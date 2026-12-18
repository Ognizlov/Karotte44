using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Threading;
using static GlasDesign.Native;

namespace GlasDesign;

// =====================================================================
// Desktop-Symbole und -Elemente
// =====================================================================

internal static class DesktopIcons
{
    private static IntPtr FindDefView()
    {
        var progman = FindWindow("Progman", null);
        var dv = FindWindowEx(progman, IntPtr.Zero, "SHELLDLL_DefView", null);
        if (dv != IntPtr.Zero) return dv;
        IntPtr w = IntPtr.Zero;
        while ((w = FindWindowEx(IntPtr.Zero, w, "WorkerW", null)) != IntPtr.Zero)
        {
            dv = FindWindowEx(w, IntPtr.Zero, "SHELLDLL_DefView", null);
            if (dv != IntPtr.Zero) return dv;
        }
        return IntPtr.Zero;
    }

    public static bool? AreVisible()
    {
        var dv = FindDefView();
        if (dv == IntPtr.Zero) return null;
        var lv = FindWindowEx(dv, IntPtr.Zero, "SysListView32", null);
        return lv != IntPtr.Zero && IsWindowVisible(lv);
    }

    /// Wie Rechtsklick auf den Desktop -> Ansicht -> "Desktopsymbole anzeigen".
    public static void SetVisible(bool visible)
    {
        var dv = FindDefView();
        if (dv == IntPtr.Zero) return;
        if (AreVisible() == visible) return;
        SendMessage(dv, WM_COMMAND, (IntPtr)0x7402, IntPtr.Zero);
    }
}

internal static class DesktopItems
{
    public static List<string> All()
    {
        var list = new List<string>();
        foreach (var dir in new[]
                 {
                     Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),
                     Environment.GetFolderPath(Environment.SpecialFolder.CommonDesktopDirectory),
                 })
        {
            try
            {
                if (!Directory.Exists(dir)) continue;
                foreach (var e in Directory.EnumerateFileSystemEntries(dir))
                {
                    var name = Path.GetFileName(e);
                    if (name.Equals("desktop.ini", StringComparison.OrdinalIgnoreCase)) continue;
                    var attr = File.GetAttributes(e);
                    if ((attr & (FileAttributes.Hidden | FileAttributes.System)) != 0) continue;
                    list.Add(e);
                }
            }
            catch (Exception ex)
            {
                Log.Error("DesktopItems", ex);
            }
        }
        return list.OrderBy(Label, StringComparer.CurrentCultureIgnoreCase).ToList();
    }

    public static bool Exists(string p) => File.Exists(p) || Directory.Exists(p);

    public static string Label(string p)
    {
        if (Directory.Exists(p)) return Path.GetFileName(p.TrimEnd('\\'));
        var ext = Path.GetExtension(p).ToLowerInvariant();
        return ext is ".lnk" or ".url" or ".exe" ? Path.GetFileNameWithoutExtension(p) : Path.GetFileName(p);
    }

    private static readonly string[] GameHints =
    {
        "steam", "epic games", "epicgames", "riot", "gog galaxy", "gog games", "ubisoft", "uplay", "battle.net",
        "battlenet", "ea games", "origin", "xboxgames", "rockstar", "minecraft", "launcher",
    };

    /// Ordnet ein Element grob einer Kategorie zu (fuer "Desktop aufraeumen").
    public static string Category(string p)
    {
        if (Directory.Exists(p)) return "Dateien";
        var ext = Path.GetExtension(p).ToLowerInvariant();
        string target = p;
        try
        {
            if (ext == ".url") target = File.ReadAllText(p);
            else if (ext == ".lnk") target = LinkTarget(p) ?? p;
        }
        catch { }
        var t = (target + " " + Path.GetFileName(p)).ToLowerInvariant();
        if (t.Contains("steam://") || t.Contains("com.epicgames.launcher://") || t.Contains("uplay://")
            || GameHints.Any(t.Contains))
            return "Spiele";
        if (ext is ".lnk" or ".url" or ".exe" or ".appref-ms") return "Apps";
        return "Dateien";
    }

    private static string? LinkTarget(string lnk)
    {
        try
        {
            var type = Type.GetTypeFromProgID("WScript.Shell");
            if (type == null) return null;
            dynamic sh = Activator.CreateInstance(type)!;
            dynamic sc = sh.CreateShortcut(lnk);
            return (string)sc.TargetPath;
        }
        catch
        {
            return null;
        }
    }
}

