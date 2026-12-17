using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Effects;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using static GlasDesign.Native;

namespace GlasDesign;

/// Schliess-Animation fuer normale Programmfenster: Wenn ein Fenster verschwindet, zeigen wir
/// an seiner Stelle ein Bild davon, das kurz "aufploppt", schrumpft, nach unten sinkt,
/// verschwimmt und ausblendet.
///
/// Ein geschlossenes Fenster kann man nicht mehr fotografieren. Deshalb merken wir uns ein Bild
/// des Vordergrundfensters: beim Wechsel in den Vordergrund, nach dem Verschieben, alle paar
/// Sekunden und genau dann, wenn auf das X geklickt oder Alt+F4 gedrueckt wird.
internal sealed class CloseAnimator : IDisposable
{
    private const uint EVENT_SYSTEM_FOREGROUND = 0x0003;
    private const uint EVENT_SYSTEM_MOVESIZEEND = 0x000B;
    private const uint EVENT_OBJECT_DESTROY = 0x8001;
    private const uint EVENT_OBJECT_HIDE = 0x8003;
    private const int DWMWA_EXTENDED_FRAME_BOUNDS = 9;

    [DllImport("dwmapi.dll")]
    private static extern int DwmGetWindowAttribute(IntPtr hwnd, int attr, out RECT value, int size);

    private readonly Dispatcher _ui = Dispatcher.CurrentDispatcher;
    private readonly WinEventDelegate _fgProc, _moveProc, _objProc;
    private IntPtr _fgHook, _moveHook, _objHook;
    private uint _objPid;
    private readonly DispatcherTimer _refresh = new() { Interval = TimeSpan.FromSeconds(5) };

    /// Sparmodus: seltener im Hintergrund fotografieren.
    public bool Eco { set => _refresh.Interval = TimeSpan.FromSeconds(value ? 15 : 5); }
    private readonly DispatcherTimer _delayed = new() { Interval = TimeSpan.FromMilliseconds(450) };
    private CloseFxWindow? _fx;
    private bool _enabled;

    // --- zuletzt fotografiertes Fenster (Zugriff nur unter _sync) ---
    private readonly object _sync = new();
    private IntPtr _tracked;          // Vordergrundfenster, das wir beobachten
    private RECT _trackedRect;        // sichtbarer Rahmen (ohne unsichtbare Raender)
    private IntPtr _shotHwnd;
    private RECT _shotRect;
    private bool _shotZoomed;
    private long _shotTick;
    private IntPtr _dc, _dib, _bits;
    private int _dibW, _dibH;
    private IntPtr _lastPlayed;
    private long _lastPlayedTick;

    public CloseAnimator()
    {
        _fgProc = (_, _, h, _, _, _, _) => OnForeground(h);
        _moveProc = (_, _, h, idObj, _, _, _) => { if (idObj == 0 && h == Volatile.Read(ref _tracked)) ScheduleShot(200); };
        _objProc = OnObjectEvent;
        _refresh.Tick += (_, _) => ShotAsync();
        _delayed.Tick += (_, _) =>
        {
            _delayed.Stop();
            ShotAsync();
        };
    }

    public bool Enabled
    {
        get => _enabled;
        set
        {
            if (value == _enabled) return;
            _enabled = value;
            if (value) Start();
            else Stop();
        }
    }

    private void Start()
    {
        try
        {
            _fgHook = SetWinEventHook(EVENT_SYSTEM_FOREGROUND, EVENT_SYSTEM_FOREGROUND, IntPtr.Zero, _fgProc, 0, 0, WINEVENT_OUTOFCONTEXT);
            _moveHook = SetWinEventHook(EVENT_SYSTEM_MOVESIZEEND, EVENT_SYSTEM_MOVESIZEEND, IntPtr.Zero, _moveProc, 0, 0, WINEVENT_OUTOFCONTEXT);
            InputTracker.Start();
            InputTracker.LeftButtonDown += OnLeftDown;
            InputTracker.AltF4 += OnAltF4;
            _refresh.Start();
            OnForeground(GetForegroundWindow());
        }
        catch (Exception ex)
        {
            Log.Error("Schließ-Animation", ex);
        }
    }

