using System.Globalization;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Threading;
using static GlasDesign.Native;

namespace GlasDesign;

/// Ein Eintrag im Dock (angeheftet und/oder laufend).
internal sealed class DockEntry
{
    public string Key = "";            // Vergleichsschluessel (exe-Pfad in Kleinbuchstaben)
    public string? Raw;                // angehefteter Eintrag (Pfad, Verknuepfung oder URI)
    public string? ExePath;            // Programmdatei zum Abgleich mit laufenden Fenstern
    public string Name = "";
    public ImageSource? Icon;
    public bool Pinned;
    public List<AppWindow> Windows = new();
}

internal static class Pins
{
    private static readonly string Windir = Environment.GetFolderPath(Environment.SpecialFolder.Windows);
    private static readonly string SettingsExe = Path.Combine(Windir, "ImmersiveControlPanel", "SystemSettings.exe");
    private static readonly Dictionary<string, string?> LnkCache = new(StringComparer.OrdinalIgnoreCase);

    public static List<string> Defaults()
    {
        var pf = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
        var pf86 = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86);
        var local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        var roaming = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);

        var list = new List<string> { Path.Combine(Windir, "explorer.exe") };
        void AddFirst(params string[] candidates)
        {
            var hit = candidates.FirstOrDefault(File.Exists);
            if (hit != null) list.Add(hit);
        }
        AddFirst(Path.Combine(pf86, @"Microsoft\Edge\Application\msedge.exe"), Path.Combine(pf, @"Microsoft\Edge\Application\msedge.exe"));
        AddFirst(Path.Combine(pf, @"Google\Chrome\Application\chrome.exe"), Path.Combine(pf86, @"Google\Chrome\Application\chrome.exe"),
                 Path.Combine(local, @"Google\Chrome\Application\chrome.exe"));
        AddFirst(Path.Combine(pf, @"Mozilla Firefox\firefox.exe"));
        AddFirst(Path.Combine(roaming, @"Spotify\Spotify.exe"));
        list.Add("ms-settings:");
        return list.Where(p => p.Length > 0).ToList();
    }

    private static readonly Dictionary<string, DockEntry> ResolveCache = new(StringComparer.OrdinalIgnoreCase);

    public static DockEntry Resolve(string raw)
    {
        if (!ResolveCache.TryGetValue(raw, out var c))
        {
            c = ResolveUncached(raw);
            ResolveCache[raw] = c;
        }
        return new DockEntry { Raw = c.Raw, Pinned = true, ExePath = c.ExePath, Name = c.Name, Icon = c.Icon, Key = c.Key };
    }

    private static DockEntry ResolveUncached(string raw)
    {
        var e = new DockEntry { Raw = raw, Pinned = true };
        if (raw.Equals("ms-settings:", StringComparison.OrdinalIgnoreCase))
        {
            e.ExePath = SettingsExe;
            e.Name = "Einstellungen";
            e.Icon = AppTile.Create("", Color.FromRgb(142, 142, 150), Color.FromRgb(88, 88, 96));
        }
        else if (raw.EndsWith(".lnk", StringComparison.OrdinalIgnoreCase))
        {
            e.ExePath = LnkTarget(raw);
            e.Name = Path.GetFileNameWithoutExtension(raw);
            e.Icon = IconLoader.ForPath(raw);
        }
        else if (raw.EndsWith(".exe", StringComparison.OrdinalIgnoreCase))
        {
            e.ExePath = raw;
            e.Name = Path.GetFileName(raw).Equals("explorer.exe", StringComparison.OrdinalIgnoreCase)
                ? "Explorer" : AppWindows.DisplayName(raw);
            e.Icon = IconLoader.ForPath(raw);
        }
        else
        {
            e.Name = Path.GetFileName(raw.TrimEnd('\\'));
            if (e.Name.Length == 0) e.Name = raw;
            e.Icon = IconLoader.ForPath(raw);
        }
        e.Icon ??= AppTile.Create("", Color.FromRgb(100, 170, 255), Color.FromRgb(40, 90, 220));
        e.Key = (e.ExePath ?? raw).ToLowerInvariant();
        return e;
    }

    private static string? LnkTarget(string lnk)
    {
        if (LnkCache.TryGetValue(lnk, out var t)) return t;
        try
        {
            var type = Type.GetTypeFromProgID("WScript.Shell");
            if (type != null)
            {
                dynamic sh = Activator.CreateInstance(type)!;
                dynamic sc = sh.CreateShortcut(lnk);
                string p = sc.TargetPath;
                t = string.IsNullOrWhiteSpace(p) ? null : p;
            }
        }
        catch { t = null; }
        LnkCache[lnk] = t;
        return t;
    }
}

