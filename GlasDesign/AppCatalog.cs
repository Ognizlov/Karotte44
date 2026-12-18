using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Media;
using System.Windows.Media.Imaging;

namespace GlasDesign;

internal sealed record AppInfo(string Name, string ParsingName, ImageSource? Icon);

/// Liest alle installierten Apps aus "shell:AppsFolder" (wie das echte Startmenue: Desktop-Programme
/// und Store-Apps) samt Symbolen. Laeuft auf einem eigenen STA-Thread, damit die Oberflaeche nicht haengt.
internal static class AppCatalog
{
    private static readonly object Gate = new();
    private static readonly Dictionary<string, ImageSource?> IconCache = new(StringComparer.OrdinalIgnoreCase);
    private static bool _loading;

    public static List<AppInfo> Apps { get; private set; } = new();
    public static event Action? Changed;

    public static void Refresh()
    {
        lock (Gate)
        {
            if (_loading) return;
            _loading = true;
        }
        var t = new Thread(() =>
        {
            try
            {
                var list = Enumerate();
                if (list.Count > 0)
                {
                    bool changed = list.Count != Apps.Count ||
                                   list.Where((a, i) => a.ParsingName != Apps[i].ParsingName || a.Icon != Apps[i].Icon).Any();
                    Apps = list;
                    if (changed) Changed?.Invoke();
                }
            }
            catch (Exception ex)
            {
                Log.Error("App-Liste", ex);
            }
            finally
            {
                lock (Gate) _loading = false;
            }
        }) { IsBackground = true, Name = "GlasDesign Apps" };
        t.SetApartmentState(ApartmentState.STA);
        t.Start();
    }

    public static void Launch(AppInfo app) =>
        SystemActions.Launch("explorer.exe", $"\"shell:AppsFolder\\{app.ParsingName}\"");

    private static readonly string[] Junk =
    {
        "uninstall", "deinstall", "readme", "liesmich", "release notes", "website", "homepage", "support",
    };

    private static List<AppInfo> Enumerate()
    {
        var result = new List<AppInfo>();
        var folderId = new Guid("1e87508d-89c2-42f0-8a7e-645a0f50ca58"); // FOLDERID_AppsFolder
        if (SHGetKnownFolderItem(ref folderId, 0, IntPtr.Zero, typeof(IShellItem).GUID, out var folderObj) != 0) return result;
        var folder = (IShellItem)folderObj;
        var bhid = new Guid("94f60519-2850-4924-aa5a-d15e84868039"); // BHID_EnumItems
        var iid = typeof(IEnumShellItems).GUID;
        folder.BindToHandler(IntPtr.Zero, ref bhid, ref iid, out var enumObj);
        var en = (IEnumShellItems)enumObj;
        var seen = new HashSet<string>(StringComparer.CurrentCultureIgnoreCase);
        while (en.Next(1, out var item, out uint fetched) == 0 && fetched == 1)
        {
            try
            {
                string name = DisplayName(item, SIGDN_NORMALDISPLAY);
                string parsing = DisplayName(item, SIGDN_PARENTRELATIVEPARSING);
                if (name.Length == 0 || parsing.Length == 0) continue;
                var lower = name.ToLowerInvariant();
                if (Junk.Any(lower.Contains)) continue;
                if (!seen.Add(name)) continue;
                ImageSource? icon;
                lock (Gate) IconCache.TryGetValue(parsing, out icon);
                if (icon == null)
                {
                    icon = LoadIcon(item);
                    lock (Gate) IconCache[parsing] = icon;
                }
                result.Add(new AppInfo(name, parsing, icon));
            }
            catch { }
            finally
            {
                Marshal.ReleaseComObject(item);
            }
        }
        Marshal.ReleaseComObject(en);
        Marshal.ReleaseComObject(folder);
        result.Sort((a, b) => string.Compare(a.Name, b.Name, StringComparison.CurrentCultureIgnoreCase));
        return result;
    }

    private static string DisplayName(IShellItem item, uint sigdn)
    {
        if (item.GetDisplayName(sigdn, out var p) != 0 || p == IntPtr.Zero) return "";
        try { return Marshal.PtrToStringUni(p) ?? ""; }
        finally { Marshal.FreeCoTaskMem(p); }
    }

