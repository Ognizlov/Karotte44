using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using Microsoft.Win32;
using static GlasDesign.Native;

namespace GlasDesign;

internal static class Log
{
    private static readonly string FilePath = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "GlasDesign", "log.txt");

    public static void Write(string msg)
    {
        try
        {
            Directory.CreateDirectory(Path.GetDirectoryName(FilePath)!);
            File.AppendAllText(FilePath, $"{DateTime.Now:yyyy-MM-dd HH:mm:ss} {msg}{Environment.NewLine}");
        }
        catch { }
    }

    public static void Error(string where, Exception ex) => Write($"FEHLER in {where}: {ex}");
}

// =====================================================================
// Laufende Programmfenster
// =====================================================================

internal sealed record AppWindow(IntPtr Hwnd, string ExePath, string Title);

internal static class AppWindows
{
    private static readonly HashSet<string> SkipClasses = new(StringComparer.OrdinalIgnoreCase)
    {
        "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "Progman", "WorkerW",
        "Windows.UI.Core.CoreWindow", "XamlExplorerHostIslandWindow", "TopLevelWindowForOverflowXamlIsland",
    };

    private static readonly Dictionary<uint, string> PathCache = new();
    private static readonly uint OwnPid = (uint)Environment.ProcessId;

    public static string? PathOfWindow(IntPtr h)
    {
        GetWindowThreadProcessId(h, out uint pid);
        string? path = PathOfPid(pid);
        // UWP-Apps laufen in ApplicationFrameHost -> echten Prozess im Kindfenster suchen
        if (path != null && path.EndsWith("ApplicationFrameHost.exe", StringComparison.OrdinalIgnoreCase))
        {
            string? inner = null;
            EnumChildWindows(h, (c, _) =>
            {
                GetWindowThreadProcessId(c, out uint cpid);
                if (cpid != pid)
                {
                    inner = PathOfPid(cpid);
                    return false;
                }
                return true;
            }, IntPtr.Zero);
            path = inner ?? path;
        }
        return path;
    }

    private static string? PathOfPid(uint pid)
    {
        if (PathCache.TryGetValue(pid, out var p)) return p;
        p = ProcessPath(pid);
        if (p != null) PathCache[pid] = p;
        return p;
    }

    public static bool IsOwn(IntPtr h)
    {
        GetWindowThreadProcessId(h, out uint pid);
        return pid == OwnPid;
    }

    /// Alle sichtbaren Programmfenster in Z-Reihenfolge (oberstes zuerst).
    public static List<AppWindow> List()
    {
        if (PathCache.Count > 400) PathCache.Clear();
        var list = new List<AppWindow>();
        EnumWindows((h, _) =>
        {
            try
            {
                if (IsAppWindow(h))
                {
                    var path = PathOfWindow(h);
                    if (path != null) list.Add(new AppWindow(h, path, WindowText(h)));
                }
            }
            catch { }
            return true;
        }, IntPtr.Zero);
        return list;
    }

    public static bool IsAppWindow(IntPtr h)
    {
        if (!IsWindowVisible(h)) return false;
        if (GetWindow(h, GW_OWNER) != IntPtr.Zero) return false;
        long ex = GetWindowLongPtr(h, GWL_EXSTYLE).ToInt64();
        if ((ex & WS_EX_TOOLWINDOW) != 0 && (ex & WS_EX_APPWINDOW) == 0) return false;
        if ((ex & WS_EX_NOACTIVATE) != 0 && (ex & WS_EX_APPWINDOW) == 0) return false;
        if (GetWindowTextLength(h) == 0) return false;
        if (IsCloaked(h)) return false;
        if (IsOwn(h)) return false;
        if (SkipClasses.Contains(ClassName(h))) return false;
        return true;
    }

    /// Fenster nach vorne holen (auch ueber eine Vollbild-App, siehe WindowFocus).
    public static void Activate(IntPtr h) => WindowFocus.Activate(h);

    public static bool IsCloakedWindow(IntPtr h) => IsCloaked(h);