    private void Stop()
    {
        InputTracker.LeftButtonDown -= OnLeftDown;
        InputTracker.AltF4 -= OnAltF4;
        _refresh.Stop();
        _delayed.Stop();
        if (_fgHook != IntPtr.Zero) UnhookWinEvent(_fgHook);
        if (_moveHook != IntPtr.Zero) UnhookWinEvent(_moveHook);
        if (_objHook != IntPtr.Zero) UnhookWinEvent(_objHook);
        _fgHook = _moveHook = _objHook = IntPtr.Zero;
        _objPid = 0;
        lock (_sync)
        {
            _tracked = IntPtr.Zero;
            _shotHwnd = IntPtr.Zero;
            FreeDib();
        }
        _fx?.Close();
        _fx = null;
    }

    // ------------------------------------------------------------------
    // Welches Fenster beobachten?
    // ------------------------------------------------------------------

    private static bool Trackable(IntPtr h, out RECT r)
    {
        r = default;
        if (h == IntPtr.Zero || !IsWindowVisible(h) || IsIconic(h) || IsCloaked(h)) return false;
        if (AppWindows.IsOwn(h) || SystemActions.IsDesktopLike(h) || SystemActions.IsShellUiActive()) return false;
        if (GetAncestor(h, 2 /* GA_ROOT */) != h) return false;
        long ex = GetWindowLongPtr(h, GWL_EXSTYLE).ToInt64();
        if ((ex & WS_EX_TOOLWINDOW) != 0) return false;
        string cls = ClassName(h);
        if (cls is "#32768" or "MultitaskingViewFrame" or "ForegroundStaging" or "XamlExplorerHostIslandWindow") return false;
        // Spiele und Videos im Vollbild nicht fotografieren (kostet dort nur Leistung)
        if (SystemActions.IsD3DFullscreen() || SystemActions.IsTrueFullscreenForeground(out _)) return false;
        if (!VisibleRect(h, out r)) return false;
        return r.Width >= 220 && r.Height >= 160;
    }

    private static bool VisibleRect(IntPtr h, out RECT r)
    {
        if (DwmGetWindowAttribute(h, DWMWA_EXTENDED_FRAME_BOUNDS, out r, Marshal.SizeOf<RECT>()) == 0 && r.Width > 0) return true;
        return GetWindowRect(h, out r);
    }

    private void OnForeground(IntPtr h)
    {
        try
        {
            if (!_enabled) return;
            if (!Trackable(h, out var r))
            {
                // Desktop/eigene Fenster: das bisher beobachtete Fenster behalten
                if (AppWindows.IsOwn(h) || SystemActions.IsDesktopLike(h)) return;
                Volatile.Write(ref _tracked, IntPtr.Zero);
                return;
            }
            lock (_sync)
            {
                _tracked = h;
                _trackedRect = r;
            }
            GetWindowThreadProcessId(h, out uint pid);
            if (pid != _objPid)
            {
                // Nur Ereignisse dieses Programms empfangen (spart Leistung)
                if (_objHook != IntPtr.Zero) UnhookWinEvent(_objHook);
                _objHook = SetWinEventHook(EVENT_OBJECT_DESTROY, EVENT_OBJECT_HIDE, IntPtr.Zero, _objProc, pid, 0, WINEVENT_OUTOFCONTEXT);
                _objPid = pid;
            }
            ScheduleShot(450);
        }
        catch (Exception ex)
        {
            Log.Error("Schließ-Animation.Vordergrund", ex);
        }
    }

