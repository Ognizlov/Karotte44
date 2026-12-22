using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Runtime.InteropServices;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Effects;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using static GlasDesign.Native;

namespace GlasDesign;

internal static class AmbientColor
{
    /// Mittlere Farbe eines kleinen Bildschirmbereichs (sehr guenstig: winzige Aufnahme).
    public static (double r, double g, double b, int weight)? Sample(int x, int y, int w, int h)
    {
        if (w <= 0 || h <= 0) return null;
        const int tw = 8, th = 2;
        IntPtr screen = GetDC(IntPtr.Zero);
        IntPtr mem = CreateCompatibleDC(screen);
        try
        {
            var bmi = new BITMAPINFOHEADER
            {
                biSize = Marshal.SizeOf<BITMAPINFOHEADER>(),
                biWidth = tw,
                biHeight = -th,
                biPlanes = 1,
                biBitCount = 32,
            };
            IntPtr dib = CreateDIBSection(screen, ref bmi, 0, out IntPtr bits, IntPtr.Zero, 0);
            if (dib == IntPtr.Zero) return null;
            IntPtr old = SelectObject(mem, dib);
            SetStretchBltMode(mem, HALFTONE);
            SetBrushOrgEx(mem, 0, 0, IntPtr.Zero);
            StretchBlt(mem, 0, 0, tw, th, screen, x, y, w, h, SRCCOPY);
            GdiFlush();
            var px = new byte[tw * th * 4];
            Marshal.Copy(bits, px, 0, px.Length);
            SelectObject(mem, old);
            DeleteObject(dib);
            double r = 0, g = 0, b = 0;
            for (int i = 0; i < px.Length; i += 4) { b += px[i]; g += px[i + 1]; r += px[i + 2]; }
            int n = tw * th;
            return (r / n, g / n, b / n, w * h);
        }
        finally
        {
            DeleteDC(mem);
            ReleaseDC(IntPtr.Zero, screen);
        }
    }

    /// Macht aus einer gemittelten (meist matten) Farbe einen kraeftigen Schimmer-Farbton.
    public static Color Vivid(double r, double g, double b)
    {
        double max = Math.Max(r, Math.Max(g, b)) / 255, min = Math.Min(r, Math.Min(g, b)) / 255;
        double h = 0, d = max - min;
        if (d > 0.0001)
        {
            double rr = r / 255, gg = g / 255, bb = b / 255;
            if (max == rr) h = 60 * (((gg - bb) / d) % 6);
            else if (max == gg) h = 60 * ((bb - rr) / d + 2);
            else h = 60 * ((rr - gg) / d + 4);
        }
        if (h < 0) h += 360;
        double sat = max <= 0 ? 0 : d / max;
        sat = Math.Clamp(sat * 1.8 + 0.12, 0, 0.9);
        double val = Math.Clamp(Math.Max(max, 0.55) * 1.15, 0, 1);
        // HSV -> RGB
        double c = val * sat, x = c * (1 - Math.Abs(h / 60 % 2 - 1)), m = val - c;
        (double r1, double g1, double b1) = h switch
        {
            < 60 => (c, x, 0d),
            < 120 => (x, c, 0d),
            < 180 => (0d, c, x),
            < 240 => (0d, x, c),
            < 300 => (x, 0d, c),
            _ => (c, 0d, x),
        };
        return Color.FromRgb((byte)((r1 + m) * 255), (byte)((g1 + m) * 255), (byte)((b1 + m) * 255));
    }
}

/// Nimmt einen Bildschirmausschnitt verkleinert auf (Grundlage fuer die Glas-Unschaerfe).
internal sealed class ScreenGrabber : IDisposable
{
    private IntPtr _memDc;
    private IntPtr _dib;
    private IntPtr _old;
    private IntPtr _bits;
    private int _w, _h;
    private WriteableBitmap? _wb;
    private long _lastHash;

    /// true, wenn sich das Bild seit der letzten Aufnahme veraendert hat.
    public bool Changed { get; private set; }

