using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Effects;
using static GlasDesign.Native;

namespace GlasDesign;

/// Randloses Fenster mit echter Hintergrund-Unschaerfe und abgerundeter Form.
internal class GlassWindow : Window
{
    protected readonly Settings S;
    protected IntPtr Hwnd { get; private set; }

    public double Radius { get; set; } = 20;
    public bool NoActivate { get; set; } = true;

    public GlassWindow(Settings s)
    {
        S = s;
        WindowStyle = WindowStyle.None;
        ResizeMode = ResizeMode.NoResize;
        ShowInTaskbar = false;
        Topmost = true;
        AllowsTransparency = false;
        Background = Brushes.Transparent;
        ShowActivated = false;
        UseLayoutRounding = true;
        SnapsToDevicePixels = true;
        FontFamily = Glass.Font;
        Foreground = Brushes.White;
        TextOptions.SetTextFormattingMode(this, TextFormattingMode.Display);
    }

    protected override void OnSourceInitialized(EventArgs e)
    {
        base.OnSourceInitialized(e);
        Hwnd = new WindowInteropHelper(this).Handle;
        if (HwndSource.FromHwnd(Hwnd) is { CompositionTarget: { } ct })
            ct.BackgroundColor = Colors.Transparent;

        long ex = GetWindowLongPtr(Hwnd, GWL_EXSTYLE).ToInt64();
        ex |= WS_EX_TOOLWINDOW;
        if (NoActivate) ex |= WS_EX_NOACTIVATE;
        SetWindowLongPtr(Hwnd, GWL_EXSTYLE, (IntPtr)ex);

        SetDwmInt(Hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, DWMWCP_DONOTROUND);
        SetDwmUInt(Hwnd, DWMWA_BORDER_COLOR, DWMWA_COLOR_NONE);
        ExtendFrame(Hwnd, true);
        ApplyBlur();
        ApplyRegion();
    }

    public void ApplyBlur()
    {
        if (Hwnd == IntPtr.Zero) return;
        uint tint = S.Glass switch
        {
            GlassTint.Hell => 0x50FFFFFFu,
            GlassTint.Dunkel => 0x700F0B0Bu,
            _ => 0x14FFFFFFu,
        };
        SetAccent(Hwnd, S.StrongBlur ? AccentState.AcrylicBlurBehind : AccentState.BlurBehind, tint);
    }

    protected override void OnRenderSizeChanged(SizeChangedInfo info)
    {
        base.OnRenderSizeChanged(info);
        ApplyRegion();
    }

    protected override void OnDpiChanged(DpiScale oldDpi, DpiScale newDpi)
    {
        base.OnDpiChanged(oldDpi, newDpi);
        ApplyRegion();
    }

    protected void ApplyRegion()
    {
        if (Hwnd == IntPtr.Zero || ActualWidth <= 0) return;
        var dpi = VisualTreeHelper.GetDpi(this);
        int w = (int)Math.Round(ActualWidth * dpi.DpiScaleX);
        int h = (int)Math.Round(ActualHeight * dpi.DpiScaleY);
        int d = (int)Math.Round(Radius * 2 * dpi.DpiScaleX);
        var rgn = CreateRoundRectRgn(0, 0, w + 1, h + 1, d, d);
        SetWindowRgn(Hwnd, rgn, true); // Windows uebernimmt die Region
    }

    public double Scale => VisualTreeHelper.GetDpi(this).DpiScaleY;
}

/// Farben, Pinsel und kleine Bausteine fuer den Glas-Look.
internal static class Glass
{
    public static readonly FontFamily Font = new("Segoe UI Variable Display, Segoe UI");
    public static readonly FontFamily Icons = new("Segoe Fluent Icons, Segoe MDL2 Assets");
    public static readonly Color Blue = Color.FromRgb(10, 132, 255);

    public static Color W(double a) => Color.FromArgb((byte)Math.Round(a * 255), 255, 255, 255);
    public static Color K(double a) => Color.FromArgb((byte)Math.Round(a * 255), 0, 0, 0);

    public static Brush Frozen(Brush b)
    {
        b.Freeze();
        return b;
    }

