using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using static GlasDesign.Native;

namespace GlasDesign;

/// Hightech-Kugel aus vielen leuchtenden Punkten. Atmet leise vor sich hin,
/// zittert beim Zuhoeren mit der Stimme, wirbelt beim Nachdenken und pulsiert beim Sprechen.
/// Sparsam gezeichnet: alles landet ueber einen eigenen kleinen Pixel-Renderer in EINEM Bild
/// (additives Licht wie bei echten Leuchtpunkten) – keine hunderte WPF-Ellipsen und Farbverlaeufe pro Bild,
/// keine Speicher-Allokationen pro Bild.
internal sealed class AuraSphere : Image
{
    private const int N = 320;
    private readonly double[] _px = new double[N], _py = new double[N], _pz = new double[N];
    private double _t, _rotY, _rotX = 0.35, _amp, _energy, _hue;   // _hue: 0 = cyan (Zuhoeren), 1 = violett, 2 = pink (Sprechen)
    private readonly double[] _ripples = { 0, 0.33, 0.66 };

    private WriteableBitmap? _wb;
    private int _w, _h;
    private double _scale = 1;
    private float[] _r = Array.Empty<float>(), _g = Array.Empty<float>(), _b = Array.Empty<float>();
    private int[] _out = Array.Empty<int>();

    public double Level;             // Lautstaerke 0..1 (Mikrofon oder Ausgabe)
    public AssistantHub.Mode Mode;

    public AuraSphere()
    {
        // Punkte gleichmaessig auf der Kugel verteilen (Fibonacci-Spirale)
        double g = Math.PI * (3 - Math.Sqrt(5));
        for (int i = 0; i < N; i++)
        {
            double y = 1 - (i + 0.5) * 2.0 / N;
            double r = Math.Sqrt(1 - y * y);
            _px[i] = Math.Cos(g * i) * r;
            _py[i] = y;
            _pz[i] = Math.Sin(g * i) * r;
        }
        IsHitTestVisible = false;
        Stretch = Stretch.Fill;
        RenderOptions.SetBitmapScalingMode(this, BitmapScalingMode.Linear);
        Loaded += (_, _) => EnsureBuffer();
    }

    private void EnsureBuffer()
    {
        double dpi = 1;
        try { dpi = VisualTreeHelper.GetDpi(this).DpiScaleX; } catch { }
        double scale = Math.Clamp(dpi, 1, 1.5);   // hoeher bringt optisch kaum etwas, kostet aber
        double wd = double.IsNaN(Width) ? ActualWidth : Width, hd = double.IsNaN(Height) ? ActualHeight : Height;
        int w = Math.Max(16, (int)Math.Round(wd * scale)), h = Math.Max(16, (int)Math.Round(hd * scale));
        if (_wb != null && w == _w && h == _h) return;
        _w = w; _h = h; _scale = scale;
        _r = new float[w * h]; _g = new float[w * h]; _b = new float[w * h];
        _out = new int[w * h];
        _wb = new WriteableBitmap(w, h, 96 * scale, 96 * scale, PixelFormats.Pbgra32, null);
        Source = _wb;
    }

