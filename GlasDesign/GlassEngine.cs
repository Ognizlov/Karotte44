using System.Diagnostics;
using static GlasDesign.Native;

namespace GlasDesign;

/// Wendet die Glas-Effekte auf Taskleiste und Fenster an und nimmt sie wieder zurueck.
internal sealed class GlassEngine : IDisposable
{
    private static readonly int Build = Environment.OSVersion.Version.Build;
    public static bool IsWin11 => Build >= 22000;
    public static bool HasBackdropApi => Build >= 22621; // Windows 11 22H2+

    private static readonly HashSet<string> SkipClasses = new(StringComparer.OrdinalIgnoreCase)
    {
        "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "Progman", "WorkerW",
        "Windows.UI.Core.CoreWindow", "XamlExplorerHostIslandWindow",
    };

    // Hintergrund-Programme, die nie veraendert werden duerfen
    private static readonly HashSet<string> AlwaysSkip = new(StringComparer.OrdinalIgnoreCase)
    {
        "wallpaper32", "wallpaper64", "webwallpaper32", "webwallpaper64", "ui32", "launcher32",
        "lively", "Lively.PlayerWebView2", "Lively.PlayerMpv", "Rainmeter",
        // Streaming / Aufnahme / Overlays
        "Discord", "DiscordPTB", "DiscordCanary", "obs64", "obs32", "Streamlabs OBS", "Medal", "Outplayed",
        "NVIDIA Share", "nvcontainer", "NVIDIA Overlay", "GameBar", "XboxGameBar", "GameBarFTServer",
        "RadeonSoftware", "AMDRSServ", "steamwebhelper", "Overwolf",
        // Anti-Cheat
        "EasyAntiCheat", "EasyAntiCheat_EOS", "BEService", "vgc", "vgtray",
    };

    private static readonly string[] GamePathHints =
    {
        @"\steamapps\", @"\epic games\", @"\ea games\", @"\origin games\", @"\riot games\",
        @"\ubisoft game launcher\games\", @"\xboxgames\", @"\gog games\", @"\gog galaxy\games\",
        @"\battle.net\", @"\rockstar games\", @"\windowsapps\", @"\games\",
    };

    private readonly Dictionary<uint, bool> _gamePids = new();

    /// Spiele werden nie veraendert (sonst Probleme mit Bildschirmaufnahme, Discord-Streaming und Anti-Cheat).
    private bool IsGame(IntPtr h)
    {
        GetWindowThreadProcessId(h, out uint pid);
        if (_gamePids.TryGetValue(pid, out bool g)) return g;
        var path = (Native.ProcessPath(pid) ?? "").ToLowerInvariant();
        g = path.Length == 0 || GamePathHints.Any(path.Contains) || path.Contains("r5apex");
        _gamePids[pid] = g;
        return g;
    }

    private static bool CoversMonitor(IntPtr h)
    {
        if (!GetWindowRect(h, out var r)) return false;
        var scr = System.Windows.Forms.Screen.FromHandle(h).Bounds;
        return r.Left <= scr.Left && r.Top <= scr.Top && r.Right >= scr.Right && r.Bottom >= scr.Bottom;
    }

    private readonly System.Windows.Forms.Timer _taskbarTimer = new() { Interval = 100 };
    private readonly System.Windows.Forms.Timer _windowTimer = new() { Interval = 2000 };

    // Fenster -> Konfigurationsversion, mit der es zuletzt behandelt wurde
    private readonly Dictionary<IntPtr, int> _touched = new();
    private readonly Dictionary<uint, string> _procNames = new();
    private readonly HashSet<IntPtr> _taskbarsTouched = new();

    private readonly WinEventDelegate _hookProc;
    private IntPtr _hook;

    private Settings _s = new();
    private int _version;
    private HashSet<string> _exclusions = new(StringComparer.OrdinalIgnoreCase);

    public GlassEngine()
    {
        _hookProc = OnWinEvent;
        _taskbarTimer.Tick += (_, _) => ApplyTaskbars();
        _windowTimer.Tick += (_, _) => ScanWindows();
    }

    private string _winSig = "", _tbSig = "";

