using Windows.Media.Core;
using Windows.Media.Playback;
using Windows.Media.SpeechRecognition;
using Windows.Media.SpeechSynthesis;
using Windows.Storage.Streams;

namespace GlasDesign;

/// Sprache fuer den KI-Assistenten: Spracherkennung (Diktat, Deutsch) und Vorlesen der Antworten.
/// Nutzt die in Windows eingebaute Spracherkennung und -ausgabe.
internal sealed class AssistantVoice : IDisposable
{
    public const string PrivacyHint =
        "Spracherkennung ist in Windows ausgeschaltet. Schalte sie ein unter Einstellungen → Datenschutz und Sicherheit → " +
        "Spracherkennung → „Online-Spracherkennung“. Ich habe die Seite für dich geöffnet.";
    public const string MicHint =
        "Kein Zugriff aufs Mikrofon. Erlaube es unter Einstellungen → Datenschutz und Sicherheit → Mikrofon " +
        "(auch „Desktop-Apps den Zugriff erlauben“). Ich habe die Seite für dich geöffnet.";

    private SpeechRecognizer? _rec;
    private SpeechSynthesizer? _synth;
    private readonly MediaPlayer _player = new();

    /// Aufnahme fertig, Text wird jetzt erkannt.
    public event Action? Recognizing;

    /// Vorlesen ist fertig (oder wurde gestoppt).
    public event Action? SpeakingEnded;

    public AssistantVoice()
    {
        _player.MediaEnded += (_, _) => SpeakingEnded?.Invoke();
        _player.MediaFailed += (_, _) => SpeakingEnded?.Invoke();
    }

    /// Hoert einmal zu, bis der Nutzer eine Pause macht. Liefert den erkannten Text oder eine Fehlermeldung.
    public async Task<(string? text, string? error)> ListenAsync(CancellationToken ct)
    {
        // Mit Gemini: selbst aufnehmen und von Gemini erkennen lassen (zuverlaessiger als die Windows-Erkennung)
        if (AiProvider.IsGemini && AssistantKey.LoadGemini() != null)
        {
            var rec = await MicRecorder.RecordAsync(ct);
            if (rec.Wav == null) return (null, rec.Error);
            Recognizing?.Invoke();
            try
            {
                var text = await GeminiBrain.TranscribeAsync(rec.Wav, ct);
                return string.IsNullOrWhiteSpace(text)
                    ? (null, "Ich habe nichts verstanden. Drück noch mal aufs Mikrofon und sprich etwas lauter.")
                    : (text, null);
            }
            catch (OperationCanceledException) when (ct.IsCancellationRequested) { return (null, null); }
            catch (Exception ex)
            {
                Log.Error("Spracherkennung (Gemini)", ex);
                return (null, GeminiBrain.FriendlyError(ex));
            }
        }
        try
        {
            if (_rec == null)
            {
                var lang = SpeechRecognizer.SupportedTopicLanguages
                               .FirstOrDefault(l => l.LanguageTag.StartsWith("de", StringComparison.OrdinalIgnoreCase))
                           ?? SpeechRecognizer.SystemSpeechLanguage;
                var rec = new SpeechRecognizer(lang);
                rec.Constraints.Add(new SpeechRecognitionTopicConstraint(SpeechRecognitionScenario.Dictation, "diktat"));
                rec.Timeouts.InitialSilenceTimeout = TimeSpan.FromSeconds(7);
                rec.Timeouts.EndSilenceTimeout = TimeSpan.FromSeconds(1.1);
                rec.Timeouts.BabbleTimeout = TimeSpan.FromSeconds(0);
                var compiled = await rec.CompileConstraintsAsync().AsTask(ct);
                if (compiled.Status != SpeechRecognitionResultStatus.Success)
                {
                    rec.Dispose();
                    return (null, compiled.Status == SpeechRecognitionResultStatus.NetworkFailure
                        ? "Für die Spracherkennung braucht Windows eine Internetverbindung."
                        : "Die Spracherkennung konnte nicht starten (" + compiled.Status + ").");
                }
                _rec = rec;
            }
            var r = await _rec.RecognizeAsync().AsTask(ct);
            if (r.Status == SpeechRecognitionResultStatus.Success && !string.IsNullOrWhiteSpace(r.Text))
                return (r.Text.Trim(), null);
            if (r.Status == SpeechRecognitionResultStatus.UserCanceled) return (null, null);
            if (r.Status == SpeechRecognitionResultStatus.TimeoutExceeded || string.IsNullOrWhiteSpace(r.Text))
                return (null, "Ich habe nichts gehört. Drück noch mal aufs Mikrofon und sprich einfach los.");
            return (null, "Spracherkennung: " + r.Status);
        }
        catch (OperationCanceledException)
        {
            return (null, null);
        }
        catch (Exception ex) when ((uint)ex.HResult == 0x80045509)
        {
            ResetRecognizer();
            SystemActions.Launch("ms-settings:privacy-speech");
            return (null, PrivacyHint);
        }
        catch (Exception ex) when (ex is UnauthorizedAccessException || (uint)ex.HResult == 0x80070005)
        {
            ResetRecognizer();
            SystemActions.Launch("ms-settings:privacy-microphone");
            return (null, MicHint);
        }
        catch (Exception ex)
        {
            ResetRecognizer();
            Log.Error("Spracherkennung", ex);
            return (null, "Die Spracherkennung hat nicht funktioniert (" + ex.Message + "). Ist ein Mikrofon angeschlossen?");
        }
    }