/// Erzeugt ein App-Symbol im iOS-Stil (abgerundetes Quadrat mit Verlauf und Symbol).
internal static class AppTile
{
    public static ImageSource Create(string glyph, Color top, Color bottom)
    {
        const double s = 128;
        var group = new DrawingGroup();
        var rect = new Rect(4, 4, s - 8, s - 8);
        group.Children.Add(new GeometryDrawing(
            new LinearGradientBrush(top, bottom, 90), null, new RectangleGeometry(rect, 28, 28)));
        group.Children.Add(new GeometryDrawing(
            new LinearGradientBrush(Glass.W(0.35), Glass.W(0), 90), null,
            new RectangleGeometry(new Rect(8, 8, s - 16, s * 0.45), 24, 24)));
        var ft = new FormattedText(glyph, CultureInfo.InvariantCulture, FlowDirection.LeftToRight,
            new Typeface(Glass.Icons, FontStyles.Normal, FontWeights.Normal, FontStretches.Normal), 64, Brushes.White, 1.0);
        var geo = ft.BuildGeometry(new Point((s - ft.Width) / 2, (s - ft.Height) / 2));
        group.Children.Add(new GeometryDrawing(Brushes.White, null, geo));
        group.Children.Add(new GeometryDrawing(Brushes.Transparent, null, new RectangleGeometry(new Rect(0, 0, s, s))));
        var img = new DrawingImage(group);
        img.Freeze();
        return img;
    }
}

internal sealed class DockWindow : GlassWindow
{
    private readonly StackPanel _panel = new() { Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Center };
    private readonly DispatcherTimer _timer = new() { Interval = TimeSpan.FromMilliseconds(800) };
    private string _lastKey = "";
    private List<DockEntry> _entries = new();

    private double IconSize => Math.Clamp(S.DockIconSize, 36, 80);
    private double Slot => IconSize + 14;
    private double DockHeight => IconSize + 24;
    private const double Pad = 10;
    private double BottomMargin => Math.Clamp(S.DockBottomMargin, 0, 120);
    private const double ClockWidth = 78;
    private static readonly System.Globalization.CultureInfo De = new("de-DE");
    private readonly TextBlock _time = Glass.Text("", 17, FontWeights.SemiBold);
    private readonly TextBlock _date = Glass.Text("", 11, FontWeights.Medium, 0.8);
    private int _clockMinute = -1, _clockHour = -1;
    private static readonly Dictionary<string, ImageSource?> WindowIcons = new(StringComparer.OrdinalIgnoreCase);

    public event Action? ControlCenterRequested;
    public event Action? SettingsRequested;
    public event Action? StartRequested;
    public event Action? AssistantRequested;
    public event Action? OverflowRequested;
    public event Action? WindowsStandardRequested;
    /// Ein Programm wurde ueber das Dock geoeffnet/gewechselt (Startmenue schliessen).
    public event Action? AppOpened;
    private const double ChevronWidth = 30;

    /// Rechte Kante des Pfeils fuer die Hintergrund-Apps (Bildschirmkoordinaten, fuer das Aufklapp-Menue).
    public double OverflowAnchorRight => SurfaceLeft + SurfaceWidth - Pad - ClockWidth;

