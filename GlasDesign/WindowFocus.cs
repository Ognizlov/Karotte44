using System.Runtime.InteropServices;
using System.Windows.Threading;
using static GlasDesign.Native;

namespace GlasDesign;

/// Holt Programme zuverlaessig nach vorne – auch wenn gerade eine andere App im Vollbild laeuft.
///
/// Ein einfaches SetForegroundWindow reicht dafuer nicht: liegt die Vollbild-App "immer im Vordergrund",
/// oeffnet sich das andere Programm unsichtbar dahinter; und manche Vollbild-Apps (oder Windows, wenn unser
/// Startmenue zugeht) holen sich den Fokus sofort zurueck. Deshalb wird nach dem Wechsel kurz nachgeprueft
/// und nur wenn noetig die verdeckende Vollbild-App minimiert. Alles laeuft auf dem UI-Thread.
internal static class WindowFocus
{
    private const long ExTopmost = 0x8, ExTransparent = 0x20;
    private const int ShowMinNoActive = 7;
    private static readonly int[] CheckAt = { 70, 180, 350, 600 };   // ms nach dem Klick
    private static int _generation;                                  // neuer Klick bricht den alten Ablauf ab

    [DllImport("user32.dll")]
    private static extern bool ShowWindowAsync(IntPtr hwnd, int cmd);

    /// Vorhandenes Fenster nach vorne holen.
    public static void Activate(IntPtr target)
    {
        int gen = ++_generation;
        var before = CoveringWindow(target);
        Bring(target);
        _ = VerifyAsync(gen, target, before);
    }

    private static async Task VerifyAsync(int gen, IntPtr target, IntPtr before)
    {
        try
        {
            int waited = 0;
            foreach (int at in CheckAt)
            {
                await Task.Delay(at - waited);
                waited = at;
                if (gen != _generation || !IsWindow(target)) return;
                var fg = GetForegroundWindow();
                bool front = SameApp(fg, target);
                // Nutzer (oder ein anderes Programm) hat inzwischen etwas Drittes nach vorne geholt -> nicht stoeren
                if (!front && fg != IntPtr.Zero && fg != before && !AppWindows.IsOwn(fg)
                    && !SystemActions.IsDesktopLike(fg) && !SystemActions.IsShellUiActive()) return;

                bool uncovered = false;
                foreach (var w in CoversAbove(target))
                {
                    // liegt trotz Wechsel noch bildschirmfuellend darueber ("immer im Vordergrund")
                    ShowWindowAsync(w, ShowMinNoActive);
                    uncovered = true;
                }
                if (!front && at == CheckAt[^1] && before != IntPtr.Zero && fg == before)
                {
                    // Vollbild-App gibt den Fokus nicht her -> minimieren, wie man es sonst von Hand macht
                    ShowWindowAsync(before, ShowMinNoActive);
                    uncovered = true;
                    await Task.Delay(120);
                    if (gen != _generation) return;
                }
                if (!front || uncovered) Bring(target);
            }
        }
        catch (Exception ex) { Log.Error("Fenster nach vorne", ex); }
    }

    /// Programm starten und sein neues Fenster nach vorne holen, falls gerade eine App den Bildschirm fuellt.
    public static void Launch(Action start, string? exe)
    {
        int gen = ++_generation;
        var before = CoveringWindow(IntPtr.Zero);
        var known = before == IntPtr.Zero ? new HashSet<IntPtr>() : AppWindows.List().Select(w => w.Hwnd).ToHashSet();
        start();
        if (before != IntPtr.Zero) _ = WaitForWindowAsync(gen, before, known, exe);
    }