    public WriteableBitmap? Grab(int sx, int sy, int sw, int sh, int factor)
    {
        int tw = Math.Max(1, sw / factor), th = Math.Max(1, sh / factor);
        IntPtr screen = GetDC(IntPtr.Zero);
        try
        {
            if (_memDc == IntPtr.Zero) _memDc = CreateCompatibleDC(screen);
            if (tw != _w || th != _h || _dib == IntPtr.Zero)
            {
                FreeDib();
                var bmi = new BITMAPINFOHEADER
                {
                    biSize = Marshal.SizeOf<BITMAPINFOHEADER>(),
                    biWidth = tw,
                    biHeight = -th, // von oben nach unten
                    biPlanes = 1,
                    biBitCount = 32,
                };
                _dib = CreateDIBSection(screen, ref bmi, 0, out _bits, IntPtr.Zero, 0);
                if (_dib == IntPtr.Zero) return null;
                _old = SelectObject(_memDc, _dib);
                _w = tw;
                _h = th;
                _wb = new WriteableBitmap(tw, th, 96, 96, PixelFormats.Bgr32, null);
            }
            SetStretchBltMode(_memDc, HALFTONE);
            SetBrushOrgEx(_memDc, 0, 0, IntPtr.Zero);
            StretchBlt(_memDc, 0, 0, tw, th, screen, sx, sy, sw, sh, SRCCOPY);
            GdiFlush();
        }
        finally
        {
            ReleaseDC(IntPtr.Zero, screen);
        }
        long hash = Hash();
        Changed = hash != _lastHash;
        _lastHash = hash;
        if (Changed) _wb!.WritePixels(new Int32Rect(0, 0, _w, _h), _bits, _w * _h * 4, _w * 4);
        return _wb;
    }

    private unsafe long Hash()
    {
        uint* p = (uint*)_bits;
        int n = _w * _h;
        long h = n;
        for (int i = 0; i < n; i += 7) h = h * 31 + p[i];
        return h;
    }

    private void FreeDib()
    {
        if (_dib != IntPtr.Zero)
        {
            SelectObject(_memDc, _old);
            DeleteObject(_dib);
            _dib = IntPtr.Zero;
        }
    }

    public void Dispose()
    {
        FreeDib();
        if (_memDc != IntPtr.Zero) DeleteDC(_memDc);
        _memDc = IntPtr.Zero;
    }
}

/// Gemeinsamer Zustand fuer den Glas-Hintergrund.
internal static class Backdrop
{
    /// Statt laufender Aufnahme ein einmaliges Standbild verwenden (Fallback / Testlauf).
    public static bool StaticMode;
    /// Nur fuer Testlaeufe: eigene Fenster nicht aus Aufnahmen ausnehmen (damit Screenshots sie zeigen).
    public static bool NoExclude;
    public static BitmapSource? Snapshot;
    public const int Factor = 3;

    /// Einmaliges Standbild des Hauptbildschirms (vor dem Anzeigen der eigenen Fenster).
    public static void TakeSnapshot()
    {
        try
        {
            var b = System.Windows.Forms.Screen.PrimaryScreen!.Bounds;
            using var g = new ScreenGrabber();
            var wb = g.Grab(b.Left, b.Top, b.Width, b.Height, Factor);
            if (wb != null)
            {
                var copy = new WriteableBitmap(wb);
                copy.Freeze();
                Snapshot = copy;
            }
        }
        catch (Exception ex)
        {
            Log.Error("Backdrop.Snapshot", ex);
        }
    }
}

/// Randloses Fenster mit selbst berechnetem Glas: unscharfer Hintergrund, Glanz, Lichtkante, Schatten.
internal class GlassWindow : Window
{
    public const double ShadowMargin = 16;
    private const double BlurPad = 30; // Rand gegen helle Kanten der Unschaerfe

    protected readonly Settings S;
    protected IntPtr Hwnd { get; private set; }

