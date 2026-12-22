using System.Windows.Forms.Integration;

namespace GlasDesign;

internal static class Program
{
    private const string MutexName = "GlasDesign_SingleInstance_7f3a91";
    private const string ShowEventName = "GlasDesign_ShowSettings_7f3a91";

    /// Testlauf: Befehle von einem zweiten Programmstart ("--cmd assistant-demo" usw.).
    private static readonly string CommandFile = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "GlasDesign", "command.txt");

    /// Testlauf (GitHub): keine Rueckfragen anzeigen.
    public static bool DemoMode;

    /// Versionsnummer, wie sie der Nutzer sieht (V11, V12 …) = Hauptversion der Assembly.
    public static int ReleaseNumber => typeof(Program).Assembly.GetName().Version?.Major ?? 0;

    [STAThread]
    private static void Main(string[] args)
    {
        // Erhoehter Hilfsaufruf fuer den Bass-Booster (einmalige Einrichtung von Equalizer APO)
        if (args.Any(a => a.Equals("--apo-setup", StringComparison.OrdinalIgnoreCase)))
        {
            Environment.ExitCode = BassBoost.SetupMain();
            return;
        }
        // Testlauf: Lautstaerke-Baustein pruefen
        int lt = Array.FindIndex(args, a => a.Equals("--loud-selftest", StringComparison.OrdinalIgnoreCase));
        if (lt >= 0 && lt + 1 < args.Length)
        {
            Environment.ExitCode = LoudSelfTest.Run(args[lt + 1]);
            return;
        }
        bool trayOnly = args.Any(a => a.Equals("--tray", StringComparison.OrdinalIgnoreCase));
        bool demoCc = args.Any(a => a.Equals("--demo-cc", StringComparison.OrdinalIgnoreCase));
        bool demoTidy = args.Any(a => a.Equals("--demo-tidy", StringComparison.OrdinalIgnoreCase));
        bool demoLock = args.Any(a => a.Equals("--demo-lock", StringComparison.OrdinalIgnoreCase));
        bool demoEq = args.Any(a => a.Equals("--demo-eq", StringComparison.OrdinalIgnoreCase));
        int cmdIdx = Array.FindIndex(args, a => a.Equals("--cmd", StringComparison.OrdinalIgnoreCase));
        string? command = cmdIdx >= 0 && cmdIdx + 1 < args.Length ? args[cmdIdx + 1] : null;
        DemoMode = demoTidy || demoCc || demoLock || demoEq;
        EqualizerWidgetWindow.Demo = demoEq;
        AuraWidgetWindow.Demo = demoEq;
        LockScreenWindow.DemoMedia = demoLock;
        Backdrop.StaticMode = args.Any(a => a.Equals("--static-backdrop", StringComparison.OrdinalIgnoreCase));
        Backdrop.NoExclude = args.Any(a => a.Equals("--no-exclude", StringComparison.OrdinalIgnoreCase));

        using var mutex = new Mutex(true, MutexName, out bool firstInstance);
        if (!firstInstance)
        {
            // Programm laeuft schon -> dort die Einstellungen oeffnen (oder einen Testlauf-Befehl ausfuehren)
            try
            {
                if (command != null)
                {
                    Directory.CreateDirectory(Path.GetDirectoryName(CommandFile)!);
                    File.WriteAllText(CommandFile, command);
                }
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
        // Sparmodus: alle Animationen mit hoechstens 30 Bildern pro Sekunde (spart Grafikleistung)
        try
        {
            if (Settings.Load().EcoMode)
                System.Windows.Media.Animation.Timeline.DesiredFrameRateProperty.OverrideMetadata(
                    typeof(System.Windows.Media.Animation.Timeline), new System.Windows.FrameworkPropertyMetadata { DefaultValue = 30 });
        }
        catch (Exception ex) { Log.Error("Sparmodus", ex); }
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
                app.Dispatcher.BeginInvoke(() => OnSecondStart(tray));
        }) { IsBackground = true };
        listener.Start();

        app.SessionEnding += (_, _) => tray.Exit();
        app.Run();
    }

    private static void OnSecondStart(TrayApp tray)
    {
        string? cmd = null;
        try
        {
            if (File.Exists(CommandFile))
            {
                cmd = File.ReadAllText(CommandFile).Trim();
                File.Delete(CommandFile);
            }
        }
        catch { }
        // Befehle nur im Testlauf – sonst oeffnet ein zweiter Start immer die Einstellungen
        if (cmd == null || !DemoMode)
        {
            tray.ShowSettings();
            return;
        }
        Log.Write("Testlauf-Befehl: " + cmd);
        switch (cmd)
        {
            case "settings-close": tray.CloseSettings(); break;
            case "assistant-demo": tray.Shell.DemoAssistant(); break;
            case "assistant-hide": tray.Shell.HideAssistant(); break;
            case "close-demo": tray.Shell.DemoCloseAnimation(); break;
            case "perf": tray.ShowPerformance(); break;
            case "perf-close": AdminMode.CloseMonitor(); break;
            case "overflow": tray.Shell.ToggleOverflow(); break;
            case "overflow-hide": tray.Shell.HideOverflow(); break;
            case "standard": tray.SetWindowsStandard(true); break;
            case "glas": tray.SetWindowsStandard(false); break;
            case "start": tray.Shell.ToggleStartMenu(); break;
            case var c when c.StartsWith("dock-where:"): tray.Shell.DemoLocateInDock(c["dock-where:".Length..]); break;
            default: tray.ShowSettings(); break;
        }
    }
}