    private void ScheduleShot(int ms)
    {
        _delayed.Stop();
        _delayed.Interval = TimeSpan.FromMilliseconds(ms);
        _delayed.Start();
    }

    private void ShotAsync()
    {
        var h = Volatile.Read(ref _tracked);
        if (h == IntPtr.Zero || !_enabled) return;
        if (_fx?.IsPlaying == true) return;
        // nur das aktuelle Vordergrundfenster, nie waehrend eines Spiels
        if (GetForegroundWindow() != h || SystemActions.IsD3DFullscreen()) return;
        ThreadPool.QueueUserWorkItem(_ => Shot(h));
    }

    // ------------------------------------------------------------------
    // Klick aufs X / Alt+F4: genau jetzt noch ein frisches Bild machen (Hook-Thread, muss schnell sein)
    // ------------------------------------------------------------------

    private void OnLeftDown(int x, int y)
    {
        IntPtr h;
        RECT r;
        lock (_sync)
        {
            h = _tracked;
            r = _trackedRect;
        }
        if (h == IntPtr.Zero) return;
        // Bereich der Fensterknoepfe oben rechts (Schliessen, auch Minimieren/Maximieren)
        if (x < r.Right - 150 || x > r.Right + 2 || y < r.Top - 2 || y > r.Top + 50) return;
        if (GetForegroundWindow() != h) return;
        Shot(h);
    }

    private void OnAltF4()
    {
        var h = Volatile.Read(ref _tracked);
        if (h != IntPtr.Zero && GetForegroundWindow() == h) Shot(h);
    }

    /// Bild des Fensters so aufnehmen, wie es auf dem Bildschirm zu sehen ist.
    private void Shot(IntPtr h)
    {
        try
        {
            if (!IsWindowVisible(h) || IsIconic(h) || !VisibleRect(h, out var r)) return;
            // auf den Bildschirm begrenzen (maximierte Fenster ragen ein paar Pixel heraus)
            var scr = System.Windows.Forms.Screen.FromHandle(h).Bounds;
            r.Left = Math.Max(r.Left, scr.Left);
            r.Top = Math.Max(r.Top, scr.Top);
            r.Right = Math.Min(r.Right, scr.Right);
            r.Bottom = Math.Min(r.Bottom, scr.Bottom);
            int w = r.Width, hh = r.Height;
            if (w < 100 || hh < 80) return;
            // sehr grosse Fenster (4K) in halber Aufloesung – reicht fuer die Animation
            double f = Math.Max(w, hh) > 2600 ? 0.5 : 1.0;
            int dw = (int)(w * f), dh = (int)(hh * f);
            bool zoomed = IsZoomed(h);
            lock (_sync)
            {
                if (!EnsureDib(dw, dh)) return;
                IntPtr screen = GetDC(IntPtr.Zero);
                try
                {
                    IntPtr old = SelectObject(_dc, _dib);
                    SetStretchBltMode(_dc, f < 1 ? HALFTONE : 3 /* COLORONCOLOR */);
                    if (f < 1) SetBrushOrgEx(_dc, 0, 0, IntPtr.Zero);
                    StretchBlt(_dc, 0, 0, dw, dh, screen, r.Left, r.Top, w, hh, SRCCOPY);
                    GdiFlush();
                    SelectObject(_dc, old);
                }
                finally
                {
                    ReleaseDC(IntPtr.Zero, screen);
                }
                _shotHwnd = h;
                _shotRect = r;
                _shotZoomed = zoomed;
                _shotTick = Environment.TickCount64;
            }
        }
        catch (Exception ex)
        {
            Log.Error("Schließ-Animation.Bild", ex);
        }
    }