// =====================================================================
// Ordner-Widget im iOS-Stil
// =====================================================================

internal sealed class FolderWidgetWindow : GlassWindow
{
    private const double CellW = 84;
    private const double CellH = 92;
    private const double IconSize = 52;
    private const double Pad = 14;
    private const double TitleH = 34;
    private const int MaxRows = 4;

    private readonly WidgetData _data;
    private readonly WidgetManager _mgr;

    public FolderWidgetWindow(Settings s, WidgetData data, WidgetManager mgr) : base(s)
    {
        _data = data;
        _mgr = mgr;
        DesktopLevel = true;
        Title = "GlasDesign Widget " + data.Title;
        Radius = 30;
        AllowDrop = true;
        Drop += OnDrop;
        DragOver += (_, e) =>
        {
            e.Effects = e.Data.GetDataPresent(DataFormats.FileDrop) ? DragDropEffects.Link : DragDropEffects.None;
            e.Handled = true;
        };
        Build();
    }

    public string Id => _data.Id;

    private void Build()
    {
        var items = _data.Items.Where(DesktopItems.Exists).ToList();
        int cols = Math.Clamp(_data.Columns, 2, 6);
        int rows = Math.Max(1, (int)Math.Ceiling(items.Count / (double)cols));
        int visibleRows = Math.Min(rows, MaxRows);

        var root = new DockPanel { Margin = new Thickness(Pad, 8, Pad, Pad) };

        // Titelzeile (zum Verschieben)
        var title = Glass.Text(_data.Title, 15, FontWeights.SemiBold);
        title.Margin = new Thickness(6, 0, 0, 0);
        var count = Glass.Text(items.Count == 1 ? "1 Element" : $"{items.Count} Elemente", 11.5, FontWeights.Medium, 0.6);
        count.HorizontalAlignment = HorizontalAlignment.Right;
        count.Margin = new Thickness(0, 0, 6, 0);
        // Stift-Symbol zum Umbenennen (erscheint beim Drueberfahren)
        var pencil = Glass.Glyph("\uE70F", 13);
        var pencilBox = new Border
        {
            Child = pencil,
            Padding = new Thickness(6, 4, 6, 4),
            CornerRadius = new CornerRadius(8),
            HorizontalAlignment = HorizontalAlignment.Left,
            VerticalAlignment = VerticalAlignment.Center,
            Opacity = 0,
            ToolTip = "Umbenennen",
        };
        Glass.Clickable(pencilBox, () => _mgr.Rename(_data));
        var titleRow = new StackPanel { Orientation = Orientation.Horizontal, Children = { title, pencilBox } };
        var header = new Grid { Height = TitleH, Background = Brushes.Transparent, Children = { titleRow, count } };
        header.ToolTip = "Doppelklick zum Umbenennen";
        header.MouseEnter += (_, _) => Glass.Animate(pencilBox, OpacityProperty, 0.85);
        header.MouseLeave += (_, _) => Glass.Animate(pencilBox, OpacityProperty, 0);
        header.MouseLeftButtonDown += (_, e) =>
        {
            if (e.ClickCount == 2)
            {
                e.Handled = true;
                _mgr.Rename(_data);
                return;
            }
            StartDrag(e);
        };
        DockPanel.SetDock(header, Dock.Top);
        root.Children.Add(header);

        // Raster mit Symbolen
        var grid = new WrapPanel { Width = cols * CellW };
        if (items.Count == 0)
        {
            var hint = Glass.Text("Rechtsklick → Elemente hinzufügen\noder Dateien hierher ziehen", 12, FontWeights.Medium, 0.75);
            hint.TextAlignment = TextAlignment.Center;
            hint.TextWrapping = TextWrapping.Wrap;
            hint.HorizontalAlignment = HorizontalAlignment.Center;
            var box = new Grid { Width = cols * CellW, Height = CellH, Children = { hint } };
            grid.Children.Add(box);
        }
        foreach (var path in items) grid.Children.Add(CreateItem(path));

        var scroll = new ScrollViewer
        {
            Content = grid,
            VerticalScrollBarVisibility = ScrollBarVisibility.Hidden,
            HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled,
            Height = visibleRows * CellH,
            PanningMode = PanningMode.VerticalOnly,
        };
        root.Children.Add(scroll);

        GlassContent = root;
        ContextMenu = WidgetMenu();
        MouseLeftButtonDown += (_, e) => { if (!e.Handled) StartDrag(e); };

        SetSurfaceSize(cols * CellW + Pad * 2, TitleH + visibleRows * CellH + Pad + 8);
        SetSurfacePosition(_data.X, _data.Y);
    }

