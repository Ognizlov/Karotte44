using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Threading;
using System.Windows.Media.Animation;

namespace GlasDesign;

/// Eigenes Startmenue im iOS-Glas-Stil: Suchfeld, Vorschlaege (zuletzt gestartet), alle Apps,
/// unten Benutzer, Einstellungen, Energie und ein Knopf fuer das originale Windows-Startmenue.
internal sealed class StartMenuWindow : GlassWindow
{
    private const int Columns = 6;
    private const double CellW = 98, CellH = 104, Pad = 22;
    private const double PanelH = 640;

    private readonly TextBox _search;
    private readonly TextBlock _placeholder;
    private readonly StackPanel _list = new();
    private readonly ScrollViewer _scroll;
    private readonly ScaleTransform _openScale = new(1, 1);
    private List<AppInfo> _shown = new();

    private bool _menuOpen;
    public DateTime LastHidden { get; private set; } = DateTime.MinValue;

    public StartMenuWindow(Settings s) : base(s, snapshotOnly: true)
    {
        NoActivate = false;
        MinDim = 0.22;
        Title = "GlasDesign Start";
        Radius = 32;
        double width = Pad * 2 + Columns * CellW;
        SetSurfaceSize(width, PanelH);

        // --- Suchfeld ---
        _search = new TextBox
        {
            Background = Brushes.Transparent,
            BorderThickness = new Thickness(0),
            Foreground = Brushes.White,
            CaretBrush = Brushes.White,
            FontFamily = Glass.Font,
            FontSize = 16,
            VerticalContentAlignment = VerticalAlignment.Center,
            Margin = new Thickness(40, 0, 14, 0),
        };
        _placeholder = Glass.Text("Apps durchsuchen", 16, null, 0.55);
        _placeholder.IsHitTestVisible = false;
        _placeholder.Margin = new Thickness(42, 0, 0, 0);
        var searchIcon = Glass.Glyph("", 16, 0.7);
        searchIcon.HorizontalAlignment = HorizontalAlignment.Left;
        searchIcon.Margin = new Thickness(15, 0, 0, 0);
        var searchInner = new Grid { Height = 44, Children = { searchIcon, _placeholder, _search } };
        var searchBox = Glass.Surface(22, S.Glass, searchInner, 1.4);
        searchBox.Margin = new Thickness(0, 0, 0, 14);
        _search.TextChanged += (_, _) =>
        {
            _placeholder.Visibility = _search.Text.Length == 0 ? Visibility.Visible : Visibility.Collapsed;
            Rebuild();
        };
        _search.PreviewKeyDown += OnSearchKey;

        // --- App-Liste ---
        _scroll = new ScrollViewer
        {
            VerticalScrollBarVisibility = ScrollBarVisibility.Hidden,
            HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled,
            Content = _list,
            Margin = new Thickness(-6, 0, -6, 0),
        };

        // --- Fusszeile ---
        var footer = BuildFooter();

        var root = new DockPanel { Margin = new Thickness(Pad, Pad, Pad, 14), LastChildFill = true };
        DockPanel.SetDock(searchBox, Dock.Top);
        DockPanel.SetDock(footer, Dock.Bottom);
        root.Children.Add(searchBox);
        root.Children.Add(footer);
        root.Children.Add(_scroll);
        GlassContent = root;

        AnimationRoot.RenderTransform = _openScale;
        AnimationRoot.RenderTransformOrigin = new Point(0.5, 1);

        // Erst nach dem Fensterwechsel ausblenden: versteckt sich das Fenster mitten im Wechsel, gibt Windows
        // den Fokus an die Vollbild-App dahinter zurueck statt an das angeklickte Programm.
        Deactivated += (_, _) => Dispatcher.BeginInvoke(() => { if (!_menuOpen && !IsActive) Close2(); }, DispatcherPriority.Input);
        KeyDown += (_, e) => { if (e.Key == Key.Escape) Close2(); };
        IsVisibleChanged += (_, _) => { if (!IsVisible) LastHidden = DateTime.Now; };
        AppCatalog.Changed += OnCatalogChanged;
        Closed += (_, _) => AppCatalog.Changed -= OnCatalogChanged;
    }

    private void OnCatalogChanged() => Dispatcher.BeginInvoke(() => { if (IsVisible) Rebuild(); });

