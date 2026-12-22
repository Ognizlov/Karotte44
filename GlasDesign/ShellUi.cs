using System.Windows;
using System.Windows.Threading;

namespace GlasDesign;

/// Verwaltet Dock, Kontrollzentrum, Taskleiste und Arbeitsbereich.
internal sealed class ShellUi : IDisposable
{
    private const uint EVENT_SYSTEM_FOREGROUND = 0x0003;

    private readonly Settings _s;
    private readonly TaskbarHider _hider;
    private readonly WorkArea _workArea = new();
    private readonly DispatcherTimer _timer = new() { Interval = TimeSpan.FromMilliseconds(250) };
    private readonly MediaService _media;
    private readonly RadioService _radios = new();
    private readonly Native.WinEventDelegate _fgProc;
    private IntPtr _fgHook;

    private DockWindow? _dock;
    private ControlCenterWindow? _cc;
    private LockScreenWindow? _lock;
    private StartMenuWindow? _start;
    private TrayOverflowWindow? _overflow;
    private bool _shellUiActive;
    private readonly DispatcherTimer _startTimer = new() { Interval = TimeSpan.FromMilliseconds(500) };
    private readonly Dispatcher _ui = Dispatcher.CurrentDispatcher;
    private readonly DispatcherTimer _idleTimer = new() { Interval = TimeSpan.FromSeconds(1) };
    private readonly CloseAnimator _closeFx = new();
    private AssistantWindow? _assistant;
    private AssistantBrain? _brain;
    private WakeWord? _wake;

    /// Was der KI-Assistent in GlasDesign ausloesen darf (setzt TrayApp).
    public AssistantActions AssistantActions { get; } = new();
    private bool _lockBlockedLogged;
    private bool _lockArmed; // erst nach einer neuen Eingabe (auch nach dem Programmstart) automatisch zeigen

    /// true, solange der Sperrbildschirm sichtbar ist (Widgets werden dann ausgeblendet).
    public event Action<bool>? LockScreenChanged;

    /// Klick auf das GlasDesign-Symbol im Dock.
    public event Action? SettingsRequested;
    /// "Zu Windows-Standard wechseln" (Dock, Hintergrund-Apps-Menue).
    public event Action? WindowsStandardRequested;
    /// "GlasDesign beenden" (Hintergrund-Apps-Menue).
    public event Action? ExitRequested;
    private string _signature = "";
    private bool _hiddenForFullscreen; // Vollbild, Startmenue oder eingeblendete Taskleiste
    private bool? _hasBrightness;
    private bool _leftoverFixed;

    public ShellUi(Settings s)
    {
        _s = s;
        _hider = new TaskbarHider(s);
        AiProvider.S = s;
        if (s.AssistantNameVersion < 2)
        {
            // alte Standardnamen: "Aura" loeste zu oft aus, "Lumira" kannte die Spracherkennung nicht -> "Athena"
            var old = (s.AssistantName ?? "").Trim();
            if (old.Length == 0 || old.Equals("Aura", StringComparison.OrdinalIgnoreCase) || old.Equals("Lumira", StringComparison.OrdinalIgnoreCase))
                s.AssistantName = "Athena";
            s.AssistantNameVersion = 2;
            try { s.Save(); } catch { }
        }
        _media = new MediaService(Dispatcher.CurrentDispatcher);
        _timer.Tick += (_, _) => Tick();
        _idleTimer.Tick += (_, _) => CheckIdle();
        // Windows-Taste: oeffnet auch im Vollbild Startmenue + Dock (nur Fernsteuerung behaelt sie fuer sich)
        _startTimer.Tick += (_, _) =>
        {
            try { InputTracker.PassWin = SystemActions.IsRemoteFullscreen(); } catch { }
        };
        InputTracker.WinTapped += () => _ui.BeginInvoke(ToggleStartMenu);
        if (Backdrop.StaticMode) Backdrop.TakeSnapshot();
        // sofort reagieren, wenn ein anderes Fenster in den Vordergrund kommt
        _fgProc = (_, _, _, _, _, _, _) => CheckFullscreen();
        _fgHook = Native.SetWinEventHook(EVENT_SYSTEM_FOREGROUND, EVENT_SYSTEM_FOREGROUND, IntPtr.Zero, _fgProc, 0, 0, Native.WINEVENT_OUTOFCONTEXT);
        _ = _media.InitAsync();
        _ = _radios.InitAsync();
        Task.Run(() => _hasBrightness = Brightness.Get() != null);
    }

