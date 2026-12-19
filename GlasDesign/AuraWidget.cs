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
/// Gerechnet wird auf einem eigenen Thread mit genauem Bildtakt (FrameClock): gleichmaessig fluessig,
/// ohne den UI-Thread zu belasten. Neu uebertragen wird nur der Bereich, in dem wirklich etwas leuchtet.
internal sealed class AuraSphere : Image
{
    private const int N = 320;
    private readonly double[] _px = new double[N], _py = new double[N], _pz = new double[N];
    // --- Zustand des Zeichen-Threads ---
    private double _t, _rotY, _rotX = 0.35, _amp, _energy, _hue, _level;   // _hue: 0 = cyan (Zuhoeren), 1 = violett, 2 = pink (Sprechen)
    private readonly double[] _ripples = { 0, 0.33, 0.66 };
    private float[] _r = Array.Empty<float>(), _g = Array.Empty<float>(), _b = Array.Empty<float>();
    private int _bx0, _by0, _bx1, _by1;          // Bereich, in den dieses Bild gezeichnet hat
    private int _ox0, _oy0, _ox1 = -1, _oy1 = -1; // Bereich des vorigen Bildes

    // --- gemeinsam (unter _sync) ---
    private readonly object _sync = new();
    private int[] _shared = Array.Empty<int>();   // fertige Pixel (vormultipliziertes BGRA)
    private int _dx0, _dy0, _dx1 = -1, _dy1 = -1; // noch nicht uebertragener Bereich
    private bool _posted;

    // --- UI ---
    private WriteableBitmap? _wb;
    private int _w, _h;
    private double _scale = 1;
    private Thread? _thread;
    private volatile bool _run;
    private volatile int _fps;
    private volatile int _mode;
    private readonly AutoResetEvent _wake = new(false);
    private readonly Action _blit;

    /// Liefert die aktuelle Lautstaerke 0..1 (Mikrofon oder Ausgabe). Wird im Zeichen-Thread aufgerufen.
    public Func<double>? LevelSource;