    private FrameworkElement BuildFooter()
    {
        string user = Environment.UserName;
        var avatar = new Border
        {
            Width = 34,
            Height = 34,
            CornerRadius = new CornerRadius(17),
            Background = new LinearGradientBrush(Color.FromRgb(90, 160, 255), Color.FromRgb(175, 82, 222), 45),
            Child = Glass.Text(user.Length > 0 ? user[..1].ToUpperInvariant() : "?", 15, FontWeights.SemiBold),
        };
        ((TextBlock)avatar.Child).HorizontalAlignment = HorizontalAlignment.Center;
        var name = Glass.Text(user, 14, FontWeights.Medium, 0.95);
        name.Margin = new Thickness(10, 0, 0, 0);
        var left = new StackPanel { Orientation = Orientation.Horizontal, VerticalAlignment = VerticalAlignment.Center, Children = { avatar, name } };
        left.Background = Brushes.Transparent;
        Glass.Clickable(left, () => { Close2(); SystemActions.Launch("ms-settings:yourinfo"); });

        FrameworkElement Btn(string glyph, string tip, Action a)
        {
            var b = new Border
            {
                Width = 38,
                Height = 38,
                CornerRadius = new CornerRadius(19),
                Background = Glass.Solid(Glass.W(0.12)),
                Child = Glass.Glyph(glyph, 16),
                Margin = new Thickness(8, 0, 0, 0),
                ToolTip = tip,
            };
            return Glass.Clickable(b, a);
        }

        FrameworkElement? power = null;
        var right = new StackPanel { Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Right };
        var winBtn = new Border
        {
            Width = 38,
            Height = 38,
            CornerRadius = new CornerRadius(19),
            Background = Glass.Solid(Glass.W(0.12)),
            Child = Glass.WindowsLogo(15),
            Margin = new Thickness(8, 0, 0, 0),
            ToolTip = "Originales Windows-Startmenü",
        };
        right.Children.Add(Glass.Clickable(winBtn, () => { Close2(); SystemActions.OpenStartMenu(); }));
        right.Children.Add(Btn("", "Explorer", () => { Close2(); SystemActions.Launch("explorer.exe"); }));
        right.Children.Add(Btn("", "Einstellungen", () => { Close2(); SystemActions.Launch("ms-settings:"); }));
        power = Btn("", "Energie", () => OpenPowerMenu(power!));
        right.Children.Add(power);

        var bar = new Grid { Margin = new Thickness(0, 12, 0, 0), Height = 40, Children = { left, right } };
        var line = new Border { Height = 1, Background = Glass.Solid(Glass.W(0.18)), VerticalAlignment = VerticalAlignment.Top, Margin = new Thickness(0, -6, 0, 0) };
        return new Grid { Children = { line, bar } };
    }

    private void OpenPowerMenu(FrameworkElement target)
    {
        var menu = Glass.Menu(
            ("Sperren", () => { Close2(); SystemActions.Lock(); }),
            ("Abmelden", () => Confirm("abmelden", SystemActions.Logoff)),
            ("-", () => { }),
            ("Neu starten", () => Confirm("neu starten", SystemActions.Restart)),
            ("Herunterfahren", () => Confirm("herunterfahren", SystemActions.Shutdown)));
        menu.PlacementTarget = target;
        menu.Placement = System.Windows.Controls.Primitives.PlacementMode.Top;
        menu.IsOpen = true;
    }

    private void Confirm(string what, Action action)
    {
        Close2();
        var r = System.Windows.Forms.MessageBox.Show($"Wirklich {what}?", "GlasDesign",
            System.Windows.Forms.MessageBoxButtons.YesNo, System.Windows.Forms.MessageBoxIcon.Question);
        if (r == System.Windows.Forms.DialogResult.Yes) action();
    }

    // ---------------- Inhalt ----------------

