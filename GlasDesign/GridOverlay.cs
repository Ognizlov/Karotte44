using System.Windows;
using System.Windows.Controls;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Shapes;
using System.Windows.Threading;
using static GlasDesign.Native;

namespace GlasDesign;

/// Zeigt beim Verschieben eines Widgets weisse Rasterlinien ueber den ganzen Bildschirm
/// und eine Vorschau, wo das Widget einrastet. Klicks gehen durch das Fenster hindurch.
internal sealed class GridOverlayWindow : Window
{
    private readonly Grid _layer = new();
    private readonly Rectangle _dim = new();
    private readonly Rectangle _lines = new();
    private readonly Border _preview;
    private readonly DispatcherTimer _autoHide = new();
    private double _grid = 40;
    private bool _hiding;

    public GridOverlayWindow()
    {
        WindowStyle = WindowStyle.None;
        AllowsTransparency = true;
        ResizeMode = ResizeMode.NoResize;
        ShowInTaskbar = false;
        ShowActivated = false;
        Topmost = true;
        IsHitTestVisible = false;
        Background = Brushes.Transparent;
        Left = SystemParameters.VirtualScreenLeft;
        Top = SystemParameters.VirtualScreenTop;
        Width = SystemParameters.VirtualScreenWidth;
        Height = SystemParameters.VirtualScreenHeight;

        _dim.Fill = Glass.Solid(Glass.K(0.14));
        _preview = new Border
        {
            BorderBrush = Glass.Solid(Glass.W(0.9)),
            BorderThickness = new Thickness(2),
            Background = Glass.Solid(Glass.W(0.12)),
            HorizontalAlignment = HorizontalAlignment.Left,
            VerticalAlignment = VerticalAlignment.Top,
            Visibility = Visibility.Collapsed,
        };
        _layer.Children.Add(_dim);
        _layer.Children.Add(_lines);
        _layer.Children.Add(_preview);
        Content = _layer;

        _autoHide.Tick += (_, _) =>
        {
            _autoHide.Stop();
            FadeOut();
        };
        SourceInitialized += (_, _) =>
        {
            var h = new WindowInteropHelper(this).Handle;
            long ex = GetWindowLongPtr(h, GWL_EXSTYLE).ToInt64();
            ex |= WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE | 0x20 /* WS_EX_TRANSPARENT: Klicks gehen durch */;
            SetWindowLongPtr(h, GWL_EXSTYLE, (IntPtr)ex);
        };
    }

    /// Rasterlinien so legen, dass sie auf Bildschirmkoordinaten liegen, die ein Vielfaches der Rastergroesse sind.
    private void BuildLines(double grid)
    {
        _grid = grid;
        double offX = Mod(-Left, grid), offY = Mod(-Top, grid);
        var line = Glass.Solid(Glass.W(0.38));
        var dot = Glass.Solid(Glass.W(0.85));
        var drawing = new DrawingGroup();
        drawing.Children.Add(new GeometryDrawing(Brushes.Transparent, null, new RectangleGeometry(new Rect(0, 0, grid, grid))));
        drawing.Children.Add(new GeometryDrawing(line, null, new RectangleGeometry(new Rect(0, 0, 1, grid))));
        drawing.Children.Add(new GeometryDrawing(line, null, new RectangleGeometry(new Rect(0, 0, grid, 1))));
        drawing.Children.Add(new GeometryDrawing(dot, null, new EllipseGeometry(new Point(0.5, 0.5), 2, 2)));
        var brush = new DrawingBrush(drawing)
        {
            TileMode = TileMode.Tile,
            Viewport = new Rect(offX, offY, grid, grid),
            ViewportUnits = BrushMappingMode.Absolute,
            Viewbox = new Rect(0, 0, grid, grid),
            ViewboxUnits = BrushMappingMode.Absolute,
            Stretch = Stretch.None,
            AlignmentX = AlignmentX.Left,
            AlignmentY = AlignmentY.Top,
        };
        brush.Freeze();
        _lines.Fill = brush;
    }

    private static double Mod(double a, double m) => ((a % m) + m) % m;

    /// Raster einblenden. Mit Widget: dessen Flaeche bleibt frei und die Einrast-Position wird angezeigt.
    public void ShowFor(GlassWindow? widget, double grid, TimeSpan? autoHide = null)
    {
        if (Math.Abs(grid - _grid) > 0.1 || _lines.Fill == null) BuildLines(grid);
        Update(widget);
        _autoHide.Stop();
        if (autoHide is TimeSpan t)
        {
            _autoHide.Interval = t;
            _autoHide.Start();
        }
        if (!IsVisible || _hiding)
        {
            _hiding = false;
            if (!IsVisible) Opacity = 0;
            Show();
            BeginAnimation(OpacityProperty, new DoubleAnimation(1, TimeSpan.FromMilliseconds(140)));
        }
    }

    /// Freie Flaeche und Einrast-Vorschau an die aktuelle Widget-Position anpassen.
    public void Update(GlassWindow? widget)
    {
        var full = new RectangleGeometry(new Rect(0, 0, Width, Height));
        if (widget == null)
        {
            _layer.Clip = null;
            _preview.Visibility = Visibility.Collapsed;
            return;
        }
        double r = widget.Radius;
        var cur = new Rect(widget.SurfaceLeft - Left, widget.SurfaceTop - Top, widget.SurfaceWidth, widget.SurfaceHeight);
        _layer.Clip = new CombinedGeometry(GeometryCombineMode.Exclude, full, new RectangleGeometry(cur, r, r));

        var (sx, sy) = WidgetManager.Snap(widget.SurfaceLeft, widget.SurfaceTop, _grid);
        _preview.Width = cur.Width;
        _preview.Height = cur.Height;
        _preview.CornerRadius = new CornerRadius(r);
        _preview.Margin = new Thickness(sx - Left, sy - Top, 0, 0);
        _preview.Visibility = Visibility.Visible;
    }

    public void FadeOut()
    {
        if (!IsVisible || _hiding) return;
        _hiding = true;
        _autoHide.Stop();
        var a = new DoubleAnimation(0, TimeSpan.FromMilliseconds(220));
        a.Completed += (_, _) =>
        {
            if (!_hiding) return;
            _hiding = false;
            Hide();
        };
        BeginAnimation(OpacityProperty, a);
    }
}
