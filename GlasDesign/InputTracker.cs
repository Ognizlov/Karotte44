using System.Runtime.InteropServices;

namespace GlasDesign;

/// Eigene Erkennung von echten Eingaben fuer den Sperrbildschirm.
///
/// GetLastInputInfo zaehlt jede Eingabe – auch kuenstliche, die andere Programme senden
/// (Wach-halte-Tools, Controller-Software, Makros) und winziges Maus-Zittern. Dann wird man
/// nie "inaktiv". Hier zaehlen nur echte Tastatur-/Maus-Eingaben (nicht "injected")
/// und Mausbewegungen ab ein paar Pixeln.
internal static class InputTracker
{
    public enum Kind { None, Move, Key, Click, Wheel }

    private const int WH_KEYBOARD_LL = 13, WH_MOUSE_LL = 14;
    private const int WM_MOUSEMOVE = 0x0200, WM_MOUSEWHEEL = 0x020A, WM_MOUSEHWHEEL = 0x020E;
    private const int WM_LBUTTONDOWN = 0x0201, WM_RBUTTONDOWN = 0x0204, WM_MBUTTONDOWN = 0x0207, WM_XBUTTONDOWN = 0x020B;
    private const int WM_KEYDOWN = 0x0100, WM_SYSKEYDOWN = 0x0104, WM_KEYUP = 0x0101, WM_SYSKEYUP = 0x0105;
    private const uint VK_LWIN = 0x5B, VK_RWIN = 0x5C;
    private const byte VK_MASK = 0xE8; // unbelegte Taste: macht aus "Win allein" eine Kombination

    /// Windows-Taste allein abfangen und stattdessen das Glas-Startmenue oeffnen.
    public static volatile bool InterceptWin;
    /// Gerade nicht abfangen (z. B. Fernsteuerung im Vollbild) – dann oeffnet Windows sein eigenes Startmenue.
    public static volatile bool PassWin;
    /// Wird auf dem Hook-Thread ausgeloest, wenn die Windows-Taste allein gedrueckt wurde.
    public static event Action? WinTapped;
    private static bool _winDown, _winCombo;

    /// Linke Maustaste gedrueckt (Bildschirmpixel). Laeuft direkt auf dem Hook-Thread: Handler muessen schnell sein.
    public static event Action<int, int>? LeftButtonDown;
    /// Alt+F4 gedrueckt – bevor das Programm die Taste bekommt. Laeuft auf dem Hook-Thread.
    public static event Action? AltF4;
    private const uint VK_F4 = 0x73, LLKHF_ALTDOWN = 0x20;
    private const uint LLMHF_INJECTED = 0x01, LLKHF_INJECTED = 0x10;
    private const int MoveThreshold = 4; // Pixel – kleineres Zittern zaehlt nicht

