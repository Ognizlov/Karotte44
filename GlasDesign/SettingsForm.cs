using System.Drawing;
using System.Windows.Forms;
using static GlasDesign.Native;

namespace GlasDesign;

internal sealed class SettingsForm : Form
{
    private readonly Settings _s;
    private readonly Action _onChanged;
    private bool _loading = true;

    private static readonly Color Bg = Color.FromArgb(32, 32, 36);
    private static readonly Color Panel = Color.FromArgb(44, 44, 50);
    private static readonly Color Fg = Color.FromArgb(240, 240, 245);
    private static readonly Color Dim = Color.FromArgb(160, 160, 170);
    private static readonly Color Accent = Color.FromArgb(96, 180, 255);

    private readonly Button _modeBtn = new();
    private readonly Label _modeLabel = new();
    private readonly Action<bool>? _setStandard;
    private readonly Action<IWin32Window?>? _fullReset;
    private readonly ComboBox _taskbar = new();
    private readonly Button _color = new();
    private readonly TrackBar _opacity = new();
    private readonly Label _opacityValue = new();
    private readonly ComboBox _windows = new();
    private readonly CheckBox _dark = new();
    private readonly CheckBox _border = new();
    private readonly CheckBox _extend = new();
    private readonly TextBox _exclusions = new();
    private readonly CheckBox _autostart = new();
    private readonly CheckBox _showDock = new();
    private readonly CheckBox _showWidgets = new();
    private readonly CheckBox _hideIcons = new();
    private readonly CheckBox _lockWidgets = new();
    private readonly CheckBox _hideTb = new();
    private readonly CheckBox _reserve = new();
    private readonly ComboBox _tint = new();
    private readonly ComboBox _blur = new();
    private readonly TrackBar _iconSize = new();
    private readonly TrackBar _dockMargin = new();
    private readonly CheckBox _shimmer = new();
    private readonly CheckBox _appInDock = new();
    private readonly CheckBox _startMenu = new();
    private readonly CheckBox _closeAnim = new();
    private readonly CheckBox _equalizer = new();
    private readonly CheckBox _auraWidget = new();
    private readonly CheckBox _eco = new();
    private readonly TextBox _aiName = new();
    private readonly ComboBox _mic = new();
    private readonly CheckBox _wake = new();
    private readonly Label _micTest = new();
    private List<(string id, string name)> _mics = new();
    private readonly CheckBox _assistant = new();
    private readonly CheckBox _assistantSpeak = new();
    private readonly ComboBox _aiProvider = new();
    private readonly Label _keyStatus = new();
    private readonly ComboBox _voiceEngine = new();
    private readonly ComboBox _gemVoice = new();
    private readonly ComboBox _azVoice = new();
    private readonly TextBox _azRegion = new();
    private readonly Label _azKeyStatus = new();
    private readonly Label _voiceTest = new();
    private AssistantVoice? _testVoice;
    private readonly CheckBox _aiSounds = new();
    private readonly ComboBox _wakeSens = new();
    private static readonly string[] VoiceEngines = { "auto", "gemini", "azure", "windows" };
    private readonly CheckBox _snap = new();
    private readonly TrackBar _gridSize = new();
    private readonly Label _gridSizeValue = new();
    private readonly System.Windows.Forms.Timer _applyDelay = new() { Interval = 200 };
    private readonly CheckBox _lockScreen = new();
    private readonly TrackBar _lockMinutes = new();
    private readonly Label _lockMinutesValue = new();
    private readonly Label _lockStatus = new();
    private readonly System.Windows.Forms.Timer _statusTimer = new() { Interval = 1000 };
    private readonly Func<string>? _getLockStatus;

    private static readonly (TaskbarStyle v, string t)[] TaskbarItems =
    {
        (TaskbarStyle.Normal, "Normal (Windows-Standard)"),
        (TaskbarStyle.Klar, "Klar – komplett durchsichtig"),
        (TaskbarStyle.Getoent, "Getönt – durchsichtig mit Farbe"),
        (TaskbarStyle.Milchglas, "Milchglas – verschwommen"),
        (TaskbarStyle.Acryl, "Acryl – verschwommen + Farbe"),
    };

    private static readonly (WindowGlass v, string t)[] WindowItems =
    {
        (WindowGlass.Aus, "Aus"),
        (WindowGlass.Mica, "Mica – dezentes Glas"),
        (WindowGlass.Acryl, "Acryl – starkes Milchglas"),
        (WindowGlass.MicaAlt, "Mica Alt – kräftiger getönt"),
    };

    private readonly WidgetManager? _widgets;
    private readonly Panel _scroll;
    private readonly Panel _footer;
    private readonly TableLayoutPanel _root;
    private readonly Action? _showLock;

    public SettingsForm(Settings s, Action onChanged, WidgetManager? widgets = null, Action? showLock = null, Func<string>? lockStatus = null,
                        Action<bool>? setStandard = null, Action<IWin32Window?>? fullReset = null)
    {
        _s = s;
        _setStandard = setStandard;
        _fullReset = fullReset;
        _onChanged = onChanged;
        _widgets = widgets;
        _applyDelay.Tick += (_, _) => ApplyNow();
        _showLock = showLock;
        _getLockStatus = lockStatus;

        Text = "GlasDesign – Einstellungen";
        Icon = TrayIcons.AppIcon;
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        AutoScaleMode = AutoScaleMode.Dpi;
        AutoScaleDimensions = new SizeF(96, 96);
        BackColor = Bg;
        ForeColor = Fg;
        Font = new Font("Segoe UI", 10f);
        Padding = new Padding(18, 18, 6, 10);

        // Inhalt scrollbar, damit das Fenster nicht so hoch ist; "Fertig" bleibt unten fest stehen
        _scroll = new Panel { Dock = DockStyle.Fill, AutoScroll = true, Padding = new Padding(0, 0, 10, 0) };
        _root = new TableLayoutPanel
        {
            ColumnCount = 1,
            AutoSize = true,
            AutoSizeMode = AutoSizeMode.GrowAndShrink,
            Location = new Point(0, 0),
        };
        var root = _root;
        _scroll.Controls.Add(root);
        _footer = new Panel { Dock = DockStyle.Bottom, Height = 52 };
        Controls.Add(_scroll);
        Controls.Add(_footer);

        var title = new Label
        {
            Text = $"GlasDesign V{Program.ReleaseNumber}",
            Font = new Font("Segoe UI Semibold", 18f),
            AutoSize = true,
            Margin = new Padding(0, 0, 0, 2),
        };
        var subtitle = new Label
        {
            Text = "iOS-Glas für Windows: Dock und Kontrollzentrum",
            ForeColor = Dim,
            AutoSize = true,
            Margin = new Padding(2, 0, 0, 12),
        };
        root.Controls.Add(title);
        root.Controls.Add(subtitle);

        // --- Modus: GlasDesign <-> Windows-Standard (jederzeit hin und zurueck) ---
        var mode = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = new Padding(0, 0, 0, 2) };
        _modeLabel.AutoSize = true;
        _modeLabel.Font = new Font("Segoe UI Semibold", 11f);
        _modeLabel.Margin = new Padding(2, 9, 12, 0);
        _modeBtn.FlatStyle = FlatStyle.Flat;
        _modeBtn.ForeColor = Color.White;
        _modeBtn.AutoSize = true;
        _modeBtn.Font = new Font("Segoe UI Semibold", 10f);
        _modeBtn.Padding = new Padding(10, 3, 10, 3);
        _modeBtn.Margin = new Padding(0, 4, 8, 2);
        _modeBtn.FlatAppearance.BorderSize = 0;
        _modeBtn.Click += (_, _) =>
        {
            _applyDelay.Stop();
            _setStandard?.Invoke(_s.Enabled);
            RefreshMode();
        };
        var reset = SmallButton("Alles zurücksetzen …");
        reset.Margin = new Padding(0, 4, 0, 2);
        reset.Click += (_, _) => _fullReset?.Invoke(this);
        mode.Controls.Add(_modeLabel);
        mode.Controls.Add(_modeBtn);
        mode.Controls.Add(reset);
        root.Controls.Add(mode);
        root.Controls.Add(Hint("Windows-Standard: Taskleiste, Startmenü, Desktop-Symbole, Hell/Dunkel und Ton wieder wie vor GlasDesign – " +
                               "das Symbol unten rechts bleibt, damit du jederzeit zurückwechseln kannst. „Alles zurücksetzen“ macht dasselbe, " +
                               "nimmt GlasDesign aus dem Autostart und beendet es."));

