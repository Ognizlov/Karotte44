using System.Diagnostics;
using System.Globalization;
using Microsoft.Win32;

namespace GlasDesign;

/// Bass-Booster fuer den gesamten PC-Ton. Windows erlaubt normalen Programmen nicht, den Ton anderer
/// Programme zu veraendern – das geht nur ueber einen Audio-Baustein. Dafuer nutzen wir das kostenlose
/// "Equalizer APO": GlasDesign schreibt eine eigene kleine Filter-Datei, die APO sofort uebernimmt.
internal static class BassBoost
{
    public const string FileName = "glasdesign-bass.txt";
    public const string DownloadUrl = "https://sourceforge.net/projects/equalizerapo/";
    public const double MaxGain = 20;
    private const string Marker = "# GlasDesign-Setup v2";

    /// Ordner "config" von Equalizer APO, oder null wenn nicht installiert.
    public static string? ConfigDir
    {
        get
        {
            try
            {
                foreach (var view in new[] { RegistryView.Registry64, RegistryView.Registry32 })
                {
                    using var hk = RegistryKey.OpenBaseKey(RegistryHive.LocalMachine, view);
                    using var k = hk.OpenSubKey(@"SOFTWARE\EqualizerAPO");
                    var p = k?.GetValue("ConfigPath") as string;
                    if (string.IsNullOrEmpty(p) && k?.GetValue("InstallPath") is string ip) p = Path.Combine(ip, "config");
                    if (!string.IsNullOrEmpty(p) && Directory.Exists(p)) return p;
                }
                var def = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), "EqualizerAPO", "config");
                return Directory.Exists(def) ? def : null;
            }
            catch { return null; }
        }
    }

    public static bool Installed => ConfigDir != null;

    /// Ist unsere Datei eingebunden und beschreibbar?
    public static bool Ready
    {
        get
        {
            var dir = ConfigDir;
            if (dir == null) return false;
            try
            {
                var cfg = Path.Combine(dir, "config.txt");
                if (!File.Exists(cfg)) return false;
                var txt = File.ReadAllText(cfg);
                if (!txt.Contains(FileName, StringComparison.OrdinalIgnoreCase) || !txt.Contains(Marker)) return false;
                var f = Path.Combine(dir, FileName);
                if (!File.Exists(f)) return false;
                using (new FileStream(f, FileMode.Open, FileAccess.Write, FileShare.ReadWrite)) { }
                return true;
            }
            catch { return false; }
        }
    }

    /// Filter-Text fuer die gewuenschte Verstaerkung.
    public static string BuildConfig(bool on, double gain)
    {
        var inv = CultureInfo.InvariantCulture;
        var lines = new List<string> { "# GlasDesign Bass-Booster – wird automatisch geschrieben, bitte nicht von Hand ändern" };
        if (on && gain > 0.2)
        {
            gain = Math.Clamp(gain, 0, MaxGain);
            // Tiefbass-Kante + bei starken Werten zusaetzlicher "Druck" um 55 Hz
            double punch = gain > 10 ? (gain - 10) * 0.4 : 0;
            // Nur der Bass wird lauter, der Rest bleibt gleich laut. Erst bei sehr starken Werten
            // ein kleines bisschen absenken, damit es bei lauter Musik nicht kratzt.
            double peak = gain + punch;
            double pre = peak > 12 ? -(peak - 12) * 0.35 : 0;
            if (pre < -0.05) lines.Add(string.Format(inv, "Preamp: {0:0.0} dB", pre));
            // Tiefbass-Kante bei 90 Hz: Bass und Kick lauter, Stimmen und Mitten bleiben unveraendert
            lines.Add(string.Format(inv, "Filter: ON LSC Fc 90 Hz Gain {0:0.0} dB Q 0.71", gain));
            if (punch > 0) lines.Add(string.Format(inv, "Filter: ON PK Fc 50 Hz Gain {0:0.0} dB Q 1.4", punch));
        }
        return string.Join(Environment.NewLine, lines) + Environment.NewLine;
    }

    /// Schreibt die aktuellen Werte (ohne Admin-Rechte, sobald eingerichtet).
    public static bool Write(bool on, double gain)
    {
        var dir = ConfigDir;
        if (dir == null) return false;
        try
        {
            File.WriteAllText(Path.Combine(dir, FileName), BuildConfig(on, gain));
            return true;
        }
        catch (Exception ex)
        {
            Log.Write("Bass-Booster: schreiben fehlgeschlagen (" + ex.GetType().Name + ")");
            return false;
        }
    }

    /// Einmalige Einrichtung mit Admin-Rechten (startet GlasDesign kurz erhoeht mit "--apo-setup").
    public static bool RunSetupElevated()
    {
        try
        {
            var exe = Environment.ProcessPath!;
            var p = Process.Start(new ProcessStartInfo(exe, "--apo-setup") { UseShellExecute = true, Verb = "runas" });
            p?.WaitForExit(20000);
            return Ready;
        }
        catch (System.ComponentModel.Win32Exception)
        {
            return false; // Nutzer hat die Admin-Abfrage abgelehnt
        }
        catch (Exception ex)
        {
            Log.Error("Bass-Booster Einrichtung", ex);
            return false;
        }
    }

    /// Laeuft im erhoehten Prozess: Datei anlegen, in config.txt einbinden, fuer normale Benutzer beschreibbar machen.
    public static int SetupMain()
    {
        try
        {
            var dir = ConfigDir;
            if (dir == null) return 2;
            var f = Path.Combine(dir, FileName);
            if (!File.Exists(f)) File.WriteAllText(f, BuildConfig(false, 0));
            var cfg = Path.Combine(dir, "config.txt");
            var lines = (File.Exists(cfg) ? File.ReadAllLines(cfg) : Array.Empty<string>()).ToList();
            if (!lines.Any(l => l.Contains(Marker)))
            {
                // Standard-Einstellungen von Equalizer APO abschalten: "Preamp: -6 dB" und der Beispiel-EQ
                // machen sonst alles leiser bzw. verfaerben den Klang.
                for (int i = 0; i < lines.Count; i++)
                {
                    var t = lines[i].TrimStart();
                    if (t.StartsWith("#")) continue;
                    if (t.StartsWith("Preamp:", StringComparison.OrdinalIgnoreCase) ||
                        t.StartsWith("GraphicEQ:", StringComparison.OrdinalIgnoreCase) ||
                        (t.StartsWith("Include:", StringComparison.OrdinalIgnoreCase) && t.Contains("example", StringComparison.OrdinalIgnoreCase)))
                        lines[i] = "# (von GlasDesign deaktiviert) " + lines[i];
                }
                lines.Add(Marker);
            }
            if (!lines.Any(l => !l.TrimStart().StartsWith("#") && l.Contains(FileName, StringComparison.OrdinalIgnoreCase)))
                lines.Add("Include: " + FileName);
            File.WriteAllLines(cfg, lines);
            // Gruppe "Benutzer" (S-1-5-32-545) darf die Datei aendern
            var psi = new ProcessStartInfo("icacls.exe", $"\"{f}\" /grant *S-1-5-32-545:M")
            {
                CreateNoWindow = true,
                UseShellExecute = false,
            };
            Process.Start(psi)?.WaitForExit(10000);
            return 0;
        }
        catch (Exception ex)
        {
            Log.Error("Bass-Booster SetupMain", ex);
            return 1;
        }
    }
}