    /// Ein Animationsschritt (dt in Sekunden).
    public void Step(double dt)
    {
        _t += dt;
        double targetAmp, spin, targetHue, targetEnergy;
        switch (Mode)
        {
            case AssistantHub.Mode.Listening:
                targetAmp = 0.03 + Level * 0.24; spin = 0.6; targetHue = 0; targetEnergy = 0.75; break;
            case AssistantHub.Mode.Thinking:
                targetAmp = 0.07; spin = 2.4; targetHue = 1; targetEnergy = 0.9; break;
            case AssistantHub.Mode.Speaking:
                targetAmp = 0.04 + Level * 0.22; spin = 0.9; targetHue = 2; targetEnergy = 1; break;
            default:
                targetAmp = 0.025 + 0.015 * Math.Sin(_t * 1.3); spin = 0.22; targetHue = 1; targetEnergy = 0.35; break;
        }
        _amp += (targetAmp - _amp) * Math.Min(1, dt * 14);
        _hue += (targetHue - _hue) * Math.Min(1, dt * 4);
        _energy += (targetEnergy - _energy) * Math.Min(1, dt * 3);
        _rotY += dt * spin;
        _rotX = 0.35 + 0.12 * Math.Sin(_t * 0.4);
        for (int i = 0; i < _ripples.Length; i++)
        {
            _ripples[i] += dt * (0.5 + _energy * 0.7);
            if (_ripples[i] > 1) _ripples[i] -= 1;
        }
        if (_wb == null) EnsureBuffer();
        if (_wb == null) return;
        Render();
        _wb.WritePixels(new Int32Rect(0, 0, _w, _h), _out, _w * 4, 0);
    }

    private void Render()
    {
        Array.Clear(_r); Array.Clear(_g); Array.Clear(_b);
        double cx = _w / 2.0, cy = _h / 2.0, R = Math.Min(_w, _h) * 0.36, sc = _scale;
        var col = Lerp3(_hue);
        float cr = col.R / 255f, cg = col.G / 255f, cb = col.B / 255f;

        // Kern-Leuchten (weicher Hof in der Mitte)
        Glow(cx, cy, R * 1.25, cr, cg, cb, (float)((40 + 70 * _energy) / 255.0));

        // Ringwellen (flache Ellipsen)
        foreach (var rp in _ripples)
        {
            double rx = R * (1.05 + rp * 0.55);
            float a = (float)(0.36 * (1 - rp) * _energy);
            if (a > 0.01) Ellipse(cx, cy, rx, rx * 0.36, 0, cr, cg, cb, a, 0, sc);
        }
        // Orbit-Ringe (gestrichelt)
        Ellipse(cx, cy, R * 1.32, R * 0.42, _rotY * 18 * Math.PI / 180, 0.63f, 0.78f, 1f, 0.3f, 8 * sc, sc);
        Ellipse(cx, cy, R * 1.18, R * 0.30, (-_rotY * 11 + 60) * Math.PI / 180, 0.63f, 0.78f, 1f, 0.3f, 8 * sc, sc);

        double cyR = Math.Cos(_rotY), syR = Math.Sin(_rotY), cxR = Math.Cos(_rotX), sxR = Math.Sin(_rotX);
        bool thinking = Mode == AssistantHub.Mode.Thinking;
        for (int i = 0; i < N; i++)
        {
            double x = _px[i], y = _py[i], z = _pz[i];
            // Wellen laufen als Baender ueber die Kugel (wie Schallwellen)
            double wave = Math.Sin(_t * 4.2 - y * 6.5) * 0.65 + Math.Sin(_t * 2.6 + x * 3.2 + z * 2.1) * 0.35;
            double k = 1 + _amp * wave;
            if (thinking) k += 0.05 * Math.Sin(_t * 9 + y * 10);
            x *= k; y *= k; z *= k;
            double x1 = x * cyR - z * syR, z1 = x * syR + z * cyR;
            double y1 = y * cxR - z1 * sxR, z2 = y * sxR + z1 * cxR;
            double persp = 1.0 / (1.6 - z2 * 0.45);
            double sx = cx + x1 * R * persp * 1.25, sy = cy + y1 * R * persp * 1.25;
            double depth = Math.Clamp((z2 + 1.2) / 2.4, 0, 1);       // 0 hinten .. 1 vorne
            double size = (0.6 + depth * 1.7 + (thinking ? 0.25 : 0)) * sc;
            // vorne heller und weisser
            float wmix = (float)(depth * 0.45);
            float dr = cr + (1 - cr) * wmix, dg = cg + (1 - cg) * wmix, db = cb + (1 - cb) * wmix;
            float alpha = (float)((50 + depth * 205) / 255.0);
            if (depth >= 0.6) Glow(sx, sy, size * 3.2, cr, cg, cb, 0.27f);
            Dot(sx, sy, size, dr * alpha, dg * alpha, db * alpha);
        }

        // in Pixel umwandeln (vormultipliziertes Alpha, Licht wird hell statt zu ueberlaufen)
        var r = _r; var g = _g; var b = _b; var o = _out;
        for (int i = 0; i < o.Length; i++)
        {
            float rr = r[i], gg = g[i], bb = b[i];
            if (rr + gg + bb < 0.004f) { o[i] = 0; continue; }
            if (rr > 1) rr = 1; if (gg > 1) gg = 1; if (bb > 1) bb = 1;
            float a = rr > gg ? (rr > bb ? rr : bb) : (gg > bb ? gg : bb);
            o[i] = ((int)(a * 255) << 24) | ((int)(rr * 255) << 16) | ((int)(gg * 255) << 8) | (int)(bb * 255);
        }
    }