    public static Brush Solid(Color c) => Frozen(new SolidColorBrush(c));

    /// Grundflaeche einer Glasflaeche (je nach Toenung).
    public static Brush Fill(GlassTint t, double strength = 1) => Frozen(t switch
    {
        GlassTint.Dunkel => new LinearGradientBrush(K(0.18 * strength), K(0.30 * strength), 90),
        GlassTint.Hell => new LinearGradientBrush(W(0.26 * strength), W(0.12 * strength), 90),
        _ => new LinearGradientBrush(W(0.12 * strength), W(0.04 * strength), 90),
    });

    /// Lichtkante: hell oben links, dunkler in der Mitte, Reflex unten rechts.
    public static Brush Rim(double strength = 1) => Frozen(new LinearGradientBrush(
        new GradientStopCollection
        {
            new(W(0.85 * strength), 0.0),
            new(W(0.28 * strength), 0.25),
            new(W(0.08 * strength), 0.55),
            new(W(0.18 * strength), 0.8),
            new(W(0.55 * strength), 1.0),
        }, new Point(0, 0), new Point(1, 1)));

    /// Glanz im oberen Bereich.
    public static Brush Sheen(double strength = 1) => Frozen(new LinearGradientBrush(
        new GradientStopCollection
        {
            new(W(0.22 * strength), 0.0),
            new(W(0.06 * strength), 0.35),
            new(W(0.0), 0.6),
        }, new Point(0.5, 0), new Point(0.5, 1)));

    /// Eine komplette Glasflaeche: Grundflaeche + Glanz + Lichtkante + Inhalt.
    public static Grid Surface(double radius, GlassTint tint, UIElement? child = null, double strength = 1, Thickness? padding = null)
    {
        var g = new Grid();
        g.Children.Add(new Border
        {
            CornerRadius = new CornerRadius(radius),
            Background = Fill(tint, strength),
        });
        g.Children.Add(new Border
        {
            CornerRadius = new CornerRadius(radius),
            Background = Sheen(strength),
            IsHitTestVisible = false,
        });
        g.Children.Add(new Border
        {
            CornerRadius = new CornerRadius(radius),
            BorderBrush = Rim(strength),
            BorderThickness = new Thickness(1.2),
            IsHitTestVisible = false,
        });
        if (child != null)
        {
            if (child is FrameworkElement fe && padding is Thickness p) fe.Margin = p;
            g.Children.Add(child);
        }
        return g;
    }

    public static readonly Effect TextShadow = CreateShadow();

    private static Effect CreateShadow()
    {
        var e = new DropShadowEffect { BlurRadius = 6, ShadowDepth = 0, Opacity = 0.45, Color = Colors.Black };
        e.Freeze();
        return e;
    }

    public static TextBlock Text(string s, double size, FontWeight? weight = null, double opacity = 1) => new()
    {
        Text = s,
        FontSize = size,
        FontFamily = Font,
        FontWeight = weight ?? FontWeights.Normal,
        Foreground = Solid(W(opacity)),
        Effect = TextShadow,
        VerticalAlignment = VerticalAlignment.Center,
        TextTrimming = TextTrimming.CharacterEllipsis,
    };

    public static TextBlock Glyph(string glyph, double size, double opacity = 1) => new()
    {
        Text = glyph,
        FontFamily = Icons,
        FontSize = size,
        Foreground = Solid(W(opacity)),
        VerticalAlignment = VerticalAlignment.Center,
        HorizontalAlignment = HorizontalAlignment.Center,
        Effect = TextShadow,
    };