    public void Apply(Settings s)
    {
        _s = s;
        // Nur neu anwenden, wenn sich etwas geaendert hat, das Fenster oder Taskleiste betrifft.
        // (Vorher wurden bei jeder Einstellung – z. B. Dock-Groesse – alle Fenster neu bearbeitet.)
        string winSig = $"{s.Enabled}|{s.Windows}|{s.ForceDarkMode}|{s.ColoredBorder}|{s.ExtendIntoContent}|{s.Tint.ToArgb()}|{s.TintOpacity}|{string.Join(",", s.Exclusions)}";
        string tbSig = $"{s.Enabled}|{s.Taskbar}|{s.HideTaskbar}|{s.ShowDock}|{s.Tint.ToArgb()}|{s.TintOpacity}";
        bool winChanged = winSig != _winSig, tbChanged = tbSig != _tbSig;
        _winSig = winSig;
        _tbSig = tbSig;
        if (!winChanged && !tbChanged) return;
        if (winChanged) _version++;
        _exclusions = new HashSet<string>(
            s.Exclusions.Select(e => e.Trim().Replace(".exe", "", StringComparison.OrdinalIgnoreCase))
                        .Where(e => e.Length > 0),
            StringComparer.OrdinalIgnoreCase);

        // Taskleiste
        bool taskbarHidden = s.HideTaskbar && s.ShowDock;
        if (!tbChanged) { }
        else if (s.Enabled && s.Taskbar != TaskbarStyle.Normal && !taskbarHidden)
        {
            ApplyTaskbars();
            _taskbarTimer.Start();
        }
        else
        {
            _taskbarTimer.Stop();
            RestoreTaskbars();
        }

        // Fenster
        if (!winChanged) { }
        else if (s.Enabled && WindowsFeatureActive(s))
        {
            ScanWindows();
            _windowTimer.Start();
            if (_hook == IntPtr.Zero)
                _hook = SetWinEventHook(EVENT_OBJECT_SHOW, EVENT_OBJECT_SHOW, IntPtr.Zero, _hookProc, 0, 0, WINEVENT_OUTOFCONTEXT);
        }
        else
        {
            StopWindowWatch();
            RestoreAllWindows();
        }
    }

    private static bool WindowsFeatureActive(Settings s) =>
        s.Windows != WindowGlass.Aus || s.ForceDarkMode || s.ColoredBorder || s.ExtendIntoContent;

    // ================= Taskleiste =================

    private IEnumerable<IntPtr> Taskbars()
    {
        var main = FindWindow("Shell_TrayWnd", null);
        if (main != IntPtr.Zero) yield return main;
        IntPtr h = IntPtr.Zero;
        while ((h = FindWindowEx(IntPtr.Zero, h, "Shell_SecondaryTrayWnd", null)) != IntPtr.Zero)
            yield return h;
    }

    private uint TintAbgr(int minAlpha = 0)
    {
        var c = _s.Tint;
        int a = (int)Math.Round(_s.TintOpacity / 100.0 * 255);
        a = Math.Clamp(a, minAlpha, 255);
        return ((uint)a << 24) | ((uint)c.B << 16) | ((uint)c.G << 8) | c.R;
    }

    private void ApplyTaskbars()
    {
        foreach (var tb in Taskbars())
        {
            switch (_s.Taskbar)
            {
                case TaskbarStyle.Klar:
                    SetAccent(tb, AccentState.TransparentGradient, 0);
                    break;
                case TaskbarStyle.Getoent:
                    SetAccent(tb, AccentState.TransparentGradient, TintAbgr());
                    break;
                case TaskbarStyle.Milchglas:
                    SetAccent(tb, AccentState.BlurBehind, TintAbgr());
                    break;
                case TaskbarStyle.Acryl:
                    // Acryl mit Alpha 0 ist unter Windows fehlerhaft -> mindestens 1
                    SetAccent(tb, AccentState.AcrylicBlurBehind, TintAbgr(minAlpha: 1));
                    break;
            }
            _taskbarsTouched.Add(tb);
        }
    }

    private void RestoreTaskbars()
    {
        foreach (var tb in _taskbarsTouched.Where(IsWindow))
        {
            SetAccent(tb, AccentState.Disabled, 0);
            RedrawWindow(tb, IntPtr.Zero, IntPtr.Zero, RDW_INVALIDATE | RDW_ALLCHILDREN | RDW_UPDATENOW | RDW_FRAME);
        }
        _taskbarsTouched.Clear();
    }

    // ================= Fenster =================

    private void OnWinEvent(IntPtr hook, uint evt, IntPtr hwnd, int idObject, int idChild, uint thread, uint time)
    {
        if (idObject != OBJID_WINDOW || idChild != 0 || hwnd == IntPtr.Zero) return;
        if (GetAncestor(hwnd, GA_ROOT) != hwnd) return;
        TryApplyWindow(hwnd);
    }

    private void ScanWindows()
    {
        // tote Fenster aufraeumen
        foreach (var dead in _touched.Keys.Where(h => !IsWindow(h)).ToList())
            _touched.Remove(dead);
        if (_procNames.Count > 500) _procNames.Clear();
        if (_gamePids.Count > 500) _gamePids.Clear();

        EnumWindows((h, _) => { TryApplyWindow(h); return true; }, IntPtr.Zero);
    }

