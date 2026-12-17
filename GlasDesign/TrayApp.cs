using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;

namespace GlasDesign;

internal static class TrayIcons
{
    private static Icon? _app;

    public static Icon AppIcon => _app ??= LoadAppIcon();

    private static Icon LoadAppIcon()
    {
        try
        {
            var ico = Icon.ExtractAssociatedIcon(Environment.ProcessPath!);
            if (ico != null) return ico;
        }
        catch { }
        return Draw(true);
    }

    /// Zeichnet das Tray-Symbol (aktiv = blau, pausiert = grau).
    public static Icon Draw(bool active)
    {
        int s = 32;
        using var bmp = new Bitmap(s, s);
        using (var g = Graphics.FromImage(bmp))
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            var rect = new RectangleF(2, 2, s - 4, s - 4);
            using var path = Rounded(rect, 8);
            var top = active ? Color.FromArgb(240, 120, 200, 255) : Color.FromArgb(220, 170, 170, 175);
            var bottom = active ? Color.FromArgb(240, 40, 110, 230) : Color.FromArgb(220, 100, 100, 105);
            using (var br = new LinearGradientBrush(rect, top, bottom, 90f))
                g.FillPath(br, path);
            using (var hl = Rounded(new RectangleF(5, 5, s - 10, 11), 5))
            using (var hb = new SolidBrush(Color.FromArgb(90, 255, 255, 255)))
                g.FillPath(hb, hl);
            using var pen = new Pen(Color.FromArgb(210, 255, 255, 255), 1.5f);
            g.DrawPath(pen, path);
        }
        IntPtr h = bmp.GetHicon();
        var icon = (Icon)Icon.FromHandle(h).Clone();
        Native.DestroyIcon(h);
        return icon;
    }

    private static GraphicsPath Rounded(RectangleF r, float rad)
    {
        var p = new GraphicsPath();
        float d = rad * 2;
        p.AddArc(r.X, r.Y, d, d, 180, 90);
        p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
        p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
        p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
        p.CloseFigure();
        return p;
    }
}

internal sealed class TrayApp
{
    private readonly Settings _settings;
    private readonly GlassEngine _engine = new();
    private readonly ShellUi _shell;
    private readonly WidgetManager _widgets;
    private readonly NotifyIcon _tray;
    private readonly ToolStripMenuItem _toggle;
    private readonly Icon _iconOn = TrayIcons.Draw(true);
    private readonly Icon _iconOff = TrayIcons.Draw(false);
    private SettingsForm? _form;
    private bool _exited;

    public TrayApp(bool showSettings)
    {
        _settings = Settings.Load();
        Autostart.RefreshPathIfEnabled();
        _shell = new ShellUi(_settings);
        _widgets = new WidgetManager(_settings);
        _shell.LockScreenChanged += on => _widgets.SetSuspended(on);
        _widgets.AuraClick = () => _shell.AssistantListenFromWidget();
        _widgets.AuraOpenChat = () => _shell.OpenAssistantChat();
        _shell.SettingsRequested += () => ShowSettings();
        _shell.AssistantActions.OpenSettings = () => ShowSettings();
        _shell.AssistantActions.ShowLockScreen = () => _shell.ShowLockScreen();
        _shell.AssistantActions.OpenControlCenter = () => _shell.ToggleControlCenter();
        _shell.AssistantActions.TidyDesktop = () => _widgets.AutoTidy();
        _shell.AssistantActions.ToggleEqualizer = () =>
        {
            _settings.ShowEqualizer = !_settings.ShowEqualizer;
            _settings.Save();
            ApplySettings();
        };

        _toggle = new ToolStripMenuItem("Glas-Effekte aktiv", null, (_, _) =>
        {
            _settings.Enabled = !_settings.Enabled;
            _settings.Save();
            ApplySettings();
        });

        var menu = new ContextMenuStrip();
        menu.Items.Add(new ToolStripMenuItem("Einstellungen …", null, (_, _) => ShowSettings()) { Font = new Font(menu.Font, FontStyle.Bold) });
        menu.Items.Add(new ToolStripMenuItem("KI-Assistent", null, (_, _) => _shell.ToggleAssistant()));
        menu.Items.Add(new ToolStripMenuItem("Kontrollzentrum", null, (_, _) => _shell.ToggleControlCenter()));
        menu.Items.Add(new ToolStripMenuItem("Sperrbildschirm anzeigen", null, (_, _) => _shell.ShowLockScreen()));
        menu.Items.Add(new ToolStripMenuItem("Desktop aufräumen (Widgets)", null, (_, _) => _widgets.AutoTidy()));
        menu.Items.Add(new ToolStripMenuItem("Neues Ordner-Widget", null, (_, _) => _widgets.CreateWidget()));
        menu.Items.Add(_toggle);
        menu.Items.Add(new ToolStripSeparator());
        menu.Items.Add(new ToolStripMenuItem("Beenden", null, (_, _) => Exit()));

        _tray = new NotifyIcon
        {
            ContextMenuStrip = menu,
            Visible = true,
        };
        _tray.MouseClick += (_, e) => { if (e.Button == MouseButtons.Left) ShowSettings(); };

        // Tray-Symbol in der Taskleiste immer sichtbar machen (nicht im Ueberlauf-Menue verstecken).
        // Windows legt den Eintrag erst an, nachdem das Symbol einmal angezeigt wurde -> kurz warten.
        var promote = new System.Windows.Forms.Timer { Interval = 6000 };
        promote.Tick += (_, _) =>
        {
            promote.Stop();
            promote.Dispose();
            PromoteTrayIcon();
        };
        promote.Start();

        ApplySettings();

        if (showSettings) ShowSettings();
    }