    [StructLayout(LayoutKind.Sequential)]
    private struct MSLLHOOKSTRUCT
    {
        public int X, Y;
        public uint mouseData, flags, time;
        public IntPtr extra;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct KBDLLHOOKSTRUCT
    {
        public uint vkCode, scanCode, flags, time;
        public IntPtr extra;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct MSG
    {
        public IntPtr hwnd;
        public uint message;
        public IntPtr wParam, lParam;
        public uint time;
        public int x, y;
    }

    private delegate IntPtr HookProc(int code, IntPtr wParam, IntPtr lParam);

    [DllImport("user32.dll", SetLastError = true)]
    private static extern IntPtr SetWindowsHookEx(int id, HookProc proc, IntPtr hMod, uint threadId);
    [DllImport("user32.dll")]
    private static extern bool UnhookWindowsHookEx(IntPtr hook);
    [DllImport("user32.dll")]
    private static extern IntPtr CallNextHookEx(IntPtr hook, int code, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll")]
    private static extern int GetMessage(out MSG msg, IntPtr hwnd, uint min, uint max);
    [DllImport("kernel32.dll")]
    private static extern IntPtr GetModuleHandle(string? name);
    [DllImport("kernel32.dll")]
    private static extern uint GetCurrentThreadId();
    [DllImport("user32.dll")]
    private static extern bool PostThreadMessage(uint threadId, uint msg, IntPtr wParam, IntPtr lParam);
    private const uint WM_QUIT = 0x0012;

    private static HookProc? _mouseProc, _keyProc; // gegen Garbage Collection festhalten
    private static long _lastTick = Environment.TickCount64;
    private static int _kind;
    private static int _anchorX = int.MinValue, _anchorY;
    private static bool _started;
    private static uint _threadId;
    private static int _generation;

    /// true, wenn die Hooks laufen (sonst wird auf GetLastInputInfo zurueckgegriffen).
    public static bool Active { get; private set; }

    public static void Start()
    {
        if (_started) return;
        _started = true;
        int gen = Interlocked.Increment(ref _generation);
        var t = new Thread(() => Run(gen)) { IsBackground = true, Name = "GlasDesign Eingaben" };
        t.Start();
    }

    /// Hooks abbauen, wenn nichts sie mehr braucht (z. B. im Windows-Standard-Modus):
    /// dann laeuft keine einzige Maus-/Tastatureingabe mehr ueber GlasDesign.
    public static void Stop()
    {
        if (!_started) return;
        _started = false;
        Interlocked.Increment(ref _generation);
        uint tid = _threadId;
        if (tid != 0) PostThreadMessage(tid, WM_QUIT, IntPtr.Zero, IntPtr.Zero);
    }

    private static void Run(int gen)
    {
        try
        {
            _threadId = GetCurrentThreadId();
            _mouseProc = MouseHook;
            _keyProc = KeyHook;
            var mod = GetModuleHandle(null);
            var m = SetWindowsHookEx(WH_MOUSE_LL, _mouseProc, mod, 0);
            var k = SetWindowsHookEx(WH_KEYBOARD_LL, _keyProc, mod, 0);
            if (m == IntPtr.Zero || k == IntPtr.Zero)
            {
                Log.Write($"Eingabe-Erkennung: Hooks nicht verfuegbar (Fehler {Marshal.GetLastWin32Error()}), nutze GetLastInputInfo");
                if (m != IntPtr.Zero) UnhookWindowsHookEx(m);
                if (k != IntPtr.Zero) UnhookWindowsHookEx(k);
                return;
            }
            if (gen != Volatile.Read(ref _generation))
            {
                // waehrend des Starts schon wieder gestoppt
                UnhookWindowsHookEx(m);
                UnhookWindowsHookEx(k);
                return;
            }
            Active = true;
            while (GetMessage(out _, IntPtr.Zero, 0, 0) > 0) { }
            UnhookWindowsHookEx(m);
            UnhookWindowsHookEx(k);
        }
        catch (Exception ex)
        {
            Log.Error("Eingabe-Erkennung", ex);
        }
        finally
        {
            if (gen == Volatile.Read(ref _generation) || !_started) Active = false;
        }
    }

    private static void Mark(Kind k)
    {
        Interlocked.Exchange(ref _lastTick, Environment.TickCount64);
        Interlocked.Exchange(ref _kind, (int)k);
    }

    // Direkt aus dem Speicher lesen statt Marshal.PtrToStructure: keine Speicher-Allokation pro Mausbewegung
    // (Gaming-Maeuse melden bis zu 1000 Bewegungen pro Sekunde).
    private static unsafe IntPtr MouseHook(int code, IntPtr wParam, IntPtr lParam)
    {
        if (code >= 0)
        {
            try
            {
                var d = *(MSLLHOOKSTRUCT*)lParam;
                if ((d.flags & LLMHF_INJECTED) == 0)
                {
                    int msg = (int)wParam;
                    if (msg == WM_MOUSEMOVE)
                    {
                        if (_anchorX == int.MinValue || Math.Abs(d.X - _anchorX) >= MoveThreshold || Math.Abs(d.Y - _anchorY) >= MoveThreshold)
                        {
                            bool first = _anchorX == int.MinValue;
                            _anchorX = d.X;
                            _anchorY = d.Y;
                            if (!first) Mark(Kind.Move);
                        }
                    }
                    else if (msg is WM_MOUSEWHEEL or WM_MOUSEHWHEEL) { Mark(Kind.Wheel); if (_winDown) _winCombo = true; }
                    else if (msg is WM_LBUTTONDOWN or WM_RBUTTONDOWN or WM_MBUTTONDOWN or WM_XBUTTONDOWN)
                    {
                        Mark(Kind.Click);
                        if (_winDown) _winCombo = true;
                        if (msg == WM_LBUTTONDOWN)
                        {
                            try { LeftButtonDown?.Invoke(d.X, d.Y); } catch { }
                        }
                    }
                }
            }
            catch { }
        }
        return CallNextHookEx(IntPtr.Zero, code, wParam, lParam);
    }

    private static unsafe IntPtr KeyHook(int code, IntPtr wParam, IntPtr lParam)
    {
        if (code >= 0)
        {
            try
            {
                int msg = (int)wParam;
                var d = *(KBDLLHOOKSTRUCT*)lParam;
                if ((d.flags & LLKHF_INJECTED) == 0)
                {
                    bool isWin = d.vkCode is VK_LWIN or VK_RWIN;
                    if (msg is WM_KEYDOWN or WM_SYSKEYDOWN)
                    {
                        Mark(Kind.Key);
                        if (d.vkCode == VK_F4 && (d.flags & LLKHF_ALTDOWN) != 0)
                        {
                            try { AltF4?.Invoke(); } catch { }
                        }
                        if (isWin)
                        {
                            if (!_winDown) { _winDown = true; _winCombo = false; }
                        }
                        else if (_winDown) _winCombo = true; // Win+E, Win+D usw. bleiben unangetastet
                    }
                    else if ((msg is WM_KEYUP or WM_SYSKEYUP) && isWin && _winDown)
                    {
                        bool tap = !_winCombo;
                        _winDown = false;
                        if (tap && InterceptWin && !PassWin && WinTapped != null)
                        {
                            // Windows oeffnet sein Startmenue beim Loslassen von "Win allein".
                            // Eine unbelegte Taste dazwischen macht daraus eine Kombination -> kein Startmenue.
                            Native.keybd_event(VK_MASK, 0, 0, UIntPtr.Zero);
                            Native.keybd_event(VK_MASK, 0, Native.KEYEVENTF_KEYUP, UIntPtr.Zero);
                            ThreadPool.QueueUserWorkItem(_ => WinTapped?.Invoke());
                        }
                    }
                }
            }
            catch { }
        }
        return CallNextHookEx(IntPtr.Zero, code, wParam, lParam);
    }

    /// Zeitpunkt (Environment.TickCount64) der letzten echten Eingabe.
    public static long LastActivity
    {
        get
        {
            if (Active) return Interlocked.Read(ref _lastTick);
            // Rueckfall: Systemwert (32-Bit-Millisekunden) auf TickCount64 umrechnen
            uint idle = Native.IdleMilliseconds();
            return Environment.TickCount64 - idle;
        }
    }

    public static Kind LastKind => Active ? (Kind)Volatile.Read(ref _kind) : Kind.Key;

    public static long IdleMilliseconds => Math.Max(0, Environment.TickCount64 - LastActivity);
}
