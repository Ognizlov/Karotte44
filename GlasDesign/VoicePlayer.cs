using NAudio.CoreAudioApi;
using NAudio.Wave;
using NAudio.Wave.SampleProviders;

namespace GlasDesign;

/// Spielt 16-Bit-PCM (mono) ab, waehrend es noch ankommt – so faengt Aura an zu sprechen,
/// sobald die ersten Silben erzeugt sind, statt auf die ganze Antwort zu warten.
internal sealed class PcmStreamPlayer : IDisposable
{
    private readonly object _sync = new();
    private BufferedWaveProvider? _buf;
    private WasapiOut? _out;
    private System.Threading.Timer? _watch;
    private readonly MemoryStream _all = new();
    private int _rate;
    private volatile bool _complete, _finished, _disposed;
    private const int PrerollMs = 220;

    /// Wiedergabe ist zu Ende (oder abgebrochen).
    public event Action? Finished;

    /// Konnte das Ausgabegeraet nicht geoeffnet werden? Dann liegt alles in AllPcm.
    public bool Failed { get; private set; }
    public bool Started => _out != null;
    public int Rate => _rate;
    public byte[] AllPcm { get { lock (_sync) return _all.ToArray(); } }

    public bool IsPlaying => _out != null && !_finished;
    public bool HasData { get { lock (_sync) return _all.Length > 0; } }

    public void Begin(int rate)
    {
        lock (_sync)
        {
            if (_buf != null) return;
            _rate = rate;
            _buf = new BufferedWaveProvider(new WaveFormat(rate, 16, 1))
            {
                BufferDuration = TimeSpan.FromMinutes(4),
                DiscardOnBufferOverflow = true,
                ReadFully = true,
            };
        }
    }

    public void Add(byte[] pcm)
    {
        if (_disposed || pcm.Length == 0) return;
        lock (_sync)
        {
            if (_buf == null) Begin(24000);
            _all.Write(pcm, 0, pcm.Length);
            _buf!.AddSamples(pcm, 0, pcm.Length);
            if (_out == null && !Failed && _buf.BufferedDuration.TotalMilliseconds >= PrerollMs) StartOutput();
        }
    }

    /// Alle Daten sind da.
    public void Complete()
    {
        lock (_sync)
        {
            _complete = true;
            if (_out == null && !Failed && _buf != null && _buf.BufferedBytes > 0) StartOutput();
        }
    }

    private void StartOutput()
    {
        try
        {
            using var en = new MMDeviceEnumerator();
            var dev = en.GetDefaultAudioEndpoint(DataFlow.Render, Role.Multimedia);
            var mix = dev.AudioClient.MixFormat;
            ISampleProvider sp = _buf!.ToSampleProvider();
            if (mix.SampleRate != _rate) sp = new WdlResamplingSampleProvider(sp, mix.SampleRate);
            sp = new MonoToChannels(sp, Math.Max(1, mix.Channels));
            var o = new WasapiOut(dev, AudioClientShareMode.Shared, true, 60);
            o.Init(new SampleToWaveProvider(sp));
            o.Play();
            _out = o;
            _watch = new System.Threading.Timer(_ => Check(), null, 80, 80);
        }
        catch (Exception ex)
        {
            Failed = true;
            Log.Write("Stimme: Direktwiedergabe nicht möglich (" + ex.Message + ")");
        }
    }

    private int _drainedTicks;

    private void Check()
    {
        if (_finished) return;
        bool drained;
        lock (_sync) drained = _complete && (_buf?.BufferedBytes ?? 0) == 0;
        // etwas nachlaufen lassen, damit das Geraet den Rest noch ausgibt
        if (drained && ++_drainedTicks >= 3) Finish();
    }

    private void Finish()
    {
        if (_finished) return;
        _finished = true;
        try { _watch?.Dispose(); } catch { }
        try { _out?.Stop(); } catch { }
        Finished?.Invoke();
    }

    public void Stop()
    {
        _complete = true;
        lock (_sync) _buf?.ClearBuffer();
        if (_out != null) Finish();
    }

    public void Dispose()
    {
        if (_disposed) return;
        _disposed = true;
        _finished = true;
        try { _watch?.Dispose(); } catch { }
        try { _out?.Stop(); } catch { }
        try { _out?.Dispose(); } catch { }
    }