    public DockWindow(Settings s) : base(s)
    {
        Title = "GlasDesign Dock";
        Radius = DockHeight * 0.38;
        GlassContent = _panel;
        AllowDrop = true;
        Drop += OnDrop;
        _timer.Tick += (_, _) => { UpdateClock(); Refresh(); };
        Refresh(true);
        Loaded += (_, _) => _timer.Start();
        Closed += (_, _) => _timer.Stop();
    }

    public double TotalHeight => DockHeight + BottomMargin;

    public void Refresh(bool force = false)
    {
        try
        {
            S.Pinned ??= Pins.Defaults();
            var windows = AppWindows.List();
            var groups = windows.GroupBy(w => w.ExePath.ToLowerInvariant()).ToDictionary(g => g.Key, g => g.ToList());

            var entries = new List<DockEntry>();
            var used = new HashSet<string>();
            foreach (var raw in S.Pinned)
            {
                var e = Pins.Resolve(raw);
                if (groups.TryGetValue(e.Key, out var ws)) { e.Windows = ws; used.Add(e.Key); }
                entries.Add(e);
            }
            foreach (var (key, ws) in groups)
            {
                if (used.Contains(key)) continue;
                var exe = ws[0].ExePath;
                entries.Add(new DockEntry
                {
                    Key = key,
                    ExePath = exe,
                    Name = Path.GetFileName(exe).Equals("SystemSettings.exe", StringComparison.OrdinalIgnoreCase) ? "Einstellungen" : AppWindows.DisplayName(exe),
                    Icon = IconLoader.ForPath(exe) ?? WindowIcon(exe, ws[0].Hwnd),
                    Windows = ws,
                });
            }

            string sig = string.Join("|", entries.Select(e => e.Key + (e.Pinned ? "P" : "") + (e.Windows.Count > 0 ? "*" : "")));
            _entries = entries;
            if (!force && sig == _lastKey) return;
            _lastKey = sig;
            Rebuild();
        }
        catch (Exception ex)
        {
            Log.Error("Dock.Refresh", ex);
        }
    }

    /// Fenster-Symbol (falls die .exe keins liefert) nur einmal holen statt bei jeder Aktualisierung.
    private static ImageSource? WindowIcon(string exe, IntPtr hwnd)
    {
        if (WindowIcons.TryGetValue(exe, out var img) && img != null) return img;
        img = IconLoader.ForWindow(hwnd);
        if (WindowIcons.Count > 200) WindowIcons.Clear();
        WindowIcons[exe] = img;
        return img;
    }

    private void UpdateClock()
    {
        var now = DateTime.Now;
        // nur bei Aenderung setzen: sonst wird das Dock jede 0,8 s komplett neu gezeichnet
        if (now.Minute == _clockMinute && now.Hour == _clockHour && _time.Text.Length > 0) return;
        _clockMinute = now.Minute;
        _clockHour = now.Hour;
        _time.Text = now.ToString("HH:mm", De);
        _date.Text = now.ToString("ddd d. MMM", De).Replace("..", ".");
    }

    private Border Separator() => new()
    {
        Width = 1,
        Margin = new Thickness(6, 14, 6, 14),
        Background = Glass.Solid(Glass.W(0.35)),
    };

    /// Start-Knopf (Windows-Logo auf einer Glas-Kachel).
    private FrameworkElement StartItem()
    {
        var tile = new Border
        {
            Width = IconSize,
            Height = IconSize,
            CornerRadius = new CornerRadius(IconSize * 0.24),
            Background = Glass.Solid(Glass.W(0.16)),
            BorderBrush = Glass.Rim(0.8),
            BorderThickness = new Thickness(1),
            Child = Glass.WindowsLogo(IconSize * 0.42),
            VerticalAlignment = VerticalAlignment.Top,
            Margin = new Thickness(0, 8, 0, 0),
        };
        var g = new Grid { Width = Slot, Height = DockHeight, Children = { tile }, ToolTip = "Start" };
        g.ContextMenu = Glass.Menu(("Originales Windows-Startmenü", SystemActions.OpenStartMenu));
        return Glass.Clickable(g, () =>
        {
            if (S.CustomStartMenu && StartRequested != null) StartRequested();
            else SystemActions.OpenStartMenu();
        });
    }