    private void Rebuild()
    {
        _list.Children.Clear();
        var apps = AppCatalog.Apps;
        string q = _search.Text.Trim();
        if (apps.Count == 0)
        {
            var t = Glass.Text("Apps werden geladen …", 14, null, 0.7);
            t.Margin = new Thickness(8, 20, 0, 0);
            _list.Children.Add(t);
            _shown = new();
            return;
        }

        if (q.Length == 0)
        {
            var recent = S.LauncherRecent
                .Select(p => apps.FirstOrDefault(a => a.ParsingName.Equals(p, StringComparison.OrdinalIgnoreCase)))
                .Where(a => a != null).Cast<AppInfo>().Take(Columns).ToList();
            if (recent.Count > 0)
            {
                _list.Children.Add(Header("Vorschläge"));
                _list.Children.Add(Grid(recent));
            }
            _list.Children.Add(Header("Alle Apps"));
            _list.Children.Add(Grid(apps));
            _shown = recent.Count > 0 ? recent.Concat(apps).ToList() : apps;
        }
        else
        {
            var hits = apps
                .Select(a => (a, score: Score(a.Name, q)))
                .Where(x => x.score > 0)
                .OrderByDescending(x => x.score)
                .ThenBy(x => x.a.Name, StringComparer.CurrentCultureIgnoreCase)
                .Select(x => x.a)
                .Take(36)
                .ToList();
            _shown = hits;
            if (hits.Count == 0)
            {
                var t = Glass.Text($"Keine App gefunden – Enter sucht mit Windows nach „{q}“", 14, null, 0.75);
                t.Margin = new Thickness(8, 20, 0, 0);
                t.TextWrapping = TextWrapping.Wrap;
                _list.Children.Add(t);
                return;
            }
            _list.Children.Add(Header("Beste Treffer"));
            _list.Children.Add(Grid(hits, highlightFirst: true));
        }
        _scroll.ScrollToTop();
    }

    private static int Score(string name, string q)
    {
        if (name.StartsWith(q, StringComparison.CurrentCultureIgnoreCase)) return 3;
        if (name.Split(' ', '-', '.', '_').Any(w => w.StartsWith(q, StringComparison.CurrentCultureIgnoreCase))) return 2;
        if (name.Contains(q, StringComparison.CurrentCultureIgnoreCase)) return 1;
        return 0;
    }

    private static TextBlock Header(string text)
    {
        var t = Glass.Text(text, 13, FontWeights.SemiBold, 0.8);
        t.Margin = new Thickness(10, 6, 0, 6);
        return t;
    }

    private WrapPanel Grid(IEnumerable<AppInfo> apps, bool highlightFirst = false)
    {
        var wp = new WrapPanel { Width = Columns * CellW, HorizontalAlignment = HorizontalAlignment.Left, Margin = new Thickness(6, 0, 0, 8) };
        bool first = true;
        foreach (var a in apps)
        {
            wp.Children.Add(Cell(a, highlightFirst && first));
            first = false;
        }
        return wp;
    }

    private FrameworkElement Cell(AppInfo app, bool highlight)
    {
        var img = new Image
        {
            Source = app.Icon,
            // Symbole sind vereinheitlicht (gleiche Groesse, Schatten schon eingebacken -> kein teurer Effekt pro Symbol)
            Width = 62,
            Height = 62,
            Margin = new Thickness(0, -4, 0, -4),
        };
        RenderOptions.SetBitmapScalingMode(img, BitmapScalingMode.HighQuality);
        var (st, tt) = Glass.HoverMotion(img, new Point(0.5, 0.6));
        var label = Glass.Text(app.Name, 11.5, FontWeights.Medium);
        label.TextAlignment = TextAlignment.Center;
        label.HorizontalAlignment = HorizontalAlignment.Center;
        label.TextWrapping = TextWrapping.Wrap;
        label.TextTrimming = TextTrimming.CharacterEllipsis;
        label.MaxHeight = 32;
        label.MaxWidth = CellW - 10;
        label.Margin = new Thickness(0, 6, 0, 0);
        var sp = new StackPanel { VerticalAlignment = VerticalAlignment.Top, Margin = new Thickness(0, 8, 0, 0), Children = { img, label } };
        var idle = highlight ? Glass.Solid(Glass.W(0.14)) : Brushes.Transparent;
        var cell = new Border
        {
            Width = CellW - 4,
            Height = CellH - 4,
            Margin = new Thickness(2),
            CornerRadius = new CornerRadius(18),
            Background = idle,
            Child = sp,
            ToolTip = app.Name,
        };
        cell.MouseEnter += (_, _) =>
        {
            cell.Background = Glass.Solid(Glass.W(0.12));
            Glass.Hover(st, tt, true, 1.1, 4);
        };
        cell.MouseLeave += (_, _) =>
        {
            cell.Background = idle;
            Glass.Hover(st, tt, false);
        };
        Glass.Clickable(cell, () => Start(app));
        cell.MouseRightButtonUp += (_, e) => { e.Handled = true; ShowAppMenu(cell, app); };
        return cell;
    }

