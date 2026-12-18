using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;

namespace GlasDesign;

/// PC-Steuerung fuer die KI: Programme schliessen, Fenster steuern, Ordner oeffnen, PC sperren/herunterfahren.
/// Schliessen geht zuerst "freundlich" (wie das X oben rechts), damit ungespeicherte Arbeit nachfragen kann.
/// Systemprozesse und GlasDesign selbst werden nie beendet.
internal static class PcControl
{
    private sealed record Win(IntPtr Hwnd, int Pid, string Title, string Proc, string Desc, string Class);

    private static readonly HashSet<string> Protected = new(StringComparer.OrdinalIgnoreCase)
    {
        "system", "idle", "csrss", "winlogon", "wininit", "lsass", "services", "smss", "svchost", "dwm", "fontdrvhost",
        "sihost", "ctfmon", "runtimebroker", "searchhost", "startmenuexperiencehost", "shellexperiencehost",
        "textinputhost", "applicationframehost", "securityhealthservice", "msmpeng", "audiodg", "conhost",
        "lockapp", "logonui", "explorer", "glasdesign",
    };

    private static readonly HashSet<string> SkipClasses = new(StringComparer.Ordinal)
    {
        "Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "Windows.UI.Core.CoreWindow",
        "NotifyIconOverflowWindow", "Button",
    };

    private static readonly Dictionary<int, string> _descCache = new();

    // ---------------- Fenster finden ----------------

    private static List<Win> OpenWindows()
    {
        var list = new List<Win>();
        int self = Environment.ProcessId;
        var procNames = new Dictionary<int, string>();
        Native.EnumWindows((h, _) =>
        {
            try
            {
                if (!Native.IsWindowVisible(h) || GetWindow(h, 4 /*GW_OWNER*/) != IntPtr.Zero) return true;
                long ex = (long)Native.GetWindowLongPtr(h, -20);
                if ((ex & 0x80) != 0) return true; // Tool-Fenster
                if (DwmGetWindowAttribute(h, 14, out int cloaked, 4) == 0 && cloaked != 0) return true;
                int len = GetWindowTextLength(h);
                if (len == 0) return true;
                var sb = new StringBuilder(len + 1);
                GetWindowText(h, sb, sb.Capacity);
                var cls = new StringBuilder(256);
                Native.GetClassName(h, cls, 256);
                if (SkipClasses.Contains(cls.ToString())) return true;
                Native.GetWindowThreadProcessId(h, out uint pid);
                if (pid == self) return true;
                if (!procNames.TryGetValue((int)pid, out var pn))
                {
                    try { using var p = Process.GetProcessById((int)pid); pn = p.ProcessName; } catch { pn = ""; }
                    procNames[(int)pid] = pn;
                }
                if (pn.Length == 0) return true;
                list.Add(new Win(h, (int)pid, sb.ToString(), pn, Desc((int)pid), cls.ToString()));
            }
            catch { }
            return true;
        }, IntPtr.Zero);
        return list;
    }

    private static string Desc(int pid)
    {
        lock (_descCache)
            if (_descCache.TryGetValue(pid, out var d)) return d;
        string desc = "";
        try
        {
            using var p = Process.GetProcessById(pid);
            desc = p.MainModule?.FileVersionInfo.FileDescription ?? "";
        }
        catch { }
        lock (_descCache) _descCache[pid] = desc;
        return desc;
    }

    private static int ScoreWin(Win w, string q)
    {
        int s = Math.Max(AssistantTools.Score(AssistantTools.Norm(w.Proc), q), AssistantTools.Score(AssistantTools.Norm(w.Desc), q));
        // Fenstertitel zaehlt etwas weniger (z. B. "Discord" im Titel eines Browser-Tabs)
        s = Math.Max(s, AssistantTools.Score(AssistantTools.Norm(w.Title), q) - 10);
        return s;
    }

    private static string Nice(Win w) => w.Desc.Length > 0 ? w.Desc : w.Proc;

