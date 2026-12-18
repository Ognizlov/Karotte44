using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Threading;

namespace GlasDesign;

internal sealed class ControlCenterWindow : GlassWindow
{
    private const double Cell = 76;
    private const double Gap = 12;
    private const double Pad = 16;

    private readonly MediaService _media;
    private readonly RadioService _radios;
    private readonly RoundToggle _wifi;
    private readonly RoundToggle _bt;
    private readonly RoundToggle _dark;
    private readonly VerticalSlider _volume;
    private readonly VerticalSlider? _brightness;
    private readonly Image _cover = new() { Width = 54, Height = 54, Stretch = Stretch.UniformToFill };
    private readonly Border _coverBox;
    private readonly TextBlock _title;
    private readonly TextBlock _artist;
    private readonly TextBlock _playGlyph;
    private readonly DispatcherTimer _timer = new() { Interval = TimeSpan.FromSeconds(1) };
    private readonly ScaleTransform _openScale = new(1, 1);
    private int? _pendingBrightness;
    private bool _brightnessBusy;

    public DateTime LastHidden { get; private set; } = DateTime.MinValue;

    public ControlCenterWindow(Settings s, MediaService media, RadioService radios, bool hasBrightness) : base(s, snapshotOnly: true)
    {
        _media = media;
        _radios = radios;
        NoActivate = false;
        MinDim = 0.22;
        Title = "GlasDesign Kontrollzentrum";
        Radius = 30;
        double size = Pad * 2 + Cell * 4 + Gap * 3;
        SetSurfaceSize(size, size);

        var canvas = new Canvas { Width = Cell * 4 + Gap * 3, Height = Cell * 4 + Gap * 3 };

        // --- Verbindungen (2x2) ---
        _wifi = new RoundToggle("", "WLAN", 50, async () =>
        {
            await _radios.SetWifiAsync(!_radios.WifiOn);
            UpdateToggles();
        });
        _bt = new RoundToggle("", "Bluetooth", 50, async () =>
        {
            await _radios.SetBluetoothAsync(!_radios.BluetoothOn);
            UpdateToggles();
        });
        _dark = new RoundToggle("", "Dunkel", 50, () =>
        {
            bool dark = SystemActions.IsDarkMode;
            // Zustand von vor GlasDesign merken (fuer "Windows-Standard") und die eigene Wahl fuer spaeter
            S.OriginalDarkMode ??= dark;
            S.ChosenDarkMode = !dark;
            S.Save();
            SystemActions.SetDarkMode(!dark);
            UpdateToggles();
        });
        var lockBtn = new RoundToggle("", "Sperren", 50, () => { Hide(); SystemActions.Lock(); });
        var conn = new System.Windows.Controls.Primitives.UniformGrid { Rows = 2, Columns = 2 };
        foreach (var t in new[] { _wifi, _bt, _dark, lockBtn })
        {
            t.HorizontalAlignment = HorizontalAlignment.Center;
            t.VerticalAlignment = VerticalAlignment.Center;
            conn.Children.Add(t);
        }
        Place(canvas, Tile(conn, new Thickness(6)), 0, 0, 2, 2);

        // --- Medien (2x2) ---
        _coverBox = new Border
        {
            Width = 54,
            Height = 54,
            CornerRadius = new CornerRadius(12),
            ClipToBounds = true,
            Background = new LinearGradientBrush(Color.FromRgb(255, 95, 130), Color.FromRgb(175, 82, 222), 45),
            Child = new Grid { Children = { Glass.Glyph("", 22), _cover } },
            HorizontalAlignment = HorizontalAlignment.Left,
        };
        _coverBox.Clip = new RectangleGeometry(new Rect(0, 0, 54, 54), 12, 12);
        _title = Glass.Text("Keine Wiedergabe", 13.5, FontWeights.SemiBold);
        _title.Margin = new Thickness(0, 8, 0, 0);
        _artist = Glass.Text("", 11.5, null, 0.7);
        _playGlyph = Glass.Glyph("", 24);
        var controls = new Grid { Margin = new Thickness(0, 6, 0, 0) };
        for (int i = 0; i < 3; i++) controls.ColumnDefinitions.Add(new ColumnDefinition());
        var prev = Glass.Clickable(new Border { Child = Glass.Glyph("", 17), Padding = new Thickness(6) }, _media.Previous);
        var play = Glass.Clickable(new Border { Child = _playGlyph, Padding = new Thickness(6) }, _media.PlayPause);
        var next = Glass.Clickable(new Border { Child = Glass.Glyph("", 17), Padding = new Thickness(6) }, _media.Next);
        Grid.SetColumn(play, 1);
        Grid.SetColumn(next, 2);
        controls.Children.Add(prev);
        controls.Children.Add(play);
        controls.Children.Add(next);
        var mediaPanel = new StackPanel { Children = { _coverBox, _title, _artist, controls } };
        Place(canvas, Tile(mediaPanel, new Thickness(14, 14, 14, 8)), 0, 2, 2, 2);

        // --- Regler ---
        _volume = new VerticalSlider("", Cell, Cell * 2 + Gap, v =>
        {
            AudioVolume.Set(v);
            UpdateVolumeGlyph(v);
        });
        if (hasBrightness)
        {
            _brightness = new VerticalSlider("", Cell, Cell * 2 + Gap, v => QueueBrightness((int)Math.Round(v * 100)));
            Place(canvas, _brightness, 2, 0, 2, 1);
        }
        else
        {
            var notif = SmallTile("\uEA8F", "Mitteilungen", () => { Hide(); SystemActions.Launch("ms-actioncenter:"); }, tall: true);
            Place(canvas, notif, 2, 0, 2, 1);
        }
        Place(canvas, _volume, 2, 1, 2, 1);

        // --- kleine Kacheln ---
        Place(canvas, SmallTile("", "Screenshot", () => { Hide(); SystemActions.Launch("ms-screenclip:"); }), 2, 2, 1, 1);
        Place(canvas, SmallTile("", "Einstellungen", () => { Hide(); SystemActions.Launch("ms-settings:"); }), 2, 3, 1, 1);
        Place(canvas, SmallTile("", "Rechner", () => { Hide(); SystemActions.Launch("calc.exe"); }), 3, 2, 1, 1);
        FrameworkElement? power = null;
        power = SmallTile("", "Energie", () => OpenPowerMenu(power!));
        Place(canvas, power, 3, 3, 1, 1);

        canvas.Margin = new Thickness(Pad);
        GlassContent = canvas;
        AnimationRoot.RenderTransform = _openScale;
        AnimationRoot.RenderTransformOrigin = new Point(1, 1);

        _media.Changed += UpdateMedia;
        _timer.Tick += (_, _) => { if (IsVisible) RefreshValues(); };
        Deactivated += (_, _) => Hide();
        KeyDown += (_, e) => { if (e.Key == Key.Escape) Hide(); };
        IsVisibleChanged += (_, _) =>
        {
            if (IsVisible) { RefreshValues(); UpdateMedia(); _timer.Start(); }
            else { _timer.Stop(); LastHidden = DateTime.Now; }
        };
    }