    /// Verteilt ein Mono-Signal auf alle Kanaele des Ausgabegeraets.
    private sealed class MonoToChannels : ISampleProvider
    {
        private readonly ISampleProvider _src;
        private readonly int _ch;
        private float[] _tmp = Array.Empty<float>();
        public WaveFormat WaveFormat { get; }

        public MonoToChannels(ISampleProvider src, int channels)
        {
            _src = src;
            _ch = channels;
            WaveFormat = WaveFormat.CreateIeeeFloatWaveFormat(src.WaveFormat.SampleRate, channels);
        }

        public int Read(float[] buffer, int offset, int count)
        {
            int frames = count / _ch;
            if (_tmp.Length < frames) _tmp = new float[frames];
            int got = _src.Read(_tmp, 0, frames);
            for (int i = 0; i < got; i++)
                for (int c = 0; c < _ch; c++)
                    buffer[offset + i * _ch + c] = _tmp[i];
            return got * _ch;
        }
    }
}

/// Eigene, weiche Hinweistoene fuer Aura (statt des Windows-Sounds).
/// Werden einmal synthetisiert: sanfte Sinus-Glocken mit leichtem Oberton und Nachhall.
internal static class Chime
{
    private const int Rate = 48000;
    private static byte[]? _start, _done;

    /// Aufsteigend, hell – "ich hoere zu". Wartet, bis der Ton vorbei ist (damit das Mikrofon ihn nicht aufnimmt).
    public static Task PlayStartAsync() => PlayAsync(_start ??= Build(new[] { (659.25, 0.0), (987.77, 0.085) }, 0.30));

    /// Absteigend, weich – "verstanden, ich denke nach".
    public static Task PlayDoneAsync() => PlayAsync(_done ??= Build(new[] { (880.0, 0.0), (587.33, 0.075) }, 0.26));

    private static async Task PlayAsync(byte[] pcm)
    {
        try
        {
            var p = new PcmStreamPlayer();
            var tcs = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
            p.Finished += () => tcs.TrySetResult();
            p.Begin(Rate);
            p.Add(pcm);
            p.Complete();
            if (!p.Started) { p.Dispose(); return; }
            await Task.WhenAny(tcs.Task, Task.Delay(1200));
            p.Dispose();
        }
        catch (Exception ex) { Log.Write("Ton: " + ex.Message); }
    }

    /// Mehrere Glockentoene (Frequenz, Startzeit in s), Gesamtlaenge in s.
    private static byte[] Build((double freq, double at)[] notes, double length)
    {
        int n = (int)(Rate * length);
        var mix = new double[n];
        foreach (var (f, at) in notes)
        {
            int start = (int)(at * Rate);
            for (int i = start; i < n; i++)
            {
                double t = (i - start) / (double)Rate;
                double attack = Math.Min(1, t / 0.006);               // weicher Einsatz, kein Klicken
                double env = attack * Math.Exp(-t * 14);              // glockenartiges Ausklingen
                double s = Math.Sin(2 * Math.PI * f * t)
                           + 0.22 * Math.Sin(2 * Math.PI * f * 2 * t) * Math.Exp(-t * 20)  // Oberton fuer "Glas"
                           + 0.08 * Math.Sin(2 * Math.PI * f * 3.01 * t) * Math.Exp(-t * 30);
                mix[i] += s * env;
            }
        }
        // kleiner Nachhall
        int d = (int)(0.045 * Rate);
        for (int i = d; i < n; i++) mix[i] += mix[i - d] * 0.22;
        double peak = mix.Max(Math.Abs);
        double gain = peak > 0 ? 0.32 / peak : 0;
        var bytes = new byte[n * 2];
        for (int i = 0; i < n; i++)
        {
            double fade = i > n - 480 ? (n - i) / 480.0 : 1; // sauberes Ende
            short v = (short)Math.Clamp(mix[i] * gain * fade * 32767, -32768, 32767);
            bytes[i * 2] = (byte)v;
            bytes[i * 2 + 1] = (byte)(v >> 8);
        }
        return bytes;
    }
}