    /// Rechtsklick auf eine App – wie im Windows-Startmenue.
    private void ShowAppMenu(FrameworkElement target, AppInfo app)
    {
        var items = new List<(string, Action)> { ("Öffnen", () => Start(app)) };
        string? exe = AppActions.TargetPath(app);
        if (!AppActions.IsStoreApp(app))
            items.Add(("Als Administrator ausführen", () => { Remember(app); Close2(); AppActions.RunAsAdmin(app); }));
        if (exe != null)
            items.Add(("Dateispeicherort öffnen", () => { Close2(); AppActions.OpenLocation(exe); }));
        items.Add(("-", () => { }));
        if (exe != null && exe.EndsWith(".exe", StringComparison.OrdinalIgnoreCase))
        {
            S.Pinned ??= Pins.Defaults();
            bool pinned = S.Pinned.Contains(exe, StringComparer.OrdinalIgnoreCase);
            items.Add(pinned
                ? ("Aus dem Dock entfernen", () => { S.Pinned!.RemoveAll(p => p.Equals(exe, StringComparison.OrdinalIgnoreCase)); S.Save(); })
                : ("Im Dock anheften", () => { S.Pinned!.Insert(Math.Max(0, S.Pinned.Count - 1), exe); S.Save(); }));
        }
        items.Add(("Deinstallieren …", () => { Close2(); SystemActions.Launch("ms-settings:appsfeatures"); }));
        var menu = Glass.Menu(items.ToArray());
        menu.PlacementTarget = target;
        menu.Placement = System.Windows.Controls.Primitives.PlacementMode.MousePoint;
        menu.Opened += (_, _) => _menuOpen = true;
        menu.Closed += (_, _) =>
        {
            _menuOpen = false;
            // ausserhalb geklickt, waehrend das Menue offen war -> Startmenue wie gewohnt schliessen
            Dispatcher.BeginInvoke(() => { if (IsVisible && !IsActive) Close2(); }, DispatcherPriority.Input);
        };
        menu.IsOpen = true;
    }

    private void Remember(AppInfo app)
    {
        S.LauncherRecent.RemoveAll(p => p.Equals(app.ParsingName, StringComparison.OrdinalIgnoreCase));
        S.LauncherRecent.Insert(0, app.ParsingName);
        if (S.LauncherRecent.Count > 12) S.LauncherRecent.RemoveRange(12, S.LauncherRecent.Count - 12);
        S.Save();
    }

    private void Start(AppInfo app)
    {
        WindowFocus.Launch(() => AppCatalog.Launch(app), AppActions.TargetPath(app));
        Close2();
        Remember(app);
    }

    private void OnSearchKey(object sender, KeyEventArgs e)
    {
        if (e.Key == Key.Enter)
        {
            string q = _search.Text.Trim();
            if (q.Length > 0 && _shown.Count > 0) Start(_shown[0]);
            else if (q.Length > 0)
            {
                Close2();
                SystemActions.Launch("search-ms:query=" + Uri.EscapeDataString(q));
            }
            e.Handled = true;
        }
        else if (e.Key == Key.Escape)
        {
            if (_search.Text.Length > 0) _search.Text = "";
            else Close2();
            e.Handled = true;
        }
        else if (e.Key == Key.Down) { _scroll.LineDown(); e.Handled = true; }
        else if (e.Key == Key.Up) { _scroll.LineUp(); e.Handled = true; }
    }

    // ---------------- Oeffnen / Schliessen ----------------

    /// Hoehe an den freien Platz anpassen (kleine Bildschirme).
    public void FitHeight(double available) =>
        SetSurfaceSize(SurfaceWidth, Math.Clamp(available, 360, PanelH));

    public void ShowAt(double left, double top)
    {
        _search.Text = "";
        Rebuild();
        SetSurfacePosition(left, top);
        Show();
        Activate();
        Raise();
        Native.SetForegroundWindow(Hwnd);
        if (Native.GetForegroundWindow() != Hwnd) WindowFocus.ForceForeground(Hwnd); // z. B. aus einem Vollbild heraus
        _search.Focus();
        Keyboard.Focus(_search);
        _openScale.ScaleX = _openScale.ScaleY = 0.92;
        Glass.Animate(_openScale, ScaleTransform.ScaleXProperty, 1, 240);
        Glass.Animate(_openScale, ScaleTransform.ScaleYProperty, 1, 240);
        BeginAnimation(OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(160)));
        AppCatalog.Refresh(); // im Hintergrund aktualisieren (neu installierte Apps)
    }

    public void Close2()
    {
        if (IsVisible) Hide();
    }
}
