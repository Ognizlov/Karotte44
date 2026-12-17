using NAudio.CoreAudioApi;
using NAudio.Wave;

namespace GlasDesign;

/// Nimmt vom Standard-Mikrofon auf, bis der Nutzer aufhoert zu sprechen (Stille-Erkennung),
/// und liefert eine kleine WAV-Datei (16 kHz, mono). Meldet laufend den Pegel fuer Animationen.
internal static class MicRecorder
{
    public sealed record Result(byte[]? Wav, string? Error);

    public static async Task<Result> RecordAsync(CancellationToken ct, double maxSeconds = 15)
    {
        WasapiCapture? cap = null;
        try
        {
            using var en = new MMDeviceEnumerator();
            MMDevice dev;
            try { dev = en.GetDefaultAudioEndpoint(DataFlow.Capture, Role.Communications); }
            catch { dev = en.GetDefaultAudioEndpoint(DataFlow.Capture, Role.Console); }
            Log.Write("Mikrofon: " + dev.FriendlyName);

            cap = new WasapiCapture(dev) { ShareMode = AudioClientShareMode.Shared };
            var fmt = cap.WaveFormat;
            int ch = fmt.Channels, rate = fmt.SampleRate;
            int bits = fmt.BitsPerSample;
            // Im geteilten Modus liefert Windows praktisch immer 32-Bit-Gleitkomma
            bool isFloat = fmt.Encoding == WaveFormatEncoding.IeeeFloat || (fmt.Encoding == WaveFormatEncoding.Extensible && bits == 32);

            var samples = new List<short>(16000 * 16);
            double step = rate / 16000.0, pos = 0;
            float noise = 0.004f;        // geschaetztes Grundrauschen
            bool spoke = false;
            double speechMs = 0, silenceMs = 0, totalMs = 0;
            var done = new TaskCompletionSource<string?>(TaskCreationOptions.RunContinuationsAsynchronously);
            object sync = new();

            cap.DataAvailable += (_, e) =>
            {
                lock (sync)
                {
                    int bytesPerSample = bits / 8;
                    int frames = e.BytesRecorded / (bytesPerSample * ch);
                    double sum = 0;
                    for (int f = 0; f < frames; f++)
                    {
                        float v = 0;
                        for (int c = 0; c < ch; c++)
                        {
                            int o = (f * ch + c) * bytesPerSample;
                            v += isFloat && bits == 32 ? BitConverter.ToSingle(e.Buffer, o)
                                : bits == 16 ? BitConverter.ToInt16(e.Buffer, o) / 32768f
                                : bits == 24 ? ((e.Buffer[o] | (e.Buffer[o + 1] << 8) | ((sbyte)e.Buffer[o + 2] << 16)) / 8388608f)
                                : bits == 32 ? BitConverter.ToInt32(e.Buffer, o) / 2147483648f : 0;
                        }
                        v /= ch;
                        sum += v * v;
                        // einfaches Herunterrechnen auf 16 kHz
                        pos += 1;
                        if (pos >= step)
                        {
                            pos -= step;
                            samples.Add((short)Math.Clamp(v * 32767f, -32768, 32767));
                        }
                    }
                    if (frames == 0) return;
                    float rms = (float)Math.Sqrt(sum / frames);
                    double ms = frames * 1000.0 / rate;
                    totalMs += ms;
                    // Pegel fuer die Animation (0..1)
                    AssistantHub.MicLevel = Math.Clamp((float)(Math.Log10(rms + 1e-5) + 3.2) / 2.4f, 0, 1);

                    bool voice = rms > Math.Max(0.012f, noise * 3.2f);
                    if (!voice) noise = noise * 0.97f + rms * 0.03f;
                    if (voice)
                    {
                        speechMs += ms;
                        silenceMs = 0;
                        if (speechMs > 180) spoke = true;
                    }
                    else silenceMs += ms;

                    if (spoke && silenceMs > 1100) done.TrySetResult(null);
                    else if (!spoke && totalMs > 7000) done.TrySetResult("Ich habe nichts gehört. Ist das richtige Mikrofon in Windows als Standard eingestellt?");
                    else if (totalMs > maxSeconds * 1000) done.TrySetResult(null);
                }
            };
            cap.RecordingStopped += (_, e) =>
            {
                if (e.Exception != null) done.TrySetException(e.Exception);
                else done.TrySetResult(null);
            };
            cap.StartRecording();

            string? err;
            using (ct.Register(() => done.TrySetCanceled()))
                err = await done.Task;
            try { cap.StopRecording(); } catch { }

            if (err != null) return new Result(null, err);
            short[] data;
            lock (sync) data = samples.ToArray();
            if (!spoke || data.Length < 16000 / 3) return new Result(null, "Ich habe nichts verstanden. Drück noch mal aufs Mikrofon und sprich etwas lauter.");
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
            AssistantHub.MicLevel = 0;
            try { cap?.Dispose(); } catch { }
        }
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