    public static void Minimize(IntPtr h) => ShowWindow(h, SW_MINIMIZE);

    public static void Close(IntPtr h) => PostMessage(h, WM_CLOSE, IntPtr.Zero, IntPtr.Zero);

    private static readonly Dictionary<string, string> NameCache = new(StringComparer.OrdinalIgnoreCase);

    public static string DisplayName(string exePath)
    {
        if (NameCache.TryGetValue(exePath, out var cached)) return cached;
        string name = Path.GetFileNameWithoutExtension(exePath);
        try
        {
            var vi = FileVersionInfo.GetVersionInfo(exePath);
            if (!string.IsNullOrWhiteSpace(vi.FileDescription)) name = vi.FileDescription!.Trim();
        }
        catch { }
        NameCache[exePath] = name;
        return name;
    }
}

// =====================================================================
// Symbole in hoher Aufloesung
// =====================================================================

internal static class IconLoader
{
    private static readonly Dictionary<string, ImageSource?> Cache = new(StringComparer.OrdinalIgnoreCase);
    private static readonly Guid IID_IImageList = new("46EB5926-582E-4017-9FDF-E8998DAA0950");

    public static ImageSource? ForPath(string path)
    {
        if (Cache.TryGetValue(path, out var c)) return c;
        ImageSource? img = null;
        try
        {
            var info = new SHFILEINFO();
            SHGetFileInfo(path, 0, ref info, (uint)Marshal.SizeOf<SHFILEINFO>(), SHGFI_SYSICONINDEX);
            img = FromList(SHIL_JUMBO, info.iIcon);
            if (img is BitmapSource bs && IsSmallInLarge(bs))
                img = FromList(SHIL_EXTRALARGE, info.iIcon);
        }
        catch (Exception ex)
        {
            Log.Error("IconLoader", ex);
        }
        Cache[path] = img;
        return img;
    }

    public static ImageSource? ForWindow(IntPtr h)
    {
        try
        {
            SendMessageTimeout(h, WM_GETICON, (IntPtr)1, IntPtr.Zero, SMTO_ABORTIFHUNG, 50, out IntPtr icon);
            if (icon == IntPtr.Zero) icon = GetClassLongPtr(h, GCLP_HICON);
            if (icon == IntPtr.Zero) return null;
            var bs = Imaging.CreateBitmapSourceFromHIcon(icon, Int32Rect.Empty, BitmapSizeOptions.FromEmptyOptions());
            bs.Freeze();
            return bs;
        }
        catch
        {
            return null;
        }
    }

    private static ImageSource? FromList(int list, int index)
    {
        var iid = IID_IImageList;
        if (SHGetImageList(list, ref iid, out var il) != 0 || il == null) return null;
        if (il.GetIcon(index, ILD_TRANSPARENT, out IntPtr hicon) != 0 || hicon == IntPtr.Zero) return null;
        try
        {
            var bs = Imaging.CreateBitmapSourceFromHIcon(hicon, Int32Rect.Empty, BitmapSizeOptions.FromEmptyOptions());
            bs.Freeze();
            return bs;
        }
        finally
        {
            DestroyIcon(hicon);
        }
    }

    /// Jumbo-Liste liefert bei Programmen ohne 256px-Symbol ein kleines Symbol in der Ecke.
    private static bool IsSmallInLarge(BitmapSource bs)
    {
        if (bs.PixelWidth < 128) return false;
        var conv = new FormatConvertedBitmap(bs, PixelFormats.Bgra32, null, 0);
        int w = conv.PixelWidth, h = conv.PixelHeight;
        var px = new byte[w * h * 4];
        conv.CopyPixels(px, w * 4, 0);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                if ((x >= 64 || y >= 64) && px[(y * w + x) * 4 + 3] > 16) return false;
        return true;
    }
}

// =====================================================================
// Windows-Taskleiste ausblenden + Arbeitsbereich
// =====================================================================

internal sealed class TaskbarHider
{
    private readonly Settings _s;
    private bool _active;

    public TaskbarHider(Settings s) => _s = s;

