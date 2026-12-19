using System.Drawing;
using System.Text.Json;
using System.Text.Json.Serialization;
using Microsoft.Win32;

namespace GlasDesign;

public enum TaskbarStyle
{
    Normal,     // Windows-Standard
    Klar,       // komplett durchsichtig
    Getoent,    // durchsichtig mit Farbton
    Milchglas,  // Unschaerfe (Blur)
    Acryl,      // Acryl-Glas (Blur + Farbton)
}

public enum GlassTint
{
    Klar,
    Hell,
    Dunkel,
}

public enum WindowGlass
{
    Aus,
    Mica,
    Acryl,
    MicaAlt,
}

public sealed class Settings
{
    public bool Enabled { get; set; } = true;
    public TaskbarStyle Taskbar { get; set; } = TaskbarStyle.Acryl;
    public int TintArgb { get; set; } = Color.FromArgb(255, 24, 28, 40).ToArgb();
    public int TintOpacity { get; set; } = 35; // Prozent
    public WindowGlass Windows { get; set; } = WindowGlass.Mica;
    public bool ExtendIntoContent { get; set; } = false;
    public bool ForceDarkMode { get; set; } = true;
    public bool ColoredBorder { get; set; } = false;
    public List<string> Exclusions { get; set; } = new() { "Taskmgr" };

    // ---- iOS-Oberflaeche ----
    public bool ShowDock { get; set; } = true;
    public bool ShowStatusBar { get; set; } = false; // veraltet (Statusleiste entfernt)
    public bool HideTaskbar { get; set; } = true;
    public bool ReserveSpace { get; set; } = false; // veraltet
    public bool ReserveDockSpace { get; set; } = false;
    public GlassTint Glass { get; set; } = GlassTint.Klar;
    public bool StrongBlur { get; set; } = true; // veraltet, nur fuer alte Einstellungsdateien
    /// 0 = keine Unschaerfe (klares Glas, beste Leistung), 1 = leicht, 2 = stark
    public int BlurLevel { get; set; } = 0;
    public int DockIconSize { get; set; } = 52;
    public int DockBottomMargin { get; set; } = 10;
    public bool ColorShimmer { get; set; } = true;
    public bool ShowAppInDock { get; set; } = true;
    public bool CustomStartMenu { get; set; } = true;
    public bool CloseAnimation { get; set; } = true;

    // ---- KI-Assistent ----
    public bool ShowAssistant { get; set; } = true;
    /// "gemini" (kostenloser Zugang moeglich) oder "claude"
    public string AssistantProvider { get; set; } = "gemini";
    /// Name des Assistenten (Anzeige, Ansprache)
    public string AssistantName { get; set; } = "Athena";
    /// 2 = alte Standardnamen ("Aura", "Lumira") wurden schon auf den neuen umgestellt
    public int AssistantNameVersion { get; set; }
    /// Mikrofon fuer die Spracheingabe (null = Windows-Standardgeraet)
    public string? MicDeviceId { get; set; }
    /// Auf den Namen hoeren ("Hey Athena") – lokal/offline, Mikrofon bleibt dafuer an
    public bool WakeWordEnabled { get; set; } = true;
    /// Wie leicht der Name ausloest: 0 = streng, 1 = normal, 2 = empfindlich
    public int WakeSensitivity { get; set; } = 1;
    /// KI als Desktop-Widget (Partikel-Kugel)
    public bool ShowAuraWidget { get; set; } = true;
    public double? AuraX { get; set; }
    public double? AuraY { get; set; }
    /// Sparmodus: weniger Bilder pro Sekunde, weniger Hintergrund-Aufnahmen
    public bool EcoMode { get; set; } = false;
    /// Bass-Booster (ueber Equalizer APO): an/aus und Verstaerkung in dB
    public bool BassBoost { get; set; } = false;
    public double BassGain { get; set; } = 8;
    /// Lautstaerke-Booster (hinter dem Bass): an/aus und Anhebung in dB (Begrenzer verhindert Uebersteuern)
    public bool LoudBoost { get; set; } = false;
    public double LoudGain { get; set; } = 10;
    public bool AssistantSpeak { get; set; } = true;
    /// Eigene Hinweistoene beim Zuhoeren (statt Windows-Sound)
    public bool AssistantSounds { get; set; } = true;
    /// Stimme: "auto" (beste verfuegbare), "gemini", "azure" oder "windows"
    public string VoiceEngine { get; set; } = "auto";
    public string? GeminiVoice { get; set; } = "Kore";
    public string? AzureVoice { get; set; } = "de-DE-SeraphinaMultilingualNeural";
    public string? AzureRegion { get; set; } = "westeurope";
    public List<string> LauncherRecent { get; set; } = new();
    public string? PromotedTrayPath { get; set; }

