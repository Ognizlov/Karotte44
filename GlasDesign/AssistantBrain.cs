using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Anthropic;
using Anthropic.Exceptions;
using Anthropic.Models.Beta.Messages;

namespace GlasDesign;

/// API-Schluessel (Claude bzw. Gemini, je nach gewaehltem Anbieter): verschluesselt mit Windows-DPAPI (nur dieses Benutzerkonto kann ihn lesen).
/// Er wird nie geloggt und nie im Klartext gespeichert.
internal static class AssistantKey
{
    private static string PathFor(bool gemini) => Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "GlasDesign", gemini ? "gemini.key" : "assistant.key");
    private static string FilePath => PathFor(AiProvider.IsGemini);
    private static readonly byte[] Entropy = Encoding.UTF8.GetBytes("GlasDesign-Assistant-v1");

    public static bool HasStoredKey => File.Exists(FilePath);

    public static void Save(string key)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(FilePath)!);
        var data = ProtectedData.Protect(Encoding.UTF8.GetBytes(key.Trim()), Entropy, DataProtectionScope.CurrentUser);
        File.WriteAllBytes(FilePath, data);
    }

    public static string? Load() => LoadFrom(FilePath);
    public static string? LoadClaude() => LoadFrom(PathFor(false));

    /// Gemini: gespeicherter Schluessel, sonst Umgebungsvariable GEMINI_API_KEY / GOOGLE_API_KEY.
    public static string? LoadGemini() => LoadFrom(PathFor(true))
        ?? NonEmpty(Environment.GetEnvironmentVariable("GEMINI_API_KEY"))
        ?? NonEmpty(Environment.GetEnvironmentVariable("GOOGLE_API_KEY"));

    private static string? NonEmpty(string? s) => string.IsNullOrWhiteSpace(s) ? null : s.Trim();

    private static string? LoadFrom(string path)
    {
        try
        {
            if (!File.Exists(path)) return null;
            var data = ProtectedData.Unprotect(File.ReadAllBytes(path), Entropy, DataProtectionScope.CurrentUser);
            var s = Encoding.UTF8.GetString(data).Trim();
            return s.Length > 0 ? s : null;
        }
        catch (Exception ex)
        {
            Log.Write("KI-Assistent: gespeicherter Schlüssel nicht lesbar (" + ex.GetType().Name + ")");
            return null;
        }
    }

    public static void Clear()
    {
        try { File.Delete(FilePath); } catch { }
    }

    // Schluessel fuer die Microsoft-Neural-Stimme (Azure Speech), ebenfalls verschluesselt
    private static string AzurePath => Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "GlasDesign", "azure-speech.key");

    public static void SaveAzure(string key)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(AzurePath)!);
        File.WriteAllBytes(AzurePath, ProtectedData.Protect(Encoding.UTF8.GetBytes(key.Trim()), Entropy, DataProtectionScope.CurrentUser));
    }

    public static string? LoadAzure() => LoadFrom(AzurePath);

    public static void ClearAzure()
    {
        try { File.Delete(AzurePath); } catch { }
    }

    /// Gibt es irgendeine Anmeldung? (gespeicherter Schluessel oder Umgebungsvariable)
    public static bool Available => AiProvider.IsGemini
        ? LoadGemini() != null
        : HasStoredKey || !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("ANTHROPIC_API_KEY"));
}

/// Ergebnis einer Anfrage an den Assistenten.
internal sealed record AssistantReply(string Text, IReadOnlyList<string> Actions, bool IsError);

/// Das "Gehirn" des Assistenten: Claude ueber die Messages-API mit einer eigenen Werkzeug-Schleife.
/// Die Werkzeuge laufen lokal auf diesem PC (Apps oeffnen, Musik steuern, Lautstaerke …).
internal sealed class AssistantBrain
{
    private const string Model = "claude-opus-5-5";
    private const int MaxToolRounds = 8;

    /// Fuehrt ein Werkzeug aus und liefert das Ergebnis als Text an Claude zurueck.
    public delegate Task<string> ToolRunner(string name, IReadOnlyDictionary<string, JsonElement> input);

    private readonly ToolRunner _runTool;
    private readonly List<BetaMessageParam> _history = new();
    private readonly List<BetaToolUnion> _tools;
    private string _system => BuildSystemPrompt(AssistantHub.Name + ", die KI-Assistentin");
    private AnthropicClient? _client;
    private string? _clientKey;
    private DateTime _lastUse = DateTime.MinValue;
    private readonly SemaphoreSlim _busy = new(1, 1);
    private readonly GeminiBrain _gemini;