    public void ShowAt(double left, double top)
    {
        SetSurfacePosition(left, top);
        Show();
        Activate();
        _openScale.ScaleX = _openScale.ScaleY = 0.9;
        Glass.Animate(_openScale, ScaleTransform.ScaleXProperty, 1, 220);
        Glass.Animate(_openScale, ScaleTransform.ScaleYProperty, 1, 220);
        BeginAnimation(OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(160)));
    }

    private static void Place(Canvas c, FrameworkElement el, int row, int col, int rowSpan, int colSpan)
    {
        el.Width = Cell * colSpan + Gap * (colSpan - 1);
        el.Height = Cell * rowSpan + Gap * (rowSpan - 1);
        Canvas.SetLeft(el, col * (Cell + Gap));
        Canvas.SetTop(el, row * (Cell + Gap));
        c.Children.Add(el);
    }

    private FrameworkElement Tile(UIElement content, Thickness padding) =>
        Glass.Surface(24, S.Glass, content, 1.3, padding);

    private FrameworkElement SmallTile(string glyph, string label, Action onClick, bool tall = false)
    {
        var sp = new StackPanel { VerticalAlignment = VerticalAlignment.Center, HorizontalAlignment = HorizontalAlignment.Center };
        sp.Children.Add(Glass.Glyph(glyph, tall ? 26 : 22));
        var t = Glass.Text(label, 10, FontWeights.Medium, 0.85);
        t.HorizontalAlignment = HorizontalAlignment.Center;
        t.Margin = new Thickness(0, 6, 0, 0);
        sp.Children.Add(t);
        var tile = Glass.Surface(tall ? 26 : 22, S.Glass, sp, 1.3);
        return Glass.Clickable(tile, onClick);
    }

    private void OpenPowerMenu(FrameworkElement target)
    {
        var menu = Glass.Menu(
            ("Sperren", () => { Hide(); SystemActions.Lock(); }),
            ("Abmelden", () => Confirm("abmelden", SystemActions.Logoff)),
            ("-", () => { }),
            ("Neu starten", () => Confirm("neu starten", SystemActions.Restart)),
            ("Herunterfahren", () => Confirm("herunterfahren", SystemActions.Shutdown)));
        menu.PlacementTarget = target;
        menu.Placement = System.Windows.Controls.Primitives.PlacementMode.Bottom;
        menu.IsOpen = true;
    }

    private void Confirm(string what, Action action)
    {
        Hide();
        var r = MessageBox.Show($"Wirklich {what}?", "GlasDesign", MessageBoxButton.YesNo, MessageBoxImage.Question);
        if (r == MessageBoxResult.Yes) action();
    }

    private void RefreshValues()
    {
        UpdateToggles();
        if (AudioVolume.Get() is var (lvl, muted))
        {
            double v = muted ? 0 : lvl;
            if (!_volume.IsMouseCaptured) _volume.SetValue(v);
            UpdateVolumeGlyph(v);
        }
        if (_brightness != null && !_brightness.IsMouseCaptured && !_brightnessBusy)
        {
            Task.Run(Brightness.Get).ContinueWith(t =>
            {
                if (t.Result is int b && !_brightness.IsMouseCaptured) _brightness.SetValue(b / 100.0);
            }, TaskScheduler.FromCurrentSynchronizationContext());
        }
    }

    private void UpdateVolumeGlyph(double v) =>
        _volume.GlyphText = v < 0.01 ? "" : v < 0.33 ? "" : v < 0.66 ? "" : "";

    private void QueueBrightness(int value)
    {
        _pendingBrightness = value;
        if (_brightnessBusy) return;
        _brightnessBusy = true;
        Task.Run(() =>
        {
            while (_pendingBrightness is int v)
            {
                _pendingBrightness = null;
                Brightness.Set(v);
            }
            _brightnessBusy = false;
        });
    }

    private void UpdateToggles()
    {
        _wifi.Available = _radios.HasWifi;
        _wifi.On = _radios.WifiOn;
        _bt.Available = _radios.HasBluetooth;
        _bt.On = _radios.BluetoothOn;
        try { _dark.On = SystemActions.IsDarkMode; } catch { }
    }

    private void UpdateMedia()
    {
        if (_media.HasSession && _media.Title.Length > 0)
        {
            _title.Text = _media.Title;
            _artist.Text = _media.Artist;
            _cover.Source = _media.Cover;
            _playGlyph.Text = _media.IsPlaying ? "" : "";
        }
        else
        {
            _title.Text = "Keine Wiedergabe";
            _artist.Text = "";
            _cover.Source = null;
            _playGlyph.Text = "";
        }
    }
}
