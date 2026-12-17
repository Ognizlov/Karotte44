using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;
using System.Windows.Forms;

namespace GlasDesign;

/// Ein Messwert des Leistungsmonitors (Prozent beziehen sich auf den ganzen PC).
internal sealed record PerfSnapshot(
    double AppCpu, double AppGpu, double AppRamMb, double AppPrivateMb, int Threads, int Handles,
    double SysCpu, double SysGpu, double SysRamUsedMb, double SysRamTotalMb,
    double DwmCpu, double DwmGpu, bool HasGpu);

/// Misst im Hintergrund alle 1,5 s, wie viel CPU, Grafikkarte und Arbeitsspeicher GlasDesign
/// und der ganze PC gerade brauchen. Laeuft nur, solange der Leistungsmonitor offen ist.
internal sealed class PerfSampler : IDisposable
{
    [StructLayout(LayoutKind.Sequential)]
    private struct FILETIME
    {
        public uint Low, High;
        public readonly ulong Value => ((ulong)High << 32) | Low;
    }

    [DllImport("kernel32.dll")]
    private static extern bool GetSystemTimes(out FILETIME idle, out FILETIME kernel, out FILETIME user);

    [StructLayout(LayoutKind.Sequential)]
    private struct MEMORYSTATUSEX
    {
        public uint dwLength, dwMemoryLoad;
        public ulong ullTotalPhys, ullAvailPhys, ullTotalPageFile, ullAvailPageFile, ullTotalVirtual, ullAvailVirtual, ullAvailExtendedVirtual;
    }

    [DllImport("kernel32.dll")]
    private static extern bool GlobalMemoryStatusEx(ref MEMORYSTATUSEX m);

    public event Action<PerfSnapshot>? Updated;
    public PerfSnapshot? Last { get; private set; }
    private readonly CancellationTokenSource _cts = new();

    public PerfSampler()
    {
        Task.Run(Loop);
    }

