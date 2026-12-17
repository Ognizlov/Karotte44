using NAudio.CoreAudioApi;
using NAudio.Wave;

namespace GlasDesign;

/// Mikrofone: Auswahl (Standard oder bestimmtes Geraet) und Umwandlung in 16 kHz mono.
internal static class MicDevices
{
    /// Alle aktiven Mikrofone (Id, Name).
    public static List<(string id, string name)> List()
    {
        var list = new List<(string, string)>();
        try
        {
            using var en = new MMDeviceEnumerator();
            foreach (var d in en.EnumerateAudioEndPoints(DataFlow.Capture, DeviceState.Active))
                list.Add((d.ID, d.FriendlyName));
        }
        catch (Exception ex) { Log.Error("Mikrofone auflisten", ex); }
        return list;
    }

    /// Gewaehltes Mikrofon, sonst das Windows-Standardgeraet (nicht das "Kommunikationsgeraet").
    public static MMDevice Open(MMDeviceEnumerator en)
    {
        var id = AiProvider.S?.MicDeviceId;
        if (!string.IsNullOrEmpty(id))
        {
            try
            {
                var d = en.GetDevice(id);
                if (d.State == DeviceState.Active) return d;
            }
            catch { }
        }
        try { return en.GetDefaultAudioEndpoint(DataFlow.Capture, Role.Console); }
        catch { return en.GetDefaultAudioEndpoint(DataFlow.Capture, Role.Communications); }
    }

    /// Wandelt einen Aufnahme-Puffer in 16-kHz-Mono-Samples um (float -1..1).
    public sealed class Converter
    {
        private readonly int _ch, _bits, _rate;
        private readonly bool _float;
        private double _pos;

        public Converter(WaveFormat fmt)
        {
            _ch = fmt.Channels;
            _bits = fmt.BitsPerSample;
            _rate = fmt.SampleRate;
            // Im geteilten Modus liefert Windows praktisch immer 32-Bit-Gleitkomma
            _float = fmt.Encoding == WaveFormatEncoding.IeeeFloat || (fmt.Encoding == WaveFormatEncoding.Extensible && _bits == 32);
        }

        public int Rate => _rate;

        /// Liefert die Mono-Werte in Originalrate an onSample und die 16-kHz-Werte an on16k.
        public (double sumSq, int frames) Process(byte[] buf, int count, Action<float> on16k)
        {
            int bps = _bits / 8;
            if (bps == 0) return (0, 0);
            int frames = count / (bps * _ch);
            double step = _rate / 16000.0, sum = 0;
            for (int f = 0; f < frames; f++)
            {
                float v = 0;
                for (int c = 0; c < _ch; c++)
                {
                    int o = (f * _ch + c) * bps;
                    v += _float && _bits == 32 ? BitConverter.ToSingle(buf, o)
                        : _bits == 16 ? BitConverter.ToInt16(buf, o) / 32768f
                        : _bits == 24 ? ((buf[o] | (buf[o + 1] << 8) | ((sbyte)buf[o + 2] << 16)) / 8388608f)
                        : _bits == 32 ? BitConverter.ToInt32(buf, o) / 2147483648f : 0;
                }
                v /= _ch;
                if (float.IsNaN(v)) v = 0;
                sum += v * v;
                _pos += 1;
                if (_pos >= step)
                {
                    _pos -= step;
                    on16k(v);
                }
            }
            return (sum, frames);
        }
    }

    public static float LevelOf(float rms) => Math.Clamp((float)(Math.Log10(rms + 1e-5) + 3.4) / 2.6f, 0, 1);
}

/// Nimmt vom Mikrofon auf, bis der Nutzer aufhoert zu sprechen (Stille-Erkennung),
/// und liefert eine kleine WAV-Datei (16 kHz, mono). Meldet laufend den Pegel fuer Animationen.
internal static class MicRecorder
{
    public sealed record Result(byte[]? Wav, string? Error);

    /// Waehrend einer Aufnahme pausiert die Namens-Erkennung.
    public static bool Recording { get; private set; }

