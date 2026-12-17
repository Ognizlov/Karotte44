using System.Net;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace GlasDesign;

/// Welcher KI-Anbieter fuer den Assistenten verwendet wird (Einstellung "AssistantProvider").
internal static class AiProvider
{
    public static Settings? S;
    public static bool IsGemini => !string.Equals(S?.AssistantProvider, "claude", StringComparison.OrdinalIgnoreCase);
    public static string Name => IsGemini ? "Gemini" : "Claude";
    public static string KeyUrl => IsGemini ? "https://aistudio.google.com/apikey" : "https://console.anthropic.com/settings/keys";
    public static string KeyPrompt => IsGemini ? "Google-Gemini-API-Schlüssel (beginnt mit AQ. oder AIza):" : "Anthropic API-Schlüssel (sk-ant-…):";
}

/// Assistent ueber Google Gemini (REST, generateContent) mit denselben lokalen Werkzeugen wie Claude.
/// Kostenloser Zugang ueber aistudio.google.com moeglich (mit Tageslimit).
internal sealed class GeminiBrain
{
    private const string Api = "https://generativelanguage.googleapis.com/v1beta/";
    private const int MaxToolRounds = 8;

    // Reihenfolge: aktuelles Flash-Modell (Alias), dann feste Namen. Bei 404 wird das naechste probiert.
    private static readonly string[] Candidates = { "gemini-flash-latest", "gemini-2.5-flash", "gemini-2.5-flash-lite" };
    private static string? _model;

    private static readonly HttpClient Http = new() { Timeout = TimeSpan.FromSeconds(40) };
    // 0 = thinkingLevel "low", 1 = thinkingBudget 0, 2 = gar keine Denk-Einstellung (je nach Modell)
    private static int _thinkMode;

    private readonly AssistantBrain.ToolRunner _runTool;
    private readonly Func<string> _system;
    private readonly List<JsonNode> _history = new();
    private DateTime _lastUse = DateTime.MinValue;

    public GeminiBrain(AssistantBrain.ToolRunner runTool, Func<string> system)
    {
        _runTool = runTool;
        _system = system;
    }

    public void Reset() => _history.Clear();

    private sealed class GeminiException : Exception
    {
        public HttpStatusCode Status { get; }
        public string Body { get; }
        public GeminiException(HttpStatusCode status, string body) : base($"Gemini {(int)status}") { Status = status; Body = body; }
    }

