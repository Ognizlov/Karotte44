using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Threading;
using static GlasDesign.Native;

namespace GlasDesign;

/// Hightech-Kugel aus vielen leuchtenden Punkten. Atmet leise vor sich hin,
/// zittert beim Zuhoeren mit der Stimme, wirbelt beim Nachdenken und pulsiert beim Sprechen.
internal sealed class AuraSphere : FrameworkElement
{
    private const int N = 340;
    private readonly double[] _px = new double[N], _py = new double[N], _pz = new double[N], _seed = new double[N];
    private static readonly Brush[] Dots = BuildDots();
    private static readonly Brush[] Glow = BuildGlow();
    private readonly Pen _ringPen;
    private double _t, _rotY, _rotX = 0.35, _amp, _energy, _hue;   // _hue: 0 = cyan (Zuhoeren), 1 = violett, 2 = pink (Sprechen)
    private readonly double[] _ripples = new double[3];

    public double Level;             // Lautstaerke 0..1 (Mikrofon oder Ausgabe)
    public AssistantHub.Mode Mode;

    public AuraSphere()
    {
        // Punkte gleichmaessig auf der Kugel verteilen (Fibonacci-Spirale)
        double g = Math.PI * (3 - Math.Sqrt(5));
        var rnd = new Random(7);
        for (int i = 0; i < N; i++)
        {
            double y = 1 - (i + 0.5) * 2.0 / N;
            double r = Math.Sqrt(1 - y * y);
            _px[i] = Math.Cos(g * i) * r;
            _py[i] = y;
            _pz[i] = Math.Sin(g * i) * r;
            _seed[i] = rnd.NextDouble() * Math.PI * 2;
        }
        var pen = new Pen(new SolidColorBrush(Color.FromArgb(70, 160, 200, 255)), 1) { DashStyle = new DashStyle(new double[] { 2, 6 }, 0) };
        pen.Freeze();
        _ringPen = pen;
        IsHitTestVisible = false;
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
        // Ringwellen beim Sprechen/Zuhoeren
        for (int i = 0; i < _ripples.Length; i++)
        {
            _ripples[i] += dt * (0.5 + _energy * 0.7);
            if (_ripples[i] > 1) _ripples[i] -= 1;
        }
        InvalidateVisual();
    }

    protected override void OnRender(DrawingContext dc)
    {
        double w = ActualWidth, h = ActualHeight;
        if (w <= 0 || h <= 0) return;
        double cx = w / 2, cy = h / 2, R = Math.Min(w, h) * 0.36;

        // Kern-Leuchten
        byte coreA = (byte)(40 + 70 * _energy);
        var core = new RadialGradientBrush(Color.FromArgb(coreA, Lerp3(_hue).R, Lerp3(_hue).G, Lerp3(_hue).B), Color.FromArgb(0, 0, 0, 0));
        dc.DrawEllipse(core, null, new Point(cx, cy), R * 1.25, R * 1.25);

        // Ringwellen
        foreach (var rp in _ripples)
        {
            double rr = R * (1.05 + rp * 0.55);
            var c = Lerp3(_hue);
            var p = new Pen(new SolidColorBrush(Color.FromArgb((byte)(90 * (1 - rp) * _energy), c.R, c.G, c.B)), 1.2);
            dc.DrawEllipse(null, p, new Point(cx, cy), rr, rr * 0.36);
        }
        // Orbit-Ringe
        dc.PushTransform(new RotateTransform(_rotY * 18, cx, cy));
        dc.DrawEllipse(null, _ringPen, new Point(cx, cy), R * 1.32, R * 0.42);
        dc.Pop();
        dc.PushTransform(new RotateTransform(-_rotY * 11 + 60, cx, cy));
        dc.DrawEllipse(null, _ringPen, new Point(cx, cy), R * 1.18, R * 0.3);
        dc.Pop();

        double cyR = Math.Cos(_rotY), syR = Math.Sin(_rotY), cxR = Math.Cos(_rotX), sxR = Math.Sin(_rotX);
        int hueBase = (int)Math.Round(Math.Clamp(_hue, 0, 2) * 10);   // 0..20 -> Farbgruppe
        bool thinking = Mode == AssistantHub.Mode.Thinking;
        for (int i = 0; i < N; i++)
        {
            double x = _px[i], y = _py[i], z = _pz[i];
            // Verformung: Wellen ueber die Oberflaeche
            // Wellen laufen als Baender ueber die Kugel (wie Schallwellen)
            double wave = Math.Sin(_t * 4.2 - y * 6.5) * 0.65 + Math.Sin(_t * 2.6 + x * 3.2 + z * 2.1) * 0.35;
            double k = 1 + _amp * wave;
            if (thinking) k += 0.05 * Math.Sin(_t * 9 + y * 10);
            x *= k; y *= k; z *= k;
            // Drehung um Y, dann um X
            double x1 = x * cyR - z * syR, z1 = x * syR + z * cyR;
            double y1 = y * cxR - z1 * sxR, z2 = y * sxR + z1 * cxR;
            double persp = 1.0 / (1.6 - z2 * 0.45);
            double sx = cx + x1 * R * persp * 1.25, sy = cy + y1 * R * persp * 1.25;
            double depth = (z2 + 1.2) / 2.4;                      // 0 hinten .. 1 vorne
            double size = 0.6 + depth * 1.7 + (thinking ? 0.25 : 0);
            int shade = Math.Clamp((int)(depth * 9.99), 0, 9);
            var pt = new Point(sx, sy);
            // vorne: weicher Leucht-Hof um den Punkt
            if (shade >= 6) dc.DrawEllipse(Glow[hueBase], null, pt, size * 3.2, size * 3.2);
            dc.DrawEllipse(Dots[hueBase * 10 + shade], null, pt, size, size);
        }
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

    private static Brush[] BuildGlow()
    {
        var list = new Brush[21];
        for (int hb = 0; hb <= 20; hb++)
        {
            var c = Lerp3(hb / 10.0);
            var br = new RadialGradientBrush(Color.FromArgb(70, c.R, c.G, c.B), Color.FromArgb(0, c.R, c.G, c.B));
            br.Freeze();
            list[hb] = br;
        }
        return list;
    }

    private static Brush[] BuildDots()
    {
        var list = new Brush[21 * 10];
        for (int hb = 0; hb <= 20; hb++)
            for (int s = 0; s < 10; s++)
            {
                var c = Lerp3(hb / 10.0);
                double d = s / 9.0;
                // vorne heller und weisser
                var col = Mix(c, Colors.White, d * 0.45);
                var br = new SolidColorBrush(Color.FromArgb((byte)(50 + d * 205), col.R, col.G, col.B));
                br.Freeze();
                list[hb * 10 + s] = br;
            }
        return list;
    }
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
        int fps = active ? (S.EcoMode ? 20 : 30) : (S.EcoMode ? 6 : 12);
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