    /// Windows-Taskleiste komplett ausblenden: auf "automatisch ausblenden" stellen (damit Fenster den ganzen
    /// Bildschirm nutzen) UND das Fenster selbst verstecken – so faehrt sie auch beim Darueberfahren unten
    /// nicht mehr heraus und es bleibt kein duenner Streifen am Rand.
    public void Hide()
    {
        var abd = new APPBARDATA { cbSize = Marshal.SizeOf<APPBARDATA>() };
        int cur = (int)SHAppBarMessage(ABM_GETSTATE, ref abd);
        if (_s.OriginalTaskbarState == null)
        {
            // Zustand von vor GlasDesign merken (fuer "Windows-Standard"). Steht sie bei einer schon laenger
            // genutzten Installation auf "automatisch ausblenden", stammt das von GlasDesign -> Windows-Standard.
            bool autohide = (cur & ABS_AUTOHIDE) != 0;
            _s.OriginalTaskbarState = autohide && !Settings.FreshInstall ? ABS_ALWAYSONTOP : cur;
            _s.Save();
        }
        if ((cur & ABS_AUTOHIDE) == 0)
        {
            abd.lParam = (IntPtr)ABS_AUTOHIDE;
            SHAppBarMessage(ABM_SETSTATE, ref abd);
        }
        _active = true;
        Enforce();
    }

    /// Versteckt halten (z. B. nach einem Neustart des Explorers taucht sie sonst wieder auf). Sehr guenstig.
    public void Enforce()
    {
        if (!_active) return;
        foreach (var tb in Taskbars())
            if (IsWindowVisible(tb)) ShowWindow(tb, SW_HIDE);
    }

    /// Ist die Windows-Taskleiste gerade eingeblendet?
    public bool IsRevealed()
    {
        if (!_active) return false;
        var tb = FindWindow("Shell_TrayWnd", null);
        if (tb == IntPtr.Zero || !IsWindowVisible(tb) || !GetWindowRect(tb, out var r)) return false;
        var scr = System.Windows.Forms.Screen.FromHandle(tb).Bounds;
        // eingefahren ragen nur 1-2 Pixel in den Bildschirm
        int visible = Math.Min(r.Bottom, scr.Bottom) - Math.Max(r.Top, scr.Top);
        int visibleW = Math.Min(r.Right, scr.Right) - Math.Max(r.Left, scr.Left);
        return Math.Min(visible, visibleW) > 12;
    }

    /// Taskleiste wieder zeigen. force: auch ohne vorheriges Ausblenden in dieser Sitzung den Zustand
    /// von vor GlasDesign wiederherstellen (Windows-Standard / Zuruecksetzen).
    public void Restore(bool force = false)
    {
        bool was = _active;
        _active = false;
        // versteckte Taskleisten immer wieder sichtbar machen (auch Reste nach einem Absturz)
        foreach (var tb in Taskbars())
            if (!IsWindowVisible(tb)) ShowWindow(tb, SW_SHOWNA);
        if (!was && !force) return;
        var abd = new APPBARDATA { cbSize = Marshal.SizeOf<APPBARDATA>() };
        int cur = (int)SHAppBarMessage(ABM_GETSTATE, ref abd);
        int target = _s.OriginalTaskbarState ?? ABS_ALWAYSONTOP;
        if ((cur & ABS_AUTOHIDE) != (target & ABS_AUTOHIDE))
        {
            abd.lParam = (IntPtr)target;
            SHAppBarMessage(ABM_SETSTATE, ref abd);
        }
    }

    private static IEnumerable<IntPtr> Taskbars()
    {
        var main = FindWindow("Shell_TrayWnd", null);
        if (main != IntPtr.Zero) yield return main;
        IntPtr h = IntPtr.Zero;
        while ((h = FindWindowEx(IntPtr.Zero, h, "Shell_SecondaryTrayWnd", null)) != IntPtr.Zero)
            yield return h;
    }
}

internal sealed class WorkArea
{
    private RECT? _original;
    private RECT? _desired;