    public async Task<AssistantReply> AskAsync(string userText, CancellationToken ct)
    {
        var actions = new List<string>();
        if ((DateTime.Now - _lastUse).TotalMinutes > 30 || _history.Count > 60) _history.Clear();
        int start = _history.Count;
        _lastUse = DateTime.Now;
        try
        {
            var key = AssistantKey.LoadGemini();
            if (key == null)
                return new AssistantReply("Es ist noch kein Gemini-Schlüssel eingetragen. Klick auf „Schlüssel eintragen“.", actions, true);

            var now = DateTime.Now.ToString("dddd, d. MMMM yyyy, HH:mm", new System.Globalization.CultureInfo("de-DE"));
            _history.Add(new JsonObject
            {
                ["role"] = "user",
                ["parts"] = new JsonArray(
                    new JsonObject { ["text"] = userText },
                    new JsonObject { ["text"] = $"(Lokale Zeit am PC: {now})" }),
            });

            var text = new StringBuilder();
            for (int round = 0; round < MaxToolRounds; round++)
            {
                var body = new JsonObject
                {
                    ["systemInstruction"] = new JsonObject { ["parts"] = new JsonArray(new JsonObject { ["text"] = _system() }) },
                    ["contents"] = new JsonArray(_history.Select(h => h.DeepClone()).ToArray()),
                    ["tools"] = new JsonArray(new JsonObject { ["functionDeclarations"] = Declarations() }),
                    ["generationConfig"] = new JsonObject { ["maxOutputTokens"] = 4096 },
                };
                var resp = await GenerateAsync(key, body, ct);

                var cand = resp["candidates"]?.AsArray().FirstOrDefault();
                var content = cand?["content"];
                string finish = cand?["finishReason"]?.GetValue<string>() ?? "";
                if (content == null || content["parts"] is not JsonArray parts)
                {
                    _history.RemoveRange(start, _history.Count - start);
                    bool blocked = resp["promptFeedback"]?["blockReason"] != null || finish is "SAFETY" or "PROHIBITED_CONTENT" or "BLOCKLIST";
                    return new AssistantReply(blocked ? "Dabei kann ich leider nicht helfen." : "Darauf habe ich gerade keine Antwort bekommen. Frag bitte nochmal.", actions, !blocked);
                }

                // Antwort unveraendert in den Verlauf (inkl. Signaturen der Denk-Schritte)
                var modelTurn = content.DeepClone();
                modelTurn["role"] = "model";
                _history.Add(modelTurn);

                var calls = new List<JsonObject>();
                foreach (var p in parts)
                {
                    if (p is not JsonObject po) continue;
                    if (po["thought"]?.GetValue<bool>() == true) continue;
                    if (po["functionCall"] is JsonObject fc) calls.Add(fc);
                    else if (po["text"] is JsonValue tv) text.Append(tv.GetValue<string>());
                }

                if (calls.Count == 0)
                    return new AssistantReply(Clean(text.ToString()), actions, false);

                var responses = new JsonArray();
                foreach (var fc in calls)
                {
                    string name = fc["name"]?.GetValue<string>() ?? "";
                    var input = ToInput(fc["args"]);
                    string result;
                    try
                    {
                        result = name == "web_search"
                            ? await WebSearchAsync(key, input.TryGetValue("query", out var q) ? q.ToString() : userText, ct)
                            : await _runTool(name, input);
                    }
                    catch (OperationCanceledException) { throw; }
                    catch (Exception ex)
                    {
                        Log.Error("KI-Werkzeug " + name, ex);
                        result = "Fehler: " + ex.Message;
                    }
                    actions.Add(name == "web_search"
                        ? "Websuche: " + (input.TryGetValue("query", out var qq) ? qq.ToString() : "")
                        : AssistantBrain.Describe(name, input, result));
                    var fr = new JsonObject
                    {
                        ["name"] = name,
                        ["response"] = new JsonObject { ["result"] = result },
                    };
                    if (fc["id"] is JsonNode id) fr["id"] = id.DeepClone();
                    responses.Add(new JsonObject { ["functionResponse"] = fr });
                }
                _history.Add(new JsonObject { ["role"] = "user", ["parts"] = responses });
                if (text.Length > 0) text.Append(' ');
            }
            return new AssistantReply(Clean(text.ToString()), actions, false);
        }
        catch (OperationCanceledException) when (ct.IsCancellationRequested)
        {
            _history.RemoveRange(start, _history.Count - start);
            throw;
        }
        catch (Exception ex)
        {
            _history.RemoveRange(start, Math.Max(0, _history.Count - start));
            Log.Write("KI-Assistent (Gemini): Anfrage fehlgeschlagen: " + ex.GetType().Name + " " + ex.Message +
                      (ex.InnerException != null ? " / " + ex.InnerException.Message : "") +
                      (ex is GeminiException ge ? " / " + (ge.Body.Length > 400 ? ge.Body[..400] : ge.Body) : ""));
            return new AssistantReply(Friendly(ex), actions, true);
        }
    }

    /// Anfrage senden; probiert bei unbekanntem Modell automatisch das naechste.
    private static List<string>? _discovered;
    private static DateTime _discoveredAt;