        // zwei Spalten, damit das Fenster nicht zu hoch wird
        var cols = new TableLayoutPanel { ColumnCount = 2, AutoSize = true, AutoSizeMode = AutoSizeMode.GrowAndShrink, Margin = Padding.Empty };
        var left = new FlowLayoutPanel { FlowDirection = FlowDirection.TopDown, WrapContents = false, AutoSize = true, Margin = new Padding(0, 0, 14, 0) };
        var right = new FlowLayoutPanel { FlowDirection = FlowDirection.TopDown, WrapContents = false, AutoSize = true, Margin = Padding.Empty };
        cols.Controls.Add(left, 0, 0);
        cols.Controls.Add(right, 1, 0);
        root.Controls.Add(cols);

        // --- iOS-Oberflaeche ---
        var ui = Section("Oberfläche (iOS-Glas)");
        Check(_showDock, "Glas-Dock unten anzeigen");
        ui.Controls.Add(_showDock);
        Check(_hideTb, "Windows-Taskleiste ausblenden");
        ui.Controls.Add(_hideTb);
        Check(_reserve, "Platz fürs Dock freihalten (Fenster überdecken es nicht)");
        ui.Controls.Add(_reserve);
        Combo(_tint, new[] { "Klar – wie iOS", "Hell – milchig weiß", "Dunkel – getönt" });
        ui.Controls.Add(Row("Glas", _tint));
        Combo(_blur, new[] { "Aus – klares Glas, beste Leistung", "Leicht (braucht Leistung)", "Stark (braucht mehr Leistung)" });
        ui.Controls.Add(Row("Unschärfe", _blur));
        Check(_shimmer, "Farbiger Schimmer (Glas nimmt die Farben der Umgebung an)");
        ui.Controls.Add(_shimmer);
        Check(_appInDock, "GlasDesign-Symbol im Dock (Klick öffnet diese Einstellungen)");
        ui.Controls.Add(_appInDock);
        Check(_startMenu, "Glas-Startmenü statt Windows-Startmenü (Windows-Taste)");
        ui.Controls.Add(_startMenu);
        Check(_closeAnim, "Schließ-Animation: Fenster verschwinden mit Effekt");
        ui.Controls.Add(_closeAnim);
        _iconSize.Minimum = 40;
        _iconSize.Maximum = 72;
        _iconSize.TickFrequency = 4;
        _iconSize.Width = 220;
        _iconSize.AutoSize = false;
        _iconSize.Height = 32;
        _iconSize.BackColor = Panel;
        ui.Controls.Add(Row("Dock-Größe", _iconSize));
        _dockMargin.Minimum = 0;
        _dockMargin.Maximum = 80;
        _dockMargin.TickFrequency = 10;
        _dockMargin.Width = 220;
        _dockMargin.AutoSize = false;
        _dockMargin.Height = 32;
        _dockMargin.BackColor = Panel;
        ui.Controls.Add(Row("Dock-Höhe", _dockMargin));
        ui.Controls.Add(Hint("Unschärfe nimmt laufend den Bildschirm auf. Mit Wallpaper Engine oder Spielen besser „Aus“ lassen."));
        ui.Controls.Add(Hint("Tipp: Programme per Drag & Drop aufs Dock ziehen, um sie anzuheften. " +
                             "Rechtsklick auf ein Symbol zum Entfernen."));
        left.Controls.Add(ui.Parent!);

        // --- Taskleiste ---
        var tb = Section("Taskleiste (wenn nicht ausgeblendet)");
        Combo(_taskbar, TaskbarItems.Select(i => i.t));
        tb.Controls.Add(Row("Stil", _taskbar));

        _color.FlatStyle = FlatStyle.Flat;
        _color.FlatAppearance.BorderColor = Dim;
        _color.Size = new Size(120, 30);
        _color.Click += (_, _) => PickColor();
        tb.Controls.Add(Row("Farbton", _color));