    public void Apply()
    {
        try
        {
            bool wantDock = _s.Enabled && _s.ShowDock;

            // Aussehen geaendert -> Fenster neu aufbauen
            string sig = $"{_s.Glass}|{_s.BlurLevel}|{_s.DockIconSize}|{_s.DockBottomMargin}|{_s.ColorShimmer}|{_s.ShowAppInDock}|{_s.ShowAssistant}";
            if (sig != _signature)
            {
                _signature = sig;
                CloseWindows();
            }

            if (wantDock && _dock == null)
            {
                _dock = new DockWindow(_s);
                _dock.ControlCenterRequested += ToggleControlCenter;
                _dock.SettingsRequested += () => SettingsRequested?.Invoke();
                _dock.StartRequested += ToggleStartMenu;
                _dock.AssistantRequested += () => ToggleAssistant();
                _dock.AppOpened += () => _start?.Close2();
                _dock.OverflowRequested += ToggleOverflow;
                _dock.WindowsStandardRequested += () => WindowsStandardRequested?.Invoke();
                _dock.Show();
            }
            else if (!wantDock && _dock != null)
            {
                _dock.Close();
                _dock = null;
                _cc?.Hide();
                _overflow?.Hide();
            }

            if (wantDock && _s.HideTaskbar) _hider.Hide();
            else _hider.Restore();

            // Platz fuers Dock nur auf Wunsch freihalten (einmal setzen, nicht staendig nachsetzen)
            if (wantDock && _s.ReserveDockSpace)
            {
                double scale = DpiScale();
                _workArea.Reserve(0, (int)Math.Ceiling((_dock!.TotalHeight + 4) * scale));
            }
            else
            {
                _workArea.Restore();
                if (wantDock && _s.HideTaskbar && !_leftoverFixed)
                {
                    // Reste aelterer Versionen (freigehaltener Rand oben) einmalig beseitigen
                    _workArea.ResetToFullScreenOnce();
                    _leftoverFixed = true;
                }
            }

            if (_dock != null) _timer.Start();
            else _timer.Stop();

            bool startMenu = _s.Enabled && _s.CustomStartMenu;
            InputTracker.InterceptWin = startMenu;
            if (startMenu)
            {
                InputTracker.Start();
                _startTimer.Start();
                if (AppCatalog.Apps.Count == 0) AppCatalog.Refresh();
            }
            else
            {
                _startTimer.Stop();
                _start?.Hide();
            }

            ApplyWakeWord();
        _closeFx.Eco = _s.EcoMode;
        _closeFx.Enabled = _s.Enabled && _s.CloseAnimation;

            if (_s.Enabled && _s.LockScreen)
            {
                InputTracker.Start();
                _idleTimer.Start();
            }
            else
            {
                _idleTimer.Stop();
                LockStatus = "aus";
            }

            // Maus-/Tastatur-Hooks nur, solange etwas sie braucht (Windows-Standard: gar nicht)
            if (!(_s.Enabled && (startMenu || _s.LockScreen || _s.CloseAnimation))) InputTracker.Stop();
        }
        catch (Exception ex)
        {
            Log.Error("ShellUi.Apply", ex);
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
            CheckFullscreen();
            // Windows-Taskleiste versteckt halten – ausser waehrend das Windows-Startmenue/die Suche offen ist
            if (_s.HideTaskbar && !_shellUiActive) _hider.Enforce();
        }
        catch (Exception ex)
        {
            Log.Error("ShellUi.Tick", ex);
        }
    }