    private static async Task<JsonNode> GenerateAsync(string key, JsonObject body, CancellationToken ct)
    {
        Exception? last = null;
        var tried = new HashSet<string>();
        // Runde 1: bekannte Modelle; Runde 2: alle Flash-Modelle, die Google fuer diesen Schluessel anbietet;
        // Runde 3: kurz warten und das Ganze noch einmal (Ueberlastung ist meist nach Sekunden vorbei)
        for (int round = 0; round < 3; round++)
        {
            List<string> models;
            if (round == 0)
                models = (_model != null ? new[] { _model } : Array.Empty<string>()).Concat(Candidates).Distinct().ToList();
            else
            {
                if (_discovered == null || (DateTime.Now - _discoveredAt).TotalHours > 6)
                {
                    _discovered = await FindModelsAsync(key, ct);
                    _discoveredAt = DateTime.Now;
                }
                models = round == 1
                    ? _discovered.Where(m => !tried.Contains(m)).ToList()
                    : tried.Where(m => !_notFound.Contains(m)).ToList();
                if (round == 2)
                {
                    if (models.Count == 0) break;
                    Log.Write("Gemini: alle Modelle ausgelastet, warte kurz und versuche es erneut");
                    await Task.Delay(2500, ct);
                }
            }
            foreach (var m in models.Take(8))
            {
                tried.Add(m);
                try
                {
                    var r = await PostWithThinkingAsync(key, m, body, ct);
                    _model = m;
                    return r;
                }
                catch (GeminiException ex) when (ex.Status == HttpStatusCode.NotFound)
                {
                    Log.Write($"Gemini: {m} gibt es nicht (mehr)");
                    _notFound.Add(m);
                    if (_model == m) _model = null;
                    last ??= ex;
                }
                catch (GeminiException ex) when ((int)ex.Status >= 500 || (int)ex.Status == 429)
                {
                    // Google ueberlastet oder Gratis-Kontingent dieses Modells aufgebraucht -> naechstes Modell
                    Log.Write($"Gemini: {m} -> {(int)ex.Status} (überlastet/Limit), probiere das nächste Modell");
                    last = ex;
                    await Task.Delay(400, ct);
                }
                catch (TaskCanceledException ex) when (!ct.IsCancellationRequested)
                {
                    Log.Write($"Gemini: {m} -> keine Antwort nach {Http.Timeout.TotalSeconds:0} s, probiere das nächste Modell");
                    last = ex;
                }
            }
        }
        throw last ?? new GeminiException(HttpStatusCode.NotFound, "kein passendes Gemini-Modell gefunden");
    }

    private static readonly HashSet<string> _notFound = new();

    /// Wenig "Nachdenken" = schnelle Antworten. Kennt das Modell die Einstellung nicht, wird die naechste probiert.
    private static async Task<JsonNode> PostWithThinkingAsync(string key, string model, JsonObject body, CancellationToken ct)
    {
        while (true)
        {
            var b = (JsonObject)body.DeepClone();
            var gc = b["generationConfig"] as JsonObject ?? new JsonObject();
            b["generationConfig"] = gc;
            if (_thinkMode == 0) gc["thinkingConfig"] = new JsonObject { ["thinkingLevel"] = "low" };
            else if (_thinkMode == 1) gc["thinkingConfig"] = new JsonObject { ["thinkingBudget"] = 0 };
            try
            {
                return await PostAsync(key, model, b, ct);
            }
            catch (GeminiException ex) when (ex.Status == HttpStatusCode.BadRequest && _thinkMode < 2 &&
                                             ex.Body.Contains("thinking", StringComparison.OrdinalIgnoreCase))
            {
                _thinkMode++;
            }
        }
    }

    private static async Task<JsonNode> PostAsync(string key, string model, JsonObject body, CancellationToken ct)
    {
        var sw = System.Diagnostics.Stopwatch.StartNew();
        using var req = new HttpRequestMessage(HttpMethod.Post, $"{Api}models/{model}:generateContent")
        {
            Content = new StringContent(body.ToJsonString(), Encoding.UTF8, "application/json"),
        };
        req.Headers.Add("x-goog-api-key", key);
        using var resp = await Http.SendAsync(req, ct);
        var s = await resp.Content.ReadAsStringAsync(ct);
        Log.Write($"Gemini: {model} -> {(int)resp.StatusCode} in {sw.ElapsedMilliseconds} ms");
        if (!resp.IsSuccessStatusCode) throw new GeminiException(resp.StatusCode, s);
        return JsonNode.Parse(s) ?? new JsonObject();
    }

