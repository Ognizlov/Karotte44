using System.Windows;
using System.Windows.Threading;

namespace GlasDesign;

/// Verwaltet Dock, Statusleiste, Kontrollzentrum, Taskleiste und Arbeitsbereich.
internal sealed class ShellUi : IDisposable
{
    private readonly Settings _s;
    private readonly TaskbarHider _hider = new();
    private readonly WorkArea _workArea = new();
    private readonly DispatcherTimer _timer = new() { Interval = TimeSpan.FromSeconds(1) };
    private readonly MediaService _media;
    private readonly RadioService _radios = new();

    private DockWindow? _dock;
    private StatusBarWindow? _bar;
    private ControlCenterWindow? _cc;
    private string _signature = "";
    private bool _hiddenForFullscreen;
    private bool? _hasBrightness;

    public ShellUi(Settings s)
    {
        _s = s;
        _media = new MediaService(Dispatcher.CurrentDispatcher);
        _timer.Tick += (_, _) => Tick();
        if (Backdrop.StaticMode) Backdrop.TakeSnapshot();
        _ = _media.InitAsync();
        _ = _radios.InitAsync();
        Task.Run(() => _hasBrightness = Brightness.Get() != null);
    }

    public void Apply()
    {
        try
        {
            bool on = _s.Enabled;
            bool wantBar = on && _s.ShowStatusBar;
            bool wantDock = on && _s.ShowDock;

            // Aussehen geaendert -> Fenster neu aufbauen
            string sig = $"{_s.Glass}|{_s.StrongBlur}|{_s.DockIconSize}";
            if (sig != _signature)
            {
                _signature = sig;
                CloseWindows();
            }

            if (wantBar && _bar == null)
            {
                _bar = new StatusBarWindow(_s);
                _bar.ControlCenterRequested += ToggleControlCenter;
                _bar.Show();
            }
            else if (!wantBar && _bar != null)
            {
                _bar.Close();
                _bar = null;
                _cc?.Hide();
            }

            if (wantDock && _dock == null)
            {
                _dock = new DockWindow(_s);
                _dock.Show();
            }
            else if (!wantDock && _dock != null)
            {
                _dock.Close();
                _dock = null;
            }

            if (on && _s.HideTaskbar && (wantBar || wantDock)) _hider.Hide();
            else _hider.Restore();

            UpdateWorkArea();

            if (_bar != null || _dock != null) _timer.Start();
            else _timer.Stop();
        }
        catch (Exception ex)
        {
            Log.Error("ShellUi.Apply", ex);
        }
    }

    private void UpdateWorkArea()
    {
        if (_s.Enabled && _s.ReserveSpace && (_bar != null || _dock != null))
        {
            double scale = DpiScale();
            int top = _bar != null ? (int)Math.Ceiling((_bar.TotalHeight + 4) * scale) : 0;
            int bottom = _dock != null ? (int)Math.Ceiling((_dock.TotalHeight + 4) * scale) : 0;
            _workArea.Reserve(top, bottom);
        }
        else
        {
            _workArea.Restore();
        }
    }

    private static double DpiScale()
    {
        using var g = System.Drawing.Graphics.FromHwnd(IntPtr.Zero);
        return g.DpiY / 96.0;
    }

    private void Tick()
    {
        try
        {
            _hider.Enforce();
            _workArea.Enforce();

            // Bei Vollbild (Spiele, Videos) Dock und Leiste ausblenden
            bool full = SystemActions.IsFullscreenForeground();
            if (full != _hiddenForFullscreen)
            {
                _hiddenForFullscreen = full;
                foreach (var w in new Window?[] { _bar, _dock })
                {
                    if (w == null) continue;
                    if (full) w.Hide();
                    else w.Show();
                }
            }
        }
        catch (Exception ex)
        {
            Log.Error("ShellUi.Tick", ex);
        }
    }

    public void ToggleControlCenter()
    {
        try
        {
            _cc ??= new ControlCenterWindow(_s, _media, _radios, _hasBrightness == true);
            if (_cc.IsVisible)
            {
                _cc.Hide();
                return;
            }
            // Der Klick auf die Leiste hat das Zentrum gerade geschlossen -> nicht sofort wieder oeffnen
            if ((DateTime.Now - _cc.LastHidden).TotalMilliseconds < 350) return;

            double top = _bar != null ? _bar.SurfaceTop + _bar.SurfaceHeight + 8 : 8;
            _cc.ShowAt(SystemParameters.PrimaryScreenWidth - _cc.SurfaceWidth - 8, top);
        }
        catch (Exception ex)
        {
            Log.Error("ControlCenter", ex);
        }
    }

    private void CloseWindows()
    {
        _bar?.Close();
        _bar = null;
        _dock?.Close();
        _dock = null;
        _cc?.Close();
        _cc = null;
    }

    public void Dispose()
    {
        _timer.Stop();
        CloseWindows();
        _workArea.Restore();
        _hider.Restore();
    }

    /// Notfall-Wiederherstellung (z. B. bei Absturz).
    public void EmergencyRestore()
    {
        try { _workArea.Restore(); } catch { }
        try { _hider.Restore(); } catch { }
    }
}