    /// GlasDesign selbst (immer die gerade laufende Version): Klick oeffnet die Einstellungen.
    private FrameworkElement AppItem()
    {
        var img = new Image
        {
            Source = IconLoader.ForPath(Environment.ProcessPath ?? ""),
            Width = IconSize,
            Height = IconSize,
            VerticalAlignment = VerticalAlignment.Top,
            Margin = new Thickness(0, 8, 0, 0),
            Effect = new System.Windows.Media.Effects.DropShadowEffect { BlurRadius = 10, ShadowDepth = 2, Opacity = 0.35, Direction = 270 },
        };
        RenderOptions.SetBitmapScalingMode(img, BitmapScalingMode.HighQuality);
        var (st, tt) = Glass.HoverMotion(img, new Point(0.5, 0.55));
        double dx = Math.Round(IconSize * 0.08);
        var g = new Grid
        {
            Width = Slot,
            Height = DockHeight,
            Background = Brushes.Transparent,
            Children = { img },
            ToolTip = "GlasDesign – Einstellungen",
        };
        g.MouseEnter += (_, _) => Glass.Hover(st, tt, true, 1.12, dx);
        g.MouseLeave += (_, _) => Glass.Hover(st, tt, false);
        g.ContextMenu = Glass.Menu(
            ("Einstellungen …", () => SettingsRequested?.Invoke()),
            ("Kontrollzentrum", () => ControlCenterRequested?.Invoke()),
            ("-", () => { }),
            ("Zu Windows-Standard wechseln", () => WindowsStandardRequested?.Invoke()));
        return Glass.Clickable(g, () => SettingsRequested?.Invoke());
    }

    /// KI-Assistent (leuchtende Kugel): Klick oeffnet den Chat, Rechtsklick -> direkt zuhoeren.
    private FrameworkElement AssistantItem()
    {
        var orb = new AssistantOrb(IconSize * 0.86)
        {
            VerticalAlignment = VerticalAlignment.Top,
            Margin = new Thickness(0, 8 + IconSize * 0.07, 0, 0),
        };
        var (st, tt) = Glass.HoverMotion(orb, new Point(0.5, 0.55));
        double dx = Math.Round(IconSize * 0.08);
        var g = new Grid
        {
            Width = Slot,
            Height = DockHeight,
            Background = Brushes.Transparent,
            Children = { orb },
            ToolTip = "KI-Assistent",
        };
        g.MouseEnter += (_, _) => { Glass.Hover(st, tt, true, 1.12, dx); orb.Active = true; };
        g.MouseLeave += (_, _) => { Glass.Hover(st, tt, false); orb.Active = false; };
        g.ContextMenu = Glass.Menu(("KI-Assistent öffnen", () => AssistantRequested?.Invoke()));
        return Glass.Clickable(g, () => AssistantRequested?.Invoke());
    }

    /// Pfeil fuer die Hintergrund-Apps (wie "Ausgeblendete Symbole einblenden" bei Windows).
    private FrameworkElement OverflowItem()
    {
        var glyph = Glass.Glyph("\uE70E", 13, 0.85); // Pfeil nach oben
        var g = new Grid { Width = ChevronWidth, Height = DockHeight, Children = { glyph }, ToolTip = "Hintergrund-Apps" };
        return Glass.Clickable(g, () => OverflowRequested?.Invoke());
    }

    /// Uhr am rechten Ende; Klick oeffnet das Kontrollzentrum.
    private FrameworkElement ClockItem()
    {
        UpdateClock();
        _time.HorizontalAlignment = HorizontalAlignment.Center;
        _date.HorizontalAlignment = HorizontalAlignment.Center;
        if (_time.Parent is Panel p1) p1.Children.Remove(_time);
        if (_date.Parent is Panel p2) p2.Children.Remove(_date);
        var sp = new StackPanel { VerticalAlignment = VerticalAlignment.Center, Children = { _time, _date } };
        var g = new Grid { Width = ClockWidth, Height = DockHeight, Children = { sp }, ToolTip = "Kontrollzentrum" };
        return Glass.Clickable(g, () => ControlCenterRequested?.Invoke());
    }

