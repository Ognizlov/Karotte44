using System.Text.Json;

namespace GlasDesign;

/// Was der Assistent in GlasDesign selbst ausloesen darf (wird von TrayApp/ShellUi gesetzt).
internal sealed class AssistantActions
{
    public Action OpenSettings { get; set; } = () => { };
    public Action ShowLockScreen { get; set; } = () => { };
    public Action TidyDesktop { get; set; } = () => { };
    public Action ToggleEqualizer { get; set; } = () => { };
    public Action OpenControlCenter { get; set; } = () => { };
}

/// Fuehrt die Werkzeuge des KI-Assistenten lokal aus. Laeuft auf dem UI-Thread.
/// Programme oeffnen/schliessen, Fenster, Ordner, Musik, Lautstaerke, PC sperren/herunterfahren (mit 30 s zum Abbrechen).
/// Nichts loeschen, keine beliebigen Befehle, nur http(s)-Adressen.
internal static class AssistantTools
{
    public static async Task<string> RunAsync(string name, IReadOnlyDictionary<string, JsonElement> input,
        MediaService media, AssistantActions actions)
    {
        switch (name)
        {
            case "open_app":
                return await OpenAppAsync(Str(input, "name"));

            case "close_app":
                return await PcControl.CloseAppAsync(Str(input, "name"),
                    input.TryGetValue("force", out var f) && f.ValueKind == JsonValueKind.True);

            case "list_open_apps":
                return PcControl.ListApps();

            case "window_control":
                return PcControl.WindowAction(Str(input, "name"), Str(input, "action"));

            case "open_folder":
                return PcControl.OpenFolder(Str(input, "name"));

            case "power":
                return PcControl.Power(Str(input, "action"));

            case "open_url":
            {
                var url = Str(input, "url").Trim();
                if (!Uri.TryCreate(url, UriKind.Absolute, out var uri) || (uri.Scheme != "https" && uri.Scheme != "http"))
                    return "Nicht geöffnet: nur http- oder https-Adressen sind erlaubt.";
                SystemActions.Launch(uri.AbsoluteUri);
                return "Im Browser geöffnet: " + uri.Host;
            }

            case "media_control":
            {
                if (!media.HasSession) return "Gerade läuft keine Musik und kein Video, das sich steuern lässt.";
                switch (Str(input, "action"))
                {
                    case "next": media.Next(); break;
                    case "previous": media.Previous(); break;
                    default: media.PlayPause(); break;
                }
                await Task.Delay(700);
                return NowPlaying(media);
            }

            case "now_playing":
                return NowPlaying(media);

            case "set_volume":
            {
                var cur = AudioVolume.Get();
                if (cur == null) return "Kein Audio-Ausgabegerät gefunden.";
                double level = cur.Value.level;
                if (input.TryGetValue("mute", out var m) && m.ValueKind is JsonValueKind.True or JsonValueKind.False)
                {
                    AudioVolume.SetMute(m.GetBoolean());
                    return m.GetBoolean() ? "Ton ist jetzt stumm." : $"Ton ist wieder an ({level * 100:0} %).";
                }
                if (input.TryGetValue("percent", out var p) && p.TryGetDouble(out double pct))
                    level = pct / 100.0;
                else if (input.TryGetValue("change", out var c) && c.TryGetDouble(out double ch))
                    level += ch / 100.0;
                else
                    return $"Lautstärke: {cur.Value.level * 100:0} %{(cur.Value.muted ? " (stumm)" : "")}.";
                level = Math.Clamp(level, 0, 1);
                AudioVolume.Set(level);
                return $"Lautstärke jetzt {level * 100:0} %.";
            }

            case "system_status":
            {
                double cpu = await SystemLoad.CpuPercentAsync();
                var (used, total) = SystemLoad.Ram();
                var (hasBat, bat, charging) = SystemActions.Battery();
                var (wifi, eth) = SystemActions.Network();
                string net = eth ? "LAN verbunden" : wifi ? "WLAN verbunden" : "kein Netzwerk erkannt";
                string batTxt = hasBat ? $"Akku {bat} %{(charging ? ", lädt" : "")}" : "kein Akku (Desktop-PC)";
                return $"CPU {cpu:0} %, RAM {used:0.0} von {total:0} GB belegt, {batTxt}, {net}, Uhrzeit {DateTime.Now:HH:mm}.";
            }

            case "glasdesign":
            {
                switch (Str(input, "action"))
                {
                    case "open_settings": actions.OpenSettings(); return "GlasDesign-Einstellungen geöffnet.";
                    case "show_lockscreen": actions.ShowLockScreen(); return "Sperrbildschirm wird angezeigt.";
                    case "tidy_desktop": actions.TidyDesktop(); return "Desktop aufgeräumt.";
                    case "toggle_equalizer": actions.ToggleEqualizer(); return "Equalizer umgeschaltet.";
                    case "open_control_center": actions.OpenControlCenter(); return "Kontrollzentrum geöffnet.";
                    default: return "Unbekannte Aktion.";
                }
            }

            default:
                return "Unbekanntes Werkzeug: " + name;
        }
    }