    private readonly Grid _root;
    private readonly Border _shadow;
    private readonly Grid _glass;
    private readonly Image _backdrop;
    private readonly Border _dim;
    private readonly Border _tint;
    private readonly Border _sheen;
    private readonly Border _glow;
    private readonly GradientStop _glowA = new(Colors.Transparent, 0);
    private readonly GradientStop _glowB = new(Colors.Transparent, 1);
    private readonly DispatcherTimer _ambientTimer = new() { Interval = TimeSpan.FromSeconds(3) };
    private readonly Border _rim;
    private readonly Border _host;
    private readonly ScreenGrabber _grabber = new();
    private readonly DispatcherTimer _timer = new(DispatcherPriority.Render);
    private double _radius = 20;
    private bool _excluded;
    private double _dimTarget = -1;
    private readonly bool _live;
    private readonly bool _snapshotOnly;
    private TimeSpan _baseInterval;
    private int _unchanged;          // so viele Aufnahmen in Folge ohne Aenderung
    private Color _ambient;          // zuletzt gesetzte Schimmer-Farbe
    private bool _hasAmbient;

    /// Mindest-Abdunklung (z. B. fuer das Kontrollzentrum).
    public double MinDim { get; set; }

    public bool NoActivate { get; set; } = true;

    /// Fenster liegt auf dem Desktop: immer hinter allen anderen Fenstern (fuer Widgets).
    public bool DesktopLevel
    {
        get => _desktopLevel;
        set
        {
            _desktopLevel = value;
            if (value) Topmost = false;
        }
    }
    private bool _desktopLevel;

