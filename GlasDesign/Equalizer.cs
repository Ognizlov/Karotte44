using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Threading;
using NAudio.CoreAudioApi;
using NAudio.Dsp;
using NAudio.Wave;
using static GlasDesign.Native;

namespace GlasDesign;

/// Schneidet den Ton mit, der gerade aus den Lautsprechern kommt (WASAPI-Loopback),
/// und zerlegt ihn per FFT in Frequenzbaender. Laeuft im Hintergrund, braucht kaum Leistung.
internal sealed class AudioSpectrum : IDisposable
{
    private const int FftM = 11;              // 2^11 = 2048 Werte
    private const int FftSize = 1 << FftM;

    private readonly object _sync = new();
    private readonly float[] _ring = new float[FftSize];
    private int _ringPos;
    private readonly Complex[] _fft = new Complex[FftSize];
    private readonly float[] _window = new float[FftSize];
    private WasapiLoopbackCapture? _capture;
    private string? _deviceId;
    private int _sampleRate = 48000;
    private long _lastSoundTick;
    private readonly System.Threading.Timer _deviceCheck;
    private bool _disposed;

    public AudioSpectrum()
    {
        for (int i = 0; i < FftSize; i++) _window[i] = (float)FastFourierTransform.HannWindow(i, FftSize);
        Start();
        // Ausgabegeraet gewechselt (z. B. Kopfhoerer)? Dann neu verbinden.
        _deviceCheck = new System.Threading.Timer(_ => CheckDevice(), null, 5000, 5000);
    }

    /// true, wenn in den letzten 0,4 s Ton lief.
    public bool HasSound => Environment.TickCount64 - Interlocked.Read(ref _lastSoundTick) < 400;

    private void Start()
    {
        try
        {
            using var en = new MMDeviceEnumerator();
            var dev = en.GetDefaultAudioEndpoint(DataFlow.Render, Role.Multimedia);
            _deviceId = dev.ID;
            var cap = new WasapiLoopbackCapture(dev);
            _sampleRate = cap.WaveFormat.SampleRate;
            cap.DataAvailable += OnData;
            cap.RecordingStopped += (_, e) =>
            {
                if (e.Exception != null) Log.Error("Equalizer.Aufnahme", e.Exception);
            };
            cap.StartRecording();
            _capture = cap;
        }
        catch (Exception ex)
        {
            Log.Error("Equalizer.Start", ex);
            _capture = null;
        }
    }

    private void StopCapture()
    {
        try
        {
            if (_capture == null) return;
            _capture.DataAvailable -= OnData;
            _capture.StopRecording();
            _capture.Dispose();
        }
        catch { }
        _capture = null;
    }

    private void CheckDevice()
    {
        if (_disposed) return;
        try
        {
            using var en = new MMDeviceEnumerator();
            var id = en.GetDefaultAudioEndpoint(DataFlow.Render, Role.Multimedia).ID;
            if (id != _deviceId || _capture == null || _capture.CaptureState == CaptureState.Stopped)
            {
                StopCapture();
                Start();
            }
        }
        catch { }
    }

    private void OnData(object? sender, WaveInEventArgs e)
    {
        var cap = _capture;
        if (cap == null || e.BytesRecorded == 0) return;
        var fmt = cap.WaveFormat;
        int ch = Math.Max(1, fmt.Channels);
        bool loud = false;
        lock (_sync)
        {
            if (fmt.Encoding == WaveFormatEncoding.IeeeFloat && fmt.BitsPerSample == 32)
            {
                int frames = e.BytesRecorded / (4 * ch);
                for (int f = 0; f < frames; f++)
                {
                    float sum = 0;
                    for (int c = 0; c < ch; c++) sum += BitConverter.ToSingle(e.Buffer, (f * ch + c) * 4);
                    float v = sum / ch;
                    if (!loud && Math.Abs(v) > 0.0005f) loud = true;
                    _ring[_ringPos] = v;
                    _ringPos = (_ringPos + 1) & (FftSize - 1);
                }
            }
            else if (fmt.BitsPerSample == 16)
            {
                int frames = e.BytesRecorded / (2 * ch);
                for (int f = 0; f < frames; f++)
                {
                    float sum = 0;
                    for (int c = 0; c < ch; c++) sum += BitConverter.ToInt16(e.Buffer, (f * ch + c) * 2) / 32768f;
                    float v = sum / ch;
                    if (!loud && Math.Abs(v) > 0.0005f) loud = true;
                    _ring[_ringPos] = v;
                    _ringPos = (_ringPos + 1) & (FftSize - 1);
                }
            }
        }
        if (loud) Interlocked.Exchange(ref _lastSoundTick, Environment.TickCount64);
    }