    /// Windows 11 merkt sich Tray-Symbole unter HKCU\Control Panel\NotifyIconSettings.
    /// Fuer die aktuelle Programmdatei (also immer die neueste Version) "IsPromoted" setzen – einmal pro Pfad,
    /// damit eine spaetere eigene Entscheidung des Nutzers respektiert wird.
    private void PromoteTrayIcon()
    {
        try
        {
            var exe = Environment.ProcessPath;
            if (string.IsNullOrEmpty(exe)) return;
            if (string.Equals(_settings.PromotedTrayPath, exe, StringComparison.OrdinalIgnoreCase)) return;
            using var root = Microsoft.Win32.Registry.CurrentUser.OpenSubKey(@"Control Panel\NotifyIconSettings");
            if (root == null) return;
            bool done = false;
            foreach (var name in root.GetSubKeyNames())
            {
                using var k = root.OpenSubKey(name, writable: true);
                if (k?.GetValue("ExecutablePath") is string p &&
                    string.Equals(Environment.ExpandEnvironmentVariables(p), exe, StringComparison.OrdinalIgnoreCase))
                {
                    k.SetValue("IsPromoted", 1, Microsoft.Win32.RegistryValueKind.DWord);
                    done = true;
                }
            }
            if (done)
            {
                _settings.PromotedTrayPath = exe;
                _settings.Save();
            }
        }
        catch (Exception ex)
        {
            Log.Error("Tray-Symbol", ex);
        }
    }

    public ShellUi Shell => _shell;
    public WidgetManager Widgets => _widgets;

    private void ApplySettings()
    {
        _engine.Apply(_settings);
        _shell.Apply();
        _widgets.Apply();
        _toggle.Checked = _settings.Enabled;
        _tray.Icon = _settings.Enabled ? _iconOn : _iconOff;
        _tray.Text = _settings.Enabled ? "GlasDesign – aktiv" : "GlasDesign – pausiert";
    }

    public void ShowSettings()
    {
        if (_form is { IsDisposed: false })
        {
            if (_form.WindowState == FormWindowState.Minimized) _form.WindowState = FormWindowState.Normal;
            _form.Activate();
            return;
        }
        _form = new SettingsForm(_settings, ApplySettings, _widgets, _shell.ShowLockScreen, () => _shell.LockStatus);
        _form.FormClosed += (_, _) => _form = null;
        _form.Show();
        _form.Activate();
    }

    public void CloseSettings() => _form?.Close();

    /// Leistungsmonitor direkt (Testlauf, ohne Passwort).
    public void ShowPerformance() => AdminMode.ShowMonitor(_settings, ApplySettings);

    public void Exit()
    {
        if (_exited) return;
        _exited = true;
        _form?.Close();
        _shell.Dispose();
        _widgets.Dispose();
        _engine.Dispose();
        _tray.Visible = false;
        _tray.Dispose();
        System.Windows.Application.Current?.Shutdown();
    }
}