    private void Rebuild()
    {
        _panel.Children.Clear();
        _panel.Margin = new Thickness(Pad, 0, Pad, 0);
        _panel.Children.Add(StartItem());
        _panel.Children.Add(Separator());
        bool sepAdded = false;
        int count = 0;
        foreach (var e in _entries)
        {
            if (!e.Pinned && !sepAdded && count > 0)
            {
                _panel.Children.Add(Separator());
                sepAdded = true;
            }
            _panel.Children.Add(CreateItem(e));
            count++;
        }

        _panel.Children.Add(Separator());
        if (S.ShowAssistant) _panel.Children.Add(AssistantItem());
        if (S.ShowAppInDock) _panel.Children.Add(AppItem());
        _panel.Children.Add(OverflowItem());
        _panel.Children.Add(ClockItem());

        double width = Pad * 2 + Slot + 13 + count * Slot + (sepAdded ? 13 : 0) + 13 + ChevronWidth + ClockWidth
                       + (S.ShowAppInDock ? Slot : 0) + (S.ShowAssistant ? Slot : 0);
        width = Math.Max(width, 120);
        SetSurfaceSize(width, DockHeight);
        SetSurfacePosition((SystemParameters.PrimaryScreenWidth - width) / 2,
                           SystemParameters.PrimaryScreenHeight - DockHeight - BottomMargin);
    }

    private FrameworkElement CreateItem(DockEntry e)
    {
        var grid = new Grid { Width = Slot, Height = DockHeight, Background = Brushes.Transparent };
        var img = new Image
        {
            Source = e.Icon,
            Width = IconSize,
            Height = IconSize,
            VerticalAlignment = VerticalAlignment.Top,
            Margin = new Thickness(0, 8, 0, 0),
            Effect = new System.Windows.Media.Effects.DropShadowEffect { BlurRadius = 10, ShadowDepth = 2, Opacity = 0.35, Direction = 270 },
        };
        RenderOptions.SetBitmapScalingMode(img, BitmapScalingMode.HighQuality);
        var (st, tt) = Glass.HoverMotion(img, new Point(0.5, 0.55));
        double dx = Math.Round(IconSize * 0.08);
        grid.Children.Add(img);

        if (e.Windows.Count > 0)
        {
            grid.Children.Add(new System.Windows.Shapes.Ellipse
            {
                Width = 5,
                Height = 5,
                Fill = Glass.Solid(Glass.W(0.9)),
                VerticalAlignment = VerticalAlignment.Bottom,
                Margin = new Thickness(0, 0, 0, 4),
                Effect = Glass.TextShadow,
            });
        }

        grid.ToolTip = new ToolTip
        {
            Content = e.Name,
            Background = Glass.Solid(Color.FromArgb(230, 40, 40, 46)),
            Foreground = Brushes.White,
            BorderThickness = new Thickness(0),
            Padding = new Thickness(10, 5, 10, 5),
            FontFamily = Glass.Font,
            FontSize = 12.5,
        };
        ToolTipService.SetInitialShowDelay(grid, 250);

        grid.MouseEnter += (_, _) => Glass.Hover(st, tt, true, 1.12, dx);
        grid.MouseLeave += (_, _) => Glass.Hover(st, tt, false);
        grid.MouseLeftButtonDown += (_, ev) =>
        {
            Glass.Animate(st, ScaleTransform.ScaleXProperty, 0.92, 80);
            Glass.Animate(st, ScaleTransform.ScaleYProperty, 0.92, 80);
            ev.Handled = true;
        };
        grid.MouseLeftButtonUp += (_, ev) =>
        {
            Glass.Animate(st, ScaleTransform.ScaleXProperty, 1.12, 220);
            Glass.Animate(st, ScaleTransform.ScaleYProperty, 1.12, 220);
            OnClick(e);
            ev.Handled = true;
        };
        grid.ContextMenu = BuildMenu(e);
        grid.Tag = e;
        return grid;
    }