    /// Weicher Leuchthof (Helligkeit faellt zum Rand hin ab).
    private void Glow(double x, double y, double rad, float cr, float cg, float cb, float a)
    {
        if (rad < 0.5) return;
        int x0 = Math.Max(0, (int)(x - rad)), x1 = Math.Min(_w - 1, (int)(x + rad) + 1);
        int y0 = Math.Max(0, (int)(y - rad)), y1 = Math.Min(_h - 1, (int)(y + rad) + 1);
        double inv = 1.0 / (rad * rad);
        for (int py = y0; py <= y1; py++)
        {
            double dy = py + 0.5 - y, dy2 = dy * dy;
            int row = py * _w;
            for (int px = x0; px <= x1; px++)
            {
                double dx = px + 0.5 - x;
                double t = 1 - (dx * dx + dy2) * inv;
                if (t <= 0) continue;
                float v = (float)(t * t) * a;
                _r[row + px] += cr * v; _g[row + px] += cg * v; _b[row + px] += cb * v;
            }
        }
    }

    /// Kantengeglaetteter Leuchtpunkt.
    private void Dot(double x, double y, double rad, float cr, float cg, float cb)
    {
        int x0 = Math.Max(0, (int)(x - rad - 1)), x1 = Math.Min(_w - 1, (int)(x + rad) + 1);
        int y0 = Math.Max(0, (int)(y - rad - 1)), y1 = Math.Min(_h - 1, (int)(y + rad) + 1);
        // sehr kleine Punkte: Flaeche erhalten, damit sie nicht flackern
        double area = rad < 0.7 ? rad * rad / 0.49 : 1;
        for (int py = y0; py <= y1; py++)
        {
            double dy = py + 0.5 - y;
            int row = py * _w;
            for (int px = x0; px <= x1; px++)
            {
                double dx = px + 0.5 - x;
                double d = Math.Sqrt(dx * dx + dy * dy);
                double v = Math.Max(rad, 0.7) + 0.5 - d;
                if (v <= 0) continue;
                float f = (float)(Math.Min(1, v) * area);
                _r[row + px] += cr * f; _g[row + px] += cg * f; _b[row + px] += cb * f;
            }
        }
    }

    /// Ellipse als Linie aus weichen Punkten; dash > 0 = gestrichelt (Strich 2, Luecke 6).
    private void Ellipse(double cx, double cy, double rx, double ry, double rot, float cr, float cg, float cb, float a, double dash, double sc)
    {
        double circ = Math.PI * (3 * (rx + ry) - Math.Sqrt((3 * rx + ry) * (rx + 3 * ry)));
        int n = Math.Max(24, (int)(circ / (0.9 * sc)));
        double cr0 = Math.Cos(rot), sr0 = Math.Sin(rot);
        double step = circ / n;
        for (int i = 0; i < n; i++)
        {
            if (dash > 0 && (i * step) % dash > dash * 0.25) continue;
            double t = i * Math.PI * 2 / n;
            double ex = Math.Cos(t) * rx, ey = Math.Sin(t) * ry;
            Splat(cx + ex * cr0 - ey * sr0, cy + ex * sr0 + ey * cr0, cr * a, cg * a, cb * a);
        }
    }