    private async Task Loop()
    {
        using var me = Process.GetCurrentProcess();
        int cores = Math.Max(1, Environment.ProcessorCount);
        int myPid = me.Id;
        ulong pIdle = 0, pBusy = 0;
        TimeSpan pApp = TimeSpan.Zero, pDwm = TimeSpan.Zero;
        long pTick = 0;
        Process? dwm = null;
        PerformanceCounterCategory? gpuCat = null;
        var prevGpu = new Dictionary<string, CounterSample>();
        try
        {
            if (PerformanceCounterCategory.Exists("GPU Engine")) gpuCat = new PerformanceCounterCategory("GPU Engine");
        }
        catch (Exception ex) { Log.Error("Leistung.GPU", ex); }

        bool first = true;
        while (!_cts.IsCancellationRequested)
        {
            try
            {
                long tick = Stopwatch.GetTimestamp();
                double wallMs = pTick == 0 ? 0 : (tick - pTick) * 1000.0 / Stopwatch.Frequency;
                pTick = tick;

                // --- CPU gesamt ---
                double sysCpu = 0;
                if (GetSystemTimes(out var fi, out var fk, out var fu))
                {
                    ulong idle = fi.Value, busy = fk.Value + fu.Value; // Kernel enthaelt Leerlauf
                    ulong dIdle = idle - pIdle, dTotal = busy - pBusy;
                    if (pBusy != 0 && dTotal > 0) sysCpu = Math.Clamp(100.0 * (1.0 - (double)dIdle / dTotal), 0, 100);
                    pIdle = idle;
                    pBusy = busy;
                }

                // --- GlasDesign ---
                me.Refresh();
                var app = me.TotalProcessorTime;
                double appCpu = wallMs > 0 ? Math.Clamp((app - pApp).TotalMilliseconds / (wallMs * cores) * 100.0, 0, 100) : 0;
                pApp = app;

                // --- Fenster-Darstellung von Windows (dwm.exe: zeichnet das Glas der Fenster) ---
                double dwmCpu = 0;
                int dwmPid = -1;
                try
                {
                    if (dwm == null || dwm.HasExited)
                    {
                        dwm?.Dispose();
                        var all = Process.GetProcessesByName("dwm");
                        dwm = all.FirstOrDefault(p => p.SessionId == me.SessionId) ?? all.FirstOrDefault();
                        foreach (var p in all) if (p != dwm) p.Dispose();
                        pDwm = TimeSpan.Zero;
                    }
                    if (dwm != null)
                    {
                        dwmPid = dwm.Id;
                        var t = dwm.TotalProcessorTime;
                        if (pDwm != TimeSpan.Zero && wallMs > 0)
                            dwmCpu = Math.Clamp((t - pDwm).TotalMilliseconds / (wallMs * cores) * 100.0, 0, 100);
                        pDwm = t;
                    }
                }
                catch { }

                // --- Grafikkarte (wie im Task-Manager: am staerksten belastete Engine) ---
                double sysGpu = 0, appGpu = 0, dwmGpu = 0;
                if (gpuCat != null)
                {
                    try
                    {
                        var data = gpuCat.ReadCategory();
                        var util = data["Utilization Percentage"];
                        var next = new Dictionary<string, CounterSample>(prevGpu.Count + 16);
                        var engTotal = new Dictionary<string, double>();
                        var engApp = new Dictionary<string, double>();
                        var engDwm = new Dictionary<string, double>();
                        if (util != null)
                        {
                            foreach (InstanceData d in util.Values)
                            {
                                string name = d.InstanceName;
                                var s = d.Sample;
                                next[name] = s;
                                if (!prevGpu.TryGetValue(name, out var old)) continue;
                                double v = CounterSample.Calculate(old, s);
                                if (!(v > 0) || double.IsInfinity(v)) continue;
                                int li = name.IndexOf("luid_", StringComparison.Ordinal);
                                string eng = li >= 0 ? name[li..] : name;
                                engTotal[eng] = engTotal.GetValueOrDefault(eng) + v;
                                int pid = ParsePid(name);
                                if (pid == myPid) engApp[eng] = engApp.GetValueOrDefault(eng) + v;
                                else if (pid == dwmPid) engDwm[eng] = engDwm.GetValueOrDefault(eng) + v;
                            }
                        }
                        prevGpu = next;
                        sysGpu = Math.Min(100, engTotal.Count > 0 ? engTotal.Values.Max() : 0);
                        appGpu = Math.Min(100, engApp.Count > 0 ? engApp.Values.Max() : 0);
                        dwmGpu = Math.Min(100, engDwm.Count > 0 ? engDwm.Values.Max() : 0);
                    }
                    catch (Exception ex)
                    {
                        Log.Error("Leistung.GPU", ex);
                        gpuCat = null;
                    }
                }

                // --- Arbeitsspeicher ---
                var ms = new MEMORYSTATUSEX { dwLength = (uint)Marshal.SizeOf<MEMORYSTATUSEX>() };
                double totalMb = 0, usedMb = 0;
                if (GlobalMemoryStatusEx(ref ms))
                {
                    totalMb = ms.ullTotalPhys / 1048576.0;
                    usedMb = (ms.ullTotalPhys - ms.ullAvailPhys) / 1048576.0;
                }

                if (!first)
                {
                    var snap = new PerfSnapshot(
                        appCpu, appGpu, me.WorkingSet64 / 1048576.0, me.PrivateMemorySize64 / 1048576.0,
                        me.Threads.Count, me.HandleCount,
                        sysCpu, sysGpu, usedMb, totalMb, dwmCpu, dwmGpu, gpuCat != null);
                    Last = snap;
                    Updated?.Invoke(snap);
                }
                first = false;
            }
            catch (Exception ex)
            {
                Log.Error("Leistung", ex);
            }
            try { await Task.Delay(first ? 400 : 1500, _cts.Token); }
            catch { break; }
        }
        dwm?.Dispose();
    }