    private ContextMenu BuildMenu(DockEntry e)
    {
        var items = new List<(string, Action)>();
        string? launch = e.Raw ?? e.ExePath;
        if (launch != null) items.Add(("Neues Fenster öffnen", () => LaunchApp(launch, e.ExePath)));
        if (e.Pinned)
            items.Add(("Aus dem Dock entfernen", () => { S.Pinned!.Remove(e.Raw!); S.Save(); Refresh(true); }));
        else if (e.ExePath != null)
            items.Add(("Im Dock behalten", () => { S.Pinned!.Add(e.ExePath); S.Save(); Refresh(true); }));
        if (e.Windows.Count > 0)
        {
            items.Add(("-", () => { }));
            items.Add((e.Windows.Count > 1 ? "Alle Fenster schließen" : "Schließen", () =>
            {
                foreach (var w in e.Windows) AppWindows.Close(w.Hwnd);
            }));
        }
        return Glass.Menu(items.ToArray());
    }

    /// Programm starten; fuellt gerade eine andere App den Bildschirm, kommt das neue Fenster davor.
    private void LaunchApp(string what, string? exe)
    {
        WindowFocus.Launch(() => SystemActions.Launch(what), exe);
        AppOpened?.Invoke();
    }

    /// Testlauf: Mitte eines Dock-Symbols in Bildschirmpixeln (null = nicht da oder Dock ausgeblendet).
    public string? DemoLocate(string exeName)
    {
        if (!IsVisible) return null;
        foreach (var g in _panel.Children.OfType<Grid>())
            if (g.Tag is DockEntry e && e.Key.EndsWith("\\" + exeName, StringComparison.OrdinalIgnoreCase))
            {
                var p = g.PointToScreen(new Point(g.ActualWidth / 2, g.ActualHeight / 2));
                return $"{(int)p.X} {(int)p.Y}";
            }
        return null;
    }

    private void OnClick(DockEntry e)
    {
        try
        {
            // frisch nachsehen: die gemerkte Liste kann veraltet sein (Fenster geschlossen und neu geoeffnet)
            var alive = AppWindows.List().Where(w => w.ExePath.Equals(e.Key, StringComparison.OrdinalIgnoreCase)).ToList();
            if (alive.Count > 0)
            {
                var fg = GetForegroundWindow();
                var current = alive.FirstOrDefault(w => w.Hwnd == fg);
                if (current != null)
                {
                    // schon vorne: bei mehreren Fenstern zum naechsten wechseln, sonst minimieren
                    if (alive.Count > 1)
                        AppWindows.Activate(alive[^1].Hwnd);
                    else
                        AppWindows.Minimize(fg);
                }
                else
                {
                    var target = alive.FirstOrDefault(w => !IsIconic(w.Hwnd)) ?? alive[0];
                    AppWindows.Activate(target.Hwnd);
                }
                AppOpened?.Invoke();
            }
            else if (e.Raw != null || e.ExePath != null)
            {
                LaunchApp(e.Raw ?? e.ExePath!, e.ExePath);
            }
        }
        catch (Exception ex)
        {
            Log.Error("Dock.Click", ex);
        }
    }

    private void OnDrop(object sender, DragEventArgs e)
    {
        if (e.Data.GetData(DataFormats.FileDrop) is string[] files)
        {
            S.Pinned ??= Pins.Defaults();
            foreach (var f in files)
                if (!S.Pinned.Contains(f, StringComparer.OrdinalIgnoreCase))
                    S.Pinned.Insert(Math.Max(0, S.Pinned.Count - 1), f);
            S.Save();
            Refresh(true);
        }
    }
}