    /// snapshotOnly: Hintergrund nur einmal beim Einblenden aufnehmen (z. B. Kontrollzentrum).
    public GlassWindow(Settings s, bool snapshotOnly = false)
    {
        S = s;
        _snapshotOnly = snapshotOnly;
        WindowStyle = WindowStyle.None;
        ResizeMode = ResizeMode.NoResize;
        ShowInTaskbar = false;
        Topmost = true;
        AllowsTransparency = true;
        Background = Brushes.Transparent;
        ShowActivated = false;
        UseLayoutRounding = true;
        FontFamily = Glass.Font;
        Foreground = Brushes.White;
        TextOptions.SetTextFormattingMode(this, TextFormattingMode.Ideal);

        _live = s.BlurLevel > 0 || Backdrop.StaticMode || snapshotOnly;
        _shadow = new Border
        {
            // Bei klarem Glas dient die Schattenflaeche zugleich als leichte Abdunklung
            Background = Glass.Solid(Glass.K(_live ? 0.35 : s.Glass == GlassTint.Dunkel ? 0.18 : 0.26)),
            Effect = new DropShadowEffect { BlurRadius = 26, ShadowDepth = 6, Direction = 270, Opacity = 0.38, Color = Colors.Black },
            // Schatten nur einmal berechnen, nicht bei jeder Animation im Inhalt (Equalizer, Hover …)
            CacheMode = new BitmapCache(),
        };
        _backdrop = new Image
        {
            Stretch = Stretch.Fill,
            Margin = new Thickness(-BlurPad),
            Effect = new BlurEffect
            {
                Radius = s.BlurLevel >= 2 || snapshotOnly ? 16 : 9,
                KernelType = KernelType.Gaussian,
                RenderingBias = RenderingBias.Performance,
            },
            // Unschaerfe zwischenspeichern: wird nur neu gerechnet, wenn sich das Hintergrundbild aendert
            CacheMode = new BitmapCache(),
        };
        RenderOptions.SetBitmapScalingMode(_backdrop, BitmapScalingMode.Linear);
        _dim = new Border { Background = Brushes.Black, Opacity = 0.1, IsHitTestVisible = false };
        _tint = new Border { Background = _live ? Glass.Fill(s.Glass) : Glass.ClearFill(s.Glass) };
        if (!_live)
        {
            _backdrop.Visibility = Visibility.Collapsed;
            _dim.Opacity = 0;
        }
        _sheen = new Border { Background = Glass.Sheen(1.1), IsHitTestVisible = false };
        _host = new Border();
        _glow = new Border
        {
            IsHitTestVisible = false,
            Background = new LinearGradientBrush(new GradientStopCollection { _glowA, _glowB }, new Point(0, 1), new Point(1, 0)),
        };
        _glass = new Grid { Children = { _backdrop, _dim, _tint, _glow, _sheen, _host } };
        _rim = new Border { BorderBrush = Glass.Rim(1.1), BorderThickness = new Thickness(1.3), IsHitTestVisible = false };
        _root = new Grid { Margin = new Thickness(ShadowMargin), Children = { _shadow, _glass, _rim } };
        base.Content = _root;

        _glass.SizeChanged += (_, _) => UpdateShape();
        _baseInterval = TimeSpan.FromMilliseconds(s.EcoMode ? 700 : s.BlurLevel >= 2 ? 150 : 250);
        _timer.Interval = _baseInterval;
        if (s.EcoMode) _ambientTimer.Interval = TimeSpan.FromSeconds(8);
        _timer.Tick += (_, _) => TimedBackdrop();
        IsVisibleChanged += (_, _) =>
        {
            if (!_live) return;
            if (IsVisible)
            {
                // erst nach dem Layout aufnehmen, damit Position und Groesse stimmen
                Dispatcher.BeginInvoke(UpdateBackdrop, DispatcherPriority.Loaded);
                _unchanged = 0;
                _timer.Interval = _baseInterval;
                if (!_snapshotOnly) _timer.Start();
            }
            else _timer.Stop();
        };
        _ambientTimer.Tick += (_, _) => UpdateAmbient();
        IsVisibleChanged += (_, _) =>
        {
            if (IsVisible && S.ColorShimmer)
            {
                Dispatcher.BeginInvoke(UpdateAmbient, DispatcherPriority.Loaded);
                _ambientTimer.Start();
            }
            else _ambientTimer.Stop();
        };
        // verschoben (z. B. Widget ziehen) -> sofort wieder im normalen Takt aufnehmen
        LocationChanged += (_, _) =>
        {
            if (_unchanged == 0 || !_timer.IsEnabled) return;
            _unchanged = 0;
            _timer.Interval = _baseInterval;
        };
        Closed += (_, _) => { _timer.Stop(); _ambientTimer.Stop(); _grabber.Dispose(); };
    }

    /// Inhalt auf der Glasflaeche.
    public UIElement? GlassContent
    {
        get => _host.Child;
        set => _host.Child = value;
    }

    /// Element fuer Ein-/Ausblend-Animationen.
    protected FrameworkElement AnimationRoot => _root;

    public double Radius
    {
        get => _radius;
        set { _radius = value; UpdateShape(); }
    }

    public void SetSurfaceSize(double w, double h)
    {
        Width = w + ShadowMargin * 2;
        Height = h + ShadowMargin * 2;
    }

    public void SetSurfacePosition(double left, double top)
    {
        Left = left - ShadowMargin;
        Top = top - ShadowMargin;
    }

    /// Ganz nach oben legen (auch ueber fremde "immer im Vordergrund"-Fenster), ohne den Fokus zu nehmen.
    public void Raise()
    {
        if (Hwnd != IntPtr.Zero)
            SetWindowPos(Hwnd, new IntPtr(-1) /* HWND_TOPMOST */, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE);
    }

    public double SurfaceLeft => Left + ShadowMargin;
    public double SurfaceTop => Top + ShadowMargin;
    public double SurfaceWidth => Width - ShadowMargin * 2;
    public double SurfaceHeight => Height - ShadowMargin * 2;

    private void UpdateShape()
    {
        var cr = new CornerRadius(_radius);
        _shadow.CornerRadius = cr;
        _tint.CornerRadius = cr;
        _dim.CornerRadius = cr;
        _glow.CornerRadius = cr;
        _sheen.CornerRadius = cr;
        _rim.CornerRadius = cr;
        if (_glass.ActualWidth > 0)
            _glass.Clip = new RectangleGeometry(new Rect(0, 0, _glass.ActualWidth, _glass.ActualHeight), _radius, _radius);
    }