    private static int ParsePid(string name)
    {
        // "pid_1234_luid_0x..._phys_0_eng_0_engtype_3D"
        if (!name.StartsWith("pid_", StringComparison.Ordinal)) return -1;
        int end = name.IndexOf('_', 4);
        return end > 4 && int.TryParse(name.AsSpan(4, end - 4), out int pid) ? pid : -1;
    }

    public void Dispose()
    {
        _cts.Cancel();
    }
}

/// Kurze Momentaufnahme der PC-Auslastung (fuer den KI-Assistenten).
internal static class SystemLoad
{
    [StructLayout(LayoutKind.Sequential)]
    private struct FILETIME
    {
        public uint Low, High;
        public readonly ulong Value => ((ulong)High << 32) | Low;
    }

    [DllImport("kernel32.dll")]
    private static extern bool GetSystemTimes(out FILETIME idle, out FILETIME kernel, out FILETIME user);

    [StructLayout(LayoutKind.Sequential)]
    private struct MEMORYSTATUSEX
    {
        public uint dwLength, dwMemoryLoad;
        public ulong ullTotalPhys, ullAvailPhys, ullTotalPageFile, ullAvailPageFile, ullTotalVirtual, ullAvailVirtual, ullAvailExtendedVirtual;
    }

    [DllImport("kernel32.dll")]
    private static extern bool GlobalMemoryStatusEx(ref MEMORYSTATUSEX m);

    public static async Task<double> CpuPercentAsync()
    {
        if (!GetSystemTimes(out var i1, out var k1, out var u1)) return 0;
        await Task.Delay(300);
        if (!GetSystemTimes(out var i2, out var k2, out var u2)) return 0;
        ulong idle = i2.Value - i1.Value, total = (k2.Value - k1.Value) + (u2.Value - u1.Value);
        return total == 0 ? 0 : Math.Clamp(100.0 * (1 - (double)idle / total), 0, 100);
    }

    public static (double usedGb, double totalGb) Ram()
    {
        var m = new MEMORYSTATUSEX { dwLength = (uint)Marshal.SizeOf<MEMORYSTATUSEX>() };
        if (!GlobalMemoryStatusEx(ref m)) return (0, 0);
        return ((m.ullTotalPhys - m.ullAvailPhys) / 1073741824.0, m.ullTotalPhys / 1073741824.0);
    }
}

/// Admin-Modus: Passwortabfrage und Leistungsmonitor.
internal static class AdminMode
{
    private const string Password = "0000";
    public static bool Unlocked { get; private set; }
    private static PerformanceForm? _form;