    private bool EnsureDib(int w, int h)
    {
        if (_dib != IntPtr.Zero && _dibW == w && _dibH == h) return true;
        FreeDib();
        IntPtr screen = GetDC(IntPtr.Zero);
        _dc = CreateCompatibleDC(screen);
        ReleaseDC(IntPtr.Zero, screen);
        var bmi = new BITMAPINFOHEADER
        {
            biSize = Marshal.SizeOf<BITMAPINFOHEADER>(),
            biWidth = w,
            biHeight = -h, // von oben nach unten
            biPlanes = 1,
            biBitCount = 32,
        };
        _dib = CreateDIBSection(_dc, ref bmi, 0, out _bits, IntPtr.Zero, 0);
        if (_dib == IntPtr.Zero)
        {
            FreeDib();
            return false;
        }
        _dibW = w;
        _dibH = h;
        return true;
    }

    private void FreeDib()
    {
        if (_dib != IntPtr.Zero) DeleteObject(_dib);
        if (_dc != IntPtr.Zero) DeleteDC(_dc);
        _dib = _dc = _bits = IntPtr.Zero;
        _dibW = _dibH = 0;
        _shotHwnd = IntPtr.Zero;
    }

    // ------------------------------------------------------------------
    // Fenster verschwindet -> Animation abspielen
    // ------------------------------------------------------------------

    private void OnObjectEvent(IntPtr hook, uint evt, IntPtr h, int idObject, int idChild, uint thread, uint time)
    {
        if (idObject != 0 || idChild != 0 || h == IntPtr.Zero) return;
        if (evt != EVENT_OBJECT_HIDE && evt != EVENT_OBJECT_DESTROY) return;
        try
        {
            if (!_enabled) return;
            BitmapSource? bmp = null;
            RECT r;
            bool zoomed;
            lock (_sync)
            {
                if (h != _shotHwnd || _bits == IntPtr.Zero) return;
                if (Environment.TickCount64 - _shotTick > 30_000) return; // zu altes Bild
                if (h == _lastPlayed && Environment.TickCount64 - _lastPlayedTick < 1500) return; // Hide + Destroy nur einmal
                // Wurde das Fenster seit dem Bild verschoben (z. B. Win+Pfeil)? Dann lieber keine Animation an falscher Stelle.
                if (evt == EVENT_OBJECT_HIDE && VisibleRect(h, out var now))
                {
                    var scr = System.Windows.Forms.Screen.FromHandle(h).Bounds;
                    int nl = Math.Max(now.Left, scr.Left), nt = Math.Max(now.Top, scr.Top);
                    if (Math.Abs(nl - _shotRect.Left) > 24 || Math.Abs(nt - _shotRect.Top) > 24) return;
                }
                r = _shotRect;
                zoomed = _shotZoomed;
                int stride = _dibW * 4;
                bmp = BitmapSource.Create(_dibW, _dibH, 96, 96, PixelFormats.Bgr32, null, _bits, stride * _dibH, stride);
                bmp.Freeze();
                _lastPlayed = h;
                _lastPlayedTick = Environment.TickCount64;
                _shotHwnd = IntPtr.Zero;
                if (_tracked == h) _tracked = IntPtr.Zero;
            }
            _fx ??= new CloseFxWindow();
            _fx.Play(bmp, r, zoomed ? 0 : 8);
        }
        catch (Exception ex)
        {
            Log.Error("Schließ-Animation.Abspielen", ex);
        }
    }