    private bool IsCandidate(IntPtr h)
    {
        if (!IsWindowVisible(h)) return false;
        long style = GetWindowLongPtr(h, GWL_STYLE).ToInt64();
        long ex = GetWindowLongPtr(h, GWL_EXSTYLE).ToInt64();
        if ((style & WS_CAPTION) != WS_CAPTION) return false;
        if ((ex & WS_EX_TOOLWINDOW) != 0) return false;
        if (SkipClasses.Contains(ClassName(h))) return false;
        return true;
    }

    private string ProcessName(IntPtr h)
    {
        GetWindowThreadProcessId(h, out uint pid);
        if (_procNames.TryGetValue(pid, out var name)) return name;
        try { name = Process.GetProcessById((int)pid).ProcessName; }
        catch { name = ""; }
        _procNames[pid] = name;
        return name;
    }

    private void TryApplyWindow(IntPtr h)
    {
        if (_touched.TryGetValue(h, out int v) && v == _version) return;
        if (!IsCandidate(h)) return;

        var pname = ProcessName(h);
        if (_exclusions.Contains(pname) || AlwaysSkip.Contains(pname) || IsGame(h) || CoversMonitor(h))
        {
            if (_touched.ContainsKey(h)) RestoreWindow(h);
            _touched.Remove(h);
            return;
        }

        ApplyWindow(h);
        _touched[h] = _version;
    }

    private void ApplyWindow(IntPtr h)
    {
        // Dunkler Modus (Titelleiste)
        int darkAttr = Build >= 18985 ? DWMWA_USE_IMMERSIVE_DARK_MODE : DWMWA_USE_IMMERSIVE_DARK_MODE_OLD;
        if (_s.ForceDarkMode)
            SetDwmInt(h, darkAttr, 1);
        else if (_touched.ContainsKey(h))
            SetDwmInt(h, darkAttr, 0);

        // Hintergrund-Material
        if (HasBackdropApi)
        {
            int type = _s.Windows switch
            {
                WindowGlass.Mica => DWMSBT_MAINWINDOW,
                WindowGlass.Acryl => DWMSBT_TRANSIENTWINDOW,
                WindowGlass.MicaAlt => DWMSBT_TABBEDWINDOW,
                _ => DWMSBT_AUTO,
            };
            SetDwmInt(h, DWMWA_SYSTEMBACKDROP_TYPE, type);
        }
        else if (IsWin11)
        {
            SetDwmInt(h, DWMWA_MICA_EFFECT, _s.Windows == WindowGlass.Aus ? 0 : 1);
        }
        else
        {
            // Windows 10: Unschaerfe hinter dem Fenster (sichtbar v.a. mit "In Fensterinhalt erweitern")
            if (_s.Windows == WindowGlass.Aus)
                SetAccent(h, AccentState.Disabled, 0);
            else
                SetAccent(h, _s.Windows == WindowGlass.Acryl ? AccentState.AcrylicBlurBehind : AccentState.BlurBehind,
                          TintAbgr(minAlpha: 1));
        }

        // Rahmenfarbe (Windows 11)
        if (IsWin11)
        {
            var c = _s.Tint;
            uint colorref = _s.ColoredBorder ? ((uint)c.B << 16) | ((uint)c.G << 8) | c.R : DWMWA_COLOR_DEFAULT;
            SetDwmUInt(h, DWMWA_BORDER_COLOR, colorref);
        }

        // Effekt in den Fensterinhalt ziehen (experimentell)
        ExtendFrame(h, _s.ExtendIntoContent);
    }

    private static void RestoreWindow(IntPtr h)
    {
        if (!IsWindow(h)) return;
        int darkAttr = Build >= 18985 ? DWMWA_USE_IMMERSIVE_DARK_MODE : DWMWA_USE_IMMERSIVE_DARK_MODE_OLD;
        SetDwmInt(h, darkAttr, 0);
        if (HasBackdropApi) SetDwmInt(h, DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_AUTO);
        else if (IsWin11) SetDwmInt(h, DWMWA_MICA_EFFECT, 0);
        else SetAccent(h, AccentState.Disabled, 0);
        if (IsWin11) SetDwmUInt(h, DWMWA_BORDER_COLOR, DWMWA_COLOR_DEFAULT);
        ExtendFrame(h, false);
        RedrawWindow(h, IntPtr.Zero, IntPtr.Zero, RDW_INVALIDATE | RDW_FRAME | RDW_ALLCHILDREN);
    }

    private void RestoreAllWindows()
    {
        foreach (var h in _touched.Keys) RestoreWindow(h);
        _touched.Clear();
    }

    private void StopWindowWatch()
    {
        _windowTimer.Stop();
        if (_hook != IntPtr.Zero)
        {
            UnhookWinEvent(_hook);
            _hook = IntPtr.Zero;
        }
    }

    public void Dispose()
    {
        _taskbarTimer.Stop();
        StopWindowWatch();
        RestoreTaskbars();
        RestoreAllWindows();
        _taskbarTimer.Dispose();
        _windowTimer.Dispose();
    }
}
