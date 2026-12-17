using System.Globalization;
using System.Speech.AudioFormat;
using System.Speech.Recognition;
using NAudio.CoreAudioApi;
using NAudio.Wave;

namespace GlasDesign;

/// Hoert dauerhaft (lokal, offline) auf den Namen des Assistenten, z. B. "Aura" oder "Hey Aura".
/// Nutzt die in Windows eingebaute Offline-Spracherkennung (SAPI) – es geht nichts ins Internet.
/// Das Mikrofon kommt ueber dasselbe Geraet wie die normale Spracheingabe.
internal sealed class WakeWord : IDisposable
{
    private WasapiCapture? _cap;
    private SpeechRecognitionEngine? _engine;
    private AudioPipe? _pipe;
    private string _name = "";
    private DateTime _lastFire = DateTime.MinValue;
    private readonly Action _onWake;

    public bool Running => _engine != null || _winrt != null;
    private Windows.Media.SpeechRecognition.SpeechRecognizer? _winrt;

    /// Fuer die Einstellungen: laeuft die Erkennung, und womit?
    public static string Status { get; private set; } = "aus";

    public WakeWord(Action onWake) => _onWake = onWake;

    public void Start(string name)
    {
        string key = name + "|" + AiProvider.S?.MicDeviceId;
        if (Running && key == _name) return;
        Stop();
        _name = key;
        try
        {
            var info = PickRecognizer();
            if (info == null)
            {
                Log.Write("Namens-Erkennung: keine klassische Windows-Spracherkennung installiert -> moderne Erkennung");
                _ = StartWinRtAsync(name.Trim());
                return;
            }
            var engine = new SpeechRecognitionEngine(info);
            var lower = name.Trim();
            var words = new List<string> { lower };
            var phrases = new Choices(words.SelectMany(w => new[] { w, "Hey " + w, "Hallo " + w, "Okay " + w, "Hi " + w }).ToArray());
            var gb = new GrammarBuilder(phrases) { Culture = info.Culture };
            engine.LoadGrammar(new Grammar(gb) { Name = "wake", Weight = 1f });
            // "Auffang"-Grammatik: normale Sprache landet hier statt faelschlich beim Namen
            try
            {
                engine.LoadGrammar(new DictationGrammar { Name = "garbage", Weight = 0.6f });
                Log.Write("Namens-Erkennung: Auffang-Grammatik aktiv");
            }
            catch (Exception ex) { Log.Write("Namens-Erkennung: ohne Auffang-Grammatik (" + ex.Message + ")"); }
            engine.SpeechRecognized += OnRecognized;
            engine.SpeechRecognitionRejected += (_, e) =>
            {
                if (e.Result != null && e.Result.Text.Length > 0 && e.Result.Grammar?.Name == "wake") Log.Write($"Namens-Erkennung: verworfen „{e.Result.Text}“ ({e.Result.Confidence:0.00})");
            };

            if (string.IsNullOrEmpty(AiProvider.S?.MicDeviceId))
            {
                // Windows-Standardmikrofon direkt nutzen (am zuverlaessigsten)
                engine.SetInputToDefaultAudioDevice();
                _engine = engine;
                engine.RecognizeAsync(RecognizeMode.Multiple);
                Status = $"aktiv ({info.Culture.Name}, Windows-Standardmikrofon)";
                Log.Write("Namens-Erkennung aktiv: " + Status);
                return;
            }

            _pipe = new AudioPipe();
            engine.SetInputToAudioStream(_pipe, new SpeechAudioFormatInfo(16000, AudioBitsPerSample.Sixteen, AudioChannel.Mono));

            using var en = new MMDeviceEnumerator();
            var dev = MicDevices.Open(en);
            var cap = new WasapiCapture(dev) { ShareMode = AudioClientShareMode.Shared };
            var conv = new MicDevices.Converter(cap.WaveFormat);
            var buf = new List<byte>(4096);
            cap.DataAvailable += (_, e) =>
            {
                // waehrend einer normalen Aufnahme Stille liefern (Erkennung pausiert, Takt bleibt)
                bool mute = MicRecorder.Recording || AssistantHub.Current != AssistantHub.Mode.Idle;
                buf.Clear();
                conv.Process(e.Buffer, e.BytesRecorded, v =>
                {
                    short s = mute ? (short)0 : (short)Math.Clamp(v * 32767f, -32768, 32767);
                    buf.Add((byte)s);
                    buf.Add((byte)(s >> 8));
                });
                _pipe?.Write(buf.ToArray());
            };
            cap.StartRecording();
            _cap = cap;
            _engine = engine;
            engine.RecognizeAsync(RecognizeMode.Multiple);
            Status = $"aktiv ({info.Culture.Name}, {dev.FriendlyName})";
            Log.Write($"Namens-Erkennung aktiv: „{name}“ ({info.Culture.Name}, Mikrofon {dev.FriendlyName})");
        }
        catch (Exception ex)
        {
            Log.Error("Namens-Erkennung", ex);
            Stop();
            _ = StartWinRtAsync(name.Trim());
        }
    }

