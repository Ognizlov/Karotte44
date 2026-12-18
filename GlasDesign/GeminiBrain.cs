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
    // Lite-Modelle zuerst: viel schneller (meist 1–2 s) und seltener ueberlastet; fuer einen Sprachassistenten reicht das.
    private static readonly string[] Candidates =
        { "gemini-flash-lite-latest", "gemini-2.5-flash-lite", "gemini-flash-latest", "gemini-2.5-flash" };
    private static string? _model;

    private static HttpClient Http => NetHttp.Client;
    // 0 = thinkingLevel "low", 1 = thinkingBudget 0, 2 = gar keine Denk-Einstellung (je nach Modell)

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

    // Modelle, die gerade ueberlastet waren, ein paar Minuten auslassen
    private static readonly Dictionary<string, DateTime> _cooldown = new();
    private static readonly HashSet<string> _notFound = new();
    private static readonly object _lock = new();

    /// Meldung fuer die Oberflaeche (z. B. "Google ist überlastet, nehme anderes Modell …").
    public static event Action<string>? Progress;

    private static List<string> Order()
    {
        lock (_lock)
        {
            var all = (_model != null ? new[] { _model } : Array.Empty<string>())
                .Concat(Candidates)
                .Concat(_discovered ?? new List<string>())
                .Distinct()
                .Where(m => !_notFound.Contains(m))
                .ToList();
            var now = DateTime.Now;
            var fresh = all.Where(m => !_cooldown.TryGetValue(m, out var until) || until < now).ToList();
            // Wenn alle "abkuehlen", trotzdem alle probieren
            return fresh.Count > 0 ? fresh.Concat(all.Except(fresh)).ToList() : all;
        }
    }

    /// Schickt die Anfrage an mehrere Modelle gestaffelt: Kommt vom ersten nach 4 s nichts, startet parallel das naechste.
    /// Die erste brauchbare Antwort gewinnt, der Rest wird abgebrochen. So dauert es nie ewig.
    private static async Task<JsonNode> GenerateAsync(string key, JsonObject body, CancellationToken ct)
    {
        if (_discovered == null)
        {
            // einmal im Hintergrund nachsehen, welche Modelle es fuer diesen Schluessel gibt
            _discovered = new List<string>();
            _ = Task.Run(async () =>
            {
                using var t = new CancellationTokenSource(TimeSpan.FromSeconds(15));
                var found = await FindModelsAsync(key, t.Token);
                lock (_lock) _discovered = found;
            });
        }

        var models = Order();
        using var all = CancellationTokenSource.CreateLinkedTokenSource(ct);
        all.CancelAfter(TimeSpan.FromSeconds(35));
        var running = new List<(Task<JsonNode> task, string model)>();
        Exception? last = null;
        int next = 0;

        void StartNext()
        {
            if (next >= models.Count) return;
            var m = models[next++];
            running.Add((PostWithThinkingAsync(key, m, body, all.Token), m));
        }

        StartNext();
        while (running.Count > 0)
        {
            var tasks = running.Select(r => (Task)r.task).ToList();
            var stagger = Task.Delay(TimeSpan.FromSeconds(running.Count == 1 ? 3.5 : 5), all.Token);
            bool canStartMore = next < models.Count && running.Count < 4;
            if (canStartMore) tasks.Add(stagger);
            Task done;
            try { done = await Task.WhenAny(tasks); }
            catch { done = stagger; }

            if (done == stagger)
            {
                if (!all.IsCancellationRequested)
                {
                    Progress?.Invoke("dauert etwas … frage parallel ein zweites Modell");
                    StartNext();
                }
                continue;
            }

            var entry = running.First(r => r.task == done);
            running.Remove(entry);
            try
            {
                var result = await entry.task;
                lock (_lock) _model = entry.model;
                all.Cancel(); // die anderen abbrechen
                return result;
            }
            catch (GeminiException ex) when (ex.Status == HttpStatusCode.NotFound)
            {
                Log.Write($"Gemini: {entry.model} gibt es nicht (mehr)");
                lock (_lock) { _notFound.Add(entry.model); if (_model == entry.model) _model = null; }
                last ??= ex;
                StartNext();
            }
            catch (GeminiException ex) when ((int)ex.Status >= 500 || (int)ex.Status == 429)
            {
                Log.Write($"Gemini: {entry.model} -> {(int)ex.Status} (überlastet/Limit), nehme sofort das nächste Modell");
                lock (_lock) { _cooldown[entry.model] = DateTime.Now.AddMinutes((int)ex.Status == 429 ? 10 : 3); if (_model == entry.model) _model = null; }
                last = ex;
                Progress?.Invoke("Google ist überlastet – nehme ein anderes Modell …");
                StartNext();
            }
            catch (OperationCanceledException ex) when (!ct.IsCancellationRequested)
            {
                if (last is not GeminiException) last = new TaskCanceledException("Zeitüberschreitung", ex);
                if (!all.IsCancellationRequested) StartNext();
            }
            catch (GeminiException ex) when (ex.Status is HttpStatusCode.Unauthorized or HttpStatusCode.Forbidden ||
                                             ex.Body.Contains("API_KEY", StringComparison.Ordinal) ||
                                             ex.Body.Contains("ACCESS_TOKEN_TYPE_UNSUPPORTED", StringComparison.Ordinal))
            {
                all.Cancel();
                throw; // Schluesselproblem: andere Modelle helfen nicht
            }
            catch (Exception ex) when (!ct.IsCancellationRequested)
            {
                // z. B. Verbindungsfehler oder ein Modell, das die Anfrage nicht mag -> naechstes probieren
                Log.Write($"Gemini: {entry.model} -> {ex.GetType().Name}: {ex.Message}");
                if (ex is GeminiException) last = ex;
                else last ??= ex;
                if (ex is GeminiException { Status: HttpStatusCode.BadRequest })
                    lock (_lock) { _cooldown[entry.model] = DateTime.Now.AddMinutes(10); if (_model == entry.model) _model = null; }
                StartNext();
            }
        }
        ct.ThrowIfCancellationRequested();
        throw last ?? new TaskCanceledException("Zeitüberschreitung");
    }

    // Denk-Einstellung je Modell: 0 = thinkingLevel "minimal", 1 = "low", 2 = thinkingBudget 0, 3 = keine Angabe
    private static readonly Dictionary<string, int> _thinkModes = new();

    /// So wenig "Nachdenken" wie moeglich = schnelle Antworten. Kennt das Modell die Einstellung nicht, wird die naechste probiert.
    private static async Task<JsonNode> PostWithThinkingAsync(string key, string model, JsonObject body, CancellationToken ct)
    {
        int mode;
        lock (_lock)
            if (!_thinkModes.TryGetValue(model, out mode)) mode = model.Contains("2.5") ? 2 : 0;
        while (true)
        {
            var b = (JsonObject)body.DeepClone();
            var gc = b["generationConfig"] as JsonObject ?? new JsonObject();
            b["generationConfig"] = gc;
            gc.Remove("thinkingConfig");
            if (mode == 0) gc["thinkingConfig"] = new JsonObject { ["thinkingLevel"] = "minimal" };
            else if (mode == 1) gc["thinkingConfig"] = new JsonObject { ["thinkingLevel"] = "low" };
            else if (mode == 2) gc["thinkingConfig"] = new JsonObject { ["thinkingBudget"] = 0 };
            try
            {
                var r = await PostAsync(key, model, b, ct);
                lock (_lock) _thinkModes[model] = mode;
                return r;
            }
            catch (GeminiException ex) when (ex.Status == HttpStatusCode.BadRequest && mode < 3 &&
                                             (ex.Body.Contains("thinking", StringComparison.OrdinalIgnoreCase) ||
                                              ex.Body.Contains("minimal", StringComparison.OrdinalIgnoreCase)))
            {
                mode++;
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
                                   "Häufige Namen: " + AssistantHub.Name + ", Claude (nicht „Cloud“), Discord, Spotify, Steam, Chrome, YouTube. " +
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
        Fn("close_app",
            "Schließt ein offenes Programm (wie das X oben rechts; läuft es im Hintergrund weiter, wird es ganz beendet). " +
            "force=true beendet sofort ohne Nachfrage – nur wenn der Nutzer das ausdrücklich will.",
            new JsonObject { ["name"] = Str("Name des Programms, so wie der Nutzer es nennt"), ["force"] = new JsonObject { ["type"] = "boolean" } },
            "name"),
        Fn("list_open_apps", "Listet die gerade offenen Programme und Fenster auf."),
        Fn("window_control",
            "Fenster steuern: minimieren, maximieren, wiederherstellen, in den Vordergrund holen (focus) oder alle Fenster minimieren (minimize_all, dann ohne name).",
            new JsonObject { ["name"] = Str("Programm/Fenster"), ["action"] = Str(null, "minimize", "maximize", "restore", "focus", "minimize_all") },
            "action"),
        Fn("open_folder",
            "Öffnet einen Ordner im Explorer: Downloads, Dokumente, Bilder, Musik, Videos, Desktop, Papierkorb, Dieser PC oder einen vollständigen Pfad.",
            new JsonObject { ["name"] = Str("Ordner") }, "name"),
        Fn("power",
            "PC sperren (lock), Energiesparmodus (sleep), herunterfahren (shutdown, nach 30 s), neu starten (restart, nach 30 s), " +
            "abmelden (logoff, nach 20 s) oder geplantes Herunterfahren/Neustarten abbrechen (cancel).",
            new JsonObject { ["action"] = Str(null, "lock", "sleep", "shutdown", "restart", "logoff", "cancel") }, "action"),
        Fn("glasdesign",
            "Steuert GlasDesign selbst (die Oberfläche, in der du läufst): Einstellungen öffnen, Sperrbildschirm zeigen, " +
            "Desktop aufräumen, Equalizer ein/aus, Kontrollzentrum öffnen.",
            new JsonObject { ["action"] = Str(null, "open_settings", "show_lockscreen", "tidy_desktop", "toggle_equalizer", "open_control_center") },
            "action"),
        Fn("web_search", "Sucht im Internet nach aktuellen Infos (Wetter, Nachrichten, Ergebnisse, Preise, Öffnungszeiten) und liefert eine kurze Zusammenfassung.",
            new JsonObject { ["query"] = Str("Suchanfrage") }, "query"));
}