    /// Weiche Animation fuer Hover/Klick.
    public static void Animate(IAnimatable target, DependencyProperty prop, double to, double ms = 160)
    {
        var a = new DoubleAnimation(to, TimeSpan.FromMilliseconds(ms))
        {
            EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut },
        };
        target.BeginAnimation(prop, a);
    }

    /// Macht ein Element klickbar mit kleinem "Eindrueck"-Effekt.
    public static T Clickable<T>(T el, Action onClick, Action? onRightClick = null) where T : FrameworkElement
    {
        var st = new ScaleTransform(1, 1);
        el.RenderTransform = st;
        el.RenderTransformOrigin = new Point(0.5, 0.5);
        el.Cursor = Cursors.Hand;
        if (el is Panel p && p.Background == null) p.Background = Brushes.Transparent;
        if (el is Border b && b.Background == null) b.Background = Brushes.Transparent;
        el.MouseLeftButtonDown += (_, e) =>
        {
            Animate(st, ScaleTransform.ScaleXProperty, 0.92, 90);
            Animate(st, ScaleTransform.ScaleYProperty, 0.92, 90);
            el.CaptureMouse();
            e.Handled = true;
        };
        el.MouseLeftButtonUp += (_, e) =>
        {
            Animate(st, ScaleTransform.ScaleXProperty, 1, 200);
            Animate(st, ScaleTransform.ScaleYProperty, 1, 200);
            bool inside = el.IsMouseCaptured && new Rect(el.RenderSize).Contains(e.GetPosition(el));
            el.ReleaseMouseCapture();
            if (inside) onClick();
            e.Handled = true;
        };
        if (onRightClick != null)
            el.MouseRightButtonUp += (_, e) => { onRightClick(); e.Handled = true; };
        return el;
    }

    /// Windows-11-Logo aus vier Quadraten.
    public static UIElement WindowsLogo(double size, double opacity = 0.95)
    {
        var g = new UniformGrid2(size);
        for (int i = 0; i < 4; i++)
            g.Children.Add(new Border
            {
                Background = Solid(W(opacity)),
                CornerRadius = new CornerRadius(size * 0.08),
                Margin = new Thickness(size * 0.04),
                Effect = TextShadow,
            });
        return g;
    }

    private sealed class UniformGrid2 : System.Windows.Controls.Primitives.UniformGrid
    {
        public UniformGrid2(double size)
        {
            Rows = 2;
            Columns = 2;
            Width = size;
            Height = size;
        }
    }

    public static ContextMenu Menu(params (string text, Action action)[] items)
    {
        var m = new ContextMenu();
        foreach (var (text, action) in items)
        {
            if (text == "-")
            {
                m.Items.Add(new Separator());
                continue;
            }
            var mi = new MenuItem { Header = text };
            mi.Click += (_, _) => action();
            m.Items.Add(mi);
        }
        return m;
    }
}

/// Runder Schalter wie im iOS-Kontrollzentrum.
internal sealed class RoundToggle : Grid
{
    private readonly Border _circle;
    private readonly TextBlock _glyph;
    private bool _on;

    public RoundToggle(string glyph, string label, double size, Action onClick)
    {
        RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
        RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
        _glyph = Glass.Glyph(glyph, size * 0.4);
        _circle = new Border
        {
            Width = size,
            Height = size,
            CornerRadius = new CornerRadius(size / 2),
            Child = _glyph,
            BorderThickness = new Thickness(1),
            BorderBrush = Glass.Rim(0.6),
        };
        Glass.Clickable(_circle, onClick);
        Children.Add(_circle);
        var t = Glass.Text(label, 10.5, FontWeights.Medium, 0.9);
        t.HorizontalAlignment = HorizontalAlignment.Center;
        t.Margin = new Thickness(0, 4, 0, 0);
        SetRow(t, 1);
        Children.Add(t);
        On = false;
    }

    public bool On
    {
        get => _on;
        set
        {
            _on = value;
            _circle.Background = value ? Glass.Solid(Glass.Blue) : Glass.Solid(Glass.W(0.16));
        }
    }

    public bool Available
    {
        set => Opacity = value ? 1 : 0.35;
    }
}

/// Grosser senkrechter Regler wie im iOS-Kontrollzentrum.
internal sealed class VerticalSlider : Border
{
    private readonly System.Windows.Shapes.Rectangle _fill;
    private readonly TextBlock _glyph;
    private readonly Action<double> _changed;
    private double _value;