    private static async Task WaitForWindowAsync(int gen, IntPtr before, HashSet<IntPtr> known, string? exe)
    {
        try
        {
            long t0 = Environment.TickCount64, otherSince = 0;
            while (Environment.TickCount64 - t0 < 15_000)
            {
                await Task.Delay(200);
                if (gen != _generation) return;
                var windows = AppWindows.List();
                var fresh = windows.Where(w => !known.Contains(w.Hwnd)).ToList();
                var hit = fresh.FirstOrDefault(w => exe == null || w.ExePath.Equals(exe, StringComparison.OrdinalIgnoreCase));
                if (hit == null && fresh.Count > 0)
                {
                    // Starter-Programme oeffnen ihr Fenster oft aus einer anderen .exe
                    if (otherSince == 0) otherSince = Environment.TickCount64;
                    else if (Environment.TickCount64 - otherSince > 1000) hit = fresh[0];
                }
                // laeuft schon und oeffnet kein zweites Fenster -> das vorhandene zeigen
                if (hit == null && fresh.Count == 0 && exe != null && Environment.TickCount64 - t0 > 2500)
                    hit = windows.FirstOrDefault(w => w.ExePath.Equals(exe, StringComparison.OrdinalIgnoreCase));
                if (hit != null) { Activate(hit.Hwnd); return; }

                var fg = GetForegroundWindow();
                if (fg != IntPtr.Zero && fg != before && known.Contains(fg)) return; // Nutzer ist schon woanders
            }
        }
        catch (Exception ex) { Log.Error("Programmstart nach vorne", ex); }
    }

    private static void Bring(IntPtr h)
    {
        if (IsIconic(h)) ShowWindow(h, SW_RESTORE);
        SetForegroundWindow(h);
        if (GetForegroundWindow() != h) ForceForeground(h);
    }

    /// Bekannter Trick: kurzer Alt-Tastendruck erlaubt den Fokuswechsel.
    public static void ForceForeground(IntPtr h)
    {
        keybd_event(VK_MENU, 0, 0, UIntPtr.Zero);
        keybd_event(VK_MENU, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
        SetForegroundWindow(h);
    }

    private static bool SameApp(IntPtr fg, IntPtr target)
    {
        if (fg == IntPtr.Zero) return false;
        if (fg == target || GetAncestor(fg, 3 /* GA_ROOTOWNER */) == target) return true;
        var a = AppWindows.PathOfWindow(fg);
        return a != null && a.Equals(AppWindows.PathOfWindow(target), StringComparison.OrdinalIgnoreCase);
    }

    /// Oberstes fremdes Fenster, das seinen ganzen Bildschirm bedeckt (Vollbild oder maximiert ohne Taskleiste).
    private static IntPtr CoveringWindow(IntPtr except)
    {
        IntPtr found = IntPtr.Zero;
        EnumWindows((h, _) =>
        {
            if (h == except || !Covers(h, IntPtr.Zero)) return true;
            found = h;
            return false;
        }, IntPtr.Zero);
        return found;
    }

    /// "Immer im Vordergrund"-Fenster anderer Programme, die ueber dem Ziel liegen und dessen Bildschirm bedecken.
    private static List<IntPtr> CoversAbove(IntPtr target)
    {
        var list = new List<IntPtr>();
        if (IsIconic(target)) return list;
        EnumWindows((h, _) =>
        {
            if (h == target) return false; // ab hier liegt alles darunter
            if ((GetWindowLongPtr(h, GWL_EXSTYLE).ToInt64() & ExTopmost) != 0 && Covers(h, target) && !SameApp(h, target)) list.Add(h);
            return true;
        }, IntPtr.Zero);
        return list;
    }

    private static bool Covers(IntPtr h, IntPtr sameScreenAs)
    {
        if (!IsWindowVisible(h) || IsIconic(h) || AppWindows.IsOwn(h)) return false;
        // durchklickbare Overlays (Grafiktreiber, Discord …) zaehlen nicht
        long ex = GetWindowLongPtr(h, GWL_EXSTYLE).ToInt64();
        if ((ex & (WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE | ExTransparent)) != 0) return false;
        if (!GetWindowRect(h, out var r)) return false;
        var screen = System.Windows.Forms.Screen.FromHandle(h);
        var b = screen.Bounds;
        const int tol = 2;
        if (r.Left > b.Left + tol || r.Top > b.Top + tol || r.Right < b.Right - tol || r.Bottom < b.Bottom - tol) return false;
        if (sameScreenAs != IntPtr.Zero && System.Windows.Forms.Screen.FromHandle(sameScreenAs).DeviceName != screen.DeviceName) return false;
        return !AppWindows.IsCloakedWindow(h) && !SystemActions.IsDesktopLike(h) && !SystemActions.IsShellWindow(h);
    }
}