    public void Reserve(int topPx, int bottomPx)
    {
        var screen = System.Windows.Forms.Screen.PrimaryScreen;
        if (screen == null) return;
        if (_original == null)
        {
            var cur = new RECT();
            SystemParametersInfo(SPI_GETWORKAREA, 0, ref cur, 0);
            _original = cur;
        }
        var b = screen.Bounds;
        _desired = new RECT { Left = b.Left, Top = b.Top + topPx, Right = b.Right, Bottom = b.Bottom - bottomPx };
        Enforce();
    }

    public void Enforce()
    {
        if (_desired is not RECT d) return;
        var cur = new RECT();
        SystemParametersInfo(SPI_GETWORKAREA, 0, ref cur, 0);
        if (cur.Left != d.Left || cur.Top != d.Top || cur.Right != d.Right || cur.Bottom != d.Bottom)
            SystemParametersInfo(SPI_SETWORKAREA, 0, ref d, SPIF_SENDCHANGE);
    }

    /// Setzt den Arbeitsbereich einmalig auf den ganzen Bildschirm (Taskleiste ist ja ausgeblendet).
    public void ResetToFullScreenOnce()
    {
        var screen = System.Windows.Forms.Screen.PrimaryScreen;
        if (screen == null) return;
        var cur = new RECT();
        SystemParametersInfo(SPI_GETWORKAREA, 0, ref cur, 0);
        var b = screen.Bounds;
        // nur wenn oben ein Rand freigehalten ist (Rest einer frueheren Version)
        if (cur.Top > b.Top && cur.Top - b.Top < 120)
        {
            var full = new RECT { Left = cur.Left, Top = b.Top, Right = cur.Right, Bottom = cur.Bottom };
            SystemParametersInfo(SPI_SETWORKAREA, 0, ref full, SPIF_SENDCHANGE);
        }
    }

    public void Restore()
    {
        _desired = null;
        if (_original is RECT o)
        {
            SystemParametersInfo(SPI_SETWORKAREA, 0, ref o, SPIF_SENDCHANGE);
            _original = null;
        }
    }
}

// =====================================================================
// Systemaktionen
// =====================================================================