    /// Alle Flash-Modelle, die Google fuer diesen Schluessel anbietet (stabile zuerst, dann Lite, dann Vorschau).
    private static async Task<List<string>> FindModelsAsync(string key, CancellationToken ct)
    {
        try
        {
            using var req = new HttpRequestMessage(HttpMethod.Get, $"{Api}models?pageSize=200");
            req.Headers.Add("x-goog-api-key", key);
            using var resp = await Http.SendAsync(req, ct);
            if (!resp.IsSuccessStatusCode) return new List<string>();
            var root = JsonNode.Parse(await resp.Content.ReadAsStringAsync(ct));
            var names = (root?["models"]?.AsArray() ?? new JsonArray())
                .Where(m => m?["supportedGenerationMethods"]?.AsArray().Any(x => x?.GetValue<string>() == "generateContent") == true)
                .Select(m => (m!["name"]?.GetValue<string>() ?? "").Replace("models/", ""))
                .Where(n => n.StartsWith("gemini") && n.Contains("flash") &&
                            !new[] { "image", "tts", "live", "audio", "embedding", "thinking", "exp" }.Any(n.Contains))
                .ToList();
            int Rank(string n) => (n.Contains("preview") ? 2 : 0) + (n.Contains("lite") ? 1 : 0);
            var list = names.OrderBy(Rank).ThenByDescending(n => n).ToList();
            Log.Write("Gemini: verfügbare Modelle: " + string.Join(", ", list));
            return list;
        }
        catch (OperationCanceledException) when (ct.IsCancellationRequested) { throw; }
        catch { return new List<string>(); }
    }

    /// Sprache zu Text: schickt die Mikrofon-Aufnahme (WAV) an Gemini und bekommt den gesprochenen Text zurueck.
    public static async Task<string> TranscribeAsync(byte[] wav, CancellationToken ct)
    {
        var key = AssistantKey.LoadGemini() ?? throw new InvalidOperationException("Kein Gemini-Schlüssel");
        var body = new JsonObject
        {
            ["contents"] = new JsonArray(new JsonObject
            {
                ["role"] = "user",
                ["parts"] = new JsonArray(
                    new JsonObject { ["inlineData"] = new JsonObject { ["mimeType"] = "audio/wav", ["data"] = Convert.ToBase64String(wav) } },
                    new JsonObject
                    {
                        ["text"] = "Schreib wörtlich auf, was in dieser Aufnahme gesagt wird (meist Deutsch). " +
                                   "Gib nur den gesprochenen Text zurück, ohne Anführungszeichen und ohne Kommentar. " +
                                   "Wenn nichts Verständliches gesagt wird, gib genau ein Minuszeichen zurück.",
                    }),
            }),
            ["generationConfig"] = new JsonObject { ["maxOutputTokens"] = 1024, ["temperature"] = 0 },
        };
        var resp = await GenerateAsync(key, body, ct);
        var parts = resp["candidates"]?.AsArray().FirstOrDefault()?["content"]?["parts"]?.AsArray();
        var sb = new StringBuilder();
        if (parts != null)
            foreach (var p in parts)
                if (p?["thought"]?.GetValue<bool>() != true && p?["text"] is JsonValue t) sb.Append(t.GetValue<string>());
        var text = sb.ToString().Trim().Trim('"', '„', '“');
        return text == "-" ? "" : text;
    }

    /// Fehlertext fuer die Spracheingabe.
    public static string FriendlyError(Exception ex) => Friendly(ex);

