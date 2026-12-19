using System.Runtime.InteropServices;

namespace GlasDesign;

/// Genauer Bildtakt fuer Animationen auf einem eigenen Thread.
/// DispatcherTimer laeuft unter Windows nur in ~15,6-ms-Schritten und wird vom UI-Thread aufgehalten –
/// daraus werden aus "30 Bildern/s" schnell ungleichmaessige 20 mit Rucklern. Hier wird mit einem
/// hochaufloesenden Wartezeitgeber geschlafen und dann auf den naechsten Bildaufbau von Windows (VSync)
/// gewartet, damit jedes Bild gleich lang zu sehen ist.
internal sealed class FrameClock : IDisposable
{
    private const uint CREATE_WAITABLE_TIMER_HIGH_RESOLUTION = 0x00000002;
    private const uint TIMER_ALL_ACCESS = 0x1F0003;

    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    private static extern IntPtr CreateWaitableTimerExW(IntPtr attributes, string? name, uint flags, uint access);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetWaitableTimer(IntPtr timer, ref long dueTime, int period, IntPtr completion, IntPtr arg, bool resume);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint WaitForSingleObject(IntPtr handle, uint ms);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr handle);

    [DllImport("dwmapi.dll")]
    private static extern int DwmFlush();

    private readonly IntPtr _timer;
    private readonly System.Diagnostics.Stopwatch _sw = System.Diagnostics.Stopwatch.StartNew();
    private double _due;
    private bool _dwmOk = true;
    private int _dwmFails;

    public FrameClock()
    {
        try { _timer = CreateWaitableTimerExW(IntPtr.Zero, null, CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, TIMER_ALL_ACCESS); }
        catch { _timer = IntPtr.Zero; }
    }

    /// Sekunden seit dem Start der Uhr.
    public double Now => _sw.Elapsed.TotalSeconds;

    /// Naechstes Bild erst wieder ab jetzt planen (nach einer Pause).
    public void Reset() => _due = Now;

    /// Wartet bis zum naechsten Bild bei der gewuenschten Bildrate und liefert die Zeit.
    public double WaitNext(double fps)
    {
        double period = 1.0 / Math.Max(1, fps);
        _due += period;
        double now = Now;
        // zu weit hinterher (z. B. nach einer Pause oder einem Haenger): neu einsortieren statt aufholen
        if (_due < now - period) _due = now;
        // bis kurz vor dem Termin schlafen ...
        double sleep = _due - now - 0.003;
        if (sleep > 0) Sleep(sleep);
        // ... dann auf den naechsten Bildaufbau von Windows warten -> gleichmaessige Abstaende
        if (_dwmOk)
        {
            double t0 = Now;
            bool ok;
            try { ok = DwmFlush() == 0; }
            catch { ok = false; }
            if (!ok || Now - t0 > 0.1)
            {
                // DWM antwortet nicht sinnvoll -> nur noch den Zeitgeber verwenden
                if (++_dwmFails >= 3) _dwmOk = false;
            }
        }
        else
        {
            double rest = _due - Now;
            if (rest > 0) Sleep(rest);
        }
        return Now;
    }

    private void Sleep(double seconds)
    {
        if (seconds <= 0) return;
        if (_timer != IntPtr.Zero)
        {
            long due = -(long)(seconds * 10_000_000); // relativ, in 100-ns-Schritten
            if (SetWaitableTimer(_timer, ref due, 0, IntPtr.Zero, IntPtr.Zero, false))
            {
                WaitForSingleObject(_timer, 1000);
                return;
            }
        }
        Thread.Sleep(Math.Max(1, (int)Math.Round(seconds * 1000)));
    }

    public void Dispose()
    {
        if (_timer != IntPtr.Zero) CloseHandle(_timer);
    }
}

/// Ist ein eigenes Fenster gerade ueberhaupt zu sehen? Prueft einige Punkte der Flaeche:
/// Liegt an keinem davon das Fenster selbst oben, ist es komplett verdeckt (z. B. von einem
/// maximierten Programm) – dann muss es weder animiert noch sein Glas-Hintergrund aufgenommen werden.
internal static class Occlusion
{
    [DllImport("user32.dll")]
    private static extern IntPtr WindowFromPoint(Native.POINT p);

    public static bool IsHidden(IntPtr hwnd, double insetPx)
    {
        try
        {
            if (hwnd == IntPtr.Zero || !Native.GetWindowRect(hwnd, out var r)) return false;
            int inset = (int)Math.Round(insetPx);
            int x0 = r.Left + inset, y0 = r.Top + inset, x1 = r.Right - inset - 1, y1 = r.Bottom - inset - 1;
            if (x1 <= x0 || y1 <= y0) return false;
            int cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
            Span<(int x, int y)> pts = stackalloc (int, int)[]
            {
                (cx, cy), (x0, y0), (x1, y0), (x0, y1), (x1, y1), (cx, y0), (cx, y1), (x0, cy), (x1, cy),
            };
            var scr = System.Windows.Forms.SystemInformation.VirtualScreen;
            foreach (var (x, y) in pts)
            {
                if (x < scr.Left || y < scr.Top || x >= scr.Right || y >= scr.Bottom) continue;
                var h = WindowFromPoint(new Native.POINT { X = x, Y = y });
                if (h == hwnd || (h != IntPtr.Zero && (Native.GetAncestor(h, Native.GA_ROOT) == hwnd
                    || Native.GetAncestor(h, 3 /* GA_ROOTOWNER */) == hwnd))) return false;
            }
            return true; // kein Punkt zeigt das Fenster (verdeckt oder ausserhalb des Bildschirms)
        }
        catch { return false; }
    }
}
