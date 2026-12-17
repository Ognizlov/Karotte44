using System.Net;
using System.Net.Http;
using System.Security;
using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace GlasDesign;

/// Natuerlich klingende Stimmen fuer Aura:
///  - Gemini (mit dem vorhandenen Gemini-Schluessel; kostenloses Kontingent ist pro Tag begrenzt)
///  - Microsoft Neural ueber Azure Speech (eigener Schluessel, 500.000 Zeichen/Monat kostenlos)
/// Klappt beides nicht, liest AssistantVoice mit der Windows-Stimme vor.
internal static class NaturalVoice
{
    public static readonly (string id, string label)[] GeminiVoices =
    {
        ("Kore", "Kore – klar und sicher"),
        ("Aoede", "Aoede – locker, luftig"),
        ("Leda", "Leda – jung und frisch"),
        ("Sulafat", "Sulafat – warm"),
        ("Despina", "Despina – sanft"),
        ("Achernar", "Achernar – weich"),
        ("Callirrhoe", "Callirrhoe – entspannt"),
        ("Zephyr", "Zephyr – hell"),
        ("Laomedeia", "Laomedeia – fröhlich"),
        ("Vindemiatrix", "Vindemiatrix – ruhig"),
        ("Erinome", "Erinome – deutlich"),
        ("Gacrux", "Gacrux – erwachsen"),
    };

    public static readonly (string id, string label)[] AzureVoices =
    {
        ("de-DE-SeraphinaMultilingualNeural", "Seraphina – sehr natürlich"),
        ("de-DE-AmalaNeural", "Amala – freundlich"),
        ("de-DE-KatjaNeural", "Katja – klar"),
        ("de-DE-LouisaNeural", "Louisa – ruhig"),
        ("de-DE-TanjaNeural", "Tanja – lebhaft"),
    };

    public const string AzureKeyUrl = "https://portal.azure.com/#create/Microsoft.CognitiveServicesSpeechServices";

    private const string GeminiApi = "https://generativelanguage.googleapis.com/v1beta/";
    private static readonly string[] GeminiTtsModels =
        { "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts", "gemini-2.5-pro-preview-tts" };
    private static readonly HttpClient Http = new() { Timeout = TimeSpan.FromSeconds(20) };
    private static readonly HashSet<string> _badModels = new();
    private static List<string>? _discovered;
    private static string? _model;
    private static DateTime _geminiPauseUntil;
    private static DateTime _azurePauseUntil;

    /// Welche Stimme zuletzt gesprochen hat bzw. warum nicht (fuer den Test in den Einstellungen).
    public static string LastInfo { get; private set; } = "";

    private static Settings S => AiProvider.S;

    /// Spricht den Text mit einer natuerlichen Stimme in den Player (gestreamt).
    /// false = keine natuerliche Stimme verfuegbar (dann Windows-Stimme benutzen).
    public static async Task<bool> StreamAsync(string text, PcmStreamPlayer sink, CancellationToken ct)
    {
        text = Clean(text);
        if (text.Length == 0) return false;
        var engine = S.VoiceEngine ?? "auto";
        if (engine == "windows") { LastInfo = "Windows-Stimme"; return false; }

        var notes = new List<string>();
        var azureKey = AssistantKey.LoadAzure();
        if (engine is "auto" or "azure")
        {
            if (azureKey == null) { if (engine == "azure") notes.Add("Azure-Schlüssel fehlt"); }
            else if (DateTime.UtcNow < _azurePauseUntil) notes.Add("Azure pausiert");
            else
            {
                try
                {
                    await AzureAsync(text, azureKey, sink, ct);
                    LastInfo = "Microsoft " + Label(AzureVoices, S.AzureVoice);
                    return true;
                }
                catch (OperationCanceledException) when (ct.IsCancellationRequested) { throw; }
                catch (Exception ex)
                {
                    Log.Write("Stimme (Azure): " + ex.Message);
                    if (sink.HasData) return true; // schon angefangen zu sprechen
                    notes.Add(ex.Message);
                }
            }
        }
        if (engine is "auto" or "gemini")
        {
            var gemKey = AssistantKey.LoadGemini();
            if (gemKey == null) notes.Add("Gemini-Schlüssel fehlt");
            else if (DateTime.UtcNow < _geminiPauseUntil) notes.Add("Gemini-Stimme: Tageslimit erreicht");
            else
            {
                try
                {
                    if (await GeminiAsync(text, gemKey, sink, ct))
                    {
                        LastInfo = "Gemini " + Label(GeminiVoices, S.GeminiVoice);
                        return true;
                    }
                    notes.Add("Gemini-Stimme nicht verfügbar");
                }
                catch (OperationCanceledException) when (ct.IsCancellationRequested) { throw; }
                catch (Exception ex)
                {
                    Log.Write("Stimme (Gemini): " + ex.Message);
                    if (sink.HasData) return true;
                    notes.Add(ex.Message);
                }
            }
        }
        LastInfo = "Windows-Stimme" + (notes.Count > 0 ? " (" + string.Join(", ", notes.Distinct()) + ")" : "");
        return false;
    }

