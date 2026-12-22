using System.Runtime.InteropServices;
using System.Text.RegularExpressions;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Animation;
using Microsoft.Win32;

namespace GlasDesign;

/// Ein Programm, das im Hintergrund laeuft und ein Symbol im Infobereich hat
/// (bei Windows hinter dem Pfeil "Ausgeblendete Symbole einblenden").
internal sealed record BackgroundApp(string ExePath, string Name, bool IsSelf);

internal static class BackgroundApps
{
    [DllImport("shell32.dll")]
    private static extern int SHGetKnownFolderPath([MarshalAs(UnmanagedType.LPStruct)] Guid id, uint flags, IntPtr token, out IntPtr path);

    private static readonly Regex GuidPrefix = new(@"^\{([0-9A-Fa-f\-]{36})\}(.*)$", RegexOptions.Compiled);

    // Teile von Windows selbst – die zeigt Windows im Infobereich ohnehin fest an
    private static readonly HashSet<string> Skip = new(StringComparer.OrdinalIgnoreCase)
    {
        "explorer", "ShellExperienceHost", "StartMenuExperienceHost", "SearchHost", "RuntimeBroker", "sihost", "ctfmon",
        "TextInputHost", "ApplicationFrameHost", "SystemSettings", "LockApp",
    };

    /// Pfad aus der Registry: kann mit {Bekannter-Ordner-GUID} beginnen (z. B. Programme).
    private static string? Resolve(string raw)
    {
        raw = Environment.ExpandEnvironmentVariables(raw.Trim().Trim('"'));
        var m = GuidPrefix.Match(raw);
        if (!m.Success) return raw;
        try
        {
            if (SHGetKnownFolderPath(Guid.Parse(m.Groups[1].Value), 0, IntPtr.Zero, out var p) != 0) return null;
            try { return Marshal.PtrToStringUni(p) + m.Groups[2].Value; }
            finally { Marshal.FreeCoTaskMem(p); }
        }
        catch { return null; }
    }

    /// Laufende Infobereich-Programme. Windows merkt sich alle Programme mit Infobereich-Symbol unter
    /// HKCU\Control Panel\NotifyIconSettings; davon zeigen wir die, die gerade laufen. (Dauert ein paar
    /// Millisekunden – nur beim Oeffnen des Menues, nicht dauernd.)
    public static List<BackgroundApp> List()
    {
        var known = new Dictionary<string, string?>(StringComparer.OrdinalIgnoreCase); // Pfad -> Tooltip
        try
        {
            using var root = Registry.CurrentUser.OpenSubKey(@"Control Panel\NotifyIconSettings");
            if (root != null)
                foreach (var name in root.GetSubKeyNames())
                {
                    using var k = root.OpenSubKey(name);
                    if (k?.GetValue("ExecutablePath") is not string raw || raw.Length == 0) continue;
                    var path = Resolve(raw);
                    if (path == null) continue;
                    if (!known.ContainsKey(path) || known[path] == null) known[path] = k.GetValue("InitialTooltip") as string;
                }
        }
        catch (Exception ex) { Log.Error("Hintergrund-Apps", ex); }

        var running = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        int session;
        using (var me = System.Diagnostics.Process.GetCurrentProcess()) session = me.SessionId;
        foreach (var p in System.Diagnostics.Process.GetProcesses())
        {
            try
            {
                if (p.Id == Environment.ProcessId || p.SessionId != session) continue;
                if (Skip.Contains(p.ProcessName)) continue;
                var path = Native.ProcessPath((uint)p.Id);
                if (path != null && known.ContainsKey(path)) running.Add(path);
            }
            catch { }
            finally { p.Dispose(); }
        }

        var list = new List<BackgroundApp>();
        if (Environment.ProcessPath is string self) list.Add(new BackgroundApp(self, "GlasDesign", true));
        foreach (var path in running)
        {
            if (Environment.ProcessPath != null && path.Equals(Environment.ProcessPath, StringComparison.OrdinalIgnoreCase)) continue;
            string name = AppWindows.DisplayName(path);
            if (string.IsNullOrWhiteSpace(name) || name.Equals(Path.GetFileNameWithoutExtension(path), StringComparison.OrdinalIgnoreCase))
            {
                var tip = known[path];
                if (!string.IsNullOrWhiteSpace(tip)) name = tip.Split('\n')[0].Trim();
            }
            list.Add(new BackgroundApp(path, name, false));
        }
        return list.Take(1).Concat(list.Skip(1).OrderBy(a => a.Name, StringComparer.CurrentCultureIgnoreCase)).ToList();
    }
}