    /// Bestes Programm (alle Fenster desselben Prozessnamens) zu einer Anfrage.
    private static (List<Win> wins, int score) FindApp(string query)
    {
        var q = AssistantTools.Norm(AssistantTools.Alias(query));
        var wins = OpenWindows();
        if (q.Length == 0 || wins.Count == 0) return (new List<Win>(), 0);
        var groups = wins.GroupBy(w => w.Proc, StringComparer.OrdinalIgnoreCase)
            .Select(g =>
            {
                var scored = g.Select(w => (w, s: ScoreWin(w, q))).ToList();
                int best = scored.Max(x => x.s);
                // gemeinsame Programme (Browser, Explorer, UWP-Rahmen): nur die passenden Fenster
                bool shared = g.Key.Equals("explorer", StringComparison.OrdinalIgnoreCase) ||
                              g.Key.Equals("ApplicationFrameHost", StringComparison.OrdinalIgnoreCase);
                var chosen = shared ? scored.Where(x => x.s >= best - 5).Select(x => x.w).ToList() : g.ToList();
                return (wins: chosen, score: best);
            })
            .OrderByDescending(x => x.score).ToList();
        return groups.Count == 0 ? (new List<Win>(), 0) : groups[0];
    }

    // ---------------- Werkzeuge ----------------

    public static async Task<string> CloseAppAsync(string query, bool force)
    {
        query = query.Trim();
        if (query.Length == 0) return "Kein Programmname angegeben.";
        if (AssistantTools.IsGlasDesign(query)) return "GlasDesign selbst kann ich nicht schließen – dafür das Symbol im Infobereich benutzen.";
        var (wins, score) = FindApp(query);
        if (wins.Count == 0 || score < 50)
            return $"Ich habe kein offenes Programm „{query}“ gefunden. Offen sind: {ListShort()}.";

        var proc = wins[0].Proc;
        var name = Nice(wins[0]);
        bool killable = !Protected.Contains(proc);
        var pids = wins.Select(w => w.Pid).Distinct().ToList();

        if (force && killable)
        {
            int n = KillAll(proc);
            return n > 0 ? $"{name} wurde sofort beendet." : $"{name} ließ sich nicht beenden (evtl. braucht es Adminrechte).";
        }

        // freundlich schliessen: wie Klick aufs X
        foreach (var w in wins) PostMessage(w.Hwnd, 0x0010 /*WM_CLOSE*/, IntPtr.Zero, IntPtr.Zero);
        for (int i = 0; i < 12; i++)
        {
            await Task.Delay(250);
            bool windowsGone = !wins.Any(w => Native.IsWindow(w.Hwnd) && Native.IsWindowVisible(w.Hwnd));
            if (windowsGone && (!killable || !pids.Any(Alive) || i >= 4)) break;
        }
        var stillVisible = wins.Where(w => Native.IsWindow(w.Hwnd) && Native.IsWindowVisible(w.Hwnd)).ToList();
        if (stillVisible.Count > 0)
            return $"{name} fragt gerade nach (z. B. „Speichern?“) – schau kurz drauf. Soll ich es hart beenden, sag „{name} sofort beenden“.";
        if (killable && Process.GetProcessesByName(proc).Length > 0)
        {
            // Fenster ist zu, Programm laeuft im Hintergrund weiter (Discord, Steam, Spotify …) -> ganz beenden
            KillAll(proc);
            return $"{name} ist geschlossen (auch im Hintergrund beendet).";
        }
        return $"{name} ist geschlossen.";
    }

    public static bool IsProtected(string procName) => Protected.Contains(procName);

    /// Alle Prozesse einer Programmdatei beenden (Rechtsklick -> Beenden im Hintergrund-Apps-Menue):
    /// erst freundlich (wie Klick aufs X), laeuft es danach nur noch im Hintergrund weiter, ganz beenden.
    public static async Task<string> CloseExeAsync(string exePath, string name)
    {
        var procName = Path.GetFileNameWithoutExtension(exePath);
        if (Protected.Contains(procName)) return $"{name} gehört zu Windows und bleibt an.";
        var pids = new List<int>();
        foreach (var p in Process.GetProcesses())
        {
            try
            {
                if (p.Id == Environment.ProcessId) continue;
                var path = Native.ProcessPath((uint)p.Id);
                if (path != null && path.Equals(exePath, StringComparison.OrdinalIgnoreCase)) pids.Add(p.Id);
            }
            catch { }
            finally { p.Dispose(); }
        }
        if (pids.Count == 0) return $"{name} läuft nicht mehr.";
        var pidSet = pids.ToHashSet();
        var wins = OpenWindows().Where(w => pidSet.Contains(w.Pid)).ToList();
        foreach (var w in wins) PostMessage(w.Hwnd, 0x0010 /*WM_CLOSE*/, IntPtr.Zero, IntPtr.Zero);
        if (wins.Count > 0)
        {
            for (int i = 0; i < 12; i++)
            {
                await Task.Delay(250);
                if (!wins.Any(w => Native.IsWindow(w.Hwnd) && Native.IsWindowVisible(w.Hwnd))) break;
            }
            if (wins.Any(w => Native.IsWindow(w.Hwnd) && Native.IsWindowVisible(w.Hwnd)))
                return $"{name} fragt gerade nach (z. B. „Speichern?“).";
        }
        int killed = 0;
        foreach (var pid in pids)
        {
            try
            {
                using var p = Process.GetProcessById(pid);
                if (p.HasExited) continue;
                p.Kill(entireProcessTree: true);
                killed++;
            }
            catch (Exception ex) { Log.Write($"Hintergrund-App {procName} ({pid}) nicht beendet: {ex.Message}"); }
        }
        await Task.Delay(300);
        return pids.Any(Alive) ? $"{name} ließ sich nicht beenden (evtl. braucht es Adminrechte)." : $"{name} wurde beendet.";
    }