    private static string Label((string id, string label)[] list, string? id)
    {
        foreach (var v in list) if (v.id == id) return v.label.Split('–')[0].Trim();
        return id ?? "";
    }

    /// Entfernt Markdown, Links und Emojis, damit nichts Seltsames vorgelesen wird.
    public static string Clean(string text)
    {
        var t = Regex.Replace(text, @"https?://\S+", "");
        t = Regex.Replace(t, @"[*_`#>|~]+", "");
        t = Regex.Replace(t, @"\[(.*?)\]\(.*?\)", "$1");
        t = Regex.Replace(t, @"[\u2600-\u27BF]|\p{Cs}|[\uFE0F\u200D]", "");
        t = Regex.Replace(t, @"\s+", " ").Trim();
        if (t.Length > 700)
        {
            int cut = t.LastIndexOfAny(new[] { '.', '!', '?' }, 700);
            t = t[..(cut > 200 ? cut + 1 : 700)];
        }
        return t;
    }

    // ---------------- Gemini ----------------

    private static readonly HashSet<string> _noStream = new();

    private static async Task<bool> GeminiAsync(string text, string key, PcmStreamPlayer sink, CancellationToken ct)
    {
        var voice = string.IsNullOrWhiteSpace(S.GeminiVoice) ? "Kore" : S.GeminiVoice!;
        foreach (var model in await ModelOrderAsync(key, ct))
        {
            bool stream;
            lock (_noStream) stream = !_noStream.Contains(model);
            var r = await GeminiTryAsync(model, stream, text, voice, key, sink, ct);
            if (r == Try.NoStream)
            {
                lock (_noStream) _noStream.Add(model);
                r = await GeminiTryAsync(model, false, text, voice, key, sink, ct);
            }
            if (r == Try.Ok) { _model = model; return true; }
            if (sink.HasData) return true;
            if (r == Try.BadModel)
            {
                lock (_badModels) _badModels.Add(model);
                if (_model == model) _model = null;
            }
        }
        return false;
    }

    private enum Try { Ok, BadModel, NoStream, Next }