/// Glas-Menue mit den Hintergrund-Apps (Pfeil im Dock). Klick = oeffnen, Rechtsklick = Menue mit "Beenden".
internal sealed class TrayOverflowWindow : GlassWindow
{
    private const double CellW = 82, CellH = 84, Pad = 14, HeaderH = 30;
    private readonly WrapPanel _grid = new() { Orientation = Orientation.Horizontal };
    private readonly TextBlock _status;
    private readonly ScaleTransform _openScale = new(1, 1);
    private int _columns = 4;

    public DateTime LastHidden { get; private set; } = DateTime.MinValue;

    public event Action? SettingsRequested;
    public event Action? WindowsStandardRequested;
    public event Action? ExitRequested;

    public TrayOverflowWindow(Settings s) : base(s, snapshotOnly: true)
    {
        NoActivate = false;
        MinDim = 0.22;
        Title = "GlasDesign Hintergrund-Apps";
        Radius = 24;

        var title = Glass.Text("Im Hintergrund", 13.5, FontWeights.SemiBold);
        _status = Glass.Text("", 11, FontWeights.Medium, 0.6);
        _status.HorizontalAlignment = HorizontalAlignment.Right;
        _status.MaxWidth = 230;
        var header = new Grid { Height = HeaderH, Margin = new Thickness(6, 0, 6, 0), Children = { title, _status } };
        DockPanel.SetDock(header, Dock.Top);
        var root = new DockPanel { Margin = new Thickness(Pad, Pad - 4, Pad, Pad), Children = { header, _grid } };
        GlassContent = root;
        AnimationRoot.RenderTransform = _openScale;
        AnimationRoot.RenderTransformOrigin = new Point(1, 1);

        Deactivated += (_, _) => { if (!AnyMenuOpen()) Hide(); };
        KeyDown += (_, e) => { if (e.Key == Key.Escape) Hide(); };
        IsVisibleChanged += (_, _) => { if (!IsVisible) LastHidden = DateTime.Now; };
    }

    private bool AnyMenuOpen() => _grid.Children.OfType<FrameworkElement>().Any(c => c.ContextMenu?.IsOpen == true);