    /// Bei Vollbild (Spiele, Videos, Praesentationen) Dock ausblenden.
    private void CheckFullscreen()
    {
        try
        {
            if (_dock == null) return;
            if (_lock?.IsVisible == true) return; // waehrend des Sperrbildschirms bleibt das Dock aus
            // Dock ausblenden bei Vollbild sowie wenn Startmenue/Suche offen oder die Windows-Taskleiste
            // eingeblendet ist (sonst verdeckt das Dock deren Knoepfe)
            _shellUiActive = SystemActions.IsShellUiActive();
            // Unser Startmenue ist offen -> Dock immer zeigen, auch wenn dahinter eine Vollbild-App laeuft
            bool full = _start?.IsVisible != true
                        && (SystemActions.IsFullscreenForeground()
                            || _shellUiActive
                            || (_s.HideTaskbar && _hider.IsRevealed()));
            if (full == _hiddenForFullscreen) return;
            _hiddenForFullscreen = full;
            if (full)
            {
                _cc?.Hide();
                _overflow?.Hide();
                _dock.Hide();
            }
            else
            {
                _dock.Show();
            }
        }
        catch (Exception ex)
        {
            Log.Error("Vollbild", ex);
        }
    }

    /// Prueft die Inaktivitaet und blendet nach der eingestellten Zeit den Sperrbildschirm ein.
    private void CheckIdle()
    {
        try
        {
            long idle = InputTracker.IdleMilliseconds;
            long need = Math.Clamp(_s.LockScreenMinutes, 1, 120) * 60_000L;
            if (_lock?.IsVisible == true)
            {
                LockStatus = "wird gerade angezeigt";
                return;
            }
            if (idle < 3000) _lockArmed = true;
            if (!_lockArmed)
            {
                LockStatus = "wartet auf die nächste Eingabe";
                return;
            }
            if (idle < need)
            {
                LockStatus = $"{Fmt(idle)} ohne Eingabe – erscheint bei {Fmt(need)}";
                return;
            }
            // Nur auf dem Desktop: ueber YouTube (auch im Vollbild), Spielen, Filmen oder anderen
            // offenen Programmen nicht – dann jede Sekunde erneut pruefen, statt aufzugeben
            if (!SystemActions.IsOnDesktop(out var what))
            {
                LockStatus = $"wartet: nicht auf dem Desktop ({what} im Vordergrund)";
                if (!_lockBlockedLogged) Log.Write("Sperrbildschirm: " + LockStatus);
                _lockBlockedLogged = true;
                return;
            }
            _lockArmed = false;
            _lockBlockedLogged = false;
            Log.Write($"Sperrbildschirm: nach {Fmt(idle)} ohne Eingabe angezeigt");
            ShowLockScreen();
        }
        catch (Exception ex)
        {
            Log.Error("Leerlauf", ex);
        }
    }

    /// Aktueller Zustand des Sperrbildschirms (wird in den Einstellungen live angezeigt).
    public string LockStatus { get; private set; } = "aus";

    private static string Fmt(long ms)
    {
        var t = TimeSpan.FromMilliseconds(ms);
        return $"{(int)t.TotalMinutes}:{t.Seconds:00}";
    }

    public void ShowLockScreen()
    {
        try
        {
            if (_lock == null)
            {
                _lock = new LockScreenWindow(_media);
                _lock.Dismissed += () =>
                {
                    LockScreenChanged?.Invoke(false);
                    _hiddenForFullscreen = true; // Dock ist gerade aus -> neu auswerten und ggf. zeigen
                    CheckFullscreen();
                };
            }
            if (_lock.IsShowing) return;
            _cc?.Hide();
            _start?.Hide();
            _assistant?.Close2();
            _dock?.Hide();
            if (_dock != null) _hiddenForFullscreen = true;
            LockScreenChanged?.Invoke(true);
            _lock.ShowNow();
        }
        catch (Exception ex)
        {
            Log.Error("Sperrbildschirm", ex);
        }
    }