    private void StartDrag(MouseButtonEventArgs e)
    {
        if (S.LockWidgets || e.ChangedButton != MouseButton.Left) return;
        try
        {
            if (S.SnapToGrid) _mgr.BeginDrag(this);
            try { DragMove(); }
            finally { if (S.SnapToGrid) _mgr.EndDrag(this); }
            double x = SurfaceLeft, y = SurfaceTop;
            if (S.SnapToGrid)
            {
                (x, y) = WidgetManager.Snap(x, y, S.GridSize);
                SetSurfacePosition(x, y);
            }
            _data.X = Math.Round(x);
            _data.Y = Math.Round(y);
            S.Save();
        }
        catch { }
        e.Handled = true;
    }

    /// Richtet das Widget sofort am Raster aus.
    public void SnapNow()
    {
        var (x, y) = WidgetManager.Snap(SurfaceLeft, SurfaceTop, S.GridSize);
        SetSurfacePosition(x, y);
        _data.X = Math.Round(x);
        _data.Y = Math.Round(y);
    }

    private FrameworkElement CreateItem(string path)
    {
        var img = new Image
        {
            Source = IconLoader.ForPath(path),
            Width = IconSize,
            Height = IconSize,
            Effect = new System.Windows.Media.Effects.DropShadowEffect { BlurRadius = 10, ShadowDepth = 2, Opacity = 0.35, Direction = 270 },
        };
        RenderOptions.SetBitmapScalingMode(img, BitmapScalingMode.HighQuality);
        var (st, tt) = Glass.HoverMotion(img, new Point(0.5, 0.6));
        var label = Glass.Text(DesktopItems.Label(path), 11.5, FontWeights.Medium);
        label.HorizontalAlignment = HorizontalAlignment.Center;
        label.TextAlignment = TextAlignment.Center;
        label.MaxWidth = CellW - 8;
        label.Margin = new Thickness(0, 6, 0, 0);

        var sp = new StackPanel { VerticalAlignment = VerticalAlignment.Center, Children = { img, label } };
        var cell = new Border
        {
            Width = CellW,
            Height = CellH,
            CornerRadius = new CornerRadius(18),
            Child = sp,
            ToolTip = DesktopItems.Label(path),
        };
        cell.MouseEnter += (_, _) =>
        {
            cell.Background = Glass.Solid(Glass.W(0.10));
            Glass.Hover(st, tt, true, 1.1, 4);
        };
        cell.MouseLeave += (_, _) =>
        {
            cell.Background = Brushes.Transparent;
            Glass.Hover(st, tt, false);
        };
        Glass.Clickable(cell, () => SystemActions.Launch(path));
        cell.ContextMenu = ItemMenu(path);
        return cell;
    }