    private static async Task<Try> GeminiTryAsync(string model, bool stream, string text, string voice, string key,
                                                  PcmStreamPlayer sink, CancellationToken ct)
    {
        var body = new JsonObject
        {
            ["contents"] = new JsonArray(new JsonObject
            {
                ["role"] = "user",
                ["parts"] = new JsonArray(new JsonObject
                {
                    ["text"] = "Say in a warm, friendly and natural voice, at a relaxed pace: " + text,
                }),
            }),
            ["generationConfig"] = new JsonObject
            {
                ["responseModalities"] = new JsonArray("AUDIO"),
                ["speechConfig"] = new JsonObject
                {
                    ["voiceConfig"] = new JsonObject
                    {
                        ["prebuiltVoiceConfig"] = new JsonObject { ["voiceName"] = voice },
                    },
                },
            },
        };
        var url = GeminiApi + "models/" + model + (stream ? ":streamGenerateContent?alt=sse" : ":generateContent");
        using var req = new HttpRequestMessage(HttpMethod.Post, url)
        {
            Content = new StringContent(body.ToJsonString(), Encoding.UTF8, "application/json"),
        };
        req.Headers.Add("x-goog-api-key", key);
        var sw = System.Diagnostics.Stopwatch.StartNew();
        using var resp = await Http.SendAsync(req, HttpCompletionOption.ResponseHeadersRead, ct);
        if (!resp.IsSuccessStatusCode)
        {
            var json = await resp.Content.ReadAsStringAsync(ct);
            Log.Write($"Stimme: {model}{(stream ? " (Stream)" : "")} -> {(int)resp.StatusCode} in {sw.ElapsedMilliseconds} ms");
            if (json.Contains("API_KEY", StringComparison.Ordinal) ||
                resp.StatusCode is HttpStatusCode.Unauthorized or HttpStatusCode.Forbidden)
                throw new Exception("Gemini-Schlüssel abgelehnt");
            if ((int)resp.StatusCode == 429)
            {
                bool daily = json.Contains("PerDay", StringComparison.OrdinalIgnoreCase) ||
                             json.Contains("per day", StringComparison.OrdinalIgnoreCase);
                _geminiPauseUntil = DateTime.UtcNow + (daily ? TimeSpan.FromHours(1) : TimeSpan.FromSeconds(60));
                throw new Exception(daily ? "Gemini-Stimme: Tageslimit erreicht" : "Gemini-Stimme: kurz zu viele Anfragen");
            }
            if (resp.StatusCode is HttpStatusCode.NotFound or HttpStatusCode.BadRequest)
                return stream ? Try.NoStream : Try.BadModel;
            if ((int)resp.StatusCode >= 500) return Try.Next; // ueberlastet -> naechstes Modell
            throw new Exception("Gemini-Stimme: Fehler " + (int)resp.StatusCode);
        }

        bool any = false;
        if (stream)
        {
            using var st = await resp.Content.ReadAsStreamAsync(ct);
            using var reader = new StreamReader(st, Encoding.UTF8);
            string? line;
            while ((line = await reader.ReadLineAsync(ct)) != null)
            {
                if (!line.StartsWith("data:", StringComparison.Ordinal)) continue;
                var payload = line[5..].Trim();
                if (payload.Length == 0 || payload == "[DONE]") continue;
                if (FeedAudio(payload, sink))
                {
                    if (!any) Log.Write($"Stimme: {model} (Stream) erste Silben nach {sw.ElapsedMilliseconds} ms");
                    any = true;
                }
            }
        }
        else
        {
            any = FeedAudio(await resp.Content.ReadAsStringAsync(ct), sink);
            Log.Write($"Stimme: {model} -> 200 in {sw.ElapsedMilliseconds} ms");
        }
        if (!any) return Try.BadModel;
        sink.Complete();
        return Try.Ok;
    }

    /// Holt Audiodaten aus einer (Teil-)Antwort und gibt sie an den Player.
    private static bool FeedAudio(string json, PcmStreamPlayer sink)
    {
        JsonNode? root;
        try { root = JsonNode.Parse(json); } catch { return false; }
        bool any = false;
        foreach (var p in root?["candidates"]?[0]?["content"]?["parts"]?.AsArray() ?? new JsonArray())
        {
            var data = p?["inlineData"]?["data"]?.GetValue<string>();
            if (string.IsNullOrEmpty(data)) continue;
            var mime = p!["inlineData"]?["mimeType"]?.GetValue<string>() ?? "";
            var bytes = Convert.FromBase64String(data);
            int rate = 24000;
            var m = Regex.Match(mime, @"rate=(\d+)");
            if (m.Success) rate = int.Parse(m.Groups[1].Value);
            if (bytes.Length > 44 && bytes[0] == 'R' && bytes[1] == 'I' && bytes[2] == 'F' && bytes[3] == 'F')
            {
                rate = BitConverter.ToInt32(bytes, 24);
                bytes = bytes[44..];
            }
            sink.Begin(rate);
            sink.Add(bytes);
            any = true;
        }
        return any;
    }

    private static async Task<List<string>> ModelOrderAsync(string key, CancellationToken ct)
    {
        var order = new List<string>();
        if (_model != null) order.Add(_model);
        order.AddRange(GeminiTtsModels);
        if (_discovered == null)
        {
            try { _discovered = await DiscoverAsync(key, ct); }
            catch (OperationCanceledException) when (ct.IsCancellationRequested) { throw; }
            catch { _discovered = new List<string>(); }
        }
        order.AddRange(_discovered);
        lock (_badModels) return order.Distinct().Where(m => !_badModels.Contains(m)).ToList();
    }