    /// Ersatzweg: moderne Windows-Erkennung mit fester Wortliste (offline, nutzt das Standardmikrofon).
    private async Task StartWinRtAsync(string name)
    {
        try
        {
            var lang = Windows.Media.SpeechRecognition.SpeechRecognizer.SystemSpeechLanguage;
            var rec = new Windows.Media.SpeechRecognition.SpeechRecognizer(lang);
            rec.Constraints.Add(new Windows.Media.SpeechRecognition.SpeechRecognitionListConstraint(
                new[] { name, "Hey " + name, "Hallo " + name, "Okay " + name }, "wake"));
            var comp = await rec.CompileConstraintsAsync();
            if (comp.Status != Windows.Media.SpeechRecognition.SpeechRecognitionResultStatus.Success)
            {
                Status = "nicht verfügbar (" + comp.Status + ")";
                Log.Write("Namens-Erkennung: " + Status);
                rec.Dispose();
                return;
            }
            rec.ContinuousRecognitionSession.AutoStopSilenceTimeout = TimeSpan.FromDays(1);
            rec.ContinuousRecognitionSession.ResultGenerated += (_, e) =>
            {
                var r = e.Result;
                Log.Write($"Namens-Erkennung (modern): „{r.Text}“ ({r.Confidence})");
                if (r.Status != Windows.Media.SpeechRecognition.SpeechRecognitionResultStatus.Success) return;
                if (r.Confidence == Windows.Media.SpeechRecognition.SpeechRecognitionConfidence.Rejected ||
                    r.Confidence == Windows.Media.SpeechRecognition.SpeechRecognitionConfidence.Low) return;
                if (r.RawConfidence < 0.6) return; // sonst zu viele Fehlausloesungen
                Fire();
            };
            rec.ContinuousRecognitionSession.Completed += async (_, e) =>
            {
                // Sitzung endet z. B. nach Fehlern -> neu starten, solange wir noch aktiv sind
                Log.Write("Namens-Erkennung (modern) beendet: " + e.Status);
                await Task.Delay(2000);
                if (_winrt == rec) try { await rec.ContinuousRecognitionSession.StartAsync(); } catch { }
            };
            await rec.ContinuousRecognitionSession.StartAsync();
            _winrt = rec;
            Status = $"aktiv ({lang.LanguageTag}, Windows-Standardmikrofon)";
            Log.Write("Namens-Erkennung aktiv (modern): " + Status);
        }
        catch (Exception ex) when ((uint)ex.HResult == 0x80045509)
        {
            Status = "nicht verfügbar – in Windows „Online-Spracherkennung“ einschalten";
            Log.Write("Namens-Erkennung: " + Status);
        }
        catch (Exception ex)
        {
            Status = "nicht verfügbar (" + ex.Message + ")";
            Log.Error("Namens-Erkennung (modern)", ex);
        }
    }