    /// Punkt auf vier Nachbarpixel verteilt (sub-pixel genau, ohne Treppchen).
    private void Splat(double x, double y, float cr, float cg, float cb)
    {
        x -= 0.5; y -= 0.5;
        int ix = (int)Math.Floor(x), iy = (int)Math.Floor(y);
        float fx = (float)(x - ix), fy = (float)(y - iy);
        Add(ix, iy, (1 - fx) * (1 - fy), cr, cg, cb);
        Add(ix + 1, iy, fx * (1 - fy), cr, cg, cb);
        Add(ix, iy + 1, (1 - fx) * fy, cr, cg, cb);
        Add(ix + 1, iy + 1, fx * fy, cr, cg, cb);
    }

    private void Add(int x, int y, float w, float cr, float cg, float cb)
    {
        if ((uint)x >= (uint)_w || (uint)y >= (uint)_h) return;
        int i = y * _w + x;
        _r[i] += cr * w; _g[i] += cg * w; _b[i] += cb * w;
    }

    /// Farben: cyan (0) -> violett (1) -> pink (2)
    private static Color Lerp3(double h)
    {
        var a = Color.FromRgb(70, 220, 255);
        var b = Color.FromRgb(150, 110, 255);
        var c = Color.FromRgb(255, 80, 190);
        return h <= 1 ? Mix(a, b, Math.Clamp(h, 0, 1)) : Mix(b, c, Math.Clamp(h - 1, 0, 1));
    }

    private static Color Mix(Color a, Color b, double f) =>
        Color.FromRgb((byte)(a.R + (b.R - a.R) * f), (byte)(a.G + (b.G - a.G) * f), (byte)(a.B + (b.B - a.B) * f));
}

/// Desktop-Widget des KI-Assistenten: Klick = sprechen, Doppelklick = Chat oeffnen.
internal sealed class AuraWidgetWindow : GlassWindow
{
    private const double W = 364, H = 300;   // gleich breit wie die anderen Widgets
    private readonly WidgetManager _mgr;
    private readonly AuraSphere _sphere = new() { Width = W - 20, Height = 200 };
    private readonly TextBlock _name, _state, _caption;
    private readonly DispatcherTimer _frame = new(DispatcherPriority.Render);
    private readonly DispatcherTimer _watch = new() { Interval = TimeSpan.FromSeconds(1) };
    private readonly DispatcherTimer _captionTimer = new() { Interval = TimeSpan.FromSeconds(14) };
    private AudioSpectrum? _out;                 // Ausgabe-Pegel waehrend des Sprechens
    private readonly float[] _bands = new float[28];
    private DateTime _lastStep = DateTime.Now;
    private bool _covered;

    public static bool Demo;                      // Testlauf: Zustaende durchspielen