    /// Berechnet die aktuellen Pegel (0..1) fuer `bands` logarithmisch verteilte Baender (40 Hz – 16 kHz).
    public void GetBands(float[] bands)
    {
        lock (_sync)
        {
            for (int i = 0; i < FftSize; i++)
            {
                _fft[i].X = _ring[(_ringPos + i) & (FftSize - 1)] * _window[i];
                _fft[i].Y = 0;
            }
        }
        FastFourierTransform.FFT(true, FftM, _fft);
        int n = bands.Length;
        double fMin = 40, fMax = Math.Min(16000, _sampleRate / 2.0 - 100);
        double binHz = (double)_sampleRate / FftSize;
        for (int b = 0; b < n; b++)
        {
            double f0 = fMin * Math.Pow(fMax / fMin, (double)b / n);
            double f1 = fMin * Math.Pow(fMax / fMin, (double)(b + 1) / n);
            int i0 = Math.Max(1, (int)(f0 / binHz));
            int i1 = Math.Max(i0 + 1, (int)Math.Ceiling(f1 / binHz));
            i1 = Math.Min(i1, FftSize / 2);
            double peak = 0;
            for (int i = i0; i < i1; i++)
            {
                double mag = Math.Sqrt(_fft[i].X * _fft[i].X + _fft[i].Y * _fft[i].Y);
                if (mag > peak) peak = mag;
            }
            // Hoehen etwas anheben, damit die Balken gleichmaessiger tanzen
            peak *= 1.0 + b * 0.09;
            double db = 20 * Math.Log10(peak + 1e-9);
            bands[b] = (float)Math.Clamp((db + 62) / 52, 0, 1);
        }
    }

    public void Dispose()
    {
        _disposed = true;
        _deviceCheck.Dispose();
        StopCapture();
    }
}

/// Equalizer-Widget im Glas-Look: tanzende, abgerundete Balken mit fallenden Spitzen.
internal sealed class EqualizerWidgetWindow : GlassWindow
{
    private const int Bars = 28;
    private const double BarW = 8, BarGap = 4.5, BarMaxH = 92;
    private const double Pad = 18;

    private readonly WidgetManager _mgr;
    private readonly AudioSpectrum _audio = new();
    private readonly float[] _raw = new float[Bars];
    private readonly double[] _level = new double[Bars];
    private readonly double[] _peak = new double[Bars];
    private readonly double[] _peakHold = new double[Bars];
    private readonly ScaleTransform[] _scales = new ScaleTransform[Bars];
    private readonly TranslateTransform[] _caps = new TranslateTransform[Bars];
    private readonly Border[] _bars = new Border[Bars];
    private readonly Border[] _capViews = new Border[Bars];
    private readonly TextBlock _status;
    private readonly DispatcherTimer _frame = new(DispatcherPriority.Render) { Interval = TimeSpan.FromMilliseconds(33) };
    private readonly DispatcherTimer _watch = new() { Interval = TimeSpan.FromSeconds(1) };
    private bool _idle = true;
    private double _demoPhase;

    public static bool Demo; // Testlauf: Balken ohne echten Ton bewegen

