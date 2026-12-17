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

    /// Was zuletzt gehoert wurde (fuer die Einstellungen, zum Einstellen der Empfindlichkeit).
    public static string LastHeard { get; private set; } = "";

    /// 0 = streng, 1 = normal, 2 = empfindlich
    private static int Sensitivity => Math.Clamp(AiProvider.S?.WakeSensitivity ?? 1, 0, 2);

    /// Schreibweisen, die ungefaehr gleich klingen – die Erkennung bildet daraus verschiedene Aussprachen.
    private static List<string> Variants(string name)
    {
        var list = new List<string> { name };
        switch (name.ToLowerInvariant())
        {
            case "athena": list.AddRange(new[] { "Atena", "Atheena", "Athene" }); break;
            case "jarvis": list.AddRange(new[] { "Jarwis", "Dschawis" }); break;
            case "nova": list.Add("Nowa"); break;
        }
        return list;
    }

    public WakeWord(Action onWake) => _onWake = onWake;

    public void Start(string name)
    {
        string key = name + "|" + AiProvider.S?.MicDeviceId + "|" + Sensitivity;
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
            var words = Variants(name.Trim());
            var phrases = new Choices(words.SelectMany(w => new[] { w, "Hey " + w, "Hallo " + w, "Okay " + w, "Hi " + w }).Distinct().ToArray());
            var gb = new GrammarBuilder(phrases) { Culture = info.Culture };
            engine.LoadGrammar(new Grammar(gb) { Name = "wake", Weight = 1f });
            // "Auffang"-Grammatik: normale Sprache landet hier statt faelschlich beim Namen.
            // Bei "empfindlich" weglassen (reagiert dann am besten, aber auch mal versehentlich).
            if (Sensitivity < 2)
                try
                {
                    engine.LoadGrammar(new DictationGrammar { Name = "garbage", Weight = Sensitivity == 0 ? 0.55f : 0.3f });
                }
                catch (Exception ex) { Log.Write("Namens-Erkennung: ohne Auffang-Grammatik (" + ex.Message + ")"); }
            engine.SpeechRecognized += OnRecognized;
            engine.SpeechRecognitionRejected += (_, e) =>
            {
                if (e.Result != null && e.Result.Text.Length > 0 && e.Result.Grammar?.Name == "wake")
                {
                    LastHeard = $"überhört „{e.Result.Text}“ ({e.Result.Confidence:0.00})";
                    Log.Write("Namens-Erkennung: " + LastHeard);
                }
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
                Variants(name).SelectMany(w => new[] { w, "Hey " + w, "Hallo " + w, "Okay " + w }).Distinct(), "wake"));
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
                double min = Sensitivity switch { 0 => 0.7, 2 => 0.3, _ => 0.5 };
                LastHeard = $"{(r.RawConfidence >= min ? "erkannt" : "zu unsicher")} „{r.Text}“ ({r.RawConfidence:0.00})";
                if (r.RawConfidence < min) return; // sonst zu viele Fehlausloesungen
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
        var (minAll, minName) = Sensitivity switch { 0 => (0.7f, 0.55f), 2 => (0.35f, 0.2f), _ => (0.5f, 0.35f) };
        var nameWord = r.Words.LastOrDefault();
        bool ok = r.Confidence >= minAll && (nameWord == null || nameWord.Confidence >= minName);
        LastHeard = $"{(ok ? "erkannt" : "zu unsicher")} „{r.Text}“ ({r.Confidence:0.00})";
        Log.Write("Namens-Erkennung: " + LastHeard);
        if (ok) Fire();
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