    /// Websuche als eigene Anfrage mit Google-Suche (laesst sich nicht immer mit eigenen Werkzeugen mischen).
    private async Task<string> WebSearchAsync(string key, string query, CancellationToken ct)
    {
        var body = new JsonObject
        {
            ["contents"] = new JsonArray(new JsonObject
            {
                ["role"] = "user",
                ["parts"] = new JsonArray(new JsonObject
                {
                    ["text"] = $"Suche im Web und fasse die Antwort kurz auf Deutsch zusammen (aktuelle Fakten, Zahlen, Datum): {query}",
                }),
            }),
            ["tools"] = new JsonArray(new JsonObject { ["google_search"] = new JsonObject() }),
            ["generationConfig"] = new JsonObject { ["maxOutputTokens"] = 2048 },
        };
        var resp = await GenerateAsync(key, body, ct);
        var parts = resp["candidates"]?.AsArray().FirstOrDefault()?["content"]?["parts"]?.AsArray();
        var sb = new StringBuilder();
        if (parts != null)
            foreach (var p in parts)
                if (p?["thought"]?.GetValue<bool>() != true && p?["text"] is JsonValue t) sb.Append(t.GetValue<string>());
        return sb.Length > 0 ? sb.ToString() : "Die Websuche hat nichts geliefert.";
    }

    private static Dictionary<string, JsonElement> ToInput(JsonNode? args)
    {
        var d = new Dictionary<string, JsonElement>();
        if (args is JsonObject o)
            foreach (var kv in o)
                d[kv.Key] = JsonSerializer.SerializeToElement(kv.Value);
        return d;
    }

    private static string Friendly(Exception ex)
    {
        if (ex is GeminiException g)
        {
            string b = g.Body;
            if (b.Contains("ACCESS_TOKEN_TYPE_UNSUPPORTED"))
                return "Google nimmt diesen Schlüssel gerade nicht an (bekanntes Problem mit neuen AQ.-Schlüsseln). " +
                       "Erstell auf aistudio.google.com einen neuen Schlüssel, am besten in einem neuen Projekt.";
            if (b.Contains("API_KEY_INVALID") || b.Contains("API key not valid") || g.Status is HttpStatusCode.Unauthorized)
                return "Der Gemini-Schlüssel wurde nicht akzeptiert. Trag in den Einstellungen unter „KI-Assistent“ einen gültigen Schlüssel ein.";
            if ((int)g.Status >= 500 || b.Contains("high demand", StringComparison.OrdinalIgnoreCase))
                return "Google ist gerade überlastet – alle Gemini-Modelle waren besetzt. Versuch es in ein paar Sekunden noch einmal.";
            if ((int)g.Status == 429)
                return "Das kostenlose Gemini-Limit ist gerade erreicht. Warte eine Minute – oder bis morgen, wenn das Tageslimit voll ist.";
            if (g.Status == HttpStatusCode.Forbidden)
                return "Google erlaubt diesen Schlüssel gerade nicht (Zugriff verweigert). Erstell auf aistudio.google.com einen neuen.";
            if (b.Contains("location is not supported", StringComparison.OrdinalIgnoreCase))
                return "Gemini ist in deiner Region über diesen Zugang nicht verfügbar.";
            string msg = "";
            try { msg = JsonNode.Parse(b)?["error"]?["message"]?.GetValue<string>() ?? ""; } catch { }
            return "Gemini hat einen Fehler gemeldet: " + (msg.Length > 200 ? msg[..200] + " …" : msg);
        }
        if (ex is TaskCanceledException)
            return "Gemini hat nicht rechtzeitig geantwortet (Google ist gerade langsam). Versuch es gleich noch einmal.";
        if (ex is HttpRequestException h)
            return "Keine Verbindung zu Gemini (" + (h.InnerException?.Message ?? h.Message) + "). Bist du online, " +
                   "oder blockiert eine Firewall/ein Virenschutz GlasDesign?";
        return "Das hat nicht geklappt: " + ex.Message;
    }