    /// Fuer den Testlauf: Animation mit einem Bild des Bildschirmausschnitts zeigen.
    public void Demo()
    {
        try
        {
            var sb = System.Windows.Forms.Screen.PrimaryScreen!.Bounds;
            int w = sb.Width * 6 / 10, h = sb.Height * 6 / 10;
            int x = sb.Left + (sb.Width - w) / 2, y = sb.Top + (sb.Height - h) / 2 - sb.Height / 12;
            var r = new RECT { Left = x, Top = y, Right = x + w, Bottom = y + h };
            var bmp = new RenderTargetBitmap(r.Width, r.Height, 96, 96, PixelFormats.Pbgra32);
            var dv = new DrawingVisual();
            using (var dc = dv.RenderOpen())
            {
                var grad = new LinearGradientBrush(Color.FromRgb(40, 60, 120), Color.FromRgb(160, 60, 140), 30);
                dc.DrawRectangle(grad, null, new Rect(0, 0, r.Width, r.Height));
                dc.DrawRectangle(new SolidColorBrush(Color.FromRgb(32, 32, 36)), null, new Rect(0, 0, r.Width, 40));
                var ft = new FormattedText("Demo-Fenster wird geschlossen", System.Globalization.CultureInfo.CurrentCulture,
                    FlowDirection.LeftToRight, new Typeface("Segoe UI"), 36, Brushes.White, 1.0);
                dc.DrawText(ft, new Point(40, r.Height * 0.35));
            }
            bmp.Render(dv);
            bmp.Freeze();
            _fx ??= new CloseFxWindow();
            _fx.Play(bmp, r, 8, slow: true);
        }
        catch (Exception ex)
        {
            Log.Error("Schließ-Animation.Demo", ex);
        }
    }

    public void Dispose()
    {
        Enabled = false;
        _fx?.Close();
        _fx = null;
    }
}

/// Durchsichtiges, klick-durchlaessiges Fenster, das die Animation zeigt.
internal sealed class CloseFxWindow : Window
{
    private readonly Image _img = new() { Stretch = Stretch.Fill };
    private readonly Border _sheen = new() { IsHitTestVisible = false };
    private readonly Grid _root = new();
    private readonly ScaleTransform _st = new(1, 1);
    private readonly TranslateTransform _tt = new();
    private readonly BlurEffect _blur = new() { Radius = 0, KernelType = KernelType.Gaussian, RenderingBias = RenderingBias.Performance };
    private IntPtr _hwnd;
    private double _radius = 8;

    public bool IsPlaying { get; private set; }

    public CloseFxWindow()
    {
        WindowStyle = WindowStyle.None;
        AllowsTransparency = true;
        Background = Brushes.Transparent;
        ShowInTaskbar = false;
        ShowActivated = false;
        Topmost = true;
        ResizeMode = ResizeMode.NoResize;
        Width = 10;
        Height = 10;
        Left = -20000;
        Top = -20000;

        _sheen.Background = new LinearGradientBrush(
            new GradientStopCollection
            {
                new(Color.FromArgb(0, 255, 255, 255), 0.0),
                new(Color.FromArgb(70, 255, 255, 255), 0.45),
                new(Color.FromArgb(0, 255, 255, 255), 1.0),
            }, new Point(0, 0), new Point(1, 1));
        _sheen.Opacity = 0;
        _root.Children.Add(_img);
        _root.Children.Add(_sheen);
        _root.RenderTransformOrigin = new Point(0.5, 0.55);
        _root.RenderTransform = new TransformGroup { Children = { _st, _tt } };
        _root.Effect = _blur;
        _root.SizeChanged += (_, _) => UpdateClip();
        Content = _root;

        SourceInitialized += (_, _) =>
        {
            _hwnd = new WindowInteropHelper(this).Handle;
            long ex = GetWindowLongPtr(_hwnd, GWL_EXSTYLE).ToInt64();
            ex |= WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE | 0x20 /* WS_EX_TRANSPARENT */;
            SetWindowLongPtr(_hwnd, GWL_EXSTYLE, (IntPtr)ex);
            // nicht in Bildschirmaufnahmen (z. B. unser eigenes Glas) auftauchen
            if (!Backdrop.NoExclude) SetWindowDisplayAffinity(_hwnd, WDA_EXCLUDEFROMCAPTURE);
        };
    }

    private void UpdateClip()
    {
        var w = _root.ActualWidth;
        var h = _root.ActualHeight;
        if (w <= 0 || h <= 0) return;
        _img.Clip = new RectangleGeometry(new Rect(0, 0, w, h), _radius, _radius);
        _sheen.Clip = _img.Clip;
    }