    /// Liste holen und rechts unten an (right, bottom) ausgerichtet zeigen.
    public async void Open(double right, double bottom)
    {
        List<BackgroundApp> apps;
        try { apps = await Task.Run(BackgroundApps.List); }
        catch (Exception ex)
        {
            Log.Error("Hintergrund-Apps", ex);
            apps = new();
        }
        Build(apps);
        SetSurfacePosition(Math.Max(8, right - SurfaceWidth), Math.Max(8, bottom - SurfaceHeight));
        Show();
        Activate();
        _openScale.ScaleX = _openScale.ScaleY = 0.9;
        Glass.Animate(_openScale, ScaleTransform.ScaleXProperty, 1, 220);
        Glass.Animate(_openScale, ScaleTransform.ScaleYProperty, 1, 220);
        BeginAnimation(OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(160)));
    }

    private void Build(List<BackgroundApp> apps)
    {
        _grid.Children.Clear();
        foreach (var a in apps) _grid.Children.Add(Cell(a));
        _columns = Math.Clamp(apps.Count, 3, 5);
        int rows = Math.Max(1, (int)Math.Ceiling(apps.Count / (double)_columns));
        _grid.Width = _columns * CellW;
        _status.Text = apps.Count <= 1 ? "keine weiteren Apps" : $"{apps.Count} Apps";
        SetSurfaceSize(_columns * CellW + Pad * 2, rows * CellH + HeaderH + Pad * 2 - 4);
    }

    private FrameworkElement Cell(BackgroundApp app)
    {
        var img = new Image
        {
            Source = IconLoader.ForPath(app.ExePath),
            Width = 40,
            Height = 40,
            HorizontalAlignment = HorizontalAlignment.Center,
            Margin = new Thickness(0, 8, 0, 0),
        };
        RenderOptions.SetBitmapScalingMode(img, BitmapScalingMode.HighQuality);
        var label = Glass.Text(app.Name, 10.5, FontWeights.Medium, 0.9);
        label.HorizontalAlignment = HorizontalAlignment.Center;
        label.TextAlignment = TextAlignment.Center;
        label.MaxWidth = CellW - 10;
        label.Margin = new Thickness(0, 6, 0, 0);
        var hover = new Border { CornerRadius = new CornerRadius(14), Background = Brushes.Transparent };
        var stack = new StackPanel { Children = { img, label } };
        var g = new Grid { Width = CellW, Height = CellH, Children = { hover, stack }, ToolTip = app.Name };
        g.MouseEnter += (_, _) => hover.Background = Glass.Solid(Glass.W(0.14));
        g.MouseLeave += (_, _) => hover.Background = Brushes.Transparent;

        if (app.IsSelf)
        {
            g.ContextMenu = Glass.Menu(
                ("Einstellungen …", () => { Hide(); SettingsRequested?.Invoke(); }),
                ("Zu Windows-Standard wechseln", () => { Hide(); WindowsStandardRequested?.Invoke(); }),
                ("-", () => { }),
                ("GlasDesign beenden", () => { Hide(); ExitRequested?.Invoke(); }));
            return Glass.Clickable(g, () => { Hide(); SettingsRequested?.Invoke(); });
        }
        g.ContextMenu = Glass.Menu(
            ("Öffnen", () => { OpenApp(app); Hide(); }),
            ("-", () => { }),
            ("Beenden", () => _ = CloseAppAsync(app, g)));
        return Glass.Clickable(g, () => { OpenApp(app); Hide(); });
    }

    /// Fenster des Programms nach vorne holen; ist keins offen, das Programm erneut starten –
    /// Infobereich-Programme (Discord, Steam, Spotify …) zeigen sich dann wie beim Klick auf ihr Symbol.
    private static void OpenApp(BackgroundApp app)
    {
        try
        {
            var win = AppWindows.List().FirstOrDefault(w => w.ExePath.Equals(app.ExePath, StringComparison.OrdinalIgnoreCase));
            if (win != null) AppWindows.Activate(win.Hwnd);
            else WindowFocus.Launch(() => SystemActions.Launch(app.ExePath), app.ExePath);
        }
        catch (Exception ex) { Log.Error("Hintergrund-App öffnen", ex); }
    }

    private async Task CloseAppAsync(BackgroundApp app, FrameworkElement cell)
    {
        cell.Opacity = 0.45;
        _status.Text = $"{app.Name} wird beendet …";
        string result;
        try { result = await PcControl.CloseExeAsync(app.ExePath, app.Name); }
        catch (Exception ex)
        {
            Log.Error("Hintergrund-App beenden", ex);
            result = $"{app.Name} ließ sich nicht beenden.";
        }
        Log.Write("Hintergrund-Apps: " + result);
        _status.Text = result;
        bool gone = result.EndsWith("beendet.") || result.EndsWith("läuft nicht mehr.");
        if (gone) _grid.Children.Remove(cell);
        else cell.Opacity = 1;
    }
}
