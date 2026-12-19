using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text.RegularExpressions;

namespace GlasDesign;

/// Aktionen fuer Apps aus dem Startmenue (Rechtsklick): als Administrator starten, Speicherort, Ziel-Pfad.
internal static class AppActions
{
    /// Store-Apps ("Paket!App") lassen sich nicht als Administrator starten und haben keinen Programmordner.
    public static bool IsStoreApp(AppInfo app) => app.ParsingName.Contains('!');

    private static readonly Dictionary<string, string?> TargetCache = new(StringComparer.OrdinalIgnoreCase);
    private static readonly Regex GuidPrefix = new(@"^\{([0-9A-Fa-f\-]{36})\}(.*)$", RegexOptions.Compiled);

    /// Programmdatei hinter einem Startmenue-Eintrag (oder null, wenn es keine gibt).
    public static string? TargetPath(AppInfo app)
    {
        if (TargetCache.TryGetValue(app.ParsingName, out var cached)) return cached;
        string? path = null;
        try
        {
            if (!IsStoreApp(app))
            {
                path = ResolveParsingName(app.ParsingName);
                if (path == null || !File.Exists(path)) path = LinkTarget(app.ParsingName);
                if (path != null && !File.Exists(path)) path = null;
            }
        }
        catch { path = null; }
        TargetCache[app.ParsingName] = path;
        return path;
    }

    /// Startmenue-Namen wie "{Programme-GUID}\Ordner\app.exe" oder ein voller Pfad.
    private static string? ResolveParsingName(string parsing)
    {
        var m = GuidPrefix.Match(parsing);
        if (m.Success)
        {
            if (SHGetKnownFolderPath(Guid.Parse(m.Groups[1].Value), 0, IntPtr.Zero, out var p) != 0) return null;
            try { return Marshal.PtrToStringUni(p) + m.Groups[2].Value; }
            finally { Marshal.FreeCoTaskMem(p); }
        }
        return Path.IsPathRooted(parsing) ? parsing : null;
    }