    protected override void OnSourceInitialized(EventArgs e)
    {
        base.OnSourceInitialized(e);
        Hwnd = new WindowInteropHelper(this).Handle;
        long ex = GetWindowLongPtr(Hwnd, GWL_EXSTYLE).ToInt64();
        ex |= WS_EX_TOOLWINDOW;
        if (NoActivate) ex |= WS_EX_NOACTIVATE;
        SetWindowLongPtr(Hwnd, GWL_EXSTYLE, (IntPtr)ex);

        if (_desktopLevel)
        {
            HwndSource.FromHwnd(Hwnd)?.AddHook(DesktopHook);
            SetWindowPos(Hwnd, HWND_BOTTOM, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE);
        }

        if (!_live)
        {
            if (MinDim > 0) _dim.Opacity = MinDim * 0.7;
            return;
        }

        // Eigenes Fenster aus der Bildschirmaufnahme ausnehmen, damit wir sehen, was dahinter liegt
        if (!Backdrop.StaticMode && !Backdrop.NoExclude)
        {
            _excluded = SetWindowDisplayAffinity(Hwnd, WDA_EXCLUDEFROMCAPTURE);
            if (!_excluded)
            {
                Log.Write("Bildschirmaufnahme-Ausschluss nicht verfuegbar -> Standbild-Modus");
                Backdrop.StaticMode = true;
                if (Backdrop.Snapshot == null) Backdrop.TakeSnapshot();
            }
        }
    }

    /// Farbiger Schimmer: nimmt die Farbe rund um das Fenster auf (nur schmale Streifen ausserhalb).
    private void UpdateAmbient()
    {
        try
        {
            if (!IsVisible || Hwnd == IntPtr.Zero || !GetWindowRect(Hwnd, out var r)) return;
            if (_desktopLevel && Occlusion.IsHidden(Hwnd, (ShadowMargin + _radius) * Scale)) return; // verdeckt: sieht keiner
            var scr = System.Windows.Forms.Screen.FromHandle(Hwnd).Bounds;
            const int gap = 6, band = 12;
            var rects = new (int x, int y, int w, int h)[]
            {
                (r.Left, r.Top - gap - band, r.Width, band),
                (r.Left, r.Bottom + gap, r.Width, band),
                (r.Left - gap - band, r.Top, band, r.Height),
                (r.Right + gap, r.Top, band, r.Height),
            };
            double sr = 0, sg = 0, sb = 0, sw = 0;
            foreach (var (x, y, w, h) in rects)
            {
                int x1 = Math.Max(x, scr.Left), y1 = Math.Max(y, scr.Top);
                int x2 = Math.Min(x + w, scr.Right), y2 = Math.Min(y + h, scr.Bottom);
                if (x2 - x1 < 4 || y2 - y1 < 4) continue;
                if (AmbientColor.Sample(x1, y1, x2 - x1, y2 - y1) is var (cr, cg, cb, wt))
                {
                    sr += cr * wt; sg += cg * wt; sb += cb * wt; sw += wt;
                }
            }
            if (sw <= 0) return;
            var c = AmbientColor.Vivid(sr / sw, sg / sw, sb / sw);
            // Gleiche Farbe wie zuletzt -> keine Animation starten. (Vorher lief alle 3 s eine 1,2-s-Farbanimation,
            // auch ohne sichtbaren Unterschied – und jedes Bild davon zeichnet das ganze Fenster neu.)
            if (_hasAmbient && Math.Abs(c.R - _ambient.R) + Math.Abs(c.G - _ambient.G) + Math.Abs(c.B - _ambient.B) < 6) return;
            _ambient = c;
            _hasAmbient = true;
            AnimateColor(_glowA, Color.FromArgb(120, c.R, c.G, c.B));
            AnimateColor(_glowB, Color.FromArgb(36, c.R, c.G, c.B));
        }
        catch (Exception ex)
        {
            Log.Error("Schimmer", ex);
            _ambientTimer.Stop();
        }
    }

