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

    public bool Running => _engine != null;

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
                Log.Write("Namens-Erkennung: keine Offline-Spracherkennung in Windows installiert");
                return;
            }
            var engine = new SpeechRecognitionEngine(info);
            var lower = name.Trim();
            var phrases = new Choices(lower, "Hey " + lower, "Hallo " + lower, "Okay " + lower, "Hi " + lower);
            var gb = new GrammarBuilder(phrases) { Culture = info.Culture };
            engine.LoadGrammar(new Grammar(gb) { Name = "wake" });
            engine.SpeechRecognized += OnRecognized;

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
            Log.Write($"Namens-Erkennung aktiv: „{name}“ ({info.Culture.Name}, Mikrofon {dev.FriendlyName})");
        }
        catch (Exception ex)
        {
            Log.Error("Namens-Erkennung", ex);
            Stop();
        }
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
        // nur sichere Treffer (sonst springt sie bei jedem aehnlichen Wort an)
        if (e.Result.Confidence < 0.72f) return;
        if ((DateTime.Now - _lastFire).TotalSeconds < 3) return;
        _lastFire = DateTime.Now;
        Log.Write($"Namens-Erkennung: „{e.Result.Text}“ ({e.Result.Confidence:0.00})");
        System.Windows.Application.Current?.Dispatcher.BeginInvoke(_onWake);
    }

    public void Stop()
    {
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