    public VerticalSlider(string glyph, double width, double height, Action<double> changed)
    {
        _changed = changed;
        Width = width;
        Height = height;
        CornerRadius = new CornerRadius(width * 0.32);
        Background = Glass.Solid(Glass.W(0.14));
        BorderBrush = Glass.Rim(0.7);
        BorderThickness = new Thickness(1.2);
        ClipToBounds = true;
        Cursor = Cursors.Hand;

        var g = new Grid();
        _fill = new System.Windows.Shapes.Rectangle
        {
            Fill = Glass.Solid(Glass.W(0.92)),
            VerticalAlignment = VerticalAlignment.Bottom,
        };
        g.Children.Add(_fill);
        _glyph = Glass.Glyph(glyph, 20);
        _glyph.VerticalAlignment = VerticalAlignment.Bottom;
        _glyph.Margin = new Thickness(0, 0, 0, 14);
        _glyph.Effect = null;
        g.Children.Add(_glyph);
        // Abgerundete Fuellung: Inhalt auf die Form beschneiden
        g.Clip = new RectangleGeometry(new Rect(0, 0, width - 2.4, height - 2.4), width * 0.3, width * 0.3);
        Child = g;

        MouseLeftButtonDown += (_, e) => { CaptureMouse(); FromMouse(e); e.Handled = true; };
        MouseMove += (_, e) => { if (IsMouseCaptured) FromMouse(e); };
        MouseLeftButtonUp += (_, e) => { ReleaseMouseCapture(); e.Handled = true; };
        MouseWheel += (_, e) => { SetValue(_value + Math.Sign(e.Delta) * 0.05, true); e.Handled = true; };
    }

    private void FromMouse(MouseEventArgs e)
    {
        double y = e.GetPosition(this).Y;
        SetValue(1 - y / ActualHeight, true);
    }

    public string GlyphText
    {
        set => _glyph.Text = value;
    }

    public double Value => _value;

    public void SetValue(double v, bool notify = false)
    {
        _value = Math.Clamp(v, 0, 1);
        double h = Height - 2.4;
        _fill.Height = Math.Max(0, h * _value);
        // Symbol dunkel, wenn es von der weissen Fuellung bedeckt ist
        _glyph.Foreground = _fill.Height > 34 ? Glass.Solid(Color.FromArgb(200, 40, 40, 48)) : Glass.Solid(Glass.W(0.95));
        if (notify) _changed(_value);
    }
}

/// Akku-Symbol im iOS-Stil.
internal sealed class BatteryIcon : StackPanel
{
    private readonly Border _fill;
    private readonly TextBlock _text;

    public BatteryIcon()
    {
        Orientation = Orientation.Horizontal;
        VerticalAlignment = VerticalAlignment.Center;
        _text = Glass.Text("", 12.5, FontWeights.SemiBold);
        _text.Margin = new Thickness(0, 0, 5, 0);
        Children.Add(_text);
        var body = new Border
        {
            Width = 25,
            Height = 12,
            CornerRadius = new CornerRadius(3.5),
            BorderBrush = Glass.Solid(Glass.W(0.55)),
            BorderThickness = new Thickness(1),
            Padding = new Thickness(1.5),
            VerticalAlignment = VerticalAlignment.Center,
            Effect = Glass.TextShadow,
        };
        _fill = new Border { CornerRadius = new CornerRadius(2), HorizontalAlignment = HorizontalAlignment.Left };
        body.Child = _fill;
        Children.Add(body);
        Children.Add(new Border
        {
            Width = 2,
            Height = 4.5,
            Margin = new Thickness(1, 0, 0, 0),
            CornerRadius = new CornerRadius(0, 1.5, 1.5, 0),
            Background = Glass.Solid(Glass.W(0.55)),
            VerticalAlignment = VerticalAlignment.Center,
        });
    }

    public void Update(int percent, bool charging)
    {
        _text.Text = $"{percent} %";
        _fill.Width = Math.Max(1.5, 20 * percent / 100.0);
        _fill.Background = charging
            ? Glass.Solid(Color.FromRgb(52, 199, 89))
            : percent <= 20 ? Glass.Solid(Color.FromRgb(255, 69, 58)) : Glass.Solid(Glass.W(0.95));
    }
}