        _opacity.Minimum = 0;
        _opacity.Maximum = 100;
        _opacity.TickFrequency = 10;
        _opacity.Width = 220;
        _opacity.AutoSize = false;
        _opacity.Height = 32;
        _opacity.BackColor = Panel;
        _opacityValue.AutoSize = true;
        _opacityValue.ForeColor = Dim;
        _opacityValue.Margin = new Padding(6, 6, 0, 0);
        var opRow = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = Padding.Empty };
        opRow.Controls.Add(_opacity);
        opRow.Controls.Add(_opacityValue);
        tb.Controls.Add(Row("Farbstärke", opRow));
        right.Controls.Add(tb.Parent!);

        // --- Fenster ---
        var win = Section("Fenster");
        Combo(_windows, WindowItems.Select(i => i.t));
        win.Controls.Add(Row("Glas-Effekt", _windows));
        Check(_dark, "Dunkle Titelleisten erzwingen");
        win.Controls.Add(_dark);
        Check(_border, "Fensterrahmen im Farbton (Windows 11)");
        win.Controls.Add(_border);
        Check(_extend, "Glas auch im Fensterinhalt (experimentell)");
        win.Controls.Add(_extend);
        win.Controls.Add(Hint("Experimentell: Bei manchen Programmen sieht der Inhalt dann komisch aus.\n" +
                              "Solche Programme einfach unten als Ausnahme eintragen."));

        _exclusions.Multiline = true;
        _exclusions.Height = 60;
        _exclusions.Width = 360;
        _exclusions.BackColor = Bg;
        _exclusions.ForeColor = Fg;
        _exclusions.BorderStyle = BorderStyle.FixedSingle;
        _exclusions.ScrollBars = ScrollBars.Vertical;
        win.Controls.Add(new Label { Text = "Ausnahmen (Programmnamen, einer pro Zeile, z. B. chrome)", AutoSize = true, ForeColor = Dim, Margin = new Padding(3, 8, 3, 3) });
        win.Controls.Add(_exclusions);
        right.Controls.Add(win.Parent!);

        // --- Sperrbildschirm ---
        var ls = Section("Sperrbildschirm");
        Check(_lockScreen, "Bei Inaktivität große Uhr + Musik anzeigen");
        ls.Controls.Add(_lockScreen);
        _lockMinutes.Minimum = 1;
        _lockMinutes.Maximum = 30;
        _lockMinutes.TickFrequency = 5;
        _lockMinutes.Width = 220;
        _lockMinutes.AutoSize = false;
        _lockMinutes.Height = 32;
        _lockMinutes.BackColor = Panel;
        _lockMinutesValue.AutoSize = true;
        _lockMinutesValue.ForeColor = Dim;
        _lockMinutesValue.Margin = new Padding(6, 6, 0, 0);
        var lmRow = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = Padding.Empty };
        lmRow.Controls.Add(_lockMinutes);
        lmRow.Controls.Add(_lockMinutesValue);
        ls.Controls.Add(Row("Nach", lmRow));
        var showLockBtn = new Button
        {
            Text = "Jetzt anzeigen",
            FlatStyle = FlatStyle.Flat,
            BackColor = Color.FromArgb(60, 60, 68),
            ForeColor = Fg,
            AutoSize = true,
            Padding = new Padding(8, 2, 8, 2),
            Margin = new Padding(2, 8, 2, 2),
        };
        showLockBtn.FlatAppearance.BorderSize = 0;
        showLockBtn.Click += (_, _) => _showLock?.Invoke();
        ls.Controls.Add(showLockBtn);
        _lockStatus.AutoSize = true;
        _lockStatus.ForeColor = Accent;
        _lockStatus.Margin = new Padding(3, 8, 3, 0);
        ls.Controls.Add(_lockStatus);
        _statusTimer.Tick += (_, _) => { UpdateLockStatus(); RefreshMode(); };
        _statusTimer.Start();
        UpdateLockStatus();
        ls.Controls.Add(Hint("Kein echtes Sperren: Maus bewegen oder eine Taste drücken blendet ihn wieder aus. " +
                             "Erscheint nur, wenn du auf dem Desktop bist – nie über YouTube, Spielen oder anderen offenen Programmen."));
        right.Controls.Add(ls.Parent!);

        // --- KI-Assistent ---
        var ai = Section("KI-Assistent");
        Combo(_aiProvider, new[] { "Google Gemini – kostenlos", "Claude (Anthropic) – pro Anfrage" });
        ai.Controls.Add(Row("KI", _aiProvider));
        _aiName.Width = 180;
        _aiName.BackColor = Color.FromArgb(45, 45, 52);
        _aiName.ForeColor = Fg;
        _aiName.BorderStyle = BorderStyle.FixedSingle;
        _aiName.MaxLength = 24;
        ai.Controls.Add(Row("Name", _aiName));
        _mics = MicDevices.List();
        Combo(_mic, new[] { "Windows-Standard" }.Concat(_mics.Select(m => m.name)));
        ai.Controls.Add(Row("Mikrofon", _mic));
        var testBtn = new Button
        {
            Text = "Mikrofon testen (3 s sprechen)",
            FlatStyle = FlatStyle.Flat,
            BackColor = Color.FromArgb(60, 60, 68),
            ForeColor = Fg,
            AutoSize = true,
            Padding = new Padding(8, 2, 8, 2),
            Margin = new Padding(2, 6, 8, 2),
        };
        testBtn.FlatAppearance.BorderSize = 0;
        testBtn.Click += async (_, _) =>
        {
            testBtn.Enabled = false;
            _micTest.ForeColor = Fg;
            _micTest.Text = "Sprich jetzt …";
            var (max, dev, err) = await MicRecorder.TestAsync();
            testBtn.Enabled = true;
            if (err != null) { _micTest.ForeColor = Color.FromArgb(255, 120, 100); _micTest.Text = "Fehler: " + err; return; }
            int pct = (int)Math.Round(MicDevices.LevelOf(max) * 100);
            (_micTest.Text, _micTest.ForeColor) = max < 0.00002f
                ? ($"{dev}: kein Signal – Windows blockiert den Zugriff?", Color.FromArgb(255, 120, 100))
                : max < 0.004f
                    ? ($"{dev}: sehr leise ({pct} %) – falsches Gerät?", Color.FromArgb(255, 180, 90))
                    : ($"{dev}: ✓ funktioniert ({pct} %)", Color.FromArgb(90, 220, 150));
        };
        _micTest.AutoSize = true;
        _micTest.MaximumSize = new Size(260, 0);
        _micTest.Margin = new Padding(3, 11, 3, 0);
        var micRow = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = Padding.Empty };
        micRow.Controls.Add(testBtn);
        micRow.Controls.Add(_micTest);
        ai.Controls.Add(micRow);
        Check(_wake, "Auf den Namen hören (z. B. „Hey " + AssistantHub.Name + "“)");
        ai.Controls.Add(_wake);
        var wakeStatus = new Label { AutoSize = true, ForeColor = Dim, Font = new Font("Segoe UI", 8.5f), Margin = new Padding(22, 0, 3, 4), MaximumSize = new Size(420, 0) };
        ai.Controls.Add(wakeStatus);
        var wakeTimer = new System.Windows.Forms.Timer { Interval = 1500 };
        void UpdateWake()
        {
            var st = WakeWord.Status;
            wakeStatus.Text = "Status: " + st + (WakeWord.LastHeard.Length > 0 ? "\nZuletzt: " + WakeWord.LastHeard : "");
            wakeStatus.ForeColor = st.StartsWith("aktiv") ? Color.FromArgb(90, 220, 150) : st == "aus" ? Dim : Color.FromArgb(255, 170, 90);
        }
        wakeTimer.Tick += (_, _) => UpdateWake();
        wakeTimer.Start();
        UpdateWake();
        FormClosed += (_, _) => wakeTimer.Dispose();
        Combo(_wakeSens, new[] { "Streng (springt kaum versehentlich an)", "Normal", "Empfindlich (reagiert sofort)" });
        ai.Controls.Add(Row("Empfindlichkeit", _wakeSens));
        Check(_assistant, "Leuchtende Kugel im Dock (Klick öffnet den Chat)");
        ai.Controls.Add(_assistant);
        Check(_assistantSpeak, "Antworten laut vorlesen");
        ai.Controls.Add(_assistantSpeak);
        Check(_aiSounds, "Töne beim Zuhören (Start / verstanden)");
        ai.Controls.Add(_aiSounds);
        Combo(_voiceEngine, new[] { "Automatisch (beste verfügbare)", "Gemini – natürlich", "Microsoft Neural (Azure)", "Windows (offline, Roboter)" });
        ai.Controls.Add(Row("Stimme", _voiceEngine));
        Combo(_gemVoice, NaturalVoice.GeminiVoices.Select(v => v.label));
        ai.Controls.Add(Row("Gemini-Stimme", _gemVoice));
        var voiceTestBtn = SmallButton("Stimme testen");
        voiceTestBtn.Click += async (_, _) =>
        {
            voiceTestBtn.Enabled = false;
            _voiceTest.ForeColor = Fg;
            _voiceTest.Text = "lädt …";
            _testVoice ??= new AssistantVoice();
            var name = AssistantHub.Name;
            await _testVoice.SpeakAsync($"Hi, ich bin {name}. So klinge ich jetzt. Gefällt dir meine Stimme?");
            voiceTestBtn.Enabled = true;
            var info = NaturalVoice.LastInfo;
            _voiceTest.Text = "spricht: " + info;
            _voiceTest.ForeColor = info.StartsWith("Windows") ? Color.FromArgb(255, 170, 90) : Color.FromArgb(90, 220, 150);
        };
        _voiceTest.AutoSize = true;
        _voiceTest.MaximumSize = new Size(300, 0);
        _voiceTest.Margin = new Padding(3, 11, 3, 0);
        var vtRow = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = Padding.Empty };
        vtRow.Controls.Add(voiceTestBtn);
        vtRow.Controls.Add(_voiceTest);
        ai.Controls.Add(vtRow);
        Combo(_azVoice, NaturalVoice.AzureVoices.Select(v => v.label));
        ai.Controls.Add(Row("Azure-Stimme", _azVoice));
        _azRegion.Width = 120;
        _azRegion.BackColor = Color.FromArgb(45, 45, 52);
        _azRegion.ForeColor = Fg;
        _azRegion.BorderStyle = BorderStyle.FixedSingle;
        ai.Controls.Add(Row("Azure-Region", _azRegion));
        var azKeyBtn = SmallButton("Azure-Schlüssel …");
        azKeyBtn.Click += (_, _) =>
        {
            var key = Dialogs.Input("Microsoft-Stimme", "Azure-Speech-Schlüssel (KEY 1 aus dem Azure-Portal):", "", password: true);
            if (string.IsNullOrWhiteSpace(key)) return;
            try { AssistantKey.SaveAzure(key); }
            catch (Exception ex) { MessageBox.Show(this, "Speichern fehlgeschlagen:\n" + ex.Message, "GlasDesign"); }
            UpdateAzureStatus();
        };
        var azDel = SmallButton("Entfernen");
        azDel.Click += (_, _) => { AssistantKey.ClearAzure(); UpdateAzureStatus(); };
        _azKeyStatus.AutoSize = true;
        _azKeyStatus.Margin = new Padding(3, 11, 3, 0);
        var azGet = new LinkLabel { Text = "Schlüssel holen", AutoSize = true, Margin = new Padding(6, 11, 3, 0), LinkColor = Accent };
        azGet.LinkClicked += (_, _) => SystemActions.Launch(NaturalVoice.AzureKeyUrl);
        var azRow = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = Padding.Empty };
        azRow.Controls.Add(azKeyBtn);
        azRow.Controls.Add(azDel);
        azRow.Controls.Add(_azKeyStatus);
        azRow.Controls.Add(azGet);
        ai.Controls.Add(azRow);
        UpdateAzureStatus();
        ai.Controls.Add(Hint("Gemini-Stimme: klingt sehr echt, nutzt deinen Gemini-Schlüssel – kostenlos aber nur einige Antworten pro Tag. " +
                             "Microsoft Neural: genauso natürlich, 500.000 Zeichen pro Monat kostenlos (Azure-Konto, Ressource „Speech“). " +
                             "Ist nichts verfügbar, spricht die Windows-Stimme."));
        FormClosed += (_, _) => { try { _testVoice?.Dispose(); } catch { } };
        var keyBtn = new Button
        {
            Text = "API-Schlüssel eintragen …",
            FlatStyle = FlatStyle.Flat,
            BackColor = Accent,
            ForeColor = Color.Black,
            AutoSize = true,
            Padding = new Padding(8, 2, 8, 2),
            Margin = new Padding(2, 8, 8, 2),
        };
        keyBtn.FlatAppearance.BorderSize = 0;
        keyBtn.Click += (_, _) =>
        {
            var key = Dialogs.Input("KI-Assistent", AiProvider.KeyPrompt, "", password: true);
            if (string.IsNullOrWhiteSpace(key)) return;
            try { AssistantKey.Save(key); }
            catch (Exception ex) { MessageBox.Show(this, "Speichern fehlgeschlagen:\n" + ex.Message, "GlasDesign"); }
            UpdateKeyStatus();
        };
        var delKey = new Button
        {
            Text = "Entfernen",
            FlatStyle = FlatStyle.Flat,
            BackColor = Color.FromArgb(60, 60, 68),
            ForeColor = Fg,
            AutoSize = true,
            Padding = new Padding(8, 2, 8, 2),
            Margin = new Padding(2, 8, 8, 2),
        };
        delKey.FlatAppearance.BorderSize = 0;
        delKey.Click += (_, _) => { AssistantKey.Clear(); UpdateKeyStatus(); };
        _keyStatus.AutoSize = true;
        _keyStatus.Margin = new Padding(3, 13, 3, 0);
        var keyRow = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = Padding.Empty };
        keyRow.Controls.Add(keyBtn);
        keyRow.Controls.Add(delKey);
        var getKey = new LinkLabel { Text = "Schlüssel holen", AutoSize = true, Margin = new Padding(6, 13, 3, 0), LinkColor = Accent };
        getKey.LinkClicked += (_, _) => SystemActions.Launch(AiProvider.KeyUrl);
        keyRow.Controls.Add(_keyStatus);
        keyRow.Controls.Add(getKey);
        ai.Controls.Add(keyRow);
        UpdateKeyStatus();
        var hint = Hint("");
        _aiHintRef = hint;
        ai.Controls.Add(hint);
        UpdateAiHint();
        right.Controls.Add(ai.Parent!);

        // --- Desktop-Widgets ---
        var wg = Section("Desktop-Widgets");
        Check(_showWidgets, "Ordner-Widgets auf dem Desktop anzeigen");
        wg.Controls.Add(_showWidgets);
        Check(_equalizer, "Equalizer-Widget mit Bass-Booster");
        wg.Controls.Add(_equalizer);
        Check(_auraWidget, "KI-Widget (Partikel-Kugel)");
        wg.Controls.Add(_auraWidget);
        Check(_hideIcons, "Normale Desktop-Symbole ausblenden");
        wg.Controls.Add(_hideIcons);
        Check(_lockWidgets, "Widgets fixieren (nicht verschiebbar)");
        wg.Controls.Add(_lockWidgets);
        Check(_snap, "Am Raster ausrichten (Widgets rasten beim Verschieben ein)");
        wg.Controls.Add(_snap);
        _gridSize.Minimum = 2;   // x 10 px
        _gridSize.Maximum = 16;
        _gridSize.TickFrequency = 2;
        _gridSize.SmallChange = 1;
        _gridSize.LargeChange = 2;
        _gridSize.Width = 220;
        _gridSize.AutoSize = false;
        _gridSize.Height = 32;
        _gridSize.BackColor = Panel;
        _gridSizeValue.AutoSize = true;
        _gridSizeValue.ForeColor = Dim;
        _gridSizeValue.Margin = new Padding(6, 6, 0, 0);
        var gsRow = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = Padding.Empty };
        gsRow.Controls.Add(_gridSize);
        gsRow.Controls.Add(_gridSizeValue);
        wg.Controls.Add(Row("Rastergröße", gsRow));
        var tidy = new Button
        {
            Text = "Desktop aufräumen",
            FlatStyle = FlatStyle.Flat,
            BackColor = Accent,
            ForeColor = Color.Black,
            AutoSize = true,
            Padding = new Padding(8, 2, 8, 2),
            Margin = new Padding(2, 8, 8, 2),
        };
        tidy.FlatAppearance.BorderSize = 0;
        tidy.Click += (_, _) => { _widgets?.AutoTidy(); LoadWidgetChecks(); };
        var add = new Button
        {
            Text = "Neues Widget",
            FlatStyle = FlatStyle.Flat,
            BackColor = Color.FromArgb(60, 60, 68),
            ForeColor = Fg,
            AutoSize = true,
            Padding = new Padding(8, 2, 8, 2),
            Margin = new Padding(2, 8, 2, 2),
        };
        add.FlatAppearance.BorderSize = 0;
        add.Click += (_, _) => { _widgets?.CreateWidget(); LoadWidgetChecks(); };
        var btns = new FlowLayoutPanel { AutoSize = true, Margin = Padding.Empty };
        btns.Controls.Add(tidy);
        btns.Controls.Add(add);
        wg.Controls.Add(btns);
        wg.Controls.Add(Hint("„Desktop aufräumen“ sortiert deine Verknüpfungen automatisch in Widgets (Apps, Spiele, Dateien) " +
                             "und blendet die normalen Symbole aus. Rechtsklick auf ein Widget für mehr Optionen."));
        left.Controls.Add(wg.Parent!);

        // --- System ---
        var sys = Section("System");
        Check(_autostart, "Mit Windows starten");
        sys.Controls.Add(_autostart);
        Check(_eco, "Sparmodus (weniger Grafikleistung)");
        sys.Controls.Add(_eco);
        sys.Controls.Add(Hint("Sparmodus: max. 30 Bilder/s, seltener im Hintergrund aktualisieren.\nWirkt ganz erst nach einem Neustart von GlasDesign."));
        var admin = new Button
        {
            Text = "Admin-Modus …",
            FlatStyle = FlatStyle.Flat,
            BackColor = Color.FromArgb(60, 60, 68),
            ForeColor = Fg,
            AutoSize = true,
            Padding = new Padding(8, 2, 8, 2),
            Margin = new Padding(2, 8, 2, 2),
        };
        admin.FlatAppearance.BorderSize = 0;
        admin.Click += (_, _) => AdminMode.Open(this, _s, _onChanged);
        sys.Controls.Add(admin);
        sys.Controls.Add(Hint("Mit Passwort: Leistungsmonitor – wie viel CPU, Grafik und RAM GlasDesign braucht " +
                              "und wie viel Leistung du ohne GlasDesign hättest."));
        left.Controls.Add(sys.Parent!);

        root.Controls.Add(Hint(VersionInfo()));

        var done = new Button
        {
            Text = "Fertig",
            FlatStyle = FlatStyle.Flat,
            BackColor = Accent,
            ForeColor = Color.Black,
            Size = new Size(120, 34),
            Anchor = AnchorStyles.Right | AnchorStyles.Bottom,
        };
        done.FlatAppearance.BorderSize = 0;
        done.Click += (_, _) => Close();
        _footer.Controls.Add(done);
        _footer.Resize += (_, _) => done.Location = new Point(_footer.ClientSize.Width - done.Width - 10, _footer.ClientSize.Height - done.Height - 4);
        AcceptButton = done;

        LoadValues();
        Wire();
        _loading = false;
    }

    [System.Runtime.InteropServices.DllImport("uxtheme.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode)]
    private static extern int SetWindowTheme(IntPtr hwnd, string? app, string? idList);

    /// Fenstergroesse nach der DPI-Skalierung festlegen: volle Breite, aber begrenzte Hoehe (Rest scrollt).
    protected override void OnLoad(EventArgs e)
    {
        base.OnLoad(e);
        try
        {
            _root.PerformLayout();
            var pref = _root.GetPreferredSize(Size.Empty);
            double scale = DeviceDpi / 96.0;
            var area = Screen.FromControl(this).WorkingArea;
            int width = pref.Width + _scroll.Padding.Horizontal + SystemInformation.VerticalScrollBarWidth + Padding.Horizontal;
            int maxH = Math.Min((int)(620 * scale), (int)(area.Height * 0.85));
            int height = Math.Min(pref.Height + _footer.Height + Padding.Vertical, maxH);
            ClientSize = new Size(Math.Min(width, area.Width - 40), height);
            CenterToScreen();
            try { SetWindowTheme(_scroll.Handle, "DarkMode_Explorer", null); } catch { }
            HookWheel(_scroll);
        }
        catch (Exception ex)
        {
            Log.Error("Einstellungen.Layout", ex);
        }
    }

    /// Mausrad scrollt immer das Fenster – Regler und Auswahllisten aendern sich dabei nicht aus Versehen.
    private void HookWheel(Control parent)
    {
        foreach (Control c in parent.Controls)
        {
            if (c is TrackBar or ComboBox or NumericUpDown)
            {
                c.MouseWheel += (_, e) =>
                {
                    if (c is ComboBox { DroppedDown: true }) return;
                    if (e is HandledMouseEventArgs h) h.Handled = true;
                    ScrollBy(-e.Delta);
                };
            }
            HookWheel(c);
        }
    }

    private void ScrollBy(int dy)
    {
        var p = _scroll.AutoScrollPosition;
        _scroll.AutoScrollPosition = new Point(-p.X, Math.Max(0, -p.Y + dy));
    }

    protected override void OnHandleCreated(EventArgs e)
    {
        base.OnHandleCreated(e);
        // eigenes Fenster: dunkle Titelleiste + Mica
        SetDwmInt(Handle, DWMWA_USE_IMMERSIVE_DARK_MODE, 1);
        if (GlassEngine.HasBackdropApi) SetDwmInt(Handle, DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_MAINWINDOW);
    }

    // ---------- UI-Helfer ----------

    private FlowLayoutPanel Section(string heading)
    {
        var outer = new Panel
        {
            BackColor = Panel,
            AutoSize = true,
            AutoSizeMode = AutoSizeMode.GrowAndShrink,
            Padding = new Padding(14, 10, 14, 12),
            Margin = new Padding(0, 10, 0, 0),
            Dock = DockStyle.Fill,
        };
        var inner = new FlowLayoutPanel
        {
            FlowDirection = FlowDirection.TopDown,
            WrapContents = false,
            AutoSize = true,
            AutoSizeMode = AutoSizeMode.GrowAndShrink,
            Dock = DockStyle.Fill,
            MinimumSize = new Size(420, 0),
        };
        inner.Controls.Add(new Label
        {
            Text = heading,
            Font = new Font("Segoe UI Semibold", 12f),
            ForeColor = Accent,
            AutoSize = true,
            Margin = new Padding(0, 0, 0, 6),
        });
        outer.Controls.Add(inner);
        return inner;
    }

    private static Button SmallButton(string text)
    {
        var b = new Button
        {
            Text = text,
            FlatStyle = FlatStyle.Flat,
            BackColor = Color.FromArgb(60, 60, 68),
            ForeColor = Fg,
            AutoSize = true,
            Padding = new Padding(8, 2, 8, 2),
            Margin = new Padding(2, 6, 8, 2),
        };
        b.FlatAppearance.BorderSize = 0;
        return b;
    }

    private void UpdateAzureStatus()
    {
        bool has = AssistantKey.LoadAzure() != null;
        _azKeyStatus.Text = has ? "✓ gespeichert" : "optional";
        _azKeyStatus.ForeColor = has ? Color.FromArgb(90, 220, 150) : Dim;
    }

    private static Control Row(string label, Control c)
    {
        var p = new TableLayoutPanel { ColumnCount = 2, AutoSize = true, Margin = new Padding(0, 2, 0, 2) };
        p.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 110));
        p.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        p.Controls.Add(new Label { Text = label, AutoSize = true, Anchor = AnchorStyles.Left, Margin = new Padding(0, 6, 0, 0) }, 0, 0);
        p.Controls.Add(c, 1, 0);
        return p;
    }

    private static void Combo(ComboBox cb, IEnumerable<string> items)
    {
        cb.DropDownStyle = ComboBoxStyle.DropDownList;
        cb.FlatStyle = FlatStyle.Flat;
        cb.BackColor = Bg;
        cb.ForeColor = Fg;
        cb.Width = 280;
        cb.Items.AddRange(items.Cast<object>().ToArray());
    }

    private static void Check(CheckBox c, string text)
    {
        c.Text = text;
        c.AutoSize = true;
        c.Margin = new Padding(2, 4, 2, 4);
    }

    private static Label Hint(string text) => new()
    {
        Text = text,
        ForeColor = Dim,
        AutoSize = true,
        Font = new Font("Segoe UI", 8.5f),
        Margin = new Padding(3, 6, 3, 0),
        MaximumSize = new Size(440, 0),
    };

    private static string VersionInfo()
    {
        int build = Environment.OSVersion.Version.Build;
        string os = build >= 22000 ? "Windows 11" : "Windows 10";
        string note = GlassEngine.HasBackdropApi
            ? "alle Effekte verfügbar"
            : GlassEngine.IsWin11
                ? "Fenster: nur Mica verfügbar (für Acryl Windows 11 22H2 oder neuer)"
                : "Fenster-Glas wirkt unter Windows 10 nur eingeschränkt, Taskleiste voll";
        return $"Erkannt: {os} (Build {build}) – {note}";
    }

    // ---------- Werte ----------

    private void LoadValues()
    {
        RefreshMode();
        _taskbar.SelectedIndex = Array.FindIndex(TaskbarItems, i => i.v == _s.Taskbar);
        _windows.SelectedIndex = Array.FindIndex(WindowItems, i => i.v == _s.Windows);
        _opacity.Value = Math.Clamp(_s.TintOpacity, 0, 100);
        _dark.Checked = _s.ForceDarkMode;
        _border.Checked = _s.ColoredBorder;
        _extend.Checked = _s.ExtendIntoContent;
        _exclusions.Text = string.Join(Environment.NewLine, _s.Exclusions);
        try { _autostart.Checked = Autostart.IsEnabled; } catch { }
        _showDock.Checked = _s.ShowDock;
        LoadWidgetChecks();
        _hideTb.Checked = _s.HideTaskbar;
        _reserve.Checked = _s.ReserveDockSpace;
        _tint.SelectedIndex = (int)_s.Glass;
        _blur.SelectedIndex = Math.Clamp(_s.BlurLevel, 0, 2);
        _iconSize.Value = Math.Clamp(_s.DockIconSize, 40, 72);
        _dockMargin.Value = Math.Clamp(_s.DockBottomMargin, 0, 80);
        _shimmer.Checked = _s.ColorShimmer;
        _appInDock.Checked = _s.ShowAppInDock;
        _startMenu.Checked = _s.CustomStartMenu;
        _closeAnim.Checked = _s.CloseAnimation;
        _assistant.Checked = _s.ShowAssistant;
        _assistantSpeak.Checked = _s.AssistantSpeak;
        _aiSounds.Checked = _s.AssistantSounds;
        _voiceEngine.SelectedIndex = Math.Max(0, Array.IndexOf(VoiceEngines, _s.VoiceEngine));
        _gemVoice.SelectedIndex = Math.Max(0, Array.FindIndex(NaturalVoice.GeminiVoices, v => v.id == _s.GeminiVoice));
        _azVoice.SelectedIndex = Math.Max(0, Array.FindIndex(NaturalVoice.AzureVoices, v => v.id == _s.AzureVoice));
        _azRegion.Text = _s.AzureRegion ?? "westeurope";
        _aiProvider.SelectedIndex = AiProvider.IsGemini ? 0 : 1;
        _aiName.Text = _s.AssistantName;
        int mi = _mics.FindIndex(m => m.id == _s.MicDeviceId);
        _mic.SelectedIndex = mi >= 0 ? mi + 1 : 0;
        _wake.Checked = _s.WakeWordEnabled;
        _wakeSens.SelectedIndex = Math.Clamp(_s.WakeSensitivity, 0, 2);
        _eco.Checked = _s.EcoMode;
        _gridSize.Value = Math.Clamp((int)Math.Round(_s.GridSize / 10.0), 2, 16);
        UpdateGridLabel();
        _lockScreen.Checked = _s.LockScreen;
        _lockMinutes.Value = Math.Clamp(_s.LockScreenMinutes, 1, 30);
        UpdateLockLabel();
        UpdateColorButton();
        UpdateOpacityLabel();
    }

    private void Wire()
    {
        _showDock.CheckedChanged += (_, _) => { _s.ShowDock = _showDock.Checked; Changed(); };
        _showWidgets.CheckedChanged += (_, _) => { if (_loading) return; _s.ShowWidgets = _showWidgets.Checked; Changed(); };
        _equalizer.CheckedChanged += (_, _) => { if (_loading) return; _s.ShowEqualizer = _equalizer.Checked; Changed(); };
        _auraWidget.CheckedChanged += (_, _) => { if (_loading) return; _s.ShowAuraWidget = _auraWidget.Checked; Changed(); };
        _eco.CheckedChanged += (_, _) => { _s.EcoMode = _eco.Checked; Changed(); };
        _aiName.Leave += (_, _) => ApplyAiName();
        _mic.SelectedIndexChanged += (_, _) =>
        {
            _s.MicDeviceId = _mic.SelectedIndex <= 0 ? null : _mics[_mic.SelectedIndex - 1].id;
            _micTest.Text = "";
            Changed();
        };
        _wake.CheckedChanged += (_, _) => { _s.WakeWordEnabled = _wake.Checked; Changed(); };
        _wakeSens.SelectedIndexChanged += (_, _) =>
        {
            if (_loading || _wakeSens.SelectedIndex < 0) return;
            _s.WakeSensitivity = _wakeSens.SelectedIndex;
            Changed();
        };
        _aiName.KeyDown += (_, e) => { if (e.KeyCode == Keys.Enter) { ApplyAiName(); e.SuppressKeyPress = true; } };
        _hideIcons.CheckedChanged += (_, _) => { if (_loading) return; _s.HideDesktopIcons = _hideIcons.Checked; Changed(); };
        _lockWidgets.CheckedChanged += (_, _) => { if (_loading) return; _s.LockWidgets = _lockWidgets.Checked; Changed(); };
        _startMenu.CheckedChanged += (_, _) => { _s.CustomStartMenu = _startMenu.Checked; Changed(); };
        _closeAnim.CheckedChanged += (_, _) => { _s.CloseAnimation = _closeAnim.Checked; Changed(); };
        _assistant.CheckedChanged += (_, _) => { _s.ShowAssistant = _assistant.Checked; Changed(); };
        _assistantSpeak.CheckedChanged += (_, _) => { _s.AssistantSpeak = _assistantSpeak.Checked; Changed(); };
        _aiSounds.CheckedChanged += (_, _) =>
        {
            if (_loading) return;
            _s.AssistantSounds = _aiSounds.Checked;
            Changed();
            if (_aiSounds.Checked) _ = Chime.PlayStartAsync();
        };
        _voiceEngine.SelectedIndexChanged += (_, _) =>
        {
            if (_loading) return;
            _s.VoiceEngine = VoiceEngines[Math.Max(0, _voiceEngine.SelectedIndex)];
            _voiceTest.Text = "";
            Changed();
        };
        _gemVoice.SelectedIndexChanged += (_, _) =>
        {
            if (_loading || _gemVoice.SelectedIndex < 0) return;
            _s.GeminiVoice = NaturalVoice.GeminiVoices[_gemVoice.SelectedIndex].id;
            _voiceTest.Text = "";
            Changed();
        };
        _azVoice.SelectedIndexChanged += (_, _) =>
        {
            if (_loading || _azVoice.SelectedIndex < 0) return;
            _s.AzureVoice = NaturalVoice.AzureVoices[_azVoice.SelectedIndex].id;
            Changed();
        };
        _azRegion.Leave += (_, _) =>
        {
            var r = _azRegion.Text.Trim().ToLowerInvariant().Replace(" ", "");
            if (r.Length == 0) r = "westeurope";
            if (r == _s.AzureRegion) return;
            _s.AzureRegion = r;
            Changed();
        };
        _aiProvider.SelectedIndexChanged += (_, _) =>
        {
            _s.AssistantProvider = _aiProvider.SelectedIndex == 0 ? "gemini" : "claude";
            UpdateKeyStatus();
            UpdateAiHint();
            Changed();
        };
        _appInDock.CheckedChanged += (_, _) => { _s.ShowAppInDock = _appInDock.Checked; Changed(); };
        _shimmer.CheckedChanged += (_, _) => { _s.ColorShimmer = _shimmer.Checked; Changed(); };
        _snap.CheckedChanged += (_, _) =>
        {
            if (_loading) return;
            if (_widgets != null) _widgets.SetSnap(_snap.Checked);
            else _s.SnapToGrid = _snap.Checked;
            Changed();
        };
        _gridSize.ValueChanged += (_, _) =>
        {
            UpdateGridLabel();
            if (_loading) return;
            _s.GridSize = _gridSize.Value * 10;
            _s.Save();
            _widgets?.PreviewGrid(); // Raster sofort zeigen, damit man die Groesse sieht
        };
        _lockScreen.CheckedChanged += (_, _) => { _s.LockScreen = _lockScreen.Checked; Changed(); };
        _lockMinutes.ValueChanged += (_, _) => { _s.LockScreenMinutes = _lockMinutes.Value; UpdateLockLabel(); Changed(); };
        _hideTb.CheckedChanged += (_, _) => { _s.HideTaskbar = _hideTb.Checked; Changed(); };
        _reserve.CheckedChanged += (_, _) => { _s.ReserveDockSpace = _reserve.Checked; Changed(); };
        _tint.SelectedIndexChanged += (_, _) => { _s.Glass = (GlassTint)_tint.SelectedIndex; Changed(); };
        _blur.SelectedIndexChanged += (_, _) => { _s.BlurLevel = _blur.SelectedIndex; Changed(); };
        _iconSize.MouseUp += (_, _) => { _s.DockIconSize = _iconSize.Value; Changed(); };
        _iconSize.KeyUp += (_, _) => { _s.DockIconSize = _iconSize.Value; Changed(); };
        _dockMargin.MouseUp += (_, _) => { _s.DockBottomMargin = _dockMargin.Value; Changed(); };
        _dockMargin.KeyUp += (_, _) => { _s.DockBottomMargin = _dockMargin.Value; Changed(); };
        _taskbar.SelectedIndexChanged += (_, _) => { _s.Taskbar = TaskbarItems[_taskbar.SelectedIndex].v; Changed(); };
        _windows.SelectedIndexChanged += (_, _) => { _s.Windows = WindowItems[_windows.SelectedIndex].v; Changed(); };
        _opacity.ValueChanged += (_, _) => { _s.TintOpacity = _opacity.Value; UpdateOpacityLabel(); Changed(); };
        _dark.CheckedChanged += (_, _) => { _s.ForceDarkMode = _dark.Checked; Changed(); };
        _border.CheckedChanged += (_, _) => { _s.ColoredBorder = _border.Checked; Changed(); };
        _extend.CheckedChanged += (_, _) => { _s.ExtendIntoContent = _extend.Checked; Changed(); };
        _exclusions.Leave += (_, _) =>
        {
            _s.Exclusions = _exclusions.Lines.Select(l => l.Trim()).Where(l => l.Length > 0).ToList();
            Changed();
        };
        _autostart.CheckedChanged += (_, _) =>
        {
            if (_loading) return;
            try { Autostart.Set(_autostart.Checked); }
            catch (Exception ex) { MessageBox.Show(this, "Autostart konnte nicht geändert werden:\n" + ex.Message, "GlasDesign"); }
        };
    }

    private void LoadWidgetChecks()
    {
        bool was = _loading;
        _loading = true;
        _showWidgets.Checked = _s.ShowWidgets;
        _equalizer.Checked = _s.ShowEqualizer;
        _auraWidget.Checked = _s.ShowAuraWidget;
        _hideIcons.Checked = _s.HideDesktopIcons;
        _lockWidgets.Checked = _s.LockWidgets;
        _snap.Checked = _s.SnapToGrid;
        _loading = was;
    }

    /// Speichert sofort, wendet die Aenderung aber erst kurz danach an. So bleibt das Fenster
    /// beim Schieben von Reglern fluessig und mehrere schnelle Aenderungen werden zusammengefasst.
    private void Changed()
    {
        if (_loading) return;
        _s.Save();
        _applyDelay.Stop();
        _applyDelay.Start();
    }

    private void ApplyNow()
    {
        _applyDelay.Stop();
        try { _onChanged(); }
        catch (Exception ex) { Log.Error("Einstellungen", ex); }
    }

    private void PickColor()
    {
        using var dlg = new ColorDialog { Color = _s.Tint, FullOpen = true };
        if (dlg.ShowDialog(this) == DialogResult.OK)
        {
            _s.Tint = dlg.Color;
            UpdateColorButton();
            Changed();
        }
    }

    private void UpdateColorButton()
    {
        var c = _s.Tint;
        _color.BackColor = c;
        _color.ForeColor = (c.R * 0.299 + c.G * 0.587 + c.B * 0.114) > 140 ? Color.Black : Color.White;
        _color.Text = $"#{c.R:X2}{c.G:X2}{c.B:X2}";
    }

    private Label? _aiHintRef;

    private void ApplyAiName()
    {
        var n = _aiName.Text.Trim();
        if (n.Length == 0) n = "Athena";
        if (n == _s.AssistantName) return;
        _s.AssistantName = n;
        Changed();
    }

    private void UpdateAiHint()
    {
        if (_aiHintRef == null) return;
        _aiHintRef.Text = (AiProvider.IsGemini
            ? "Gemini: Schlüssel kostenlos auf aistudio.google.com (mit Google-Konto anmelden → „Create API key“). " +
              "Im Gratis-Tarif gibt es ein Tageslimit, und Google darf die Eingaben zur Verbesserung nutzen. "
            : "Claude: Schlüssel auf console.anthropic.com (eigenes Konto, Abrechnung pro Anfrage – ein Claude-Abo zählt dafür nicht). ") +
            "Der Schlüssel wird verschlüsselt nur auf diesem PC gespeichert. " +
            "Sprachfunktion: Mikrofon für Desktop-Apps erlauben (Windows → Datenschutz → Mikrofon). Der Name wird offline auf dem PC erkannt – " +
            "am besten ein seltener Name mit drei Silben, sonst springt sie bei ähnlichen Wörtern an.";
    }

    private void UpdateKeyStatus()
    {
        bool stored = AssistantKey.HasStoredKey;
        _keyStatus.Text = stored ? "✓ gespeichert" : AssistantKey.Available ? "aus Umgebungsvariable" : "fehlt noch";
        _keyStatus.ForeColor = stored || AssistantKey.Available ? Color.FromArgb(90, 220, 150) : Color.FromArgb(255, 170, 90);
    }

    /// Modus-Anzeige aktualisieren (auch wenn ueber das Tray-Menue oder das Dock gewechselt wurde).
    public void RefreshMode()
    {
        bool glas = _s.Enabled;
        string label = glas ? "Modus: GlasDesign" : "Modus: Windows-Standard";
        string btn = glas ? "Zu Windows-Standard wechseln" : "Zu GlasDesign wechseln";
        if (_modeLabel.Text != label) _modeLabel.Text = label;
        if (_modeBtn.Text != btn) _modeBtn.Text = btn;
        var bg = glas ? Color.FromArgb(70, 70, 80) : Color.FromArgb(10, 132, 255);
        if (_modeBtn.BackColor != bg) _modeBtn.BackColor = bg;
    }

    private void UpdateGridLabel() => _gridSizeValue.Text = $"{_gridSize.Value * 10} px";

    private void UpdateLockStatus()
    {
        if (_getLockStatus == null) return;
        try { _lockStatus.Text = "Status: " + _getLockStatus(); } catch { }
    }

    private void UpdateLockLabel() =>
        _lockMinutesValue.Text = _lockMinutes.Value == 1 ? "1 Minute" : $"{_lockMinutes.Value} Minuten";

    private void UpdateOpacityLabel() => _opacityValue.Text = $"{_opacity.Value} %";

    protected override void OnFormClosing(FormClosingEventArgs e)
    {
        // Ausnahmen uebernehmen, falls das Feld noch Fokus hatte
        _s.Exclusions = _exclusions.Lines.Select(l => l.Trim()).Where(l => l.Length > 0).ToList();
        _s.Save();
        _applyDelay.Stop();
        _onChanged();
        _applyDelay.Dispose();
        _statusTimer.Stop();
        _statusTimer.Dispose();
        base.OnFormClosing(e);
    }
}