    private ContextMenu ItemMenu(string path)
    {
        var m = Glass.Menu(
            ("Öffnen", () => SystemActions.Launch(path)),
            ("Speicherort öffnen", () => SystemActions.Launch("explorer.exe", $"/select,\"{path}\"")),
            ("-", () => { }),
            ("Aus diesem Widget entfernen", () => _mgr.RemoveItem(_data, path)));
        var others = _mgr.Data.Where(w => w.Id != _data.Id).ToList();
        if (others.Count > 0)
        {
            var move = new MenuItem { Header = "Verschieben nach" };
            foreach (var o in others)
            {
                var mi = new MenuItem { Header = o.Title };
                mi.Click += (_, _) => _mgr.MoveItem(_data, o, path);
                move.Items.Add(mi);
            }
            m.Items.Insert(3, move);
        }
        return m;
    }

    private ContextMenu WidgetMenu()
    {
        var m = Glass.Menu(
            ("Elemente vom Desktop hinzufügen …", () => _mgr.PickItems(_data)),
            ("Umbenennen …", () => _mgr.Rename(_data)),
            ("-", () => { }),
            ("Neues Ordner-Widget", () => _mgr.CreateWidget()),
            ("Desktop aufräumen (automatisch sortieren)", () => _mgr.AutoTidy()),
            ("-", () => { }),
            ("Widget löschen", () => _mgr.DeleteWidget(_data)));
        var size = new MenuItem { Header = "Größe" };
        foreach (var (label, c) in new[] { ("Klein (3 Spalten)", 3), ("Mittel (4 Spalten)", 4), ("Groß (5 Spalten)", 5) })
        {
            var mi = new MenuItem { Header = label, IsCheckable = true, IsChecked = _data.Columns == c };
            mi.Click += (_, _) => _mgr.SetColumns(_data, c);
            size.Items.Add(mi);
        }
        m.Items.Insert(2, size);
        var snap = new MenuItem { Header = "Am Raster ausrichten", IsCheckable = true };
        snap.Click += (_, _) => _mgr.SetSnap(snap.IsChecked);
        m.Items.Insert(3, snap);
        m.Opened += (_, _) => snap.IsChecked = S.SnapToGrid;
        return m;
    }

    private void OnDrop(object sender, DragEventArgs e)
    {
        if (e.Data.GetData(DataFormats.FileDrop) is string[] files)
            _mgr.AddItems(_data, files);
    }
}

// =====================================================================
// Verwaltung aller Widgets
// =====================================================================

internal sealed class WidgetManager : IDisposable
{
    private readonly Settings _s;
    private readonly List<FolderWidgetWindow> _windows = new();
    private readonly DispatcherTimer _iconTimer = new() { Interval = TimeSpan.FromSeconds(5) };
    private bool _weHidIcons;
    private string _signature = "";
    private EqualizerWidgetWindow? _eq;
    private AuraWidgetWindow? _aura;
    private string _auraSignature = "";
    /// Klick auf das KI-Widget: sprechen. Doppelklick: Chat oeffnen. (von TrayApp gesetzt)
    public Action? AuraClick { get; set; }
    public Action? AuraOpenChat { get; set; }
    private string _eqSignature = "";

    public WidgetManager(Settings s)
    {
        _s = s;
        _iconTimer.Tick += (_, _) => ApplyIcons(); // z. B. nach Explorer-Neustart erneut ausblenden
    }

    public List<WidgetData> Data => _s.Widgets;