    // ---- Windows-Zustand von vor GlasDesign (fuer "Windows-Standard" und "Alles zuruecksetzen") ----
    /// Taskleisten-Zustand (ABM_GETSTATE) bevor GlasDesign sie ausgeblendet hat
    public int? OriginalTaskbarState { get; set; }
    /// Hell/Dunkel bevor GlasDesign (Kontrollzentrum) es das erste Mal umgeschaltet hat
    public bool? OriginalDarkMode { get; set; }
    /// Hell/Dunkel, wie im Kontrollzentrum zuletzt gewaehlt (wird beim Zurueckwechseln zu GlasDesign wieder gesetzt)
    public bool? ChosenDarkMode { get; set; }

    // ---- Sperrbildschirm ----
    public bool LockScreen { get; set; } = true;
    public int LockScreenMinutes { get; set; } = 5;
    public List<string>? Pinned { get; set; }

    // ---- Desktop-Widgets ----
    public bool ShowWidgets { get; set; } = true;
    public bool HideDesktopIcons { get; set; } = false;
    public bool LockWidgets { get; set; } = false;
    public bool SnapToGrid { get; set; } = true;
    public int GridSize { get; set; } = 40;
    public List<WidgetData> Widgets { get; set; } = new();
    public bool ShowEqualizer { get; set; } = true;
    public double? EqualizerX { get; set; }
    public double? EqualizerY { get; set; }
    public int EqualizerStyle { get; set; } = 1;

    [JsonIgnore]
    public Color Tint
    {
        get => Color.FromArgb(TintArgb);
        set => TintArgb = Color.FromArgb(255, value).ToArgb();
    }

    private static string Folder =>
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "GlasDesign");

    private static string FilePath => Path.Combine(Folder, "settings.json");

    private static readonly JsonSerializerOptions JsonOpts = new()
    {
        WriteIndented = true,
        Converters = { new JsonStringEnumConverter() },
    };

    public static bool Exists => File.Exists(FilePath);

    /// true, wenn GlasDesign auf diesem PC zum ersten Mal laeuft (noch keine Einstellungsdatei).
    [JsonIgnore]
    public static bool FreshInstall { get; set; }

    public static Settings Load()
    {
        try
        {
            if (File.Exists(FilePath))
                return JsonSerializer.Deserialize<Settings>(File.ReadAllText(FilePath), JsonOpts) ?? new Settings();
        }
        catch
        {
            // kaputte Datei -> Standardwerte
        }
        return new Settings();
    }

    /// Waehrend der Leistungsmessung sind die Effekte kurz aus. Gespeichert wird dann trotzdem dieser Wert,
    /// damit sie nach einem Absturz oder Schliessen nicht aus bleiben.
    [JsonIgnore]
    public static bool? PinnedEnabled { get; set; }

    public void Save()
    {
        try
        {
            Directory.CreateDirectory(Folder);
            bool keep = Enabled;
            if (PinnedEnabled is bool pinned) Enabled = pinned;
            string json = JsonSerializer.Serialize(this, JsonOpts);
            Enabled = keep;
            File.WriteAllText(FilePath, json);
        }
        catch
        {
            // nicht kritisch
        }
    }
}

public sealed class WidgetData
{
    public string Id { get; set; } = Guid.NewGuid().ToString("N");
    public string Title { get; set; } = "Ordner";
    public double X { get; set; } = 60;
    public double Y { get; set; } = 60;
    public int Columns { get; set; } = 4;
    public List<string> Items { get; set; } = new();
}

public static class Autostart
{
    private const string RunKey = @"Software\Microsoft\Windows\CurrentVersion\Run";
    private const string ValueName = "GlasDesign";

    private static string Command => $"\"{Environment.ProcessPath}\" --tray";

    public static bool IsEnabled
    {
        get
        {
            using var key = Registry.CurrentUser.OpenSubKey(RunKey);
            return key?.GetValue(ValueName) is string s && s.Length > 0;
        }
    }

    public static void Set(bool enabled)
    {
        using var key = Registry.CurrentUser.CreateSubKey(RunKey);
        if (enabled)
            key.SetValue(ValueName, Command);
        else
            key.DeleteValue(ValueName, false);
    }

    /// Falls die .exe verschoben wurde, den Pfad im Autostart aktualisieren.
    public static void RefreshPathIfEnabled()
    {
        try
        {
            if (IsEnabled) Set(true);
        }
        catch { }
    }
}