    public AuraWidgetWindow(Settings s, WidgetManager mgr) : base(s)
    {
        _mgr = mgr;
        DesktopLevel = true;
        Title = "GlasDesign KI-Widget";
        Radius = 34;
        MinDim = 0.42;

        _name = Glass.Text(AssistantHub.Name.ToUpperInvariant(), 15, FontWeights.Bold);
        _name.HorizontalAlignment = HorizontalAlignment.Center;
        _name.Foreground = new LinearGradientBrush(Color.FromRgb(120, 230, 255), Color.FromRgb(255, 120, 210), 0);
        _name.Margin = new Thickness(0, 0, 0, 0);
        TextOptions.SetTextFormattingMode(_name, TextFormattingMode.Display);
        _state = Glass.Text("Klick mich an und sprich", 11, FontWeights.Medium, 0.6);
        _state.HorizontalAlignment = HorizontalAlignment.Center;
        _caption = Glass.Text("", 12, FontWeights.Medium, 0.92);
        _caption.TextWrapping = TextWrapping.Wrap;
        _caption.TextAlignment = TextAlignment.Center;
        _caption.TextTrimming = TextTrimming.CharacterEllipsis;
        _caption.MaxHeight = 50;
        _caption.Margin = new Thickness(14, 6, 14, 0);

        var root = new StackPanel { Margin = new Thickness(10, 6, 10, 12), Background = Brushes.Transparent };
        // dunkler Neon-Hintergrund, damit die Punkte richtig leuchten
        var bg = new RadialGradientBrush(Color.FromArgb(235, 14, 16, 34), Color.FromArgb(215, 6, 6, 14))
        { GradientOrigin = new Point(0.5, 0.36), Center = new Point(0.5, 0.36), RadiusX = 0.8, RadiusY = 0.7 };
        bg.Freeze();
        root.Children.Add(_sphere);
        root.Children.Add(_name);
        root.Children.Add(_state);
        root.Children.Add(_caption);
        GlassContent = new Border { Background = bg, CornerRadius = new CornerRadius(26), Margin = new Thickness(-6), Child = root };
        ToolTip = "Klick: sprechen · Doppelklick: Chat öffnen";

        SetSurfaceSize(W, H);
        double x = S.AuraX ?? SystemParameters.WorkArea.Right - W - 60;
        double y = S.AuraY ?? 280;
        SetSurfacePosition(x, y);

        ContextMenu = Glass.Menu(
            ("Sprechen", () => _mgr.AuraClick?.Invoke()),
            ("Chat öffnen", () => _mgr.AuraOpenChat?.Invoke()),
            ("Widget ausblenden", () => _mgr.SetAura(false)));
        MouseLeftButtonDown += OnMouseDown;

        _frame.Tick += (_, _) => Frame();
        _watch.Tick += (_, _) => Watch();
        _captionTimer.Tick += (_, _) => { _captionTimer.Stop(); FadeCaption(); };
        AssistantHub.Changed += OnHub;
        IsVisibleChanged += (_, _) =>
        {
            if (IsVisible) { _watch.Start(); UpdateTimer(); }
            else { _watch.Stop(); _frame.Stop(); }
        };
        Closed += (_, _) =>
        {
            AssistantHub.Changed -= OnHub;
            _frame.Stop();
            _watch.Stop();
            _out?.Dispose();
            _out = null;
        };
        OnHub();
    }

    private void OnHub()
    {
        var m = AssistantHub.Current;
        _sphere.Mode = m;
        _name.Text = AssistantHub.Name.ToUpperInvariant();
        _state.Text = m switch
        {
            AssistantHub.Mode.Listening => "hört zu …",
            AssistantHub.Mode.Thinking => "denkt nach …",
            AssistantHub.Mode.Speaking => "spricht …",
            _ => "Klick mich an und sprich",
        };
        if (!string.IsNullOrEmpty(AssistantHub.Caption) && AssistantHub.Caption != "…")
        {
            _caption.BeginAnimation(OpacityProperty, null);
            _caption.Opacity = 0.92;
            _caption.Text = AssistantHub.Caption;
            _captionTimer.Stop();
            if (m == AssistantHub.Mode.Idle) _captionTimer.Start();
        }
        // Ausgabe-Pegel nur waehrend des Sprechens mitlesen
        if (m == AssistantHub.Mode.Speaking) _out ??= new AudioSpectrum();
        else if (_out != null) { _out.Dispose(); _out = null; }
        UpdateTimer();
    }

    private void FadeCaption() =>
        _caption.BeginAnimation(OpacityProperty, new DoubleAnimation(0, TimeSpan.FromMilliseconds(600)));