    /// KI-Assistent oeffnen/schliessen (Dock-Kugel, Tray-Menue).
    public void ToggleAssistant(bool listen = false)
    {
        try
        {
            if (_lock?.IsVisible == true) return;
            EnsureAssistant();
            if (_assistant!.IsVisible)
            {
                _assistant.Close2();
                return;
            }
            if ((DateTime.Now - _assistant.LastHidden).TotalMilliseconds < 300) return;
            _cc?.Hide();
            _start?.Hide();
            double w = _assistant.SurfaceWidth, h = _assistant.SurfaceHeight;
            double left = (SystemParameters.PrimaryScreenWidth - w) / 2;
            double top = _dock != null && _dock.IsVisible
                ? _dock.SurfaceTop - h - 14
                : (SystemParameters.PrimaryScreenHeight - h) / 2;
            _assistant.ShowAt(left, Math.Max(8, top), listen);
        }
        catch (Exception ex)
        {
            Log.Error("KI-Assistent", ex);
        }
    }

    /// Namens-Erkennung ("Hey Athena") an/aus.
    private void ApplyWakeWord()
    {
        try
        {
            bool on = _s.Enabled && _s.ShowAssistant && _s.WakeWordEnabled && !Program.DemoMode;
            if (!on) { _wake?.Stop(); return; }
            _wake ??= new WakeWord(OnWakeWord);
            _wake.Start(AssistantHub.Name);
        }
        catch (Exception ex) { Log.Error("Namens-Erkennung", ex); }
    }

    private void OnWakeWord()
    {
        if (_lock?.IsVisible == true || AssistantHub.Current != AssistantHub.Mode.Idle) return;
        AssistantListenFromWidget();
    }

    private void EnsureAssistant()
    {
        _brain ??= new AssistantBrain((name, input) =>
            _ui.InvokeAsync(() => AssistantTools.RunAsync(name, input, _media, AssistantActions)).Task.Unwrap());
        _assistant ??= new AssistantWindow(_s, _brain);
    }

    /// Klick aufs KI-Widget: direkt zuhoeren, ohne das Chat-Fenster zu oeffnen.
    public void AssistantListenFromWidget()
    {
        try
        {
            if (_lock?.IsVisible == true) return;
            EnsureAssistant();
            _assistant!.ListenFromWidget();
        }
        catch (Exception ex)
        {
            Log.Error("KI-Widget", ex);
        }
    }

    /// Doppelklick aufs KI-Widget: Chat oeffnen (falls zu).
    public void OpenAssistantChat()
    {
        EnsureAssistant();
        if (_assistant!.IsVisible) _assistant.Activate();
        else ToggleAssistant();
    }

    public void HideAssistant() => _assistant?.Close2();

    /// Testlauf: Assistent mit Beispiel-Unterhaltung zeigen (ohne echte Anfrage).
    public void DemoAssistant()
    {
        ToggleAssistant();
        _assistant?.DemoConversation();
    }