    private static bool Alive(int pid)
    {
        try { using var p = Process.GetProcessById(pid); return !p.HasExited; }
        catch { return false; }
    }

    private static int KillAll(string proc)
    {
        if (Protected.Contains(proc)) return 0;
        int n = 0;
        foreach (var p in Process.GetProcessesByName(proc))
        {
            try
            {
                if (p.Id == Environment.ProcessId) continue;
                p.Kill(entireProcessTree: true);
                n++;
            }
            catch (Exception ex) { Log.Write($"PC-Steuerung: {proc} ({p.Id}) nicht beendet: {ex.Message}"); }
            finally { p.Dispose(); }
        }
        return n;
    }

    private static string ListShort()
    {
        var names = OpenWindows().GroupBy(w => w.Proc, StringComparer.OrdinalIgnoreCase)
            .Select(g => Nice(g.First())).Distinct().Take(12).ToList();
        return names.Count == 0 ? "keine Programme mit Fenster" : string.Join(", ", names);
    }

    public static string ListApps()
    {
        var groups = OpenWindows().GroupBy(w => w.Proc, StringComparer.OrdinalIgnoreCase).ToList();
        if (groups.Count == 0) return "Gerade ist kein Programm mit Fenster offen.";
        var parts = groups.Take(20).Select(g =>
        {
            var w = g.First();
            var title = w.Title.Length > 50 ? w.Title[..50] + "…" : w.Title;
            return g.Count() > 1 ? $"{Nice(w)} ({g.Count()} Fenster)" : $"{Nice(w)} („{title}“)";
        });
        return "Offen: " + string.Join("; ", parts) + ".";
    }

    public static string WindowAction(string query, string action)
    {
        if (action == "minimize_all" || action == "show_desktop")
        {
            SystemActions.Launch("shell:::{3080F90D-D7AD-11D9-BD98-0000947B0257}");
            return "Alle Fenster minimiert (Desktop).";
        }
        var (wins, score) = FindApp(query);
        if (wins.Count == 0 || score < 50) return $"Kein offenes Fenster „{query}“ gefunden. Offen sind: {ListShort()}.";
        var name = Nice(wins[0]);
        foreach (var w in wins)
        {
            switch (action)
            {
                case "minimize": ShowWindow(w.Hwnd, 6); break;
                case "maximize": ShowWindow(w.Hwnd, 3); break;
                case "restore": ShowWindow(w.Hwnd, 9); break;
            }
        }
        if (action == "focus")
        {
            var w = wins[0];
            if (IsIconic(w.Hwnd)) ShowWindow(w.Hwnd, 9);
            // Alt kurz druecken, damit Windows den Fokuswechsel erlaubt
            keybd_event(0x12, 0, 0, UIntPtr.Zero);
            SetForegroundWindow(w.Hwnd);
            keybd_event(0x12, 0, 2, UIntPtr.Zero);
            return $"{name} ist jetzt im Vordergrund.";
        }
        return action switch
        {
            "minimize" => $"{name} minimiert.",
            "maximize" => $"{name} maximiert.",
            "restore" => $"{name} wiederhergestellt.",
            _ => "Unbekannte Fenster-Aktion.",
        };
    }

    // ---------------- Energie ----------------

    private static CancellationTokenSource? _logoff;
    public static bool PowerPending { get; private set; }