    private static ImageSource? LoadIcon(IShellItem item)
    {
        if (item is not IShellItemImageFactory f) return null;
        if (f.GetImage(new SIZE { cx = 128, cy = 128 }, SIIGBF_BIGGERSIZEOK | SIIGBF_ICONONLY, out var hbmp) != 0 || hbmp == IntPtr.Zero)
            return null;
        try
        {
            var raw = ReadPixels(hbmp);
            if (raw == null) return null;
            // gleichmaessig machen: Raender weg, weisse Rahmen weg, gleiche Groesse, Schatten eingebacken
            byte[] px;
            try { px = IconNormalizer.Normalize(raw.Value.px, raw.Value.w, raw.Value.h); }
            catch (Exception ex)
            {
                Log.Write("Symbol: Vereinheitlichen fehlgeschlagen (" + ex.Message + ")");
                var plain = BitmapSource.Create(raw.Value.w, raw.Value.h, 96, 96, PixelFormats.Pbgra32, null, raw.Value.px, raw.Value.w * 4);
                plain.Freeze();
                return plain;
            }
            int n = IconNormalizer.Size;
            var src = BitmapSource.Create(n, n, 96, 96, PixelFormats.Pbgra32, null, px, n * 4);
            src.Freeze();
            return src;
        }
        finally { Native.DeleteObject(hbmp); }
    }

    /// HBITMAP (32 Bit, mit Alpha) -> Pixel (BGRA, vormultipliziert), von oben nach unten ausgelesen.
    private static (byte[] px, int w, int h)? ReadPixels(IntPtr hbmp)
    {
        if (GetObject(hbmp, Marshal.SizeOf<BITMAP>(), out var bm) == 0 || bm.bmWidth <= 0 || bm.bmHeight == 0) return null;
        int w = bm.bmWidth, h = Math.Abs(bm.bmHeight);
        var bmi = new Native.BITMAPINFOHEADER
        {
            biSize = Marshal.SizeOf<Native.BITMAPINFOHEADER>(),
            biWidth = w,
            biHeight = -h,
            biPlanes = 1,
            biBitCount = 32,
        };
        var px = new byte[w * h * 4];
        IntPtr dc = Native.CreateCompatibleDC(IntPtr.Zero);
        try
        {
            if (GetDIBits(dc, hbmp, 0, (uint)h, px, ref bmi, 0) == 0) return null;
        }
        finally
        {
            Native.DeleteDC(dc);
        }
        bool hasAlpha = false;
        for (int i = 3; i < px.Length; i += 4) if (px[i] != 0) { hasAlpha = true; break; }
        if (!hasAlpha) for (int i = 3; i < px.Length; i += 4) px[i] = 255;
        return (px, w, h);
    }

    // ---------------- COM / Win32 ----------------

    private const uint SIGDN_NORMALDISPLAY = 0;
    private const uint SIGDN_PARENTRELATIVEPARSING = 0x80018001;
    private const int SIIGBF_BIGGERSIZEOK = 0x1;
    private const int SIIGBF_ICONONLY = 0x4;

    [StructLayout(LayoutKind.Sequential)]
    private struct SIZE { public int cx, cy; }

    [StructLayout(LayoutKind.Sequential)]
    private struct BITMAP
    {
        public int bmType, bmWidth, bmHeight, bmWidthBytes;
        public ushort bmPlanes, bmBitsPixel;
        public IntPtr bmBits;
    }

    [DllImport("shell32.dll")]
    private static extern int SHGetKnownFolderItem(ref Guid rfid, int flags, IntPtr token, [MarshalAs(UnmanagedType.LPStruct)] Guid riid,
                                                   [MarshalAs(UnmanagedType.Interface)] out object item);

    [DllImport("gdi32.dll")]
    private static extern int GetObject(IntPtr h, int size, out BITMAP bm);

    [DllImport("gdi32.dll")]
    private static extern int GetDIBits(IntPtr dc, IntPtr hbmp, uint start, uint lines, byte[] bits, ref Native.BITMAPINFOHEADER bmi, uint usage);

    [ComImport, Guid("43826d1e-e718-42ee-bc55-a1e261c37bfe"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IShellItem
    {
        void BindToHandler(IntPtr pbc, ref Guid bhid, ref Guid riid, [MarshalAs(UnmanagedType.Interface)] out object ppv);
        void GetParent(out IShellItem ppsi);
        [PreserveSig] int GetDisplayName(uint sigdnName, out IntPtr ppszName);
        void GetAttributes(uint sfgaoMask, out uint psfgaoAttribs);
        void Compare(IShellItem psi, uint hint, out int piOrder);
    }

    [ComImport, Guid("70629033-e363-4a28-a567-0db78006e6d7"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IEnumShellItems
    {
        [PreserveSig] int Next(uint celt, out IShellItem rgelt, out uint pceltFetched);
        void Skip(uint celt);
        void Reset();
        void Clone(out IEnumShellItems ppenum);
    }

    [ComImport, Guid("bcc18b79-ba16-442f-80c4-8a59c30c463b"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IShellItemImageFactory
    {
        [PreserveSig] int GetImage(SIZE size, int flags, out IntPtr phbm);
    }
}