    public void Play(BitmapSource bmp, RECT r, double radius, bool slow = false)
    {
        _radius = radius;
        _img.Source = bmp;
        // Animationen zuruecksetzen
        _st.BeginAnimation(ScaleTransform.ScaleXProperty, null);
        _st.BeginAnimation(ScaleTransform.ScaleYProperty, null);
        _tt.BeginAnimation(TranslateTransform.YProperty, null);
        _root.BeginAnimation(OpacityProperty, null);
        _blur.BeginAnimation(BlurEffect.RadiusProperty, null);
        _sheen.BeginAnimation(OpacityProperty, null);
        _st.ScaleX = _st.ScaleY = 1;
        _tt.Y = 0;
        _root.Opacity = 1;
        _blur.Radius = 0;

        if (!IsVisible) Show();
        // Position in echten Bildschirmpixeln setzen (unabhaengig von der DPI-Skalierung)
        SetWindowPos(_hwnd, new IntPtr(-1) /* HWND_TOPMOST */, r.Left, r.Top, r.Width, r.Height, SWP_NOACTIVATE | 0x0040 /* SWP_SHOWWINDOW */);
        UpdateLayout();
        UpdateClip();
        IsPlaying = true;

        double k = slow ? 8.0 : 1.0;
        var total = TimeSpan.FromMilliseconds(340 * k);
        var pop = KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(70 * k));
        var ease = new CubicEase { EasingMode = EasingMode.EaseIn };

        var scale = new DoubleAnimationUsingKeyFrames { Duration = total };
        scale.KeyFrames.Add(new LinearDoubleKeyFrame(1.0, KeyTime.FromTimeSpan(TimeSpan.Zero)));
        scale.KeyFrames.Add(new EasingDoubleKeyFrame(1.018, pop, new QuadraticEase { EasingMode = EasingMode.EaseOut }));
        scale.KeyFrames.Add(new EasingDoubleKeyFrame(0.82, KeyTime.FromTimeSpan(total), ease));

        var drop = new DoubleAnimation(0, Math.Max(24, ActualHeight * 0.06), total) { EasingFunction = ease };

        var fade = new DoubleAnimationUsingKeyFrames { Duration = total };
        fade.KeyFrames.Add(new LinearDoubleKeyFrame(1.0, KeyTime.FromTimeSpan(TimeSpan.Zero)));
        fade.KeyFrames.Add(new LinearDoubleKeyFrame(1.0, KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(90 * k))));
        fade.KeyFrames.Add(new EasingDoubleKeyFrame(0.0, KeyTime.FromTimeSpan(total), new QuadraticEase { EasingMode = EasingMode.EaseIn }));

        var blur = new DoubleAnimation(0, 18, total) { EasingFunction = ease };

        var sheen = new DoubleAnimationUsingKeyFrames { Duration = total };
        sheen.KeyFrames.Add(new LinearDoubleKeyFrame(0, KeyTime.FromTimeSpan(TimeSpan.Zero)));
        sheen.KeyFrames.Add(new EasingDoubleKeyFrame(1, KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(110 * k)), new QuadraticEase()));
        sheen.KeyFrames.Add(new LinearDoubleKeyFrame(0, KeyTime.FromTimeSpan(total)));

        fade.Completed += (_, _) =>
        {
            IsPlaying = false;
            _img.Source = null;
            Hide();
        };

        _st.BeginAnimation(ScaleTransform.ScaleXProperty, scale);
        _st.BeginAnimation(ScaleTransform.ScaleYProperty, scale);
        _tt.BeginAnimation(TranslateTransform.YProperty, drop);
        _blur.BeginAnimation(BlurEffect.RadiusProperty, blur);
        _sheen.BeginAnimation(OpacityProperty, sheen);
        _root.BeginAnimation(OpacityProperty, fade);
    }
}