    public void Apply()
    {
        try
        {
            bool on = _s.Enabled && _s.ShowWidgets;
            string sig = on ? $"{_s.Glass}|{_s.BlurLevel}|{_s.LockWidgets}|{_s.ColorShimmer}|" +
                              string.Join(";", _s.Widgets.Select(w => $"{w.Id},{w.Title},{w.Columns},{string.Join("|", w.Items)}"))
                            : "off";
            if (sig != _signature)
            {
                _signature = sig;
                CloseAll();
                if (on)
                    foreach (var d in _s.Widgets)
                    {
                        var w = new FolderWidgetWindow(_s, d, this);
                        _windows.Add(w);
                        w.Show();
                    }
            }
            ApplyEqualizer();
            ApplyAura();
            ApplyIcons();
            if (on && _s.HideDesktopIcons) _iconTimer.Start();
            else _iconTimer.Stop();
        }
        catch (Exception ex)
        {
            Log.Error("Widgets.Apply", ex);
        }
    }

    private void ApplyEqualizer()
    {
        bool on = _s.Enabled && _s.ShowEqualizer;
        string sig = on ? $"{_s.Glass}|{_s.BlurLevel}|{_s.LockWidgets}|{_s.ColorShimmer}|{_s.EqualizerStyle}|{_s.EcoMode}" : "off";
        if (sig == _eqSignature) return;
        _eqSignature = sig;
        _eq?.Close();
        _eq = null;
        if (!on) return;
        _eq = new EqualizerWidgetWindow(_s, this);
        if (!_suspended) _eq.Show();
    }

    private void ApplyAura()
    {
        bool on = _s.Enabled && _s.ShowAuraWidget && _s.ShowAssistant;
        string sig = on ? $"{_s.Glass}|{_s.BlurLevel}|{_s.LockWidgets}|{_s.ColorShimmer}|{_s.AssistantName}|{_s.EcoMode}" : "off";
        if (sig == _auraSignature) return;
        _auraSignature = sig;
        _aura?.Close();
        _aura = null;
        if (!on) return;
        _aura = new AuraWidgetWindow(_s, this);
        if (!_suspended) _aura.Show();
    }

    public void SetAura(bool on)
    {
        _s.ShowAuraWidget = on;
        Changed();
    }

    /// Equalizer ein-/ausblenden (Widget-Menue und Einstellungen).
    public void SetEqualizer(bool on)
    {
        _s.ShowEqualizer = on;
        Changed();
    }

    public void SetEqualizerStyle(int style)
    {
        _s.EqualizerStyle = style;
        Changed();
    }

    /// Windows-Standard: Desktop-Symbole wieder zeigen, falls GlasDesign sie ausgeblendet hat.
    public void RestoreDesktopIcons()
    {
        try
        {
            if ((_weHidIcons || _s.HideDesktopIcons) && DesktopIcons.AreVisible() == false) DesktopIcons.SetVisible(true);
            _weHidIcons = false;
        }
        catch (Exception ex) { Log.Error("Desktop-Symbole", ex); }
    }

    private void ApplyIcons()
    {
        bool hide = _s.Enabled && _s.ShowWidgets && _s.HideDesktopIcons;
        if (hide)
        {
            if (DesktopIcons.AreVisible() == true)
            {
                DesktopIcons.SetVisible(false);
                _weHidIcons = true;
            }
        }
        else if (_weHidIcons)
        {
            DesktopIcons.SetVisible(true);
            _weHidIcons = false;
        }
    }

    private void Changed()
    {
        _s.Save();
        Apply();
    }

    public WidgetData? CreateWidget(string? title = null, double? x = null, double? y = null)
    {
        // Namen gleich beim Anlegen abfragen
        title ??= Dialogs.Input("Neues Ordner-Widget", "Wie soll der Ordner heißen?", "Ordner");
        if (string.IsNullOrWhiteSpace(title)) return null;
        title = title.Trim();
        var d = new WidgetData
        {
            Title = title,
            X = x ?? 60 + _s.Widgets.Count * 40,
            Y = y ?? 60 + _s.Widgets.Count * 40,
        };
        _s.Widgets.Add(d);
        Changed();
        return d;
    }