    public static void Open(IWin32Window? owner, Settings s, Action apply)
    {
        if (!Unlocked)
        {
            var pw = Dialogs.Input("Admin-Modus", "Passwort eingeben:", "", password: true);
            if (pw == null) return;
            if (pw.Trim() != Password)
            {
                MessageBox.Show(owner, "Falsches Passwort.", "GlasDesign – Admin-Modus", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            Unlocked = true;
        }
        ShowMonitor(s, apply);
    }

    public static void CloseMonitor() => _form?.Close();

    public static void ShowMonitor(Settings s, Action apply)
    {
        if (_form is { IsDisposed: false })
        {
            if (_form.WindowState == FormWindowState.Minimized) _form.WindowState = FormWindowState.Normal;
            _form.Activate();
            return;
        }
        _form = new PerformanceForm(s, apply);
        _form.FormClosed += (_, _) => _form = null;
        _form.Show();
        _form.Activate();
    }
}

/// Dunkles Fenster mit Live-Werten: was braucht GlasDesign, was der ganze PC – und wie viel
/// Leistung haettest du ohne GlasDesign. "Vergleich messen" schaltet die Effekte kurz ab und misst echt.
internal sealed class PerformanceForm : Form
{
    private static readonly Color Bg = Color.FromArgb(24, 24, 28);
    private static readonly Color Card = Color.FromArgb(38, 38, 44);
    private static readonly Color Fg = Color.FromArgb(240, 240, 245);
    private static readonly Color Dim = Color.FromArgb(150, 150, 162);
    private static readonly Color Blue = Color.FromArgb(96, 180, 255);
    private static readonly Color Pink = Color.FromArgb(255, 110, 190);
    private static readonly Color Green = Color.FromArgb(90, 220, 150);
    private static readonly Color Track = Color.FromArgb(60, 60, 68);

    private const int W = 700, H = 880;

    private readonly Settings _s;
    private readonly Action _apply;
    private readonly PerfSampler _sampler = new();
    private readonly PerfView _view;
    private readonly Button _measure;
    private readonly List<PerfSnapshot> _collect = new();
    private bool _collecting;
    private CancellationTokenSource? _measureCts;

    public PerformanceForm(Settings s, Action apply)
    {
        _s = s;
        _apply = apply;
        Text = "GlasDesign – Leistungsmonitor (Admin)";
        try { Icon = TrayIcons.AppIcon; } catch { }
        BackColor = Bg;
        ForeColor = Fg;
        Font = new Font("Segoe UI", 10f);
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        AutoScaleMode = AutoScaleMode.None;
        AutoScroll = true;

        _view = new PerfView(this) { Location = new Point(0, 0) };
        Controls.Add(_view);

        _measure = new Button
        {
            Text = "Vergleich messen (ca. 25 s)",
            FlatStyle = FlatStyle.Flat,
            BackColor = Blue,
            ForeColor = Color.Black,
            Font = new Font("Segoe UI Semibold", 10f),
            Cursor = Cursors.Hand,
        };
        _measure.FlatAppearance.BorderSize = 0;
        _measure.Click += async (_, _) => await MeasureAsync();
        _view.Controls.Add(_measure);

        _sampler.Updated += snap =>
        {
            try
            {
                if (IsDisposed || !IsHandleCreated) return;
                BeginInvoke(() => OnSample(snap));
            }
            catch { }
        };
    }

    protected override void OnHandleCreated(EventArgs e)
    {
        base.OnHandleCreated(e);
        Native.SetDwmInt(Handle, Native.DWMWA_USE_IMMERSIVE_DARK_MODE, 1);
    }

    protected override void OnLoad(EventArgs e)
    {
        base.OnLoad(e);
        double scale = DeviceDpi / 96.0;
        _view.Scale = scale;
        _view.Size = new Size((int)(W * scale), (int)(H * scale));
        _measure.Bounds = new Rectangle((int)(W * scale - 270 * scale), (int)(H * scale - 64 * scale), (int)(246 * scale), (int)(38 * scale));
        var area = Screen.FromControl(this).WorkingArea;
        int cw = _view.Width + SystemInformation.VerticalScrollBarWidth;
        int ch = Math.Min(_view.Height, (int)(area.Height * 0.9));
        ClientSize = new Size(Math.Min(cw, area.Width - 20), ch);
        CenterToScreen();
    }

    private void OnSample(PerfSnapshot snap)
    {
        _view.Push(snap);
        if (_collecting) _collect.Add(snap);
    }

    /// Echter Vergleich: erst mit Effekten messen, dann GlasDesign-Effekte kurz abschalten und erneut messen.
    private async Task MeasureAsync()
    {
        if (_measureCts != null) return;
        if (!_s.Enabled)
        {
            _view.Result = "Die Glas-Effekte sind gerade ausgeschaltet. Schalte „Glas-Effekte aktiv“ ein, um zu vergleichen.";
            _view.Invalidate();
            return;
        }
        _measureCts = new CancellationTokenSource();
        var ct = _measureCts.Token;
        _measure.Enabled = false;
        bool restored = false;
        try
        {
            _view.Result = "Schritt 1/2: Messe MIT GlasDesign … (bitte nichts anderes machen)";
            _view.Invalidate();
            var with = await CollectAsync(9000, ct);

            _view.Result = "Schritt 2/2: Effekte kurz aus – messe OHNE GlasDesign …";
            _view.Invalidate();
            Settings.PinnedEnabled = true; // falls zwischendurch gespeichert wird: "an" bleibt gespeichert
            _s.Enabled = false;
            _apply();
            await Task.Delay(2500, ct);
            var without = await CollectAsync(9000, ct);

            _s.Enabled = true;
            Settings.PinnedEnabled = null;
            _apply();
            restored = true;

            _view.Compare = (Avg(with), Avg(without));
            _view.Result = null;
        }
        catch (OperationCanceledException) { }
        catch (Exception ex)
        {
            Log.Error("Leistungsvergleich", ex);
            _view.Result = "Messung fehlgeschlagen: " + ex.Message;
        }
        finally
        {
            if (!restored && !_s.Enabled)
            {
                _s.Enabled = true;
                Settings.PinnedEnabled = null;
                try { _apply(); } catch { }
            }
            Settings.PinnedEnabled = null;
            _collecting = false;
            _measureCts = null;
            if (!IsDisposed)
            {
                _measure.Enabled = true;
                _view.Invalidate();
            }
        }
    }

    private async Task<List<PerfSnapshot>> CollectAsync(int ms, CancellationToken ct)
    {
        _collect.Clear();
        _collecting = true;
        await Task.Delay(ms, ct);
        _collecting = false;
        return _collect.ToList();
    }

    private static PerfSnapshot Avg(List<PerfSnapshot> l)
    {
        if (l.Count == 0) return new PerfSnapshot(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, false);
        return new PerfSnapshot(
            l.Average(x => x.AppCpu), l.Average(x => x.AppGpu), l.Average(x => x.AppRamMb), l.Average(x => x.AppPrivateMb),
            (int)l.Average(x => x.Threads), (int)l.Average(x => x.Handles),
            l.Average(x => x.SysCpu), l.Average(x => x.SysGpu), l.Average(x => x.SysRamUsedMb), l[^1].SysRamTotalMb,
            l.Average(x => x.DwmCpu), l.Average(x => x.DwmGpu), l[^1].HasGpu);
    }

    protected override void OnFormClosing(FormClosingEventArgs e)
    {
        _measureCts?.Cancel();
        if (!_s.Enabled && Settings.PinnedEnabled == true)
        {
            _s.Enabled = true;
            Settings.PinnedEnabled = null;
            try { _apply(); } catch { }
        }
        _sampler.Dispose();
        base.OnFormClosing(e);
    }

    // =================================================================
    // Zeichenflaeche
    // =================================================================

    private sealed class PerfView : Control
    {
        private readonly PerformanceForm _owner;
        private readonly List<PerfSnapshot> _history = new();
        public new double Scale = 1;
        public string? Result;
        public (PerfSnapshot with, PerfSnapshot without)? Compare;

        public PerfView(PerformanceForm owner)
        {
            _owner = owner;
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw, true);
            BackColor = Bg;
        }

        public void Push(PerfSnapshot s)
        {
            _history.Add(s);
            if (_history.Count > 80) _history.RemoveAt(0);
            Invalidate();
        }

        private static Font F(float px, bool bold = false) =>
            new(bold ? "Segoe UI Semibold" : "Segoe UI", px, bold ? FontStyle.Bold : FontStyle.Regular, GraphicsUnit.Pixel);

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = System.Drawing.Text.TextRenderingHint.ClearTypeGridFit;
            g.ScaleTransform((float)Scale, (float)Scale);
            var s = _history.Count > 0 ? _history[^1] : null;

            using var title = F(26, true);
            using var big = F(22, true);
            using var norm = F(14);
            using var small = F(12);
            using var head = F(15, true);
            using var fg = new SolidBrush(Fg);
            using var dim = new SolidBrush(Dim);
            using var blue = new SolidBrush(Blue);
            using var pink = new SolidBrush(Pink);

            g.DrawString("Leistungsmonitor", title, fg, 22, 16);
            g.DrawString("Admin-Modus · live alle 1,5 Sekunden · Prozent = Anteil am ganzen PC", small, dim, 24, 54);

            // --- Karten: GlasDesign | Ganzer PC ---
            var r1 = new RectangleF(20, 82, 320, 210);
            var r2 = new RectangleF(360, 82, 320, 210);
            CardBg(g, r1);
            CardBg(g, r2);
            g.DrawString("GlasDesign", head, pink, r1.X + 16, r1.Y + 12);
            g.DrawString("Dein PC gesamt", head, blue, r2.X + 16, r2.Y + 12);
            if (s == null)
            {
                g.DrawString("Messe …", norm, dim, r1.X + 16, r1.Y + 50);
                g.DrawString("Messe …", norm, dim, r2.X + 16, r2.Y + 50);
            }
            else
            {
                float y = r1.Y + 46;
                Meter(g, r1.X + 16, y, 288, "CPU", $"{s.AppCpu:0.0} %", s.AppCpu, Pink, norm, big, fg, dim);
                Meter(g, r1.X + 16, y + 52, 288, "Grafikkarte", s.HasGpu ? $"{s.AppGpu:0.0} %" : "n. v.", s.AppGpu, Pink, norm, big, fg, dim);
                Meter(g, r1.X + 16, y + 104, 288, "Arbeitsspeicher", $"{s.AppPrivateMb:0} MB",
                    s.SysRamTotalMb > 0 ? s.AppPrivateMb / s.SysRamTotalMb * 100 : 0, Pink, norm, big, fg, dim);
                g.DrawString($"Threads {s.Threads} · Handles {s.Handles} · Working Set {s.AppRamMb:0} MB", small, dim, r1.X + 16, r1.Bottom - 22);

                Meter(g, r2.X + 16, y, 288, "CPU", $"{s.SysCpu:0.0} %", s.SysCpu, Blue, norm, big, fg, dim);
                Meter(g, r2.X + 16, y + 52, 288, "Grafikkarte", s.HasGpu ? $"{s.SysGpu:0.0} %" : "n. v.", s.SysGpu, Blue, norm, big, fg, dim);
                Meter(g, r2.X + 16, y + 104, 288, "Arbeitsspeicher", $"{s.SysRamUsedMb / 1024:0.0} / {s.SysRamTotalMb / 1024:0} GB",
                    s.SysRamTotalMb > 0 ? s.SysRamUsedMb / s.SysRamTotalMb * 100 : 0, Blue, norm, big, fg, dim);
                g.DrawString($"Fenster-Darstellung (dwm): CPU {s.DwmCpu:0.0} % · GPU {s.DwmGpu:0.0} %", small, dim, r2.X + 16, r2.Bottom - 22);
            }

            // --- Mit vs. ohne (live geschaetzt) ---
            var r3 = new RectangleF(20, 308, 660, 196);
            CardBg(g, r3);
            g.DrawString("Freie Leistung: mit GlasDesign vs. ohne GlasDesign", head, fg, r3.X + 16, r3.Y + 12);
            g.DrawString("Live-Schätzung: Gesamtverbrauch minus GlasDesign. Genauer: unten „Vergleich messen“.", small, dim, r3.X + 16, r3.Y + 36);
            if (s != null)
            {
                float y = r3.Y + 62;
                double ramTot = Math.Max(1, s.SysRamTotalMb);
                FreeRow(g, r3.X + 16, y, "CPU frei", 100 - s.SysCpu, 100 - Math.Max(0, s.SysCpu - s.AppCpu), "%", norm, small, fg, dim);
                if (s.HasGpu)
                    FreeRow(g, r3.X + 16, y + 42, "Grafik frei", 100 - s.SysGpu, 100 - Math.Max(0, s.SysGpu - s.AppGpu), "%", norm, small, fg, dim);
                double ramFreeWith = (ramTot - s.SysRamUsedMb) / ramTot * 100;
                double ramFreeWithout = (ramTot - Math.Max(0, s.SysRamUsedMb - s.AppPrivateMb)) / ramTot * 100;
                FreeRow(g, r3.X + 16, y + 84, "RAM frei", ramFreeWith, ramFreeWithout, "%", norm, small, fg, dim);
            }

            // --- Verlauf ---
            var r4 = new RectangleF(20, 520, 660, 150);
            CardBg(g, r4);
            g.DrawString("Verlauf CPU (2 Minuten)", head, fg, r4.X + 16, r4.Y + 10);
            g.DrawString("● PC gesamt", small, blue, r4.Right - 210, r4.Y + 14);
            g.DrawString("● GlasDesign", small, pink, r4.Right - 116, r4.Y + 14);
            var plot = new RectangleF(r4.X + 16, r4.Y + 38, r4.Width - 32, r4.Height - 52);
            using (var grid = new Pen(Color.FromArgb(52, 52, 60)))
            {
                for (int i = 0; i <= 4; i++)
                {
                    float gy = plot.Y + plot.Height * i / 4f;
                    g.DrawLine(grid, plot.X, gy, plot.Right, gy);
                }
            }
            if (_history.Count > 1)
            {
                double max = Math.Max(10, _history.Max(h => h.SysCpu));
                max = Math.Ceiling(max / 10) * 10;
                Line(g, plot, _history.Select(h => h.SysCpu).ToList(), max, Blue);
                Line(g, plot, _history.Select(h => h.AppCpu).ToList(), max, Pink);
                g.DrawString($"{max:0} %", small, dim, plot.X, plot.Y - 2);
            }

            // --- Ergebnis des Vergleichs ---
            var r5 = new RectangleF(20, 686, 660, 120);
            CardBg(g, r5);
            g.DrawString("Echter Vergleich", head, fg, r5.X + 16, r5.Y + 10);
            if (Result != null)
            {
                g.DrawString(Result, norm, blue, new RectangleF(r5.X + 16, r5.Y + 40, r5.Width - 32, 70));
            }
            else if (Compare is { } c)
            {
                var w = c.with;
                var o = c.without;
                float x = r5.X + 16, y = r5.Y + 38;
                g.DrawString("mit GlasDesign", small, dim, x + 200, y);
                g.DrawString("ohne GlasDesign", small, dim, x + 330, y);
                g.DrawString("Unterschied", small, dim, x + 470, y);
                CompareRow(g, x, y + 18, "CPU gesamt", w.SysCpu, o.SysCpu, "%", norm, fg, dim);
                if (w.HasGpu) CompareRow(g, x, y + 38, "Grafikkarte gesamt", w.SysGpu, o.SysGpu, "%", norm, fg, dim);
                CompareRow(g, x, y + 58, "RAM belegt", w.SysRamUsedMb / 1024, o.SysRamUsedMb / 1024, "GB", norm, fg, dim);
            }
            else
            {
                g.DrawString("Misst ca. 9 s mit Effekten, schaltet sie dann kurz aus und misst 9 s ohne. " +
                             "So siehst du, wie viel Leistung GlasDesign wirklich kostet (inkl. Fenster-Glas von Windows).",
                    norm, dim, new RectangleF(r5.X + 16, r5.Y + 40, r5.Width - 32, 70));
            }

            g.DrawString($"GlasDesign V{Program.ReleaseNumber}", small, dim, 24, H - 50);
        }

        private static void CardBg(Graphics g, RectangleF r)
        {
            using var p = Round(r, 14);
            using var b = new SolidBrush(Card);
            g.FillPath(b, p);
        }

        private static void Meter(Graphics g, float x, float y, float w, string label, string value, double pct, Color c,
            Font norm, Font big, Brush fg, Brush dim)
        {
            g.DrawString(label, norm, dim, x, y);
            var sz = g.MeasureString(value, norm);
            g.DrawString(value, norm, fg, x + w - sz.Width, y);
            Bar(g, new RectangleF(x, y + 24, w, 8), pct, c);
        }

        private static void Bar(Graphics g, RectangleF r, double pct, Color c)
        {
            using (var p = Round(r, r.Height / 2))
            using (var t = new SolidBrush(Track))
                g.FillPath(t, p);
            float fw = (float)(r.Width * Math.Clamp(pct, 0, 100) / 100.0);
            if (fw < 1) return;
            var fr = new RectangleF(r.X, r.Y, Math.Max(fw, r.Height), r.Height);
            using var fp = Round(fr, r.Height / 2);
            using var fb = new LinearGradientBrush(new RectangleF(r.X, r.Y, r.Width, r.Height), Lighten(c), c, 0f);
            g.FillPath(fb, fp);
        }

        private static void FreeRow(Graphics g, float x, float y, string label, double with, double without, string unit,
            Font norm, Font small, Brush fg, Brush dim)
        {
            g.DrawString(label, norm, fg, x, y + 6);
            float bx = x + 110, bw = 380;
            Bar(g, new RectangleF(bx, y + 4, bw, 8), with, Pink);
            Bar(g, new RectangleF(bx, y + 18, bw, 8), without, Green);
            g.DrawString($"mit {with:0.0} {unit}", small, dim, bx + bw + 12, y);
            g.DrawString($"ohne {without:0.0} {unit}", small, dim, bx + bw + 12, y + 15);
        }

        private static void CompareRow(Graphics g, float x, float y, string label, double with, double without, string unit,
            Font norm, Brush fg, Brush dim)
        {
            g.DrawString(label, norm, fg, x, y);
            string fmt = unit == "GB" ? "0.00" : "0.0";
            g.DrawString($"{with.ToString(fmt)} {unit}", norm, fg, x + 200, y);
            g.DrawString($"{without.ToString(fmt)} {unit}", norm, fg, x + 330, y);
            double d = with - without;
            using var b = new SolidBrush(d > 0.05 ? Pink : Green);
            g.DrawString($"{(d >= 0 ? "+" : "")}{d.ToString(fmt)} {unit}", norm, b, x + 470, y);
        }

        private static void Line(Graphics g, RectangleF plot, List<double> v, double max, Color c)
        {
            if (v.Count < 2) return;
            var pts = new PointF[v.Count];
            for (int i = 0; i < v.Count; i++)
            {
                float px = plot.X + plot.Width * i / 79f + plot.Width * (80 - v.Count) / 79f;
                float py = plot.Bottom - (float)(Math.Clamp(v[i], 0, max) / max) * plot.Height;
                pts[i] = new PointF(px, py);
            }
            using var pen = new Pen(c, 2f) { LineJoin = LineJoin.Round };
            g.DrawLines(pen, pts);
        }

        private static Color Lighten(Color c) =>
            Color.FromArgb(c.A, Math.Min(255, c.R + 50), Math.Min(255, c.G + 50), Math.Min(255, c.B + 50));

        private static GraphicsPath Round(RectangleF r, float rad)
        {
            var p = new GraphicsPath();
            float d = Math.Min(rad * 2, Math.Min(r.Width, r.Height));
            if (d <= 0)
            {
                p.AddRectangle(r);
                return p;
            }
            p.AddArc(r.X, r.Y, d, d, 180, 90);
            p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
            p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
            p.CloseFigure();
            return p;
        }
    }
}
