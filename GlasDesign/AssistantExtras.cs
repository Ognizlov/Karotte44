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
        t = Regex.Replace(t, @"[.!?,;:]+", " ").Trim();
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
        var open = Regex.Match(t, @"^(öffne|oeffne|starte|start|öffnen|mach) (\S+( \S+){0,2}?)( auf| öffnen| starten)?$");
        if (open.Success && !open.Groups[2].Value.Contains(" und ") && open.Groups[1].Value != "mach" || 
            (open.Success && open.Groups[1].Value == "mach" && open.Groups[4].Value == " auf"))
            return ("open_app", In(("name", open.Groups[2].Value)));
        return null;
    }
}
