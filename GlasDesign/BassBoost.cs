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
                if (!File.Exists(cfg) || !File.ReadAllText(cfg).Contains(FileName, StringComparison.OrdinalIgnoreCase)) return false;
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
            double punch = gain > 8 ? (gain - 8) * 0.6 : 0;
            double peak = gain + punch * 0.7;
            // Vorverstaerkung absenken, damit es nicht uebersteuert/kratzt
            lines.Add(string.Format(inv, "Preamp: {0:0.0} dB", -peak * 0.75));
            lines.Add(string.Format(inv, "Filter: ON LSC Fc 105 Hz Gain {0:0.0} dB Q 0.71", gain));
            if (punch > 0) lines.Add(string.Format(inv, "Filter: ON PK Fc 55 Hz Gain {0:0.0} dB Q 1.1", punch));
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
            var text = File.Exists(cfg) ? File.ReadAllText(cfg) : "";
            if (!text.Contains(FileName, StringComparison.OrdinalIgnoreCase))
                File.AppendAllText(cfg, (text.Length > 0 && !text.EndsWith('\n') ? Environment.NewLine : "") +
                                        "Include: " + FileName + Environment.NewLine);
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