    public void DeleteWidget(WidgetData d)
    {
        var r = MessageBox.Show($"Widget „{d.Title}“ löschen?\n\nDie Dateien selbst bleiben erhalten.", "GlasDesign",
            MessageBoxButton.YesNo, MessageBoxImage.Question);
        if (r != MessageBoxResult.Yes) return;
        _s.Widgets.Remove(d);
        Changed();
    }

    public void AddItems(WidgetData d, IEnumerable<string> paths)
    {
        foreach (var p in paths)
        {
            foreach (var w in _s.Widgets) w.Items.RemoveAll(i => i.Equals(p, StringComparison.OrdinalIgnoreCase));
            d.Items.Add(p);
        }
        Changed();
    }

    public void RemoveItem(WidgetData d, string path)
    {
        d.Items.RemoveAll(i => i.Equals(path, StringComparison.OrdinalIgnoreCase));
        Changed();
    }

    public void MoveItem(WidgetData from, WidgetData to, string path)
    {
        from.Items.RemoveAll(i => i.Equals(path, StringComparison.OrdinalIgnoreCase));
        to.Items.Add(path);
        Changed();
    }

    public static (double x, double y) Snap(double x, double y, double grid)
    {
        grid = Math.Max(4, grid);
        return (Math.Round(x / grid) * grid, Math.Round(y / grid) * grid);
    }

    private GridOverlayWindow? _overlay;
    private GridOverlayWindow Overlay => _overlay ??= new GridOverlayWindow();

    /// Waehrend ein Widget gezogen wird: Rasterlinien zeigen und mitfuehren.
    public void BeginDrag(GlassWindow w)
    {
        try
        {
            Overlay.ShowFor(w, _s.GridSize);
            w.LocationChanged += OnDragMoved;
        }
        catch (Exception ex) { Log.Error("Raster", ex); }
    }

    public void EndDrag(GlassWindow w)
    {
        w.LocationChanged -= OnDragMoved;
        _overlay?.FadeOut();
    }

    private void OnDragMoved(object? sender, EventArgs e) => _overlay?.Update(sender as GlassWindow);

    /// Nur fuer Testlaeufe: Raster so zeigen, als wuerde gerade das erste Widget gezogen.
    public void DemoGrid()
    {
        if (_windows.Count == 0) return;
        var w = _windows[^1];
        w.SetSurfacePosition(w.SurfaceLeft + 17, w.SurfaceTop + 23);
        Overlay.ShowFor(w, _s.GridSize, TimeSpan.FromSeconds(12));
    }

    /// Raster kurz zeigen (z. B. beim Aendern der Rastergroesse) und alle Widgets neu ausrichten.
    public void PreviewGrid()
    {
        try
        {
            if (_s.SnapToGrid)
            {
                foreach (var w in _windows) w.SnapNow();
                _eq?.SnapNow();
                _aura?.SnapNow();
                _s.Save();
            }
            Overlay.ShowFor(null, _s.GridSize, TimeSpan.FromSeconds(1.6));
        }
        catch (Exception ex) { Log.Error("Raster", ex); }
    }

    /// Raster ein/aus (Einstellungen + Widget-Menue). Beim Einschalten werden alle Widgets ausgerichtet.
    public void SetSnap(bool on)
    {
        _s.SnapToGrid = on;
        if (on)
        {
            foreach (var w in _windows) w.SnapNow();
            _eq?.SnapNow();
            _aura?.SnapNow();
        }
        _s.Save();
    }

    /// Blendet die Widgets voruebergehend aus (z. B. waehrend der Sperrbildschirm sichtbar ist).
    public void SetSuspended(bool suspended)
    {
        _suspended = suspended;
        foreach (var w in _windows)
        {
            if (suspended) w.Hide();
            else w.Show();
        }
        if (suspended) { _eq?.Hide(); _aura?.Hide(); }
        else { _eq?.Show(); _aura?.Show(); }
    }
    private bool _suspended;