    public EqualizerWidgetWindow(Settings s, WidgetManager mgr) : base(s)
    {
        _mgr = mgr;
        DesktopLevel = true;
        Title = "GlasDesign Equalizer";
        Radius = 30;

        var root = new DockPanel { Margin = new Thickness(Pad, 10, Pad, Pad) };
        var icon = Glass.Glyph("\uE8D6", 14); // Musiknote
        icon.Margin = new Thickness(4, 0, 8, 0);
        var title = Glass.Text("Equalizer", 15, FontWeights.SemiBold);
        _status = Glass.Text("Kein Ton", 11.5, FontWeights.Medium, 0.6);
        _status.HorizontalAlignment = HorizontalAlignment.Right;
        _status.Margin = new Thickness(0, 0, 4, 0);
        var header = new Grid
        {
            Height = 30,
            Background = Brushes.Transparent,
            Children = { new StackPanel { Orientation = Orientation.Horizontal, VerticalAlignment = VerticalAlignment.Center, Children = { icon, title } }, _status },
        };
        DockPanel.SetDock(header, Dock.Top);
        root.Children.Add(header);

        var canvas = new Canvas { Width = Bars * (BarW + BarGap) - BarGap, Height = BarMaxH + 6, Margin = new Thickness(0, 6, 0, 0), ClipToBounds = false };
        var palette = Palette(S.EqualizerStyle);
        for (int i = 0; i < Bars; i++)
        {
            var c = Mix(palette, i / (double)(Bars - 1));
            var bar = new Border
            {
                Width = BarW,
                Height = BarMaxH,
                CornerRadius = new CornerRadius(BarW / 2),
                Background = new LinearGradientBrush(Lighten(c, 0.35), c, 90),
                RenderTransformOrigin = new Point(0.5, 1),
                Opacity = 0.95,
            };
            var st = new ScaleTransform(1, 0.04);
            bar.RenderTransform = st;
            Canvas.SetLeft(bar, i * (BarW + BarGap));
            Canvas.SetTop(bar, 6);
            canvas.Children.Add(bar);
            _bars[i] = bar;
            _scales[i] = st;

            var cap = new Border
            {
                Width = BarW,
                Height = 3,
                CornerRadius = new CornerRadius(1.5),
                Background = new SolidColorBrush(Lighten(c, 0.6)),
                Opacity = 0.9,
            };
            var tt = new TranslateTransform(0, BarMaxH);
            cap.RenderTransform = tt;
            Canvas.SetLeft(cap, i * (BarW + BarGap));
            Canvas.SetTop(cap, 0);
            canvas.Children.Add(cap);
            _caps[i] = tt;
            _capViews[i] = cap;
        }
        root.Children.Add(canvas);
        GlassContent = root;

        ContextMenu = Menu();
        MouseLeftButtonDown += (_, e) => { if (!e.Handled) StartDrag(e); };

        SetSurfaceSize(canvas.Width + Pad * 2, 30 + 6 + BarMaxH + 6 + Pad + 10);
        double x = S.EqualizerX ?? SystemParameters.WorkArea.Right - (canvas.Width + Pad * 2) - 60;
        double y = S.EqualizerY ?? 60;
        SetSurfacePosition(x, y);

        _frame.Tick += (_, _) => Frame();
        _watch.Tick += (_, _) => Watch();
        IsVisibleChanged += (_, _) =>
        {
            if (IsVisible) _watch.Start();
            else
            {
                _watch.Stop();
                _frame.Stop();
            }
        };
        Closed += (_, _) =>
        {
            _frame.Stop();
            _watch.Stop();
            _audio.Dispose();
        };
    }

    /// Jede Sekunde: laeuft Ton und ist das Widget ueberhaupt zu sehen? Sonst Animation anhalten (spart Leistung).
    private void Watch()
    {
        bool sound = _audio.HasSound || Demo;
        bool covered = IsCovered();
        bool run = !covered && (sound || !_idle);
        if (covered) _frame.Stop();
        else if (run && !_frame.IsEnabled) _frame.Start();
        _status.Text = sound ? "Live" : "Kein Ton";
    }

    /// Liegt ein maximiertes oder Vollbild-Fenster ueber dem Widget?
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