    private void Fire()
    {
        if ((DateTime.Now - _lastFire).TotalSeconds < 3) return;
        _lastFire = DateTime.Now;
        System.Windows.Application.Current?.Dispatcher.BeginInvoke(_onWake);
    }

    private static RecognizerInfo? PickRecognizer()
    {
        var all = SpeechRecognitionEngine.InstalledRecognizers();
        return all.FirstOrDefault(r => r.Culture.TwoLetterISOLanguageName == CultureInfo.CurrentUICulture.TwoLetterISOLanguageName)
               ?? all.FirstOrDefault(r => r.Culture.TwoLetterISOLanguageName == "de")
               ?? all.FirstOrDefault(r => r.Culture.TwoLetterISOLanguageName == "en")
               ?? all.FirstOrDefault();
    }

    private void OnRecognized(object? sender, SpeechRecognizedEventArgs e)
    {
        var r = e.Result;
        if (r.Grammar?.Name != "wake") return; // normale Sprache (Auffang-Grammatik)
        Log.Write($"Namens-Erkennung: „{r.Text}“ ({r.Confidence:0.00})");
        // nur sichere Treffer, sonst springt sie bei jedem aehnlichen Wort an
        if (r.Confidence < 0.72f) return;
        // der Name selbst muss sicher erkannt sein (nicht nur "Hey")
        var nameWord = r.Words.LastOrDefault();
        if (nameWord != null && nameWord.Confidence < 0.6f) return;
        Fire();
    }

    public void Stop()
    {
        var w = _winrt;
        _winrt = null;
        if (w != null) { try { _ = w.ContinuousRecognitionSession.CancelAsync(); } catch { } try { w.Dispose(); } catch { } }
        Status = "aus";
        try { _engine?.RecognizeAsyncCancel(); } catch { }
        try { _cap?.StopRecording(); } catch { }
        try { _cap?.Dispose(); } catch { }
        _cap = null;
        _pipe?.Close();
        _pipe = null;
        try { _engine?.Dispose(); } catch { }
        _engine = null;
    }

    public void Dispose() => Stop();

    /// Endloser Datenstrom fuer SAPI: Read wartet, bis neue Mikrofon-Daten da sind.
    private sealed class AudioPipe : Stream
    {
        private readonly Queue<byte[]> _q = new();
        private byte[]? _cur;
        private int _curPos;
        private bool _closed;
        private readonly object _sync = new();

        public void Write(byte[] data)
        {
            lock (_sync)
            {
                if (_closed) return;
                if (_q.Count > 200) _q.Dequeue(); // nicht unendlich puffern
                _q.Enqueue(data);
                Monitor.PulseAll(_sync);
            }
        }

        public override int Read(byte[] buffer, int offset, int count)
        {
            lock (_sync)
            {
                while (true)
                {
                    if (_cur != null && _curPos < _cur.Length)
                    {
                        int n = Math.Min(count, _cur.Length - _curPos);
                        Array.Copy(_cur, _curPos, buffer, offset, n);
                        _curPos += n;
                        return n;
                    }
                    if (_q.Count > 0) { _cur = _q.Dequeue(); _curPos = 0; continue; }
                    if (_closed) return 0;
                    Monitor.Wait(_sync, 500);
                }
            }
        }

        public override void Close()
        {
            lock (_sync) { _closed = true; Monitor.PulseAll(_sync); }
            base.Close();
        }

        public override bool CanRead => true;
        public override bool CanSeek => false;
        public override bool CanWrite => false;
        public override long Length => -1;
        public override long Position { get => 0; set { } }
        public override void Flush() { }
        public override long Seek(long offset, SeekOrigin origin) => 0;
        public override void SetLength(long value) { }
        public override void Write(byte[] buffer, int offset, int count) { }
    }
}