    /// Testlauf: Position eines Dock-Symbols in eine Datei schreiben (der Test klickt dann echt mit der Maus).
    public void DemoLocateInDock(string exeName) => File.WriteAllText(
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "GlasDesign", "dock-where.txt"),
        _dock?.DemoLocate(exeName) ?? "-");

    /// Testlauf: Schliess-Animation einmal langsam zeigen.
    public void DemoCloseAnimation() => _closeFx.Demo();

    /// Glas-Startmenue oeffnen/schliessen (Windows-Taste oder Start-Knopf im Dock).
    public void ToggleStartMenu()
    {
        try
        {
            if (_lock?.IsVisible == true) return;
            _start ??= new StartMenuWindow(_s);
            if (_start.IsVisible)
            {
                _start.Close2();
                return;
            }
            if ((DateTime.Now - _start.LastHidden).TotalMilliseconds < 300) return;
            _cc?.Hide();
            if (_dock != null)
            {
                // aus dem Vollbild heraus: Dock mit einblenden, damit man direkt eine App auswaehlen kann
                _hiddenForFullscreen = false;
                if (!_dock.IsVisible) _dock.Show();
                _dock.Raise();
            }
            double bottomSpace = _dock != null && _dock.IsVisible ? SystemParameters.PrimaryScreenHeight - _dock.SurfaceTop + 14 : 40;
            _start.FitHeight(SystemParameters.PrimaryScreenHeight - bottomSpace - 30);
            double w = _start.SurfaceWidth, h = _start.SurfaceHeight;
            double left = (SystemParameters.PrimaryScreenWidth - w) / 2;
            double top = _dock != null && _dock.IsVisible
                ? _dock.SurfaceTop - h - 14
                : (SystemParameters.PrimaryScreenHeight - h) / 2;
            _start.ShowAt(left, Math.Max(8, top));
        }
        catch (Exception ex)
        {
            Log.Error("Startmenü", ex);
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
            // Der Klick aufs Dock hat das Zentrum gerade geschlossen -> nicht sofort wieder oeffnen
            if ((DateTime.Now - _cc.LastHidden).TotalMilliseconds < 350) return;

            double left, top;
            if (_dock != null && _dock.IsVisible)
            {
                left = _dock.SurfaceLeft + _dock.SurfaceWidth - _cc.SurfaceWidth;
                top = _dock.SurfaceTop - _cc.SurfaceHeight - 12;
            }
            else
            {
                left = SystemParameters.PrimaryScreenWidth - _cc.SurfaceWidth - 12;
                top = SystemParameters.PrimaryScreenHeight - _cc.SurfaceHeight - 12;
            }
            left = Math.Clamp(left, 8, SystemParameters.PrimaryScreenWidth - _cc.SurfaceWidth - 8);
            _cc.ShowAt(left, Math.Max(8, top));
        }
        catch (Exception ex)
        {
            Log.Error("ControlCenter", ex);
        }
    }

    /// Pfeil im Dock: Hintergrund-Apps (wie der Infobereich-Pfeil bei Windows).
    public void ToggleOverflow()
    {
        try
        {
            if (_overflow == null)
            {
                _overflow = new TrayOverflowWindow(_s);
                _overflow.SettingsRequested += () => SettingsRequested?.Invoke();
                _overflow.WindowsStandardRequested += () => WindowsStandardRequested?.Invoke();
                _overflow.ExitRequested += () => ExitRequested?.Invoke();
            }
            if (_overflow.IsVisible)
            {
                _overflow.Hide();
                return;
            }
            if ((DateTime.Now - _overflow.LastHidden).TotalMilliseconds < 350) return;
            _cc?.Hide();
            _start?.Hide();
            double right, bottom;
            if (_dock != null && _dock.IsVisible)
            {
                right = _dock.OverflowAnchorRight + 40;
                bottom = _dock.SurfaceTop - 12;
            }
            else
            {
                right = SystemParameters.PrimaryScreenWidth - 12;
                bottom = SystemParameters.PrimaryScreenHeight - 12;
            }
            right = Math.Min(right, SystemParameters.PrimaryScreenWidth - 8);
            _overflow.Open(right, bottom);
        }
        catch (Exception ex)
        {
            Log.Error("Hintergrund-Apps", ex);
        }
    }

    public void HideOverflow() => _overflow?.Hide();

    /// Windows-Standard: Taskleiste und Arbeitsbereich so wie vor GlasDesign (auch wenn in dieser
    /// Sitzung noch nichts ausgeblendet wurde, z. B. Reste einer frueheren Version).
    public void RestoreWindowsDefaults()
    {
        try { _workArea.Restore(); } catch (Exception ex) { Log.Error("Arbeitsbereich", ex); }
        try { _hider.Restore(force: true); } catch (Exception ex) { Log.Error("Taskleiste", ex); }
    }

    private void CloseWindows()
    {
        _dock?.Close();
        _dock = null;
        _cc?.Close();
        _cc = null;
        _start?.Close();
        _start = null;
        _overflow?.Close();
        _overflow = null;
        _assistant?.Close();
        _assistant = null;
    }

    public void Dispose()
    {
        _timer.Stop();
        _idleTimer.Stop();
        _startTimer.Stop();
        InputTracker.InterceptWin = false;
        _closeFx.Dispose();
        _wake?.Dispose();
        _lock?.Close();
        _lock = null;
        if (_fgHook != IntPtr.Zero) Native.UnhookWinEvent(_fgHook);
        _fgHook = IntPtr.Zero;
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