    private void Frame()
    {
        bool sound = _audio.HasSound;
        if (Demo)
        {
            _demoPhase += 0.12;
            for (int i = 0; i < Bars; i++)
            {
                double t = i / (double)Bars;
                _raw[i] = (float)Math.Clamp(0.55 + 0.35 * Math.Sin(_demoPhase * 1.7 + t * 9) * Math.Cos(_demoPhase * 0.6 + t * 3)
                                            - t * 0.25 + 0.12 * Math.Sin(_demoPhase * 5 + i), 0.05, 1);
            }
            sound = true;
        }
        else if (sound) _audio.GetBands(_raw);
        else Array.Clear(_raw);

        bool anyUp = false;
        for (int i = 0; i < Bars; i++)
        {
            double target = _raw[i];
            // schnell hoch, langsam runter
            _level[i] = target > _level[i] ? _level[i] + (target - _level[i]) * 0.65 : _level[i] * 0.86 + target * 0.14;
            if (_level[i] < 0.004) _level[i] = 0;
            _scales[i].ScaleY = Math.Max(0.04, _level[i]);

            // Spitze kurz halten, dann fallen lassen
            if (_level[i] >= _peak[i])
            {
                _peak[i] = _level[i];
                _peakHold[i] = 10;
            }
            else if (_peakHold[i] > 0) _peakHold[i]--;
            else _peak[i] = Math.Max(0, _peak[i] - 0.018);
            _caps[i].Y = 6 + BarMaxH * (1 - Math.Max(0.04, _peak[i])) - 5;
            if (_level[i] > 0 || _peak[i] > 0.01) anyUp = true;
        }
        _idle = !anyUp;
        if (!sound && _idle) _frame.Stop(); // alles unten -> bis zum naechsten Ton schlafen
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
            S.EqualizerX = Math.Round(x);
            S.EqualizerY = Math.Round(y);
            S.Save();
        }
        catch { }
        e.Handled = true;
    }

    public void SnapNow()
    {
        var (x, y) = WidgetManager.Snap(SurfaceLeft, SurfaceTop, S.GridSize);
        SetSurfacePosition(x, y);
        S.EqualizerX = Math.Round(x);
        S.EqualizerY = Math.Round(y);
    }

    private ContextMenu Menu()
    {
        var m = Glass.Menu(
            ("Equalizer ausblenden", () => _mgr.SetEqualizer(false)));
        var style = new MenuItem { Header = "Farben" };
        foreach (var (label, v) in new[] { ("Regenbogen", 0), ("Neon (Pink → Blau)", 1), ("Eisblau", 2), ("Sonnenuntergang", 3) })
        {
            var mi = new MenuItem { Header = label, IsCheckable = true, IsChecked = S.EqualizerStyle == v };
            mi.Click += (_, _) => _mgr.SetEqualizerStyle(v);
            style.Items.Add(mi);
        }
        m.Items.Insert(0, style);
        var snap = new MenuItem { Header = "Am Raster ausrichten", IsCheckable = true };
        snap.Click += (_, _) => _mgr.SetSnap(snap.IsChecked);
        m.Items.Insert(1, snap);
        m.Items.Insert(2, new Separator());
        m.Opened += (_, _) => snap.IsChecked = S.SnapToGrid;
        return m;
    }

    private static Color[] Palette(int style) => style switch
    {
        1 => new[] { Color.FromRgb(255, 70, 170), Color.FromRgb(170, 90, 255), Color.FromRgb(70, 150, 255) },
        2 => new[] { Color.FromRgb(120, 220, 255), Color.FromRgb(80, 160, 255), Color.FromRgb(190, 240, 255) },
        3 => new[] { Color.FromRgb(255, 200, 80), Color.FromRgb(255, 110, 80), Color.FromRgb(230, 60, 140) },
        _ => new[] { Color.FromRgb(255, 80, 120), Color.FromRgb(255, 190, 60), Color.FromRgb(90, 230, 140), Color.FromRgb(70, 170, 255), Color.FromRgb(180, 100, 255) },
    };

    private static Color Mix(Color[] p, double t)
    {
        double pos = t * (p.Length - 1);
        int i = Math.Min((int)pos, p.Length - 2);
        double f = pos - i;
        var a = p[i];
        var b = p[i + 1];
        return Color.FromRgb((byte)(a.R + (b.R - a.R) * f), (byte)(a.G + (b.G - a.G) * f), (byte)(a.B + (b.B - a.B) * f));
    }

    private static Color Lighten(Color c, double k) =>
        Color.FromRgb((byte)(c.R + (255 - c.R) * k), (byte)(c.G + (255 - c.G) * k), (byte)(c.B + (255 - c.B) * k));
}