    private static void AnimateColor(GradientStop stop, Color to)
    {
        var a = new ColorAnimation(to, TimeSpan.FromMilliseconds(1200))
        {
            EasingFunction = new SineEase { EasingMode = EasingMode.EaseInOut },
        };
        stop.BeginAnimation(GradientStop.ColorProperty, a);
    }

    /// Haelt Desktop-Fenster ganz unten in der Z-Reihenfolge.
    private static IntPtr DesktopHook(IntPtr hwnd, int msg, IntPtr wParam, IntPtr lParam, ref bool handled)
    {
        if (msg == WM_WINDOWPOSCHANGING)
        {
            var wp = Marshal.PtrToStructure<WINDOWPOS>(lParam);
            wp.hwndInsertAfter = HWND_BOTTOM;
            wp.flags &= ~SWP_NOZORDER;
            Marshal.StructureToPtr(wp, lParam, false);
        }
        return IntPtr.Zero;
    }

    /// Regelmaessige Aufnahme, aber sparsam: Desktop-Widgets, die gerade komplett verdeckt sind, brauchen keine
    /// (hinter ihnen liegt nur das Hintergrundbild); und solange sich hinter dem Glas nichts aendert,
    /// wird seltener nachgesehen. Sobald sich etwas aendert, geht es sofort wieder im normalen Takt weiter.
    private void TimedBackdrop()
    {
        if (_desktopLevel && Hwnd != IntPtr.Zero && Occlusion.IsHidden(Hwnd, (ShadowMargin + _radius) * Scale))
        {
            _timer.Interval = TimeSpan.FromMilliseconds(Math.Max(1000, _baseInterval.TotalMilliseconds * 2));
            _unchanged = 0;
            return;
        }
        UpdateBackdrop();
        if (Backdrop.StaticMode || !_timer.IsEnabled) return;
        if (_grabber.Changed) _unchanged = 0;
        else _unchanged++;
        // Desktop-Widgets: hinter ihnen liegt nur das Hintergrundbild -> bis 8x seltener;
        // Dock & Co.: hoechstens doppelt so lange warten, damit Bewegungen dahinter flott nachgezogen werden
        int maxFactor = _desktopLevel ? 8 : 2;
        int factor = _unchanged < 3 ? 1 : Math.Min(maxFactor, 1 << Math.Min(4, (_unchanged - 2) / 2 + 1));
        var want = TimeSpan.FromMilliseconds(_baseInterval.TotalMilliseconds * factor);
        if (want != _timer.Interval) _timer.Interval = want;
    }

    private void UpdateBackdrop()
    {
        try
        {
            if (!IsVisible || _glass.ActualWidth <= 0 || PresentationSource.FromVisual(_glass) == null) return;
            var dpi = VisualTreeHelper.GetDpi(this);
            var tl = _glass.PointToScreen(new Point(-BlurPad, -BlurPad));
            int w = (int)Math.Round((_glass.ActualWidth + BlurPad * 2) * dpi.DpiScaleX);
            int h = (int)Math.Round((_glass.ActualHeight + BlurPad * 2) * dpi.DpiScaleY);

            if (Backdrop.StaticMode)
            {
                if (Backdrop.Snapshot is not BitmapSource snap) return;
                var b = System.Windows.Forms.Screen.PrimaryScreen!.Bounds;
                int f = Backdrop.Factor;
                int x = Math.Clamp(((int)tl.X - b.Left) / f, 0, snap.PixelWidth - 1);
                int y = Math.Clamp(((int)tl.Y - b.Top) / f, 0, snap.PixelHeight - 1);
                int cw = Math.Clamp(w / f, 1, snap.PixelWidth - x);
                int ch = Math.Clamp(h / f, 1, snap.PixelHeight - y);
                var crop = new CroppedBitmap(snap, new Int32Rect(x, y, cw, ch));
                _backdrop.Source = crop;
                AdaptDim(crop);
                _timer.Stop(); // Standbild muss nicht laufend erneuert werden
                return;
            }

            var wb = _grabber.Grab((int)tl.X, (int)tl.Y, w, h, Backdrop.Factor);
            if (wb != null)
            {
                if (!ReferenceEquals(_backdrop.Source, wb)) _backdrop.Source = wb;
                if (_grabber.Changed) AdaptDim(wb);
            }
        }
        catch (Exception ex)
        {
            Log.Error("GlassWindow.Backdrop", ex);
            _timer.Stop();
        }
    }

