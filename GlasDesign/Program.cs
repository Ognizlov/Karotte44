namespace GlasDesign;

internal static class Program
{
    private const string MutexName = "GlasDesign_SingleInstance_7f3a91";
    private const string ShowEventName = "GlasDesign_ShowSettings_7f3a91";

    [STAThread]
    private static void Main(string[] args)
    {
        bool trayOnly = args.Any(a => a.Equals("--tray", StringComparison.OrdinalIgnoreCase));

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

        Application.SetHighDpiMode(HighDpiMode.PerMonitorV2);
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);

        using var showEvent = new EventWaitHandle(false, EventResetMode.AutoReset, ShowEventName);
        var app = new TrayApp(showSettings: !trayOnly);

        var ui = SynchronizationContext.Current ?? new WindowsFormsSynchronizationContext();
        var listener = new Thread(() =>
        {
            while (showEvent.WaitOne())
                ui.Post(_ => app.ShowSettings(), null);
        }) { IsBackground = true };
        listener.Start();

        Application.Run(app);
    }
}