    /// Bildrate passend zum Zustand: aktiv fluessig, im Leerlauf sparsam, verdeckt gar nicht.
    private void UpdateTimer()
    {
        if (!IsVisible || _covered) { _frame.Stop(); return; }
        bool active = AssistantHub.Current != AssistantHub.Mode.Idle || Demo;
        int fps = active ? (S.EcoMode ? 20 : 30) : (S.EcoMode ? 5 : 10);
        _frame.Interval = TimeSpan.FromMilliseconds(1000.0 / fps);
        if (!_frame.IsEnabled) { _lastStep = DateTime.Now; _frame.Start(); }
    }

    private void Watch()
    {
        bool covered = IsCovered();
        if (covered != _covered) { _covered = covered; UpdateTimer(); }
    }

    private bool IsCovered()
    {
        try
        {
            var fg = GetForegroundWindow();
            if (fg == IntPtr.Zero || AppWindows.IsOwn(fg) || SystemActions.IsDesktopLike(fg) || IsIconic(fg)) return false;
            if (!GetWindowRect(fg, out var r) || !GetWindowRect(Hwnd, out var me)) return false;
            return r.Left <= me.Left + 20 && r.Top <= me.Top + 20 && r.Right >= me.Right - 20 && r.Bottom >= me.Bottom - 20;
        }
        catch { return false; }
    }

    private double _demoT;

    private void Frame()
    {
        var now = DateTime.Now;
        double dt = Math.Clamp((now - _lastStep).TotalSeconds, 0.001, 0.2);
        _lastStep = now;
        double level = 0;
        if (Demo)
        {
            _demoT += dt;
            _sphere.Mode = AssistantHub.Mode.Speaking;
            level = 0.45 + 0.4 * Math.Abs(Math.Sin(_demoT * 6.5) * Math.Sin(_demoT * 2.1));
        }
        else if (AssistantHub.Current == AssistantHub.Mode.Listening) level = AssistantHub.MicLevel;
        else if (AssistantHub.Current == AssistantHub.Mode.Speaking && _out != null && _out.HasSound)
        {
            _out.GetBands(_bands);
            double sum = 0;
            for (int i = 2; i < 18; i++) sum += _bands[i];
            level = Math.Clamp(sum / 16 * 1.4, 0, 1);
        }
        _sphere.Level += (level - _sphere.Level) * 0.5;
        _sphere.Step(dt);
    }

    private void OnMouseDown(object sender, MouseButtonEventArgs e)
    {
        if (e.ClickCount == 2)
        {
            _mgr.AuraOpenChat?.Invoke();
            e.Handled = true;
            return;
        }
        var start = new Point(SurfaceLeft, SurfaceTop);
        if (!S.LockWidgets)
        {
            try
            {
                if (S.SnapToGrid) _mgr.BeginDrag(this);
                try { DragMove(); }
                finally { if (S.SnapToGrid) _mgr.EndDrag(this); }
            }
            catch { }
        }
        double x = SurfaceLeft, y = SurfaceTop;
        bool moved = Math.Abs(x - start.X) > 3 || Math.Abs(y - start.Y) > 3;
        if (moved)
        {
            if (S.SnapToGrid)
            {
                (x, y) = WidgetManager.Snap(x, y, S.GridSize);
                SetSurfacePosition(x, y);
            }
            S.AuraX = Math.Round(x);
            S.AuraY = Math.Round(y);
            S.Save();
        }
        else
        {
            // Einzelklick (kurz warten, ob ein Doppelklick folgt)
            var t = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(260) };
            int clicks = 0;
            void Handler(object? o, MouseButtonEventArgs ev) => clicks++;
            PreviewMouseLeftButtonDown += Handler;
            t.Tick += (_, _) =>
            {
                t.Stop();
                PreviewMouseLeftButtonDown -= Handler;
                if (clicks == 0) _mgr.AuraClick?.Invoke();
            };
            t.Start();
        }
        e.Handled = true;
    }

    public void SnapNow()
    {
        var (x, y) = WidgetManager.Snap(SurfaceLeft, SurfaceTop, S.GridSize);
        SetSurfacePosition(x, y);
        S.AuraX = Math.Round(x);
        S.AuraY = Math.Round(y);
    }
}