    private static string Clean(string s)
    {
        s = s.Replace("**", "").Replace("__", "").Replace("`", "");
        s = System.Text.RegularExpressions.Regex.Replace(s, @"^\s*#+\s*", "", System.Text.RegularExpressions.RegexOptions.Multiline);
        s = System.Text.RegularExpressions.Regex.Replace(s, @"^\s*\*\s+", "", System.Text.RegularExpressions.RegexOptions.Multiline);
        return s.Trim();
    }

    // ------------------------------------------------------------------
    // Werkzeuge (gleiche Namen wie beim Claude-Assistenten)
    // ------------------------------------------------------------------

    private static JsonObject Fn(string name, string desc, JsonObject? props = null, params string[] required)
    {
        var f = new JsonObject { ["name"] = name, ["description"] = desc };
        if (props != null)
        {
            var p = new JsonObject { ["type"] = "object", ["properties"] = props };
            if (required.Length > 0) p["required"] = new JsonArray(required.Select(r => (JsonNode)JsonValue.Create(r)!).ToArray());
            f["parameters"] = p;
        }
        return f;
    }

    private static JsonObject Str(string? desc = null, params string[] options)
    {
        var o = new JsonObject { ["type"] = "string" };
        if (desc != null) o["description"] = desc;
        if (options.Length > 0) o["enum"] = new JsonArray(options.Select(x => (JsonNode)JsonValue.Create(x)!).ToArray());
        return o;
    }

    private static JsonArray Declarations() => new(
        Fn("open_app",
            "Öffnet ein installiertes Programm oder eine App auf dem Windows-PC (z. B. Spotify, Discord, Steam, Chrome, Rechner, Explorer). " +
            "Gibt zurück, was geöffnet wurde oder ähnliche Namen.",
            new JsonObject { ["name"] = Str("Name der App, so wie der Nutzer sie nennt") }, "name"),
        Fn("open_url",
            "Öffnet eine Webseite im Standardbrowser (nur http/https). Für eine YouTube-Suche: https://www.youtube.com/results?search_query=<Suchbegriff>.",
            new JsonObject { ["url"] = Str("Vollständige Adresse mit https://") }, "url"),
        Fn("media_control", "Steuert die gerade laufende Musik oder das Video (Spotify, YouTube im Browser usw.).",
            new JsonObject { ["action"] = Str(null, "play_pause", "next", "previous") }, "action"),
        Fn("now_playing", "Liefert Titel, Künstler und Status der Musik, die gerade am PC läuft."),
        Fn("set_volume",
            "Ändert die Lautstärke des PCs: absolut (percent 0–100), relativ (change, z. B. -10 für leiser) oder stumm (mute). " +
            "Ohne Angaben wird nur die aktuelle Lautstärke zurückgegeben.",
            new JsonObject
            {
                ["percent"] = new JsonObject { ["type"] = "integer" },
                ["change"] = new JsonObject { ["type"] = "integer" },
                ["mute"] = new JsonObject { ["type"] = "boolean" },
            }),
        Fn("system_status", "Liefert den Zustand des PCs: Akku, CPU- und RAM-Auslastung, Netzwerk und Uhrzeit."),
        Fn("glasdesign",
            "Steuert GlasDesign selbst (die Oberfläche, in der du läufst): Einstellungen öffnen, Sperrbildschirm zeigen, " +
            "Desktop aufräumen, Equalizer ein/aus, Kontrollzentrum öffnen.",
            new JsonObject { ["action"] = Str(null, "open_settings", "show_lockscreen", "tidy_desktop", "toggle_equalizer", "open_control_center") },
            "action"),
        Fn("web_search", "Sucht im Internet nach aktuellen Infos (Wetter, Nachrichten, Ergebnisse, Preise, Öffnungszeiten) und liefert eine kurze Zusammenfassung.",
            new JsonObject { ["query"] = Str("Suchanfrage") }, "query"));
}