    /// Ziel der Verknuepfung, die Windows fuer den Eintrag kennt (z. B. "Chrome" -> chrome.exe).
    private static string? LinkTarget(string parsing)
    {
        var iid = typeof(IShellItem2).GUID;
        if (SHCreateItemFromParsingName(@"shell:AppsFolder\" + parsing, IntPtr.Zero, ref iid, out var item) != 0 || item == null)
            return null;
        try
        {
            var key = new PROPERTYKEY { fmtid = new Guid("B9B4B3FC-2B51-4A42-B5D8-324146AFCF25"), pid = 2 }; // System.Link.TargetParsingPath
            if (item.GetString(ref key, out var s) != 0 || s == IntPtr.Zero) return null;
            try { return Environment.ExpandEnvironmentVariables(Marshal.PtrToStringUni(s) ?? ""); }
            finally { Marshal.FreeCoTaskMem(s); }
        }
        finally { Marshal.ReleaseComObject(item); }
    }

    /// Als Administrator starten (Windows fragt wie gewohnt nach). Abbrechen ist kein Fehler.
    public static void RunAsAdmin(AppInfo app)
    {
        try
        {
            var exe = TargetPath(app);
            if (exe != null)
            {
                Process.Start(new ProcessStartInfo(exe)
                {
                    UseShellExecute = true,
                    Verb = "runas",
                    WorkingDirectory = Path.GetDirectoryName(exe) ?? "",
                })?.Dispose();
                return;
            }
            // ohne bekannte Programmdatei: Windows selbst den Eintrag erhoeht oeffnen lassen
            if (SHParseDisplayName(@"shell:AppsFolder\" + app.ParsingName, IntPtr.Zero, out var pidl, 0, out _) != 0 || pidl == IntPtr.Zero)
                throw new InvalidOperationException("Eintrag nicht gefunden");
            try
            {
                var sei = new SHELLEXECUTEINFO
                {
                    cbSize = Marshal.SizeOf<SHELLEXECUTEINFO>(),
                    fMask = 0x0000000C, // SEE_MASK_INVOKEIDLIST
                    lpVerb = "runas",
                    lpIDList = pidl,
                    nShow = 1,
                };
                if (!ShellExecuteEx(ref sei))
                {
                    int err = Marshal.GetLastWin32Error();
                    if (err != 1223) throw new System.ComponentModel.Win32Exception(err); // 1223 = abgebrochen
                }
            }
            finally { Marshal.FreeCoTaskMem(pidl); }
        }
        catch (System.ComponentModel.Win32Exception ex) when (ex.NativeErrorCode == 1223)
        {
            // Nutzer hat die Administrator-Abfrage abgebrochen
        }
        catch (Exception ex)
        {
            Log.Error("Als Administrator starten", ex);
            System.Windows.Forms.MessageBox.Show($"„{app.Name}“ ließ sich nicht als Administrator starten.", "GlasDesign",
                System.Windows.Forms.MessageBoxButtons.OK, System.Windows.Forms.MessageBoxIcon.Information);
        }
    }

    /// Explorer mit markierter Programmdatei oeffnen.
    public static void OpenLocation(string path)
    {
        try
        {
            Process.Start(new ProcessStartInfo("explorer.exe", $"/select,\"{path}\"") { UseShellExecute = true })?.Dispose();
        }
        catch (Exception ex) { Log.Error("Dateispeicherort", ex); }
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct PROPERTYKEY
    {
        public Guid fmtid;
        public uint pid;
    }

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct SHELLEXECUTEINFO
    {
        public int cbSize;
        public uint fMask;
        public IntPtr hwnd;
        public string? lpVerb;
        public string? lpFile;
        public string? lpParameters;
        public string? lpDirectory;
        public int nShow;
        public IntPtr hInstApp;
        public IntPtr lpIDList;
        public string? lpClass;
        public IntPtr hkeyClass;
        public uint dwHotKey;
        public IntPtr hIconOrMonitor;
        public IntPtr hProcess;
    }

    [DllImport("shell32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool ShellExecuteEx(ref SHELLEXECUTEINFO info);

    [DllImport("shell32.dll", CharSet = CharSet.Unicode)]
    private static extern int SHParseDisplayName(string name, IntPtr bindCtx, out IntPtr pidl, uint sfgaoIn, out uint sfgaoOut);

    [DllImport("shell32.dll")]
    private static extern int SHGetKnownFolderPath([MarshalAs(UnmanagedType.LPStruct)] Guid id, uint flags, IntPtr token, out IntPtr path);

    [DllImport("shell32.dll", CharSet = CharSet.Unicode)]
    private static extern int SHCreateItemFromParsingName(string path, IntPtr bindCtx, ref Guid riid,
                                                          [MarshalAs(UnmanagedType.Interface)] out IShellItem2? item);

    [ComImport, Guid("7e9fb0d3-919f-4307-ab2e-9b1860310c93"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IShellItem2
    {
        // IShellItem
        [PreserveSig] int BindToHandler(IntPtr pbc, ref Guid bhid, ref Guid riid, out IntPtr ppv);
        [PreserveSig] int GetParent(out IntPtr ppsi);
        [PreserveSig] int GetDisplayName(uint sigdnName, out IntPtr ppszName);
        [PreserveSig] int GetAttributes(uint sfgaoMask, out uint psfgaoAttribs);
        [PreserveSig] int Compare(IntPtr psi, uint hint, out int piOrder);
        // IShellItem2
        [PreserveSig] int GetPropertyStore(int flags, ref Guid riid, out IntPtr ppv);
        [PreserveSig] int GetPropertyStoreWithCreateObject(int flags, IntPtr punkCreateObject, ref Guid riid, out IntPtr ppv);
        [PreserveSig] int GetPropertyStoreForKeys(IntPtr rgKeys, uint cKeys, int flags, ref Guid riid, out IntPtr ppv);
        [PreserveSig] int GetPropertyDescriptionList(ref PROPERTYKEY keyType, ref Guid riid, out IntPtr ppv);
        [PreserveSig] int Update(IntPtr pbc);
        [PreserveSig] int GetProperty(ref PROPERTYKEY key, IntPtr ppropvar);
        [PreserveSig] int GetCLSID(ref PROPERTYKEY key, out Guid pclsid);
        [PreserveSig] int GetFileTime(ref PROPERTYKEY key, out long pft);
        [PreserveSig] int GetInt32(ref PROPERTYKEY key, out int pi);
        [PreserveSig] int GetString(ref PROPERTYKEY key, out IntPtr ppsz);
    }
}