    public AssistantBrain(ToolRunner runTool)
    {
        _runTool = runTool;
        _tools = BuildTools();
        _gemini = new GeminiBrain(runTool, () => BuildSystemPrompt(AssistantHub.Name + ", die KI-Assistentin"));
    }

    public int MessageCount => _history.Count;

    /// Neues Gespraech beginnen.
    public void Reset()
    {
        _history.Clear();
        _gemini.Reset();
    }

    private AnthropicClient Client()
    {
        var key = AssistantKey.LoadClaude();
        if (_client != null && key == _clientKey) return _client;
        _clientKey = key;
        // Gespeicherter Schluessel hat Vorrang; sonst ANTHROPIC_API_KEY bzw. "ant auth login"
        _client = key != null ? new AnthropicClient { ApiKey = key } : new AnthropicClient();
        return _client;
    }

    public async Task<AssistantReply> AskAsync(string userText, CancellationToken ct)
    {
        // Einfache Befehle sofort lokal erledigen (geht auch ohne Schluessel und offline)
        var quick = QuickCommands.Match(userText);
        if (quick != null)
        {
            await _busy.WaitAsync(ct);
            try
            {
                var (tool, input) = quick.Value;
                string result = await _runTool(tool, input);
                return new AssistantReply(result, new[] { Describe(tool, input, result) }, false);
            }
            catch (Exception ex)
            {
                Log.Error("Schnellbefehl", ex);
            }
            finally { _busy.Release(); }
        }
        await _busy.WaitAsync(ct);
        if (AiProvider.IsGemini)
        {
            try { return await _gemini.AskAsync(userText, ct); }
            finally { _busy.Release(); }
        }
        int start = _history.Count;
        var actions = new List<string>();
        try
        {
            // nach langer Pause oder sehr langem Verlauf: frisch anfangen
            if ((DateTime.Now - _lastUse).TotalMinutes > 30 || _history.Count > 60) _history.Clear();
            start = _history.Count;
            _lastUse = DateTime.Now;

            var now = DateTime.Now.ToString("dddd, d. MMMM yyyy, HH:mm", new System.Globalization.CultureInfo("de-DE"));
            _history.Add(new BetaUserMessageParam
            {
                Content = new List<BetaContentBlockParam>
                {
                    new BetaTextBlockParam { Text = userText },
                    new BetaTextBlockParam { Text = $"(Lokale Zeit am PC: {now})" },
                },
            });

            var client = Client();
            var text = new StringBuilder();
            for (int round = 0; round < MaxToolRounds; round++)
            {
                BetaMessage resp = await client.Beta.Messages.Create(new MessageCreateParams
                {
                    Model = Model,
                    MaxTokens = 8000,
                    // Bei einer Ablehnung springt serverseitig das empfohlene Ersatzmodell ein
                    Betas = ["server-side-fallback-2026-07-01"],
                    Fallbacks = new Default(),
                    // Sprachassistent: schnelle, kurze Antworten
                    OutputConfig = new BetaOutputConfig { Effort = Effort.Low },
                    System = _system,
                    Tools = _tools,
                    Messages = _history,
                    CacheControl = new BetaCacheControlEphemeral(),
                }, ct);

                // Ablehnung zuerst pruefen, bevor der Inhalt gelesen wird
                if (resp.StopReason?.Raw() == "refusal")
                {
                    _history.RemoveRange(start, _history.Count - start);
                    return new AssistantReply("Dabei kann ich leider nicht helfen.", actions, false);
                }

                var toolUses = new List<BetaToolUseBlock>();
                foreach (var block in resp.Content)
                {
                    if (block.TryPickText(out BetaTextBlock? t)) text.Append(t.Text);
                    else if (block.TryPickToolUse(out BetaToolUseBlock? tu)) toolUses.Add(tu);
                }

                // Antwort unveraendert in den Verlauf (inkl. Denk-Bloecke)
                _history.Add(new BetaAssistantMessageParam
                {
                    Content = resp.Content.Select(b => new BetaContentBlockParam(b.Json)).ToList(),
                });

                string stop = resp.StopReason?.Raw() ?? "";
                if (stop == "pause_turn") continue; // Websuche laeuft noch -> weiter
                if (stop == "max_tokens" && toolUses.Count > 0)
                {
                    _history.RemoveRange(start, _history.Count - start);
                    return new AssistantReply("Die Antwort wurde zu lang. Frag bitte etwas kürzer.", actions, true);
                }
                if (stop != "tool_use" || toolUses.Count == 0)
                    return new AssistantReply(Clean(text.ToString()), actions, false);

                // Werkzeuge lokal ausfuehren – fuer jeden Aufruf genau ein Ergebnis
                var results = new List<BetaContentBlockParam>();
                foreach (var tu in toolUses)
                {
                    string result;
                    try
                    {
                        result = await _runTool(tu.Name, tu.Input);
                    }
                    catch (Exception ex)
                    {
                        Log.Error("KI-Werkzeug " + tu.Name, ex);
                        result = "Fehler: " + ex.Message;
                    }
                    actions.Add(Describe(tu.Name, tu.Input, result));
                    results.Add(new BetaToolResultBlockParam { ToolUseID = tu.ID, Content = result });
                }
                _history.Add(new BetaUserMessageParam { Content = results });
                if (text.Length > 0) text.Append(' ');
            }
            return new AssistantReply(Clean(text.ToString()), actions, false);
        }
        catch (OperationCanceledException)
        {
            _history.RemoveRange(start, _history.Count - start);
            throw;
        }
        catch (Exception ex)
        {
            _history.RemoveRange(start, Math.Max(0, _history.Count - start));
            Log.Write("KI-Assistent: Anfrage fehlgeschlagen: " + ex.GetType().Name + " " + ex.Message);
            return new AssistantReply(Friendly(ex), actions, true);
        }
        finally
        {
            _busy.Release();
        }
    }