    public void SetColumns(WidgetData d, int cols)
    {
        d.Columns = cols;
        Changed();
    }

    public void Rename(WidgetData d)
    {
        var name = Dialogs.Input("Ordner umbenennen", "Neuer Name:", d.Title);
        if (string.IsNullOrWhiteSpace(name)) return;
        d.Title = name.Trim();
        Changed();
    }

    private HashSet<string> Assigned() =>
        new(_s.Widgets.SelectMany(w => w.Items), StringComparer.OrdinalIgnoreCase);

    public void PickItems(WidgetData d)
    {
        var assigned = Assigned();
        var free = DesktopItems.All().Where(p => !assigned.Contains(p)).ToList();
        if (free.Count == 0)
        {
            MessageBox.Show("Alle Desktop-Elemente sind schon in Widgets.", "GlasDesign");
            return;
        }
        var chosen = Dialogs.Pick($"Elemente für „{d.Title}“", free, DesktopItems.Label);
        if (chosen.Count > 0) AddItems(d, chosen);
    }

    /// Sortiert alle noch nicht zugeordneten Desktop-Elemente automatisch in Widgets.
    public void AutoTidy()
    {
        var assigned = Assigned();
        var free = DesktopItems.All().Where(p => !assigned.Contains(p)).ToList();
        if (free.Count == 0 && _s.Widgets.Count > 0)
        {
            MessageBox.Show("Der Desktop ist schon aufgeräumt.", "GlasDesign");
            return;
        }
        double x = 40, y = 40;
        var created = new List<WidgetData>();
        const double widgetW = 4 * 84 + 28;
        foreach (var group in free.GroupBy(DesktopItems.Category).OrderBy(g => g.Key switch { "Apps" => 0, "Spiele" => 1, _ => 2 }))
        {
            bool isNew = false;
            var w = _s.Widgets.FirstOrDefault(v => v.Title.Equals(group.Key, StringComparison.OrdinalIgnoreCase));
            if (w == null)
            {
                isNew = true;
                if (x + widgetW > SystemParameters.PrimaryScreenWidth - 20 && x > 40)
                {
                    x = 40;
                    y += 360; // naechste Reihe
                }
                w = new WidgetData { Title = group.Key, X = x, Y = y, Columns = 4 };
                _s.Widgets.Add(w);
                x += widgetW + 40;
            }
            if (isNew) created.Add(w);
            w.Items.AddRange(group);
        }
        _s.ShowWidgets = true;
        _s.HideDesktopIcons = true;
        Changed();
        if (created.Count > 0 && !Program.DemoMode)
            NameNewWidgets(created);
    }

    /// Fragt nach dem Aufraeumen fuer jeden neuen Ordner einen Namen ab (Vorschlag bleibt bei Abbrechen).
    private void NameNewWidgets(List<WidgetData> created)
    {
        var r = MessageBox.Show("Desktop aufgeräumt!\n\nMöchtest du die neuen Ordner jetzt benennen?\n" +
                                "(Später geht das per Doppelklick auf den Ordnernamen.)",
            "GlasDesign", MessageBoxButton.YesNo, MessageBoxImage.Question);
        if (r != MessageBoxResult.Yes) return;
        foreach (var d in created)
        {
            var name = Dialogs.Input("Ordner benennen", $"Name für „{d.Title}“ ({d.Items.Count} Elemente):", d.Title);
            if (!string.IsNullOrWhiteSpace(name)) d.Title = name.Trim();
        }
        Changed();
    }

    private void CloseAll()
    {
        foreach (var w in _windows) w.Close();
        _windows.Clear();
    }

    public void Dispose()
    {
        _iconTimer.Stop();
        _overlay?.Close();
        _overlay = null;
        CloseAll();
        _eq?.Close();
        _eq = null;
        _aura?.Close();
        _aura = null;
        if (_weHidIcons) DesktopIcons.SetVisible(true);
        _weHidIcons = false;
    }
}
