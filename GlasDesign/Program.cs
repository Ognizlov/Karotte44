using System.Windows.Forms.Integration;

namespace GlasDesign;

internal static class Program
{
    private const string MutexName = "GlasDesign_SingleInstance_7f3a91";
    private const string ShowEventName = "GlasDesign_ShowSettings_7f3a91";

    /// Testlauf (GitHub): keine Rueckfragen anzeigen.
    public static bool DemoMode;

    /// Versionsnummer, wie sie der Nutzer sieht (V11, V12 …) = Hauptversion der Assembly.
    public static int ReleaseNumber => typeof(Program).Assembly.GetName().Version?.Major ?? 0;

    [STAThread]
    private static void Main(string[] args)
    {
        bool trayOnly = args.Any(a => a.Equals("--tray", StringComparison.OrdinalIgnoreCase));
        bool demoCc = args.Any(a => a.Equals("--demo-cc", StringComparison.OrdinalIgnoreCase));
        bool demoTidy = args.Any(a => a.Equals("--demo-tidy", StringComparison.OrdinalIgnoreCase));
        bool demoLock = args.Any(a => a.Equals("--demo-lock", StringComparison.OrdinalIgnoreCase));
        DemoMode = demoTidy || demoCc || demoLock;
        LockScreenWindow.DemoMedia = demoLock;
        Backdrop.StaticMode = args.Any(a => a.Equals("--static-backdrop", StringComparison.OrdinalIgnoreCase));
        Backdrop.NoExclude = args.Any(a => a.Equals("--no-exclude", StringComparison.OrdinalIgnoreCase));

        using var mutex = new Mutex(true, MutexName, out bool firstInstance);
        if (!firstInstance)
        {
            // Programm laeuft schon -> dort die Einstellungen oeffnen
            try
            {
                using var evt = EventWaitHandle.OpenExisting(ShowEventName);
                evt.Set();
            }
            catch { }
            return;
        }

        System.Windows.Forms.Application.EnableVisualStyles();
        System.Windows.Forms.Application.SetCompatibleTextRenderingDefault(false);

        var app = new System.Windows.Application { ShutdownMode = System.Windows.ShutdownMode.OnExplicitShutdown };
        WindowsFormsHost.EnableWindowsFormsInterop();

        TrayApp? tray = null;
        app.DispatcherUnhandledException += (_, e) =>
        {
            Log.Error("UI", e.Exception);
            e.Handled = true; // weiterlaufen statt abstuerzen
        };
        AppDomain.CurrentDomain.UnhandledException += (_, e) =>
        {
            Log.Write("Absturz: " + e.ExceptionObject);
            tray?.Shell.EmergencyRestore();
        };
        System.Windows.Forms.Application.ThreadException += (_, e) => Log.Error("WinForms", e.Exception);

        using var showEvent = new EventWaitHandle(false, EventResetMode.AutoReset, ShowEventName);
        tray = new TrayApp(showSettings: !trayOnly);
        if (demoTidy) app.Dispatcher.BeginInvoke(() => tray.Widgets.AutoTidy(),
            System.Windows.Threading.DispatcherPriority.ApplicationIdle);
        if (demoCc) app.Dispatcher.BeginInvoke(() => tray.Shell.ToggleControlCenter(),
            System.Windows.Threading.DispatcherPriority.ApplicationIdle);

        if (demoLock)
        {
            var g = new System.Windows.Threading.DispatcherTimer { Interval = TimeSpan.FromSeconds(24) };
            g.Tick += (_, _) =>
            {
                g.Stop();
                tray.Widgets.DemoGrid();
            };
            g.Start();
            var sm = new System.Windows.Threading.DispatcherTimer { Interval = TimeSpan.FromSeconds(42) };
            sm.Tick += (_, _) =>
            {
                sm.Stop();
                tray.Shell.ToggleStartMenu();
            };
            sm.Start();
        }

        var listener = new Thread(() =>
        {
            while (showEvent.WaitOne())
                app.Dispatcher.BeginInvoke(() => tray.ShowSettings());
        }) { IsBackground = true };
        listener.Start();

        app.SessionEnding += (_, _) => tray.Exit();
        app.Run();
    }
}