    private static string Friendly(Exception ex)
    {
        if (ex is AnthropicUnauthorizedException)
            return "Der API-Schlüssel wurde nicht akzeptiert. Trag in den Einstellungen unter „KI-Assistent“ einen gültigen Schlüssel ein.";
        if (ex is AnthropicApiException api)
        {
            string m = api.Message;
            if (m.Contains("429")) return "Gerade zu viele Anfragen. Versuch es gleich noch einmal.";
            if (m.Contains("credit", StringComparison.OrdinalIgnoreCase) || m.Contains("billing", StringComparison.OrdinalIgnoreCase))
                return "Dein Anthropic-Konto hat kein Guthaben mehr (console.anthropic.com → Billing).";
            return "Claude hat einen Fehler gemeldet: " + Short(m);
        }
        if (ex is System.Net.Http.HttpRequestException or TaskCanceledException)
            return "Keine Verbindung zu Claude. Bist du online?";
        if (!AssistantKey.Available)
            return "Es ist noch kein API-Schlüssel eingetragen. Klick auf „Schlüssel eintragen“.";
        return "Das hat nicht geklappt: " + Short(ex.Message);
    }

    private static string Short(string s) => s.Length > 220 ? s[..220] + " …" : s;

    /// Markdown-Reste entfernen (Antworten werden angezeigt und vorgelesen).
    private static string Clean(string s)
    {
        s = s.Replace("**", "").Replace("__", "").Replace("`", "");
        s = System.Text.RegularExpressions.Regex.Replace(s, @"^\s*#+\s*", "", System.Text.RegularExpressions.RegexOptions.Multiline);
        return s.Trim();
    }

    internal static string Describe(string name, IReadOnlyDictionary<string, JsonElement> input, string result)
    {
        string Arg(string k) => input.TryGetValue(k, out var v) ? v.ToString() : "";
        return name switch
        {
            "open_app" => $"App öffnen: {Arg("name")}",
            "close_app" => $"Programm schließen: {Arg("name")}",
            "list_open_apps" => "Offene Programme abgefragt",
            "window_control" => $"Fenster: {Arg("name")} {Arg("action")}".Trim(),
            "open_folder" => $"Ordner: {Arg("name")}",
            "power" => "PC: " + Arg("action") switch { "lock" => "sperren", "sleep" => "Energiesparen", "shutdown" => "herunterfahren", "restart" => "neu starten", "logoff" => "abmelden", "cancel" => "abbrechen", var a => a },
            "open_url" => $"Webseite: {Arg("url")}",
            "media_control" => "Musik: " + Arg("action") switch { "next" => "nächstes Lied", "previous" => "vorheriges Lied", _ => "Play/Pause" },
            "now_playing" => "Musik abgefragt",
            "set_volume" => "Lautstärke geändert",
            "system_status" => "PC-Status abgefragt",
            "glasdesign" => "GlasDesign: " + Arg("action"),
            _ => name,
        };
    }

