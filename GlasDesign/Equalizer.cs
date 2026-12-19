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
    // gleiche Breite wie die Ordner-Widgets (4 Spalten = 364 px): 28 * (7.85 + 4) - 4 + 2 * 18
    private const double BarW = 7.85, BarGap = 4, BarMaxH = 92;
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
    private readonly Border _bassBtn;
    private readonly BassSlider _bassSlider;
    private readonly TextBlock _bassLabel;
    private readonly DispatcherTimer _bassWrite = new() { Interval = TimeSpan.FromMilliseconds(120) };
    private bool _bassBusy;
    private readonly Border _loudBtn;
    private readonly BassSlider _loudSlider;
    private readonly TextBlock _loudLabel;
    private readonly DispatcherTimer _loudWrite = new() { Interval = TimeSpan.FromMilliseconds(40) };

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
        // --- Bass-Booster ---
        _bassBtn = new Border
        {
            Width = 54, Height = 24, CornerRadius = new CornerRadius(12),
            Background = Glass.Solid(Glass.W(0.12)),
            Child = new TextBlock
            {
                Text = "BASS", FontSize = 11, FontWeight = FontWeights.Bold, Foreground = Brushes.White,
                HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center,
            },
            ToolTip = "Bass-Booster an/aus (für den ganzen PC-Ton)",
            Cursor = Cursors.Hand,
        };
        _bassBtn.MouseLeftButtonDown += (_, e) => { e.Handled = true; _ = ToggleBassAsync(); };
        _bassSlider = new BassSlider(S.BassGain / BassBoost.MaxGain, Mix(palette, 0.0), Mix(palette, 1.0));
        _bassSlider.Changed += v => OnBassChanged(v);
        _bassSlider.Released += () => S.Save();
        _bassLabel = Glass.Text("", 11.5, FontWeights.SemiBold, 0.9);
        _bassLabel.Width = 62;
        _bassLabel.TextAlignment = TextAlignment.Right;
        _bassLabel.VerticalAlignment = VerticalAlignment.Center;
        var bassRow = new DockPanel { Margin = new Thickness(0, 10, 0, 0), Height = 26 };
        DockPanel.SetDock(_bassBtn, Dock.Left);
        DockPanel.SetDock(_bassLabel, Dock.Right);
        bassRow.Children.Add(_bassBtn);
        bassRow.Children.Add(_bassLabel);
        _bassSlider.Margin = new Thickness(10, 0, 6, 0);
        bassRow.Children.Add(_bassSlider);
        // --- Lautstaerke-Booster (direkt unter dem Bass) ---
        _loudBtn = new Border
        {
            Width = 54, Height = 24, CornerRadius = new CornerRadius(12),
            Background = Glass.Solid(Glass.W(0.12)),
            Child = new TextBlock
            {
                Text = "LAUT", FontSize = 11, FontWeight = FontWeights.Bold, Foreground = Brushes.White,
                HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center,
            },
            ToolTip = "Lautstärke-Booster an/aus: macht den ganzen PC-Ton lauter als 100 %, ohne zu übersteuern",
            Cursor = Cursors.Hand,
        };
        _loudBtn.MouseLeftButtonDown += (_, e) => { e.Handled = true; _ = ToggleLoudAsync(); };
        _loudSlider = new BassSlider(S.LoudGain / LoudBoost.MaxGain, Mix(palette, 0.0), Mix(palette, 1.0));
        _loudSlider.Changed += v => OnLoudChanged(v);
        _loudSlider.Released += () => S.Save();
        _loudLabel = Glass.Text("", 11.5, FontWeights.SemiBold, 0.9);
        _loudLabel.Width = 62;
        _loudLabel.TextAlignment = TextAlignment.Right;
        _loudLabel.VerticalAlignment = VerticalAlignment.Center;
        var loudRow = new DockPanel { Margin = new Thickness(0, 8, 0, 0), Height = 26 };
        DockPanel.SetDock(_loudBtn, Dock.Left);
        DockPanel.SetDock(_loudLabel, Dock.Right);
        loudRow.Children.Add(_loudBtn);
        loudRow.Children.Add(_loudLabel);
        _loudSlider.Margin = new Thickness(10, 0, 6, 0);
        loudRow.Children.Add(_loudSlider);
        _loudWrite.Tick += (_, _) => { _loudWrite.Stop(); LoudBoost.WriteLevel(S.LoudGain); };

        // unten zuerst andocken: LAUT ganz unten, BASS direkt darueber
        DockPanel.SetDock(loudRow, Dock.Bottom);
        root.Children.Add(loudRow);
        DockPanel.SetDock(bassRow, Dock.Bottom);
        root.Children.Add(bassRow);
        UpdateBassUi();
        UpdateLoudUi();

        root.Children.Add(canvas);
        GlassContent = root;

        ContextMenu = Menu();
        MouseLeftButtonDown += (_, e) => { if (!e.Handled) StartDrag(e); };

        SetSurfaceSize(canvas.Width + Pad * 2, 30 + 6 + BarMaxH + 6 + 36 + 34 + Pad + 10);
        double x = S.EqualizerX ?? SystemParameters.WorkArea.Right - (canvas.Width + Pad * 2) - 60;
        double y = S.EqualizerY ?? 60;
        SetSurfacePosition(x, y);

        if (S.EcoMode) _frame.Interval = TimeSpan.FromMilliseconds(50);   // Sparmodus: 20 statt 30 Bilder/s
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

    /// Komplett verdeckt (von irgendeinem Fenster, nicht nur dem Vordergrundfenster)?
    private bool IsCovered() => Occlusion.IsHidden(Hwnd, (ShadowMargin + 20) * Scale);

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

    // ------------------------------------------------------------------
    // Bass-Booster
    // ------------------------------------------------------------------

    private void UpdateBassUi()
    {
        double db = Math.Round(S.BassGain);
        _bassLabel.Text = S.BassBoost ? (db >= 16 ? $"+{db:0} dB 🔥" : $"+{db:0} dB") : "aus";
        _bassLabel.Foreground = S.BassBoost && db >= 14 ? Glass.Solid(Color.FromRgb(255, 120, 90)) : Brushes.White;
        _bassBtn.Background = S.BassBoost
            ? new LinearGradientBrush(Color.FromRgb(255, 70, 150), Color.FromRgb(140, 90, 255), 0)
            : Glass.Solid(Glass.W(0.12));
        _bassSlider.Opacity = S.BassBoost ? 1 : 0.45;
    }

    private void OnBassChanged(double v)
    {
        S.BassGain = Math.Round(v * BassBoost.MaxGain * 2) / 2;
        if (!S.BassBoost)
        {
            _ = ToggleBassAsync(true);
            return;
        }
        UpdateBassUi();
        // nicht bei jeder Mausbewegung schreiben
        _bassWrite.Stop();
        _bassWrite.Tick -= BassWriteTick;
        _bassWrite.Tick += BassWriteTick;
        _bassWrite.Start();
    }

    private void BassWriteTick(object? sender, EventArgs e)
    {
        _bassWrite.Stop();
        BassBoost.Write(S.BassBoost, S.BassGain, S.LoudBoost);
    }

    private async Task ToggleBassAsync(bool forceOn = false)
    {
        if (_bassBusy) return;
        bool want = forceOn || !S.BassBoost;
        if (want && !await EnsureBassReadyAsync()) { UpdateBassUi(); return; }
        S.BassBoost = want;
        if (want && S.BassGain < 1) { S.BassGain = 8; _bassSlider.SetValue(S.BassGain / BassBoost.MaxGain); }
        BassBoost.Write(S.BassBoost, S.BassGain, S.LoudBoost);
        S.Save();
        UpdateBassUi();
    }

    // ------------------------------------------------------------------
    // Lautstaerke-Booster
    // ------------------------------------------------------------------

    private void UpdateLoudUi()
    {
        double db = Math.Round(S.LoudGain);
        _loudLabel.Text = S.LoudBoost ? (db >= 18 ? $"+{db:0} dB 🔥" : $"+{db:0} dB") : "aus";
        _loudLabel.Foreground = S.LoudBoost && db >= 16 ? Glass.Solid(Color.FromRgb(255, 120, 90)) : Brushes.White;
        _loudBtn.Background = S.LoudBoost
            ? new LinearGradientBrush(Color.FromRgb(255, 150, 60), Color.FromRgb(255, 70, 150), 0)
            : Glass.Solid(Glass.W(0.12));
        _loudSlider.Opacity = S.LoudBoost ? 1 : 0.45;
    }

    private void OnLoudChanged(double v)
    {
        S.LoudGain = Math.Round(v * LoudBoost.MaxGain * 2) / 2;
        if (!S.LoudBoost)
        {
            _ = ToggleLoudAsync(true);
            return;
        }
        UpdateLoudUi();
        // sofort hoerbar: nur die kleine Wert-Datei, Equalizer APO muss nichts neu laden
        if (!_loudWrite.IsEnabled) _loudWrite.Start();
    }

    private async Task ToggleLoudAsync(bool forceOn = false)
    {
        if (_bassBusy) return;
        bool want = forceOn || !S.LoudBoost;
        if (want && !await EnsureLoudReadyAsync()) { UpdateLoudUi(); return; }
        S.LoudBoost = want;
        if (want && S.LoudGain < 1) { S.LoudGain = 10; _loudSlider.SetValue(S.LoudGain / LoudBoost.MaxGain); }
        if (want) LoudBoost.WriteLevel(S.LoudGain);   // erst den Wert, dann den Baustein einschalten
        BassBoost.Write(S.BassBoost, S.BassGain, S.LoudBoost);
        S.Save();
        UpdateLoudUi();
    }

    private async Task<bool> EnsureLoudReadyAsync()
    {
        if (LoudBoost.Ready) return true;
        if (!LoudBoost.Bundled)
        {
            System.Windows.MessageBox.Show("Der Lautstärke-Booster ist in dieser Version nicht enthalten.",
                "GlasDesign – Lautstärke-Booster", MessageBoxButton.OK, MessageBoxImage.Information);
            return false;
        }
        if (!BassBoost.Installed || !BassBoost.Ready)
        {
            // gleiche Einrichtung wie beim Bass (Equalizer APO + einmalig Admin) – richtet beides ein
            if (!await EnsureBassReadyAsync()) return false;
            if (LoudBoost.Ready) return true;
        }
        _bassBusy = true;
        try
        {
            var ok = System.Windows.MessageBox.Show(
                "GlasDesign richtet den Lautstärke-Booster jetzt einmalig ein – Windows fragt dafür nach " +
                "Administrator-Rechten. Danach geht der Regler ohne Nachfrage.\n\nJetzt einrichten?",
                "GlasDesign – Lautstärke-Booster", MessageBoxButton.YesNo, MessageBoxImage.Question);
            if (ok != MessageBoxResult.Yes) return false;
            await Task.Run(BassBoost.RunSetupElevated);
            bool ready = LoudBoost.Ready;
            if (!ready)
                System.Windows.MessageBox.Show("Die Einrichtung hat nicht geklappt (Admin-Rechte abgelehnt?). Versuch es noch einmal.",
                    "GlasDesign – Lautstärke-Booster", MessageBoxButton.OK, MessageBoxImage.Warning);
            return ready;
        }
        finally { _bassBusy = false; }
    }

    private async Task<bool> EnsureBassReadyAsync()
    {
        if (BassBoost.Ready) return true;
        _bassBusy = true;
        try
        {
            if (!BassBoost.Installed)
            {
                var r = System.Windows.MessageBox.Show(
                    "Für den Bass-Booster brauchst du einmalig das kostenlose Programm „Equalizer APO“ " +
                    "(Windows lässt normale Programme den Ton sonst nicht verändern).\n\n" +
                    "So geht's:\n1. Equalizer APO herunterladen und installieren\n" +
                    "2. Im Fenster „Configurator“ deine Lautsprecher/Kopfhörer anhaken\n" +
                    "3. PC neu starten\n4. Hier wieder auf BASS klicken\n\nDownload-Seite jetzt öffnen?",
                    "GlasDesign – Bass-Booster", MessageBoxButton.YesNo, MessageBoxImage.Information);
                if (r == MessageBoxResult.Yes) SystemActions.Launch(BassBoost.DownloadUrl);
                return false;
            }
            var ok = System.Windows.MessageBox.Show(
                "Equalizer APO ist installiert. GlasDesign richtet den Bass-Booster jetzt einmalig ein – " +
                "Windows fragt dafür nach Administrator-Rechten. Danach geht der Regler ohne Nachfrage.\n\nJetzt einrichten?",
                "GlasDesign – Bass-Booster", MessageBoxButton.YesNo, MessageBoxImage.Question);
            if (ok != MessageBoxResult.Yes) return false;
            bool ready = await Task.Run(BassBoost.RunSetupElevated);
            if (!ready)
                System.Windows.MessageBox.Show("Die Einrichtung hat nicht geklappt (Admin-Rechte abgelehnt?). Versuch es noch einmal.",
                    "GlasDesign – Bass-Booster", MessageBoxButton.OK, MessageBoxImage.Warning);
            return ready;
        }
        finally { _bassBusy = false; }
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

/// Waagerechter Regler fuer den Bass (ziehen oder klicken). Wird ab ca. 70 % "heiss" (orange/rot).
internal sealed class BassSlider : Grid
{
    private readonly Border _fill, _thumb;
    private readonly ScaleTransform _fillScale = new(0, 1);
    private readonly TranslateTransform _thumbMove = new();
    private readonly Color _a, _b;
    private double _value;

    public event Action<double>? Changed;
    public event Action? Released;

    public BassSlider(double value, Color a, Color b)
    {
        _a = a; _b = b;
        Height = 26;
        Background = Brushes.Transparent;
        Cursor = Cursors.Hand;
        var track = new Border { Height = 8, CornerRadius = new CornerRadius(4), Background = Glass.Solid(Glass.W(0.14)), VerticalAlignment = VerticalAlignment.Center };
        _fill = new Border
        {
            Height = 8, CornerRadius = new CornerRadius(4), VerticalAlignment = VerticalAlignment.Center,
            HorizontalAlignment = HorizontalAlignment.Stretch, RenderTransform = _fillScale,
        };
        _thumb = new Border
        {
            Width = 18, Height = 18, CornerRadius = new CornerRadius(9), Background = Brushes.White,
            HorizontalAlignment = HorizontalAlignment.Left, VerticalAlignment = VerticalAlignment.Center,
            RenderTransform = _thumbMove,
            Effect = new System.Windows.Media.Effects.DropShadowEffect { BlurRadius = 8, ShadowDepth = 1, Opacity = 0.45 },
        };
        Children.Add(track);
        Children.Add(_fill);
        Children.Add(_thumb);
        SizeChanged += (_, _) => Layout();
        MouseLeftButtonDown += (_, e) => { CaptureMouse(); FromMouse(e); e.Handled = true; };
        MouseMove += (_, e) => { if (IsMouseCaptured) FromMouse(e); };
        MouseLeftButtonUp += (_, e) => { if (IsMouseCaptured) { ReleaseMouseCapture(); Released?.Invoke(); } e.Handled = true; };
        MouseWheel += (_, e) => { SetValue(_value + Math.Sign(e.Delta) * 0.05); Changed?.Invoke(_value); Released?.Invoke(); e.Handled = true; };
        SetValue(value);
    }

    private void FromMouse(MouseEventArgs e)
    {
        double w = Math.Max(1, ActualWidth - 18);
        SetValue((e.GetPosition(this).X - 9) / w);
        Changed?.Invoke(_value);
    }

    public void SetValue(double v)
    {
        _value = Math.Clamp(v, 0, 1);
        Layout();
    }

    private void Layout()
    {
        double w = Math.Max(1, ActualWidth - 18);
        _thumbMove.X = _value * w;
        _fillScale.ScaleX = (_value * w + 9) / Math.Max(1, ActualWidth);
        // ab 70 % wird es heiss
        var hot = Color.FromRgb(255, 90, 60);
        var end = _value > 0.7 ? Lerp(_b, hot, (_value - 0.7) / 0.3) : _b;
        _fill.Background = new LinearGradientBrush(_a, end, 0);
    }

    private static Color Lerp(Color a, Color b, double f) =>
        Color.FromRgb((byte)(a.R + (b.R - a.R) * f), (byte)(a.G + (b.G - a.G) * f), (byte)(a.B + (b.B - a.B) * f));
}