    public static string Power(string action)
    {
        switch (action)
        {
            case "lock":
                LockWorkStation();
                return "PC ist gesperrt.";
            case "sleep":
                _ = Task.Run(async () => { await Task.Delay(1500); SetSuspendState(false, false, false); });
                return "PC geht gleich in den Energiesparmodus.";
            case "shutdown":
                Run("shutdown", "/s /t 30");
                PowerPending = true;
                return "PC fährt in 30 Sekunden herunter. Sag „abbrechen“, wenn du das nicht willst.";
            case "restart":
                Run("shutdown", "/r /t 30");
                PowerPending = true;
                return "PC startet in 30 Sekunden neu. Sag „abbrechen“, wenn du das nicht willst.";
            case "logoff":
            {
                _logoff?.Cancel();
                var cts = _logoff = new CancellationTokenSource();
                PowerPending = true;
                _ = Task.Run(async () =>
                {
                    try { await Task.Delay(20000, cts.Token); Run("shutdown", "/l"); } catch { }
                });
                return "Du wirst in 20 Sekunden abgemeldet. Sag „abbrechen“, wenn du das nicht willst.";
            }
            case "cancel":
                Run("shutdown", "/a");
                _logoff?.Cancel();
                bool was = PowerPending;
                PowerPending = false;
                return was ? "Abgebrochen – der PC bleibt an." : "Es war nichts geplant, der PC bleibt an.";
            default:
                return "Unbekannte Aktion.";
        }
    }

    private static void Run(string exe, string args)
    {
        try
        {
            Process.Start(new ProcessStartInfo(exe, args) { CreateNoWindow = true, UseShellExecute = false })?.Dispose();
        }
        catch (Exception ex) { Log.Write($"PC-Steuerung: {exe} {args} fehlgeschlagen: {ex.Message}"); }
    }

    // ---------------- Ordner ----------------

    public static string OpenFolder(string name)
    {
        var n = AssistantTools.Norm(name);
        string home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
        string? target = n switch
        {
            "downloads" or "download" => Path.Combine(home, "Downloads"),
            "dokumente" or "documents" or "eigene dateien" => Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),
            "bilder" or "pictures" or "fotos" => Environment.GetFolderPath(Environment.SpecialFolder.MyPictures),
            "musik" or "music" => Environment.GetFolderPath(Environment.SpecialFolder.MyMusic),
            "videos" or "video" => Environment.GetFolderPath(Environment.SpecialFolder.MyVideos),
            "desktop" => Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),
            "papierkorb" or "recycle bin" => "shell:RecycleBinFolder",
            "dieser pc" or "arbeitsplatz" or "computer" or "this pc" => "shell:MyComputerFolder",
            "benutzerordner" or "home" => home,
            _ => null,
        };
        if (target == null && Directory.Exists(name.Trim().Trim('"'))) target = name.Trim().Trim('"');
        if (target == null) return $"Den Ordner „{name}“ kenne ich nicht. Ich kann Downloads, Dokumente, Bilder, Musik, Videos, Desktop, Papierkorb oder Dieser PC öffnen.";
        SystemActions.Launch(target);
        return "Ordner geöffnet: " + name;
    }

    // ---------------- Win32 ----------------

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern int GetWindowText(IntPtr hwnd, StringBuilder sb, int max);

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern int GetWindowTextLength(IntPtr hwnd);

    [DllImport("user32.dll")]
    private static extern IntPtr GetWindow(IntPtr hwnd, uint cmd);

    [DllImport("user32.dll")]
    private static extern bool PostMessage(IntPtr hwnd, uint msg, IntPtr w, IntPtr l);

    [DllImport("user32.dll")]
    private static extern bool ShowWindow(IntPtr hwnd, int cmd);

    [DllImport("user32.dll")]
    private static extern bool IsIconic(IntPtr hwnd);

    [DllImport("user32.dll")]
    private static extern bool SetForegroundWindow(IntPtr hwnd);

    [DllImport("user32.dll")]
    private static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);

    [DllImport("user32.dll")]
    private static extern bool LockWorkStation();

    [DllImport("powrprof.dll")]
    private static extern bool SetSuspendState(bool hibernate, bool force, bool disableWake);

    [DllImport("dwmapi.dll")]
    private static extern int DwmGetWindowAttribute(IntPtr hwnd, int attr, out int value, int size);
}