    // ------------------------------------------------------------------
    // Werkzeuge und Anweisungen
    // ------------------------------------------------------------------

    private static JsonElement Prop(object o) => JsonSerializer.SerializeToElement(o);

    private static List<BetaToolUnion> BuildTools() =>
    [
        new BetaTool
        {
            Name = "open_app",
            Description = "Öffnet ein installiertes Programm oder eine App auf dem Windows-PC des Nutzers " +
                          "(z. B. Spotify, Discord, Steam, Chrome, Rechner, Explorer, Einstellungen). " +
                          "Sucht über die App-Liste des Startmenüs. Gibt zurück, was geöffnet wurde oder ähnliche Namen.",
            InputSchema = new InputSchema
            {
                Properties = new Dictionary<string, JsonElement>
                {
                    ["name"] = Prop(new { type = "string", description = "Name der App, so wie der Nutzer sie nennt" }),
                },
                Required = ["name"],
            },
        },
        new BetaTool
        {
            Name = "open_url",
            Description = "Öffnet eine Webseite im Standardbrowser. Nur http- und https-Adressen. " +
                          "Für eine YouTube-Suche: https://www.youtube.com/results?search_query=<Suchbegriff>.",
            InputSchema = new InputSchema
            {
                Properties = new Dictionary<string, JsonElement>
                {
                    ["url"] = Prop(new { type = "string", description = "Vollständige Adresse mit https://" }),
                },
                Required = ["url"],
            },
        },
        new BetaTool
        {
            Name = "media_control",
            Description = "Steuert die gerade laufende Musik oder das Video (Spotify, YouTube im Browser usw.).",
            InputSchema = new InputSchema
            {
                Properties = new Dictionary<string, JsonElement>
                {
                    ["action"] = Prop(new { type = "string", @enum = new[] { "play_pause", "next", "previous" } }),
                },
                Required = ["action"],
            },
        },
        new BetaTool
        {
            Name = "now_playing",
            Description = "Liefert Titel, Künstler und Status der Musik, die gerade am PC läuft.",
            InputSchema = new InputSchema { Properties = new Dictionary<string, JsonElement>() },
        },
        new BetaTool
        {
            Name = "set_volume",
            Description = "Ändert die Lautstärke des PCs. Entweder absolut (percent), relativ (change, z. B. -10 für leiser) " +
                          "oder stumm schalten (mute). Ohne Angaben wird nur die aktuelle Lautstärke zurückgegeben.",
            InputSchema = new InputSchema
            {
                Properties = new Dictionary<string, JsonElement>
                {
                    ["percent"] = Prop(new { type = "integer", minimum = 0, maximum = 100 }),
                    ["change"] = Prop(new { type = "integer", minimum = -100, maximum = 100 }),
                    ["mute"] = Prop(new { type = "boolean" }),
                },
            },
        },
        new BetaTool
        {
            Name = "system_status",
            Description = "Liefert den Zustand des PCs: Akku, CPU- und RAM-Auslastung, Netzwerk und Uhrzeit.",
            InputSchema = new InputSchema { Properties = new Dictionary<string, JsonElement>() },
        },
        new BetaTool
        {
            Name = "close_app",
            Description = "Schließt ein offenes Programm (wie das X oben rechts; läuft es im Hintergrund weiter, wird es ganz beendet). " +
                          "force=true beendet sofort ohne Nachfrage – nur wenn der Nutzer das ausdrücklich will.",
            InputSchema = new InputSchema
            {
                Properties = new Dictionary<string, JsonElement>
                {
                    ["name"] = Prop(new { type = "string", description = "Name des Programms, so wie der Nutzer es nennt" }),
                    ["force"] = Prop(new { type = "boolean" }),
                },
                Required = ["name"],
            },
        },
        new BetaTool
        {
            Name = "list_open_apps",
            Description = "Listet die gerade offenen Programme und Fenster auf.",
            InputSchema = new InputSchema { Properties = new Dictionary<string, JsonElement>() },
        },
        new BetaTool
        {
            Name = "window_control",
            Description = "Fenster steuern: minimieren, maximieren, wiederherstellen, in den Vordergrund holen (focus) " +
                          "oder alle Fenster minimieren (minimize_all, dann ohne name).",
            InputSchema = new InputSchema
            {
                Properties = new Dictionary<string, JsonElement>
                {
                    ["name"] = Prop(new { type = "string", description = "Programm/Fenster" }),
                    ["action"] = Prop(new { type = "string", @enum = new[] { "minimize", "maximize", "restore", "focus", "minimize_all" } }),
                },
                Required = ["action"],
            },
        },
        new BetaTool
        {
            Name = "open_folder",
            Description = "Öffnet einen Ordner im Explorer: Downloads, Dokumente, Bilder, Musik, Videos, Desktop, Papierkorb, Dieser PC oder einen vollständigen Pfad.",
            InputSchema = new InputSchema
            {
                Properties = new Dictionary<string, JsonElement> { ["name"] = Prop(new { type = "string" }) },
                Required = ["name"],
            },
        },
        new BetaTool
        {
            Name = "power",
            Description = "PC sperren (lock), Energiesparmodus (sleep), herunterfahren (shutdown, nach 30 s), neu starten (restart, nach 30 s), " +
                          "abmelden (logoff, nach 20 s) oder geplantes Herunterfahren/Neustarten abbrechen (cancel).",
            InputSchema = new InputSchema
            {
                Properties = new Dictionary<string, JsonElement>
                {
                    ["action"] = Prop(new { type = "string", @enum = new[] { "lock", "sleep", "shutdown", "restart", "logoff", "cancel" } }),
                },
                Required = ["action"],
            },
        },
        new BetaTool
        {
            Name = "glasdesign",
            Description = "Steuert GlasDesign selbst (die Oberfläche, in der du läufst): Einstellungen öffnen, " +
                          "Sperrbildschirm zeigen, Desktop aufräumen, Equalizer ein/aus, Kontrollzentrum öffnen.",
            InputSchema = new InputSchema
            {
                Properties = new Dictionary<string, JsonElement>
                {
                    ["action"] = Prop(new
                    {
                        type = "string",
                        @enum = new[] { "open_settings", "show_lockscreen", "tidy_desktop", "toggle_equalizer", "open_control_center" },
                    }),
                },
                Required = ["action"],
            },
        },
        new BetaToolUnion(new BetaWebSearchTool20260318 { MaxUses = 3 }),
    ];