    private static async Task<List<string>> DiscoverAsync(string key, CancellationToken ct)
    {
        using var req = new HttpRequestMessage(HttpMethod.Get, GeminiApi + "models?pageSize=200");
        req.Headers.Add("x-goog-api-key", key);
        using var resp = await Http.SendAsync(req, ct);
        if (!resp.IsSuccessStatusCode) return new List<string>();
        var root = JsonNode.Parse(await resp.Content.ReadAsStringAsync(ct));
        var list = new List<string>();
        foreach (var m in root?["models"]?.AsArray() ?? new JsonArray())
        {
            var name = m?["name"]?.GetValue<string>()?.Replace("models/", "");
            if (name == null || !name.Contains("tts", StringComparison.OrdinalIgnoreCase)) continue;
            list.Add(name);
        }
        // Flash (schnell) vor Pro, neuere Versionen zuerst
        return list.OrderBy(n => n.Contains("pro") ? 1 : 0).ThenByDescending(n => n, StringComparer.Ordinal).ToList();
    }

    /// 16-Bit-PCM (mono) in eine WAV-Datei verpacken.
    public static byte[] Wav(byte[] pcm, int rate)
    {
        using var ms = new MemoryStream(pcm.Length + 44);
        using var w = new BinaryWriter(ms);
        w.Write(Encoding.ASCII.GetBytes("RIFF"));
        w.Write(36 + pcm.Length);
        w.Write(Encoding.ASCII.GetBytes("WAVEfmt "));
        w.Write(16);
        w.Write((short)1);
        w.Write((short)1);
        w.Write(rate);
        w.Write(rate * 2);
        w.Write((short)2);
        w.Write((short)16);
        w.Write(Encoding.ASCII.GetBytes("data"));
        w.Write(pcm.Length);
        w.Write(pcm);
        w.Flush();
        return ms.ToArray();
    }

    // ---------------- Azure (Microsoft Neural) ----------------

    private static async Task AzureAsync(string text, string key, PcmStreamPlayer sink, CancellationToken ct)
    {
        var region = string.IsNullOrWhiteSpace(S.AzureRegion) ? "westeurope" : S.AzureRegion!.Trim().ToLowerInvariant().Replace(" ", "");
        var voice = string.IsNullOrWhiteSpace(S.AzureVoice) ? AzureVoices[0].id : S.AzureVoice!;
        var ssml =
            "<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='de-DE'>" +
            $"<voice name='{SecurityElement.Escape(voice)}'><prosody rate='+4%'>{SecurityElement.Escape(text)}</prosody></voice></speak>";
        using var req = new HttpRequestMessage(HttpMethod.Post, $"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1")
        {
            Content = new StringContent(ssml, Encoding.UTF8, "application/ssml+xml"),
        };
        req.Content.Headers.ContentType = new System.Net.Http.Headers.MediaTypeHeaderValue("application/ssml+xml");
        req.Headers.Add("Ocp-Apim-Subscription-Key", key);
        req.Headers.Add("X-Microsoft-OutputFormat", "raw-24khz-16bit-mono-pcm");
        req.Headers.UserAgent.ParseAdd("GlasDesign");
        var sw = System.Diagnostics.Stopwatch.StartNew();
        HttpResponseMessage resp;
        try { resp = await Http.SendAsync(req, HttpCompletionOption.ResponseHeadersRead, ct); }
        catch (HttpRequestException) { throw new Exception("Azure nicht erreichbar – Region richtig?"); }
        using (resp)
        {
            Log.Write($"Stimme: Azure {voice} -> {(int)resp.StatusCode} nach {sw.ElapsedMilliseconds} ms");
            if (resp.StatusCode is HttpStatusCode.Unauthorized or HttpStatusCode.Forbidden)
                throw new Exception("Azure-Schlüssel oder Region falsch");
            if ((int)resp.StatusCode == 429)
            {
                _azurePauseUntil = DateTime.UtcNow.AddMinutes(1);
                throw new Exception("Azure: Kontingent erreicht");
            }
            if (!resp.IsSuccessStatusCode) throw new Exception("Azure: Fehler " + (int)resp.StatusCode);
            sink.Begin(24000);
            using var st = await resp.Content.ReadAsStreamAsync(ct);
            var buf = new byte[9600];
            int carry = -1;
            int n;
            while ((n = await st.ReadAsync(buf, ct)) > 0)
            {
                // nur ganze 16-Bit-Samples weitergeben
                int start = 0;
                var chunk = new List<byte>(n + 1);
                if (carry >= 0) { chunk.Add((byte)carry); carry = -1; }
                for (int i = start; i < n; i++) chunk.Add(buf[i]);
                if (chunk.Count % 2 == 1) { carry = chunk[^1]; chunk.RemoveAt(chunk.Count - 1); }
                sink.Add(chunk.ToArray());
            }
            if (!sink.HasData) throw new Exception("Azure: keine Audiodaten");
            sink.Complete();
        }
    }
}