internal static class SystemActions
{
    public static void OpenStartMenu()
    {
        keybd_event(VK_LWIN, 0, 0, UIntPtr.Zero);
        keybd_event(VK_LWIN, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
    }

    public static void Launch(string target, string? args = null)
    {
        try
        {
            var psi = new ProcessStartInfo(target) { UseShellExecute = true };
            if (args != null) psi.Arguments = args;
            Process.Start(psi);
        }
        catch (Exception ex)
        {
            Log.Error($"Launch {target}", ex);
        }
    }

    private const string PersonalizeKey = @"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize";

    public static bool IsDarkMode
    {
        get
        {
            using var k = Registry.CurrentUser.OpenSubKey(PersonalizeKey);
            return k?.GetValue("AppsUseLightTheme") is int v && v == 0;
        }
    }

    public static void SetDarkMode(bool dark)
    {
        using (var k = Registry.CurrentUser.CreateSubKey(PersonalizeKey))
        {
            k.SetValue("AppsUseLightTheme", dark ? 0 : 1, RegistryValueKind.DWord);
            k.SetValue("SystemUsesLightTheme", dark ? 0 : 1, RegistryValueKind.DWord);
        }
        SendMessageTimeoutString(HWND_BROADCAST, WM_SETTINGCHANGE, IntPtr.Zero, "ImmersiveColorSet", SMTO_ABORTIFHUNG, 200, out _);
    }

    public static void Lock() => LockWorkStation();
    public static void Shutdown() => Launch("shutdown.exe", "/s /t 0");
    public static void Restart() => Launch("shutdown.exe", "/r /t 0");
    public static void Logoff() => Launch("shutdown.exe", "/l");

    public static (bool hasBattery, int percent, bool charging) Battery()
    {
        if (!GetSystemPowerStatus(out var st)) return (false, 0, false);
        bool has = (st.BatteryFlag & 128) == 0 && st.BatteryFlag != 255 && st.BatteryLifePercent <= 100;
        return (has, st.BatteryLifePercent, st.ACLineStatus == 1);
    }

    public static (bool wifi, bool ethernet) Network()
    {
        bool wifi = false, eth = false;
        try
        {
            foreach (var ni in System.Net.NetworkInformation.NetworkInterface.GetAllNetworkInterfaces())
            {
                if (ni.OperationalStatus != System.Net.NetworkInformation.OperationalStatus.Up) continue;
                if (ni.NetworkInterfaceType == System.Net.NetworkInformation.NetworkInterfaceType.Wireless80211) wifi = true;
                else if (ni.NetworkInterfaceType == System.Net.NetworkInformation.NetworkInterfaceType.Ethernet
                         && !ni.Description.Contains("Virtual", StringComparison.OrdinalIgnoreCase)
                         && !ni.Description.Contains("Hyper-V", StringComparison.OrdinalIgnoreCase)) eth = true;
            }
        }
        catch { }
        return (wifi, eth);
    }

    /// Ist gerade ein Vollbild-Programm (Spiel, Video) im Vordergrund?
    [DllImport("shell32.dll")]
    private static extern int SHQueryUserNotificationState(out int state);

    [DllImport("user32.dll")]
    private static extern IntPtr GetShellWindow();

    private static readonly HashSet<string> DesktopProcesses = new(StringComparer.OrdinalIgnoreCase)
    {
        "wallpaper32", "wallpaper64", "webwallpaper32", "webwallpaper64",
        "lively", "Lively.PlayerWebView2", "Lively.PlayerMpv", "Rainmeter",
    };

    /// Gehoert das Fenster zum Desktop (Hintergrund, Wallpaper Engine, Desktop-Symbole)?
    public static bool IsDesktopLike(IntPtr h)
    {
        if (h == IntPtr.Zero || h == GetShellWindow()) return true;
        var root = GetAncestor(h, GA_ROOT);
        foreach (var w in new[] { h, root })
        {
            if (w == IntPtr.Zero) continue;
            var cls = ClassName(w);
            if (cls is "Progman" or "WorkerW" or "SHELLDLL_DefView" or "SysListView32"
                or "Shell_TrayWnd" or "Shell_SecondaryTrayWnd") return true;
        }
        return DesktopProcesses.Contains(ProcName(h));
    }

    private static readonly Dictionary<uint, string> PidNames = new();

    private static string ProcName(IntPtr h)
    {
        GetWindowThreadProcessId(h, out uint pid);
        if (PidNames.TryGetValue(pid, out var n)) return n;
        if (PidNames.Count > 300) PidNames.Clear();
        try
        {
            using var p = Process.GetProcessById((int)pid);
            n = p.ProcessName;
        }
        catch { n = ""; }
        PidNames[pid] = n;
        return n;
    }

    private static readonly HashSet<string> ShellProcesses = new(StringComparer.OrdinalIgnoreCase)
    {
        "StartMenuExperienceHost", "SearchHost", "SearchApp", "ShellExperienceHost", "ShellHost",
    };

    /// Sind Startmenue, Suche, Infocenter oder die Taskleiste gerade im Vordergrund?
    public static bool IsShellUiActive()
    {
        var fg = GetForegroundWindow();
        if (fg == IntPtr.Zero) return false;
        var cls = ClassName(fg);
        // versteckte Taskleiste mit Fokus (z. B. nachdem alle Fenster minimiert wurden) zaehlt nicht
        if (cls is "Shell_TrayWnd" or "Shell_SecondaryTrayWnd") return IsWindowVisible(fg);
        if (cls is "NotifyIconOverflowWindow" or "TopLevelWindowForOverflowXamlIsland" or "XamlExplorerHostIslandWindow") return true;
        return ShellProcesses.Contains(ProcName(fg));
    }

    /// Fenster von Startmenue, Suche, Infocenter?
    public static bool IsShellWindow(IntPtr h) => ShellProcesses.Contains(ProcName(h));

    private static readonly HashSet<string> RemoteProcesses = new(StringComparer.OrdinalIgnoreCase)
    {
        "mstsc", "msrdc", "vmconnect", "vmware", "VirtualBoxVM", "parsecd", "Moonlight",
    };

    /// Fernsteuerung/virtueller PC im Vollbild: dort gehoert die Windows-Taste dem anderen Rechner.
    public static bool IsRemoteFullscreen() =>
        IsTrueFullscreenForeground(out _) && RemoteProcesses.Contains(ProcName(GetForegroundWindow()));

    /// Strenge Pruefung fuer den Sperrbildschirm: nur echtes Vollbild (Spiel, Video im Vollbild),
    /// also ein randloses Fenster ohne Titelleiste, das den ganzen Bildschirm bedeckt.
    /// Maximierte Fenster und die (von Wallpaper Engine verfaelschte) Windows-Meldung zaehlen nicht.
    public static bool IsTrueFullscreenForeground(out string what)
    {
        what = "";
        var fg = GetForegroundWindow();
        if (fg == IntPtr.Zero || AppWindows.IsOwn(fg) || IsDesktopLike(fg)) return false;
        if (IsZoomed(fg)) return false;
        long style = GetWindowLongPtr(fg, GWL_STYLE).ToInt64();
        if ((style & WS_CAPTION) == WS_CAPTION) return false;
        if (!GetWindowRect(fg, out var r)) return false;
        var scr = System.Windows.Forms.Screen.FromHandle(fg).Bounds;
        const int tol = 2;
        bool covers = r.Left <= scr.Left + tol && r.Top <= scr.Top + tol && r.Right >= scr.Right - tol && r.Bottom >= scr.Bottom - tol;
        if (covers) what = ProcName(fg);
        return covers;
    }

    /// Ist der Nutzer gerade "auf dem Desktop"? Also kein anderes Programm im Vordergrund
    /// (Desktop, Wallpaper, Taskleiste, eigene Widgets/Dock oder nur minimierte Fenster).
    /// Fuer den Sperrbildschirm: ueber YouTube, Spielen, Filmen usw. erscheint er nicht.
    public static bool IsOnDesktop(out string what)
    {
        what = "";
        var fg = GetForegroundWindow();
        if (fg == IntPtr.Zero || IsDesktopLike(fg) || AppWindows.IsOwn(fg)) return true;
        if (IsIconic(fg) || !IsWindowVisible(fg)) return true;
        if (IsShellUiActive()) return true;
        what = ProcName(fg);
        if (what.Length == 0) what = ClassName(fg);
        return false;
    }

    /// Meldet Windows gerade ein Direct3D-Vollbild-Spiel oder den Praesentationsmodus?
    public static bool IsD3DFullscreen() =>
        SHQueryUserNotificationState(out int st) == 0 && (st == 3 || st == 4);

    public static bool IsFullscreenForeground()
    {
        var fg = GetForegroundWindow();
        if (fg == IntPtr.Zero || AppWindows.IsOwn(fg) || IsDesktopLike(fg)) return false;

        // 1) Windows meldet Direct3D-Vollbild oder Praesentationsmodus
        if (SHQueryUserNotificationState(out int st) == 0 && (st == 3 || st == 4))
            return true;

        // 2) Vordergrundfenster bedeckt den ganzen Bildschirm
        if (!GetWindowRect(fg, out var r)) return false;
        var scr = System.Windows.Forms.Screen.FromHandle(fg).Bounds;
        const int tol = 2;
        return r.Left <= scr.Left + tol && r.Top <= scr.Top + tol && r.Right >= scr.Right - tol && r.Bottom >= scr.Bottom - tol;
    }
}

// =====================================================================
// Lautstaerke (Core Audio)
// =====================================================================

internal static class AudioVolume
{
    [ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")]
    private class MMDeviceEnumeratorCom { }

    [ComImport, Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IMMDeviceEnumerator
    {
        [PreserveSig] int EnumAudioEndpoints(int dataFlow, int mask, out IntPtr devices);
        [PreserveSig] int GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice device);
    }

    [ComImport, Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IMMDevice
    {
        [PreserveSig] int Activate(ref Guid iid, int clsCtx, IntPtr activationParams, [MarshalAs(UnmanagedType.IUnknown)] out object iface);
    }

    [ComImport, Guid("5CDF2C82-841E-4546-9722-0CF74078229A"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IAudioEndpointVolume
    {
        [PreserveSig] int RegisterControlChangeNotify(IntPtr p);
        [PreserveSig] int UnregisterControlChangeNotify(IntPtr p);
        [PreserveSig] int GetChannelCount(out uint c);
        [PreserveSig] int SetMasterVolumeLevel(float db, ref Guid ctx);
        [PreserveSig] int SetMasterVolumeLevelScalar(float level, ref Guid ctx);
        [PreserveSig] int GetMasterVolumeLevel(out float db);
        [PreserveSig] int GetMasterVolumeLevelScalar(out float level);
        [PreserveSig] int SetChannelVolumeLevel(uint ch, float db, ref Guid ctx);
        [PreserveSig] int SetChannelVolumeLevelScalar(uint ch, float level, ref Guid ctx);
        [PreserveSig] int GetChannelVolumeLevel(uint ch, out float db);
        [PreserveSig] int GetChannelVolumeLevelScalar(uint ch, out float level);
        [PreserveSig] int SetMute([MarshalAs(UnmanagedType.Bool)] bool mute, ref Guid ctx);
        [PreserveSig] int GetMute([MarshalAs(UnmanagedType.Bool)] out bool mute);
    }

    private static IAudioEndpointVolume? Endpoint()
    {
        try
        {
            var en = (IMMDeviceEnumerator)new MMDeviceEnumeratorCom();
            if (en.GetDefaultAudioEndpoint(0 /*eRender*/, 1 /*eMultimedia*/, out var dev) != 0 || dev == null) return null;
            var iid = typeof(IAudioEndpointVolume).GUID;
            if (dev.Activate(ref iid, 23 /*CLSCTX_ALL*/, IntPtr.Zero, out object o) != 0) return null;
            return o as IAudioEndpointVolume;
        }
        catch
        {
            return null;
        }
    }

    /// Lautstaerke 0..1, null wenn kein Ausgabegeraet.
    public static (double level, bool muted)? Get()
    {
        var ep = Endpoint();
        if (ep == null) return null;
        ep.GetMasterVolumeLevelScalar(out float lvl);
        ep.GetMute(out bool mute);
        return (lvl, mute);
    }

    public static void Set(double level)
    {
        var ep = Endpoint();
        if (ep == null) return;
        var ctx = Guid.Empty;
        ep.SetMasterVolumeLevelScalar((float)Math.Clamp(level, 0, 1), ref ctx);
        ep.SetMute(level <= 0.001, ref ctx);
    }

    public static void SetMute(bool mute)
    {
        var ep = Endpoint();
        if (ep == null) return;
        var ctx = Guid.Empty;
        ep.SetMute(mute, ref ctx);
    }
}

// =====================================================================
// Bildschirmhelligkeit (nur Laptops / interne Displays)
// =====================================================================

internal static class Brightness
{
    public static int? Get()
    {
        try
        {
            using var s = new System.Management.ManagementObjectSearcher(@"root\wmi", "SELECT CurrentBrightness FROM WmiMonitorBrightness");
            foreach (System.Management.ManagementObject mo in s.Get())
                return Convert.ToInt32(mo["CurrentBrightness"]);
        }
        catch { }
        return null;
    }

    public static void Set(int percent)
    {
        try
        {
            using var s = new System.Management.ManagementObjectSearcher(@"root\wmi", "SELECT * FROM WmiMonitorBrightnessMethods");
            foreach (System.Management.ManagementObject mo in s.Get())
                mo.InvokeMethod("WmiSetBrightness", new object[] { (uint)1, (byte)Math.Clamp(percent, 0, 100) });
        }
        catch { }
    }
}