    private static string BuildSystemPrompt(string who)
    {
        string region;
        try { region = System.Globalization.RegionInfo.CurrentRegion.DisplayName; }
        catch { region = "Deutschland"; }
        return
            $"Du bist {who} in GlasDesign, einer Glas-Oberfläche für Windows. " +
            "Du läufst auf dem PC des Nutzers und wirst per Text oder Sprache gefragt.\n\n" +
            "So antwortest du:\n" +
            "- Auf Deutsch, locker und freundlich (du-Form).\n" +
            "- Kurz: meist ein bis drei Sätze. Deine Antworten werden oft laut vorgelesen, " +
            "deshalb kein Markdown, keine Listen mit Sternchen, keine Tabellen, keine Emojis und keine langen URLs im Text.\n" +
            "- Wenn der Nutzer etwas am PC erledigt haben will (App öffnen, Musik, Lautstärke, Webseite), " +
            "benutze direkt das passende Werkzeug und sag danach kurz, was du gemacht hast.\n" +
            "- Für aktuelle Infos (Wetter, Nachrichten, Ergebnisse, Preise) nutze die Websuche.\n" +
            "- Du hast die Kontrolle über den PC: Programme öffnen und schließen (close_app), Fenster minimieren/maximieren/" +
            "in den Vordergrund holen, Ordner öffnen, PC sperren, Energiesparen, herunterfahren, neu starten. " +
            "Schließen geht erst freundlich; force=true nur, wenn der Nutzer ausdrücklich sofort/hart/erzwingen sagt. " +
            "Herunterfahren und Neustart nur, wenn der Nutzer das klar will (es gibt 30 Sekunden zum Abbrechen).\n" +
            "- „Claude“ (in Spracheingaben oft als „Cloud“ oder „Klod“ verstanden) ist die Claude-App von Anthropic – " +
            "öffne dafür open_app mit name „Claude“, niemals Nextcloud oder eine andere Cloud-App, außer der Nutzer sagt ausdrücklich „Nextcloud“.\n" +
            "- Wenn eine Sprach-Eingabe unklar oder verstümmelt wirkt, rate das Wahrscheinlichste oder frag kurz nach.\n\n" +
            $"Der PC steht in der Region: {region}. Die lokale Uhrzeit steht jeweils am Ende der Nutzer-Nachricht.";
    }
}