    private static string Str(IReadOnlyDictionary<string, JsonElement> input, string key) =>
        input.TryGetValue(key, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() ?? "" : "";

    private static string NowPlaying(MediaService media)
    {
        if (!media.HasSession || string.IsNullOrWhiteSpace(media.Title)) return "Gerade läuft nichts.";
        string who = string.IsNullOrWhiteSpace(media.Artist) ? "" : " von " + media.Artist;
        return $"„{media.Title}“{who} – {(media.IsPlaying ? "läuft" : "pausiert")}.";
    }

    private static readonly Dictionary<string, string[]> Synonyms = new(StringComparer.OrdinalIgnoreCase)
    {
        ["rechner"] = new[] { "Rechner", "Calculator" },
        ["taschenrechner"] = new[] { "Rechner", "Calculator" },
        ["einstellungen"] = new[] { "Einstellungen", "Settings" },
        ["windows einstellungen"] = new[] { "Einstellungen", "Settings" },
        ["explorer"] = new[] { "Explorer", "Datei-Explorer", "File Explorer" },
        ["datei explorer"] = new[] { "Explorer", "Datei-Explorer", "File Explorer" },
        ["browser"] = new[] { "Google Chrome", "Microsoft Edge", "Firefox", "Opera GX", "Brave" },
        ["chrome"] = new[] { "Google Chrome" },
        ["edge"] = new[] { "Microsoft Edge" },
        ["editor"] = new[] { "Editor", "Notepad" },
        ["task manager"] = new[] { "Task-Manager", "Task Manager" },
        ["taskmanager"] = new[] { "Task-Manager", "Task Manager" },
    };

    private static async Task<string> OpenAppAsync(string query)
    {
        query = query.Trim();
        if (query.Length == 0) return "Kein App-Name angegeben.";
        query = Alias(query);
        if (AppCatalog.Apps.Count == 0)
        {
            AppCatalog.Refresh();
            for (int i = 0; i < 25 && AppCatalog.Apps.Count == 0; i++) await Task.Delay(200);
        }
        var apps = AppCatalog.Apps;
        if (apps.Count == 0) return "Die App-Liste konnte nicht geladen werden.";

        var candidates = new List<string> { query };
        if (Synonyms.TryGetValue(Norm(query), out var syn)) candidates.InsertRange(0, syn);

        AppInfo? best = null;
        int bestScore = 0;
        foreach (var cand in candidates)
        {
            string q = Norm(cand);
            foreach (var a in apps)
            {
                int sc = Score(Norm(a.Name), q);
                if (sc > bestScore || (sc == bestScore && best != null && a.Name.Length < best.Name.Length))
                {
                    bestScore = sc;
                    best = a;
                }
            }
            if (bestScore >= 80) break;
        }
        // "Claude" darf nie eine andere App treffen (frueher: Nextcloud, weil "Cloud" verstanden wurde)
        if (IsClaude(query) && (best == null || !Norm(best.Name).Contains("claude")))
        {
            SystemActions.Launch("https://claude.ai/");
            return "Claude im Browser geöffnet (claude.ai) – die Claude-App ist nicht installiert.";
        }
        if (best != null && bestScore >= 45)
        {
            AppCatalog.Launch(best);
            return "Geöffnet: " + best.Name;
        }
        var similar = apps.Select(a => (a, s: Similarity(Norm(a.Name), Norm(query))))
            .OrderByDescending(x => x.s).Take(5).Select(x => x.a.Name);
        return $"Keine App „{query}“ gefunden. Ähnliche Apps: {string.Join(", ", similar)}.";
    }

    /// Spracherkennung macht aus "Claude" oft "Cloud", "Klod" o. Ae. -> immer Claude meinen.
    internal static string Alias(string query)
    {
        query = System.Text.RegularExpressions.Regex.Replace(query.Trim(), @"^(den|die|das|dem|mein|meine|meinen)\s+", "",
            System.Text.RegularExpressions.RegexOptions.IgnoreCase);
        var n = Norm(query);
        return IsClaude(n) ? "Claude" : query;
    }

    private static bool IsClaude(string q) =>
        Norm(q) is "claude" or "cloud" or "clod" or "klod" or "klot" or "clode" or "claud" or "klaud" or "claude ai"
            or "claude app" or "die claude app" or "cloud app" or "cloud ki" or "claude ki" or "clout" or "klaut";

    internal static bool IsGlasDesign(string q) => Norm(q) is "glasdesign" or "glas design" or "glass design";

    internal static string Norm(string s)
    {
        var chars = s.ToLowerInvariant().Where(c => char.IsLetterOrDigit(c) || c == ' ').ToArray();
        return string.Join(' ', new string(chars).Split(' ', StringSplitOptions.RemoveEmptyEntries));
    }

    internal static int Score(string name, string q)
    {
        if (name.Length == 0 || q.Length == 0) return 0;
        if (name == q) return 100;
        if (name.StartsWith(q)) return 85;
        if (name.Split(' ').Any(w => w.StartsWith(q))) return 75;
        // Treffer mitten im Wort nur bei laengeren Namen ("cloud" darf nicht "Nextcloud" oeffnen)
        if (name.Contains(q)) return q.Length >= 6 ? 65 : 30;
        if (q.Contains(name) && name.Length >= 4) return 55;
        double sim = Similarity(name, q);
        return sim >= 0.78 ? 50 : (int)(sim * 40);
    }

    /// 0..1, 1 = gleich (Levenshtein).
    private static double Similarity(string a, string b)
    {
        if (a.Length == 0 || b.Length == 0) return 0;
        var d = new int[a.Length + 1, b.Length + 1];
        for (int i = 0; i <= a.Length; i++) d[i, 0] = i;
        for (int j = 0; j <= b.Length; j++) d[0, j] = j;
        for (int i = 1; i <= a.Length; i++)
            for (int j = 1; j <= b.Length; j++)
                d[i, j] = Math.Min(Math.Min(d[i - 1, j] + 1, d[i, j - 1] + 1), d[i - 1, j - 1] + (a[i - 1] == b[j - 1] ? 0 : 1));
        return 1.0 - (double)d[a.Length, b.Length] / Math.Max(a.Length, b.Length);
    }
}