    /// Heller Hintergrund -> Glas etwas abdunkeln, damit weisse Schrift lesbar bleibt.
    private void AdaptDim(BitmapSource bmp)
    {
        int w = bmp.PixelWidth, h = bmp.PixelHeight;
        if (w < 1 || h < 1) return;
        var px = new byte[w * h * 4];
        var src = bmp.Format == PixelFormats.Bgr32 || bmp.Format == PixelFormats.Bgra32 ? bmp : new FormatConvertedBitmap(bmp, PixelFormats.Bgr32, null, 0);
        src.CopyPixels(px, w * 4, 0);
        double sum = 0;
        int n = 0;
        for (int i = 0; i < px.Length; i += 4 * 3)
        {
            sum += 0.114 * px[i] + 0.587 * px[i + 1] + 0.299 * px[i + 2];
            n++;
        }
        double lum = n > 0 ? sum / n / 255.0 : 0.5;
        double target = Math.Max(MinDim, Math.Clamp((lum - 0.35) * 0.75, 0.05, 0.42));
        if (Math.Abs(target - _dimTarget) < 0.02) return;
        _dimTarget = target;
        Glass.Animate(_dim, OpacityProperty, target, 400);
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

    /// Fuellung fuer klares Glas ohne Unschaerfe (etwas mehr Milchigkeit).
    public static Brush ClearFill(GlassTint t) => Frozen(t switch
    {
        GlassTint.Dunkel => new LinearGradientBrush(K(0.28), K(0.40), 90),
        GlassTint.Hell => new LinearGradientBrush(W(0.36), W(0.22), 90),
        _ => new LinearGradientBrush(W(0.20), W(0.08), 90),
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

    /// Hover-Bewegung fuer App-Symbole: leicht vergroessern und ein Stueck nach rechts schieben.
    public static (ScaleTransform scale, TranslateTransform move) HoverMotion(UIElement target, Point origin)
    {
        var st = new ScaleTransform(1, 1);
        var tt = new TranslateTransform();
        target.RenderTransform = new TransformGroup { Children = { st, tt } };
        target.RenderTransformOrigin = origin;
        return (st, tt);
    }

    public static void Hover(ScaleTransform st, TranslateTransform tt, bool on, double scale = 1.12, double dx = 4)
    {
        double s = on ? scale : 1, x = on ? dx : 0;
        var ease = on ? (IEasingFunction)new BackEase { Amplitude = 0.35, EasingMode = EasingMode.EaseOut }
                      : new CubicEase { EasingMode = EasingMode.EaseOut };
        foreach (var (t, p, v) in new (IAnimatable, DependencyProperty, double)[]
                 {
                     (st, ScaleTransform.ScaleXProperty, s),
                     (st, ScaleTransform.ScaleYProperty, s),
                     (tt, TranslateTransform.XProperty, x),
                 })
        {
            t.BeginAnimation(p, new DoubleAnimation(v, TimeSpan.FromMilliseconds(on ? 260 : 200)) { EasingFunction = ease });
        }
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
            _circle.Background = value ? Glass.Solid(Glass.Blue) : Glass.Solid(Glass.K(0.22));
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
        Background = Glass.Solid(Glass.K(0.2));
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
