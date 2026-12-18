using System.Text.Json;
using System.Text.RegularExpressions;

namespace GlasDesign;

/// Gemeinsamer Zustand des Assistenten, damit Fenster und Desktop-Widget dasselbe anzeigen.
internal static class AssistantHub
{
    public enum Mode { Idle, Listening, Thinking, Speaking }

    public static Mode Current { get; private set; } = Mode.Idle;
    /// Letzte Antwort bzw. Hinweis (fuer die Untertitel im Widget).
    public static string Caption { get; private set; } = "";
    /// Lautstaerke des Mikrofons beim Zuhoeren (0..1), wird vom Aufnahme-Thread gesetzt.
    public static volatile float MicLevel;

    /// Wird auf dem UI-Thread ausgeloest.
    public static event Action? Changed;

    public static void Set(Mode m, string? caption = null)
    {
        Current = m;
        if (caption != null) Caption = caption;
        if (m != Mode.Listening) MicLevel = 0;
        Changed?.Invoke();
    }

    /// Anzeigename des Assistenten (einstellbar).
    public static string Name => string.IsNullOrWhiteSpace(AiProvider.S?.AssistantName) ? "Athena" : AiProvider.S!.AssistantName.Trim();
}

/// Einfache Befehle sofort lokal ausfuehren – ohne KI, ohne Internet, ohne Wartezeit
/// ("nächstes Lied", "leiser", "Pause", "öffne Spotify" …).
internal static class QuickCommands
{
    public static (string tool, Dictionary<string, JsonElement> input)? Match(string text)
    {
        var t = text.Trim().ToLowerInvariant();
        t = Regex.Replace(t, @"[.!?,;:]+", " ");
        t = Regex.Replace(t, @"\s+", " ").Trim();
        t = Regex.Replace(t, @"^(hey |hallo |ok |okay )?(" + Regex.Escape(AssistantHub.Name.ToLowerInvariant()) + @" )?", "");
        t = Regex.Replace(t, @"^(bitte |kannst du |könntest du |mach mal |mal )+", "").Trim();
        t = Regex.Replace(t, @" ?(bitte|mal|danke)$", "").Trim();
        if (t.Length == 0 || t.Split(' ').Length > 6) return null;

        static Dictionary<string, JsonElement> In(params (string k, object v)[] kv) =>
            kv.ToDictionary(x => x.k, x => JsonSerializer.SerializeToElement(x.v));

        if (Regex.IsMatch(t, @"^(nächste[snr]?|naechste[snr]?|next|skip|überspring\w*)( (lied|song|titel|track))?$") ||
            Regex.IsMatch(t, @"^(spiel )?(das )?(nächste[snr]? |next )(lied|song|titel|track)( ab| spielen)?$") ||
            t is "weiter" or "lied überspringen" or "song überspringen")
            return ("media_control", In(("action", "next")));
        if (Regex.IsMatch(t, @"^(vorherige[snr]?|letzte[snr]?|previous|zurück)( (lied|song|titel|track))?$") ||
            t is "noch mal das letzte lied" or "eins zurück")
            return ("media_control", In(("action", "previous")));
        if (Regex.IsMatch(t, @"^(pause|pausieren|stopp?|anhalten|play|abspielen|weiterspielen|fortsetzen|musik (an|aus|stoppen|pausieren))$") ||
            Regex.IsMatch(t, @"^(mach|halt) (die )?musik (an|aus|weiter)$"))
            return ("media_control", In(("action", "play_pause")));
        if (Regex.IsMatch(t, @"^(mach )?(viel )?lauter( machen)?$"))
            return ("set_volume", In(("change", t.Contains("viel") ? 25 : 10)));
        if (Regex.IsMatch(t, @"^(mach )?(viel )?leiser( machen)?$"))
            return ("set_volume", In(("change", t.Contains("viel") ? -25 : -10)));
        if (Regex.IsMatch(t, @"^(stumm( schalten)?|ton aus|mute)$"))
            return ("set_volume", In(("mute", true)));
        if (Regex.IsMatch(t, @"^(ton an|ton wieder an|unmute)$"))
            return ("set_volume", In(("mute", false)));
        var vol = Regex.Match(t, @"^(stell )?(die )?lautstärke (auf )?(\d{1,3})( ?%| prozent)?( stellen)?$");
        if (vol.Success && int.TryParse(vol.Groups[4].Value, out int pct))
            return ("set_volume", In(("percent", Math.Clamp(pct, 0, 100))));
        // --- PC-Steuerung ---
        if (Regex.IsMatch(t, @"^((den |die )?(pc|computer|rechner|bildschirm) sperren|sperr(e)? (den |die )?(pc|computer|rechner|bildschirm))$"))
            return ("power", In(("action", "lock")));
        if (Regex.IsMatch(t, @"^((den )?(pc|computer|rechner) )?(herunterfahren|runterfahren|ausschalten)$") ||
            Regex.IsMatch(t, @"^(fahr|schalt) (den )?(pc|computer|rechner) (herunter|runter|aus)$"))
            return ("power", In(("action", "shutdown")));
        if (Regex.IsMatch(t, @"^((den )?(pc|computer|rechner) )?(neu starten|neustarten|neustart)$") ||
            Regex.IsMatch(t, @"^starte? (den )?(pc|computer|rechner) neu$"))
            return ("power", In(("action", "restart")));
        if (Regex.IsMatch(t, @"^((herunterfahren|neustart|ausschalten) )?(abbrechen|stopp|stop)$|^nicht (herunterfahren|neu starten|ausschalten)$") &&
            (PcControl.PowerPending || !t.StartsWith("abbrechen") && !t.StartsWith("stop")))
            return ("power", In(("action", "cancel")));
        if (Regex.IsMatch(t, @"^(zeig (mir )?(den )?desktop|alle fenster minimieren|minimiere alle(s| fenster)?|alles minimieren)$"))
            return ("window_control", In(("action", "minimize_all")));
        var close = Regex.Match(t, @"^(schließ|schliess|schließe|schliesse|beende|mach) (das |den |die )?(\S+( \S+){0,2}?)( sofort| hart| komplett)?( zu| aus)?$");
        static bool NotAnApp(string n) => Regex.IsMatch(n, @"\b(fenster|ton|musik|licht|lautstärke|pc|computer|bildschirm|alles|alle)\b");
        if (close.Success && (close.Groups[1].Value != "mach" || close.Groups[6].Success) && !NotAnApp(close.Groups[3].Value))
            return ("close_app", In(("name", close.Groups[3].Value), ("force", close.Groups[5].Value is " sofort" or " hart")));
        var close2 = Regex.Match(t, @"^(\S+( \S+)?) (schließen|schliessen|beenden|zumachen)$");
        if (close2.Success && !NotAnApp(close2.Groups[1].Value))
            return ("close_app", In(("name", close2.Groups[1].Value), ("force", false)));
        var folder = Regex.Match(t, @"^(öffne|oeffne|zeig( mir)?) (den |die |meine )?(downloads?|dokumente|bilder|fotos|musik|videos|desktop|papierkorb|dieser pc)( ordner)?$");
        if (folder.Success)
            return ("open_folder", In(("name", folder.Groups[4].Value)));

        var open = Regex.Match(t, @"^(öffne|oeffne|starte|start|öffnen|mach) (\S+( \S+){0,2}?)( auf| öffnen| starten)?$");
        if (open.Success && !open.Groups[2].Value.Contains(" und ") && open.Groups[1].Value != "mach" || 
            (open.Success && open.Groups[1].Value == "mach" && open.Groups[4].Value == " auf"))
            return ("open_app", In(("name", open.Groups[2].Value)));
        return null;
    }
}