    public static async Task<Result> RecordAsync(CancellationToken ct, double maxSeconds = 15)
    {
        WasapiCapture? cap = null;
        Recording = true;
        try
        {
            using var en = new MMDeviceEnumerator();
            var dev = MicDevices.Open(en);
            cap = new WasapiCapture(dev) { ShareMode = AudioClientShareMode.Shared };
            var conv = new MicDevices.Converter(cap.WaveFormat);
            Log.Write($"Mikrofon: {dev.FriendlyName} ({cap.WaveFormat.SampleRate} Hz, {cap.WaveFormat.BitsPerSample} Bit, {cap.WaveFormat.Channels} Kanäle, {cap.WaveFormat.Encoding})");

            var samples = new List<short>(16000 * 16);
            float noise = -1, maxRms = 0;
            bool spoke = false;
            double speechMs = 0, silenceMs = 0, totalMs = 0;
            var done = new TaskCompletionSource<string?>(TaskCreationOptions.RunContinuationsAsynchronously);
            object sync = new();

            cap.DataAvailable += (_, e) =>
            {
                lock (sync)
                {
                    var (sum, frames) = conv.Process(e.Buffer, e.BytesRecorded, v => samples.Add((short)Math.Clamp(v * 32767f, -32768, 32767)));
                    if (frames == 0) return;
                    float rms = (float)Math.Sqrt(sum / frames);
                    double ms = frames * 1000.0 / conv.Rate;
                    totalMs += ms;
                    maxRms = Math.Max(maxRms, rms);
                    AssistantHub.MicLevel = MicDevices.LevelOf(rms);

                    // Grundrauschen der ersten Momente lernen, danach langsam nachfuehren
                    if (noise < 0) noise = rms;
                    float threshold = Math.Max(0.0025f, noise * 2.6f);
                    bool voice = rms > threshold;
                    if (!voice) noise = noise * 0.95f + rms * 0.05f;
                    if (voice)
                    {
                        speechMs += ms;
                        silenceMs = 0;
                        if (speechMs > 150) spoke = true;
                    }
                    else silenceMs += ms;

                    if (spoke && silenceMs > 1200) done.TrySetResult(null);
                    else if (!spoke && totalMs > 7000) done.TrySetResult(null);
                    else if (totalMs > maxSeconds * 1000) done.TrySetResult(null);
                }
            };
            cap.RecordingStopped += (_, e) =>
            {
                if (e.Exception != null) done.TrySetException(e.Exception);
                else done.TrySetResult(null);
            };
            cap.StartRecording();

            using (ct.Register(() => done.TrySetCanceled()))
                await done.Task;
            try { cap.StopRecording(); } catch { }

            short[] data;
            lock (sync) data = samples.ToArray();
            Log.Write($"Mikrofon: {totalMs / 1000:0.0} s aufgenommen, Pegel max {maxRms:0.0000}, Sprache erkannt: {spoke}");

            if (maxRms < 0.00002f)
            {
                // Nur Nullen: Windows gibt Desktop-Programmen keinen Zugriff aufs Mikrofon
                SystemActions.Launch("ms-settings:privacy-microphone");
                return new Result(null,
                    "Vom Mikrofon kommt gar nichts an – Windows blockiert wahrscheinlich den Zugriff. Schalte unter " +
                    "Datenschutz → Mikrofon „Desktop-Apps den Zugriff auf das Mikrofon erlauben“ ein (Seite ist offen). " +
                    "Oder wähle in den GlasDesign-Einstellungen unter „Mikrofon“ ein anderes Gerät.");
            }
            if (!spoke && maxRms < 0.003f)
                return new Result(null,
                    $"Ich habe nichts gehört (Mikrofon „{dev.FriendlyName}“ ist sehr leise). Wähle in den Einstellungen unter " +
                    "„KI-Assistent → Mikrofon“ das richtige Gerät und teste es dort.");
            if (data.Length < 16000 / 3) return new Result(null, "Die Aufnahme war zu kurz. Drück noch mal und sprich los.");
            Normalize(data);
            return new Result(ToWav(data), null);
        }
        catch (TaskCanceledException)
        {
            return new Result(null, null);
        }
        catch (Exception ex) when (ex is UnauthorizedAccessException || (uint)ex.HResult == 0x80070005)
        {
            SystemActions.Launch("ms-settings:privacy-microphone");
            return new Result(null, AssistantVoice.MicHint);
        }
        catch (Exception ex) when ((uint)ex.HResult == 0x80070490)
        {
            return new Result(null, "Kein Mikrofon gefunden. Schließ eins an oder stell es in Windows unter Sound → Eingabe ein.");
        }
        catch (Exception ex)
        {
            Log.Error("Mikrofon", ex);
            return new Result(null, "Das Mikrofon konnte nicht starten (" + ex.Message + ").");
        }
        finally
        {
            Recording = false;
            AssistantHub.MicLevel = 0;
            try { cap?.Dispose(); } catch { }
        }
    }

    /// Mikrofontest fuer die Einstellungen: 3 Sekunden aufnehmen, hoechsten Pegel liefern.
    public static async Task<(float maxRms, string device, string? error)> TestAsync()
    {
        WasapiCapture? cap = null;
        try
        {
            using var en = new MMDeviceEnumerator();
            var dev = MicDevices.Open(en);
            cap = new WasapiCapture(dev) { ShareMode = AudioClientShareMode.Shared };
            var conv = new MicDevices.Converter(cap.WaveFormat);
            float max = 0;
            cap.DataAvailable += (_, e) =>
            {
                var (sum, frames) = conv.Process(e.Buffer, e.BytesRecorded, _ => { });
                if (frames > 0) max = Math.Max(max, (float)Math.Sqrt(sum / frames));
            };
            cap.StartRecording();
            await Task.Delay(3000);
            cap.StopRecording();
            return (max, dev.FriendlyName, null);
        }
        catch (Exception ex)
        {
            return (0, "", ex.Message);
        }
        finally
        {
            try { cap?.Dispose(); } catch { }
        }
    }

    /// Leise Aufnahmen anheben, damit die Erkennung besser klappt.
    private static void Normalize(short[] d)
    {
        int peak = 1;
        foreach (var s in d) peak = Math.Max(peak, Math.Abs((int)s));
        double gain = Math.Min(12, 26000.0 / peak);
        if (gain <= 1.05) return;
        for (int i = 0; i < d.Length; i++) d[i] = (short)Math.Clamp(d[i] * gain, -32768, 32767);
    }

    private static byte[] ToWav(short[] pcm)
    {
        using var ms = new MemoryStream();
        using var w = new BinaryWriter(ms);
        int dataLen = pcm.Length * 2;
        w.Write("RIFF"u8.ToArray());
        w.Write(36 + dataLen);
        w.Write("WAVEfmt "u8.ToArray());
        w.Write(16);
        w.Write((short)1);      // PCM
        w.Write((short)1);      // mono
        w.Write(16000);
        w.Write(16000 * 2);
        w.Write((short)2);
        w.Write((short)16);
        w.Write("data"u8.ToArray());
        w.Write(dataLen);
        foreach (var s in pcm) w.Write(s);
        w.Flush();
        return ms.ToArray();
    }
}