    public AssistantHub.Mode Mode
    {
        get => (AssistantHub.Mode)_mode;
        set => _mode = (int)value;
    }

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
        _blit = Blit;
        Loaded += (_, _) => { EnsureBuffer(); ApplyFps(); };
        DpiChanged += (_, _) => { EnsureBuffer(); ApplyFps(); };
    }

    /// Bildrate setzen (0 = anhalten). Aufruf vom UI-Thread.
    public void SetFps(int fps)
    {
        _fps = Math.Max(0, fps);
        ApplyFps();
    }

    private void ApplyFps()
    {
        if (_wb == null) return;
        if (_fps > 0 && _thread == null)
        {
            _run = true;
            _thread = new Thread(Loop) { IsBackground = true, Name = "Athena-Kugel", Priority = ThreadPriority.AboveNormal };
            _thread.Start();
        }
        _wake.Set();
    }

    /// Zeichen-Thread beenden (Fenster geschlossen).
    public void Shutdown()
    {
        _run = false;
        _wake.Set();
        _thread?.Join(500);
        _thread = null;
    }

    private void EnsureBuffer()
    {
        double dpi = 1;
        try { dpi = VisualTreeHelper.GetDpi(this).DpiScaleX; } catch { }
        double scale = Math.Clamp(dpi, 1, 1.5);   // hoeher bringt optisch kaum etwas, kostet aber
        double wd = double.IsNaN(Width) ? ActualWidth : Width, hd = double.IsNaN(Height) ? ActualHeight : Height;
        int w = Math.Max(16, (int)Math.Round(wd * scale)), h = Math.Max(16, (int)Math.Round(hd * scale));
        if (_wb != null && w == _w && h == _h) return;
        Shutdown(); // Groesse aendert sich -> Thread mit den neuen Puffern neu starten
        _w = w; _h = h; _scale = scale;
        _r = new float[w * h]; _g = new float[w * h]; _b = new float[w * h];
        lock (_sync)
        {
            _shared = new int[w * h];
            _dx1 = _dy1 = -1;
            _posted = false;
        }
        _ox1 = _oy1 = -1;
        _wb = new WriteableBitmap(w, h, 96 * scale, 96 * scale, PixelFormats.Pbgra32, null);
        Source = _wb;
    }

    private void Loop()
    {
        using var clock = new FrameClock();
        Log.Write($"KI-Kugel: Zeichen-Thread gestartet ({_w}x{_h})");
        double last = clock.Now;
        bool paused = true;
        while (_run)
        {
            int fps = _fps;
            if (fps <= 0)
            {
                paused = true;
                _wake.WaitOne();
                continue;
            }
            if (paused)
            {
                paused = false;
                clock.Reset();
                last = clock.Now;
            }
            double now = clock.WaitNext(fps);
            if (!_run) break;
            double dt = Math.Clamp(now - last, 0.001, 0.1);
            last = now;
            try { Frame(dt); }
            catch (Exception ex)
            {
                Log.Error("KI-Kugel", ex);
                Thread.Sleep(500);
            }
        }
    }

    private void Frame(double dt)
    {
        double level = 0;
        try { level = LevelSource?.Invoke() ?? 0; } catch { }
        _level += (level - _level) * (1 - Math.Exp(-dt * 20));
        Step(dt);
        Render();
        bool post = false;
        lock (_sync)
        {
            if (!_posted) { _posted = true; post = true; }
        }
        if (post) Dispatcher.BeginInvoke(_blit, DispatcherPriority.Render);
    }

    /// Ein Animationsschritt (dt in Sekunden).
    private void Step(double dt)
    {
        _t += dt;
        double targetAmp, spin, targetHue, targetEnergy;
        switch (Mode)
        {
            case AssistantHub.Mode.Listening:
                targetAmp = 0.03 + _level * 0.24; spin = 0.6; targetHue = 0; targetEnergy = 0.75; break;
            case AssistantHub.Mode.Thinking:
                targetAmp = 0.07; spin = 2.4; targetHue = 1; targetEnergy = 0.9; break;
            case AssistantHub.Mode.Speaking:
                targetAmp = 0.04 + _level * 0.22; spin = 0.9; targetHue = 2; targetEnergy = 1; break;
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
    }

    /// UI-Thread: fertige Pixel des veraenderten Bereichs ins Bild uebertragen.
    private void Blit()
    {
        var wb = _wb;
        lock (_sync)
        {
            _posted = false;
            if (wb == null || _dx1 < _dx0 || _dy1 < _dy0 || _shared.Length != _w * _h) return;
            try
            {
                var rect = new Int32Rect(_dx0, _dy0, _dx1 - _dx0 + 1, _dy1 - _dy0 + 1);
                wb.WritePixels(rect, _shared, _w * 4, _dx0, _dy0);
            }
            catch (Exception ex) { Log.Error("KI-Kugel.Bild", ex); }
            _dx1 = _dy1 = -1;
        }
    }

    private void Render()
    {
        _bx0 = _w; _by0 = _h; _bx1 = -1; _by1 = -1;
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

        // Umzuwandelnder Bereich: was jetzt leuchtet + was im vorigen Bild leuchtete (muss geloescht werden)
        int ux0 = Math.Min(_bx0, _ox0), uy0 = Math.Min(_by0, _oy0), ux1 = Math.Max(_bx1, _ox1), uy1 = Math.Max(_by1, _oy1);
        if (_ox1 < 0) { ux0 = _bx0; uy0 = _by0; ux1 = _bx1; uy1 = _by1; }
        if (_bx1 < 0) { ux0 = _ox0; uy0 = _oy0; ux1 = _ox1; uy1 = _oy1; }
        _ox0 = _bx0; _oy0 = _by0; _ox1 = _bx1; _oy1 = _by1;
        if (ux1 < ux0 || uy1 < uy0) return;

        // in Pixel umwandeln (vormultipliziertes Alpha, Licht wird hell statt zu ueberlaufen);
        // die Licht-Summen werden dabei gleich wieder geleert -> kein eigenes Loeschen noetig
        var r = _r; var g = _g; var b = _b;
        lock (_sync)
        {
            var o = _shared;
            if (o.Length != r.Length) return;
            for (int py = uy0; py <= uy1; py++)
            {
                int row = py * _w;
                for (int i = row + ux0, end = row + ux1; i <= end; i++)
                {
                    float rr = r[i], gg = g[i], bb = b[i];
                    if (rr + gg + bb < 0.004f)
                    {
                        o[i] = 0;
                        if (rr != 0 || gg != 0 || bb != 0) { r[i] = 0; g[i] = 0; b[i] = 0; }
                        continue;
                    }
                    r[i] = 0; g[i] = 0; b[i] = 0;
                    if (rr > 1) rr = 1; if (gg > 1) gg = 1; if (bb > 1) bb = 1;
                    float a = rr > gg ? (rr > bb ? rr : bb) : (gg > bb ? gg : bb);
                    o[i] = ((int)(a * 255) << 24) | ((int)(rr * 255) << 16) | ((int)(gg * 255) << 8) | (int)(bb * 255);
                }
            }
            if (_dx1 < 0) { _dx0 = ux0; _dy0 = uy0; _dx1 = ux1; _dy1 = uy1; }
            else
            {
                _dx0 = Math.Min(_dx0, ux0); _dy0 = Math.Min(_dy0, uy0);
                _dx1 = Math.Max(_dx1, ux1); _dy1 = Math.Max(_dy1, uy1);
            }
        }
    }

    private void Touch(int x0, int y0, int x1, int y1)
    {
        if (x1 < x0 || y1 < y0) return;
        if (x0 < _bx0) _bx0 = x0;
        if (y0 < _by0) _by0 = y0;
        if (x1 > _bx1) _bx1 = x1;
        if (y1 > _by1) _by1 = y1;
    }

    /// Weicher Leuchthof (Helligkeit faellt zum Rand hin ab).
    private void Glow(double x, double y, double rad, float cr, float cg, float cb, float a)
    {
        if (rad < 0.5) return;
        int x0 = Math.Max(0, (int)(x - rad)), x1 = Math.Min(_w - 1, (int)(x + rad) + 1);
        int y0 = Math.Max(0, (int)(y - rad)), y1 = Math.Min(_h - 1, (int)(y + rad) + 1);
        Touch(x0, y0, x1, y1);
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
        Touch(x0, y0, x1, y1);
        // sehr kleine Punkte: Flaeche erhalten, damit sie nicht flackern
        double area = rad < 0.7 ? rad * rad / 0.49 : 1;
        double rr = Math.Max(rad, 0.7) + 0.5;
        for (int py = y0; py <= y1; py++)
        {
            double dy = py + 0.5 - y;
            int row = py * _w;
            for (int px = x0; px <= x1; px++)
            {
                double dx = px + 0.5 - x;
                double d = Math.Sqrt(dx * dx + dy * dy);
                double v = rr - d;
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
        // umschliessendes Rechteck der (gedrehten) Ellipse
        double hw = Math.Sqrt(rx * rx * cr0 * cr0 + ry * ry * sr0 * sr0) + 2, hh = Math.Sqrt(rx * rx * sr0 * sr0 + ry * ry * cr0 * cr0) + 2;
        Touch(Math.Max(0, (int)(cx - hw)), Math.Max(0, (int)(cy - hh)), Math.Min(_w - 1, (int)(cx + hw) + 1), Math.Min(_h - 1, (int)(cy + hh) + 1));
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

/// Eigenes kleines, durchsichtiges Fenster nur fuer die Kugel, genau ueber ihrem Platz im Widget.
/// So wird pro Bild nur dieses kleine Fenster neu zusammengesetzt – das Glas-Widget darunter
/// (Unschaerfe, Schatten, Texte) bleibt still. Klicks gehen hindurch aufs Widget.
internal sealed class AuraSphereHost : Window
{
    private const int WS_EX_TRANSPARENT = 0x20, WS_EX_TOOLWINDOW = 0x80, WS_EX_NOACTIVATE = 0x08000000;
    private const uint NOSIZE = 0x1, NOZORDER = 0x4, NOACTIVATE = 0x10;
    private IntPtr _hwnd;

    public AuraSphereHost(AuraSphere sphere)
    {
        WindowStyle = WindowStyle.None;
        ResizeMode = ResizeMode.NoResize;
        AllowsTransparency = true;
        Background = Brushes.Transparent;
        ShowInTaskbar = false;
        ShowActivated = false;
        Focusable = false;
        IsHitTestVisible = false;
        Title = "GlasDesign KI-Kugel";
        Content = sphere;
        SizeToContent = SizeToContent.WidthAndHeight;
    }

    protected override void OnSourceInitialized(EventArgs e)
    {
        base.OnSourceInitialized(e);
        _hwnd = new System.Windows.Interop.WindowInteropHelper(this).Handle;
        long ex = GetWindowLongPtr(_hwnd, GWL_EXSTYLE).ToInt64();
        ex |= WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE;
        SetWindowLongPtr(_hwnd, GWL_EXSTYLE, (IntPtr)ex);
        // wie das Widget selbst: nicht in Bildschirmaufnahmen (sonst saehe das Glas die Kugel im eigenen Hintergrund)
        if (!Backdrop.StaticMode && !Backdrop.NoExclude) SetWindowDisplayAffinity(_hwnd, WDA_EXCLUDEFROMCAPTURE);
    }

    /// Auf Bildschirm-Pixel (links oben) setzen – ohne Z-Reihenfolge zu aendern.
    public void MoveTo(int x, int y)
    {
        if (_hwnd != IntPtr.Zero) SetWindowPos(_hwnd, IntPtr.Zero, x, y, 0, 0, NOSIZE | NOZORDER | NOACTIVATE);
    }
}

/// Desktop-Widget des KI-Assistenten: Klick = sprechen, Doppelklick = Chat oeffnen.
internal sealed class AuraWidgetWindow : GlassWindow
{
    private const double W = 364, H = 300;   // gleich breit wie die anderen Widgets
    private readonly WidgetManager _mgr;
    private readonly AuraSphere _sphere = new() { Width = W - 20, Height = 200 };
    // Platzhalter im Widget; die Kugel selbst liegt in einem eigenen kleinen Fenster darueber
    private readonly Border _sphereSlot = new() { Width = W - 20, Height = 200, Background = Brushes.Transparent };
    private AuraSphereHost? _host;
    private readonly TextBlock _name, _state, _caption;
    private readonly DispatcherTimer _watch = new() { Interval = TimeSpan.FromSeconds(1) };
    private readonly DispatcherTimer _captionTimer = new() { Interval = TimeSpan.FromSeconds(14) };
    private AudioSpectrum? _out;                 // Ausgabe-Pegel waehrend des Sprechens
    private readonly float[] _bands = new float[28];   // nur im Zeichen-Thread der Kugel benutzt
    private bool _covered;
    private readonly long _demoStart = Environment.TickCount64;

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
        root.Children.Add(_sphereSlot);
        root.Children.Add(_name);
        root.Children.Add(_state);
        root.Children.Add(_caption);
        GlassContent = new Border { Background = bg, CornerRadius = new CornerRadius(26), Margin = new Thickness(-6), Child = root };
        ToolTip = "Klick: sprechen · Doppelklick: Chat öffnen";

        SetSurfaceSize(W, H);
        double x = S.AuraX ?? SystemParameters.WorkArea.Right - W - 60;
        double y = S.AuraY ?? 320;
        SetSurfacePosition(x, y);

        ContextMenu = Glass.Menu(
            ("Sprechen", () => _mgr.AuraClick?.Invoke()),
            ("Chat öffnen", () => _mgr.AuraOpenChat?.Invoke()),
            ("Widget ausblenden", () => _mgr.SetAura(false)));
        MouseLeftButtonDown += OnMouseDown;

        _sphere.LevelSource = CurrentLevel;
        if (Demo) _sphere.Mode = AssistantHub.Mode.Speaking;
        _watch.Tick += (_, _) => Watch();
        _captionTimer.Tick += (_, _) => { _captionTimer.Stop(); FadeCaption(); };
        AssistantHub.Changed += OnHub;
        IsVisibleChanged += (_, _) =>
        {
            if (IsVisible) { ShowSphere(); _watch.Start(); UpdateTimer(); }
            else { _watch.Stop(); _sphere.SetFps(0); _host?.Hide(); }
        };
        Loaded += (_, _) => ShowSphere();
        LocationChanged += (_, _) => PlaceSphere();
        _sphereSlot.SizeChanged += (_, _) => PlaceSphere();
        DpiChanged += (_, _) => Dispatcher.BeginInvoke(PlaceSphere, DispatcherPriority.Loaded);
        Closed += (_, _) =>
        {
            AssistantHub.Changed -= OnHub;
            _sphere.Shutdown();
            _host?.Close();
            _host = null;
            _watch.Stop();
            _out?.Dispose();
            _out = null;
        };
        OnHub();
    }

    private void OnHub()
    {
        var m = AssistantHub.Current;
        _sphere.Mode = Demo ? AssistantHub.Mode.Speaking : m;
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

    /// Kugel-Fenster anzeigen (gehoert zum Widget: liegt immer direkt darueber, auch ganz unten auf dem Desktop).
    private void ShowSphere()
    {
        if (!IsVisible) return;
        if (Hwnd == IntPtr.Zero || PresentationSource.FromVisual(this) == null)
        {
            // Fenster noch nicht ganz fertig -> gleich nach dem Aufbau nochmal
            Dispatcher.BeginInvoke(ShowSphere, DispatcherPriority.Loaded);
            return;
        }
        try
        {
            bool created = _host == null;
            _host ??= new AuraSphereHost(_sphere) { Owner = this };
            PlaceSphere();
            if (!_host.IsVisible) _host.Show();
            PlaceSphere();
            if (created) Log.Write("KI-Kugel: eigenes Zeichenfenster aktiv");
        }
        catch (Exception ex) { Log.Error("KI-Kugel.Fenster", ex); }
    }

    /// Kugel-Fenster genau auf den Platzhalter legen (in Bildschirm-Pixeln, damit nichts verrutscht).
    private void PlaceSphere()
    {
        if (_host == null || !IsVisible || PresentationSource.FromVisual(_sphereSlot) == null) return;
        try
        {
            var p = _sphereSlot.PointToScreen(new Point(0, 0));
            _host.MoveTo((int)Math.Round(p.X), (int)Math.Round(p.Y));
        }
        catch { }
    }

    private void FadeCaption() =>
        _caption.BeginAnimation(OpacityProperty, new DoubleAnimation(0, TimeSpan.FromMilliseconds(600)));

    /// Bildrate passend zum Zustand: aktiv sehr fluessig, im Leerlauf gleichmaessig 30, verdeckt gar nicht.
    /// (Der genaue Takt auf eigenem Thread macht 30 Bilder/s ruckelfrei – vorher waren es ungleichmaessige 10.)
    private void UpdateTimer()
    {
        if (!IsVisible || _covered) { _sphere.SetFps(0); return; }
        bool active = AssistantHub.Current != AssistantHub.Mode.Idle || Demo;
        int fps = active ? (S.EcoMode ? 30 : 60) : (S.EcoMode ? 20 : 30);
        _sphere.SetFps(fps);
    }

    private void Watch()
    {
        bool covered = IsCovered();
        if (covered != _covered) { _covered = covered; UpdateTimer(); }
    }

    /// Verdeckt? Prueft, ob an irgendeiner Stelle des Widgets ueberhaupt das Widget selbst oben liegt
    /// (nicht nur, ob das Vordergrundfenster es abdeckt).
    private bool IsCovered() => Occlusion.IsHidden(Hwnd, (ShadowMargin + 20) * Scale);

    /// Lautstaerke fuer die Kugel (laeuft im Zeichen-Thread der Kugel).
    private double CurrentLevel()
    {
        if (Demo)
        {
            double t = (Environment.TickCount64 - _demoStart) / 1000.0;
            return 0.45 + 0.4 * Math.Abs(Math.Sin(t * 6.5) * Math.Sin(t * 2.1));
        }
        var mode = AssistantHub.Current;
        if (mode == AssistantHub.Mode.Listening) return AssistantHub.MicLevel;
        var o = _out;
        if (mode == AssistantHub.Mode.Speaking && o != null && o.HasSound)
        {
            o.GetBands(_bands);
            double sum = 0;
            for (int i = 2; i < 18; i++) sum += _bands[i];
            return Math.Clamp(sum / 16 * 1.4, 0, 1);
        }
        return 0;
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
