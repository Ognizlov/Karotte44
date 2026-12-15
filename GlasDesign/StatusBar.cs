using System.Globalization;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Threading;

namespace GlasDesign;

internal sealed class StatusBarWindow : GlassWindow
{
    public const double BarHeight = 34;
    public const double Margin6 = 6;

    private static readonly CultureInfo De = new("de-DE");
    private readonly TextBlock _app;
    private readonly TextBlock _clock;
    private readonly TextBlock _wifi;
    private readonly TextBlock _volume;
    private readonly BatteryIcon _battery = new();
    private readonly DispatcherTimer _timer = new() { Interval = TimeSpan.FromSeconds(1) };
    private int _tick;

    public event Action? ControlCenterRequested;

    public double TotalHeight => BarHeight + Margin6;

    public StatusBarWindow(Settings s) : base(s)
    {
        Title = "GlasDesign Statusleiste";
        Radius = BarHeight / 2;
        Height = BarHeight;
        Width = SystemParameters.PrimaryScreenWidth - Margin6 * 2;
        Left = Margin6;
        Top = Margin6;

        var grid = new Grid();
        grid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
        grid.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
        grid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });

        // links: Start + aktives Programm
        var left = new StackPanel { Orientation = Orientation.Horizontal, Margin = new Thickness(14, 0, 0, 0) };
        var start = new Border { Child = Glass.WindowsLogo(15), Padding = new Thickness(4), VerticalAlignment = VerticalAlignment.Center };
        left.Children.Add(Glass.Clickable(start, SystemActions.OpenStartMenu));
        _app = Glass.Text("Schreibtisch", 13, FontWeights.SemiBold);
        _app.Margin = new Thickness(14, 0, 0, 0);
        _app.MaxWidth = 420;
        left.Children.Add(_app);
        grid.Children.Add(left);

        // Mitte: Datum + Uhrzeit
        _clock = Glass.Text("", 13, FontWeights.SemiBold);
        var clockBox = new Border { Child = _clock, Padding = new Thickness(10, 0, 10, 0) };
        Glass.Clickable(clockBox, () => SystemActions.Launch("ms-actioncenter:"));
        Grid.SetColumn(clockBox, 1);
        grid.Children.Add(clockBox);

        // rechts: WLAN, Lautstaerke, Akku, Kontrollzentrum
        var right = new StackPanel
        {
            Orientation = Orientation.Horizontal,
            HorizontalAlignment = HorizontalAlignment.Right,
            Margin = new Thickness(0, 0, 12, 0),
        };
        _wifi = Glass.Glyph("", 14);
        _volume = Glass.Glyph("", 14);
        foreach (var el in new FrameworkElement[] { _wifi, _volume, _battery })
        {
            var box = new Border { Child = el, Padding = new Thickness(7, 0, 7, 0) };
            Glass.Clickable(box, () => ControlCenterRequested?.Invoke());
            right.Children.Add(box);
        }
        var ccBox = new Border { Child = ControlCenterGlyph(), Padding = new Thickness(9, 0, 4, 0) };
        Glass.Clickable(ccBox, () => ControlCenterRequested?.Invoke());
        right.Children.Add(ccBox);
        Grid.SetColumn(right, 2);
        grid.Children.Add(right);

        Content = Glass.Surface(Radius, S.Glass, grid);

        _timer.Tick += (_, _) => UpdateAll();
        Loaded += (_, _) => { UpdateAll(true); _timer.Start(); };
        Closed += (_, _) => _timer.Stop();
    }

    /// Symbol fuer das Kontrollzentrum: zwei kleine Schalter.
    private static UIElement ControlCenterGlyph()
    {
        var sp = new StackPanel { VerticalAlignment = VerticalAlignment.Center, Effect = Glass.TextShadow };
        for (int i = 0; i < 2; i++)
        {
            var g = new Grid { Width = 18, Height = 7, Margin = new Thickness(0, i == 0 ? 0 : 3, 0, 0) };
            g.Children.Add(new Border
            {
                CornerRadius = new CornerRadius(3.5),
                BorderBrush = Glass.Solid(Glass.W(0.95)),
                BorderThickness = new Thickness(1.3),
            });
            g.Children.Add(new System.Windows.Shapes.Ellipse
            {
                Width = 7,
                Height = 7,
                Fill = Glass.Solid(Glass.W(0.95)),
                HorizontalAlignment = i == 0 ? HorizontalAlignment.Left : HorizontalAlignment.Right,
            });
            sp.Children.Add(g);
        }
        return sp;
    }

    private void UpdateAll(bool full = false)
    {
        try
        {
            var now = DateTime.Now;
            _clock.Text = now.ToString("ddd d. MMM", De).Replace("..", ".") + "    " + now.ToString("HH:mm", De);

            var fg = Native.GetForegroundWindow();
            if (fg != IntPtr.Zero && !AppWindows.IsOwn(fg))
            {
                var cls = Native.ClassName(fg);
                if (cls is "Progman" or "WorkerW") _app.Text = "Schreibtisch";
                else if (AppWindows.PathOfWindow(fg) is string path)
                {
                    var file = Path.GetFileName(path);
                    _app.Text = file.Equals("explorer.exe", StringComparison.OrdinalIgnoreCase) ? "Explorer"
                        : file.Equals("SystemSettings.exe", StringComparison.OrdinalIgnoreCase) ? "Einstellungen"
                        : AppWindows.DisplayName(path);
                }
            }

            if (AudioVolume.Get() is var (lvl, muted))
                _volume.Text = muted || lvl < 0.01 ? "" : lvl < 0.33 ? "" : lvl < 0.66 ? "" : "";

            if (full || _tick % 5 == 0)
            {
                var (wifi, eth) = SystemActions.Network();
                _wifi.Text = wifi || !eth ? "" : "";
                _wifi.Opacity = wifi || eth ? 1 : 0.4;
            }

            if (full || _tick % 10 == 0)
            {
                var (has, pct, charging) = SystemActions.Battery();
                _battery.Visibility = has ? Visibility.Visible : Visibility.Collapsed;
                if (has) _battery.Update(pct, charging);
            }
            _tick++;
        }
        catch (Exception ex)
        {
            Log.Error("StatusBar.Update", ex);
        }
    }
}