    private void ResetRecognizer()
    {
        try { _rec?.Dispose(); } catch { }
        _rec = null;
    }

    private int _speakGen;
    private CancellationTokenSource? _speakCts;
    private PcmStreamPlayer? _stream;

    /// Liest einen Text vor: zuerst mit einer natuerlichen Stimme (Gemini / Microsoft Neural), gestreamt –
    /// die Wiedergabe beginnt mit den ersten Silben. Sonst mit einer deutschen Windows-Stimme.
    public async Task SpeakAsync(string text)
    {
        try
        {
            StopSpeaking();
            if (string.IsNullOrWhiteSpace(text)) { SpeakingEnded?.Invoke(); return; }
            int gen = ++_speakGen;
            var cts = new CancellationTokenSource(TimeSpan.FromSeconds(90));
            _speakCts = cts;
            var sink = new PcmStreamPlayer();
            _stream = sink;
            sink.Finished += () => { if (gen == _speakGen) SpeakingEnded?.Invoke(); };
            // kommt nach 12 s noch kein Ton, lieber die Windows-Stimme nehmen
            using var firstAudio = new System.Threading.Timer(_ => { if (!sink.HasData) try { cts.Cancel(); } catch { } }, null, 12000, Timeout.Infinite);

            bool natural = false;
            try { natural = await NaturalVoice.StreamAsync(text, sink, cts.Token); }
            catch (OperationCanceledException) { if (gen != _speakGen) return; natural = sink.HasData; }
            catch (Exception ex) { Log.Error("Natürliche Stimme", ex); natural = sink.HasData; }
            if (gen != _speakGen) return; // inzwischen gestoppt oder neu gestartet

            if (natural)
            {
                sink.Complete();
                if (!sink.Failed) return; // laeuft bereits
                // Ausgabegeraet liess sich nicht direkt oeffnen: als WAV ueber den Media-Player
                var wav = NaturalVoice.Wav(sink.AllPcm, sink.Rate);
                sink.Dispose();
                _stream = null;
                await PlayWavAsync(wav, gen);
                return;
            }
            sink.Dispose();
            _stream = null;
            _synth ??= CreateSynth();
            var stream = await _synth.SynthesizeTextToStreamAsync(NaturalVoice.Clean(text));
            if (gen != _speakGen) return;
            _player.Source = MediaSource.CreateFromStream(stream, stream.ContentType);
            _player.Play();
        }
        catch (Exception ex)
        {
            Log.Error("Vorlesen", ex);
            SpeakingEnded?.Invoke();
        }
    }

    private async Task PlayWavAsync(byte[] wav, int gen)
    {
        var ms = new InMemoryRandomAccessStream();
        using (var w = new DataWriter(ms))
        {
            w.WriteBytes(wav);
            await w.StoreAsync();
            await w.FlushAsync();
            w.DetachStream();
        }
        ms.Seek(0);
        if (gen != _speakGen) return;
        _player.Source = MediaSource.CreateFromStream(ms, "audio/wav");
        _player.Play();
    }

    private static SpeechSynthesizer CreateSynth()
    {
        var s = new SpeechSynthesizer();
        var voices = SpeechSynthesizer.AllVoices.Where(v => v.Language.StartsWith("de", StringComparison.OrdinalIgnoreCase)).ToList();
        var v = voices.FirstOrDefault(x => x.DisplayName.Contains("Katja", StringComparison.OrdinalIgnoreCase))
                ?? voices.FirstOrDefault(x => x.Gender == VoiceGender.Female) ?? voices.FirstOrDefault();
        if (v != null) s.Voice = v;
        s.Options.SpeakingRate = 1.02;
        s.Options.AudioPitch = 1.04;
        return s;
    }

    public bool IsSpeaking
    {
        get
        {
            if (_stream?.IsPlaying == true) return true;
            try { return _player.PlaybackSession.PlaybackState == MediaPlaybackState.Playing; }
            catch { return false; }
        }
    }

    public void StopSpeaking()
    {
        _speakGen++;
        try { _speakCts?.Cancel(); } catch { }
        var st = _stream;
        _stream = null;
        if (st != null) { st.Stop(); st.Dispose(); }
        try
        {
            if (_player.Source == null) return;
            _player.Pause();
            _player.Source = null;
        }
        catch { }
    }

    public void Dispose()
    {
        StopSpeaking();
        ResetRecognizer();
        try { _synth?.Dispose(); } catch { }
        try { _player.Dispose(); } catch { }
    }
}
