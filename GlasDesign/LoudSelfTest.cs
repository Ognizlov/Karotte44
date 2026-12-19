using System.Globalization;
using System.Runtime.InteropServices;

namespace GlasDesign;

/// Testlauf (--loud-selftest datei): laedt den Lautstaerke-Baustein wie ein Audio-Programm, schickt
/// Testtoene durch und prueft Lautstaerke, Obergrenze und Verzoegerung. Schreibt das Ergebnis in die Datei.
internal static class LoudSelfTest
{
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr HostCallback(IntPtr fx, int op, int index, IntPtr value, IntPtr ptr, float opt);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr MainProc(HostCallback host);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate IntPtr DispatcherProc(IntPtr fx, int op, int index, IntPtr value, IntPtr ptr, float opt);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void ProcessProc(IntPtr fx, IntPtr inputs, IntPtr outputs, int frames);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern IntPtr LoadLibraryW(string path);
    [DllImport("kernel32.dll", CharSet = CharSet.Ansi)]
    private static extern IntPtr GetProcAddress(IntPtr module, string name);

    public static int Run(string outFile)
    {
        var report = new List<string>();
        bool ok = true;
        void Check(bool cond, string what) { report.Add((cond ? "OK   " : "FEHLER ") + what); ok &= cond; }
        try
        {
            using var src = typeof(LoudSelfTest).Assembly.GetManifestResourceStream("glasloud64.dll");
            if (src == null) { report.Add("FEHLER Baustein nicht in der exe enthalten"); File.WriteAllLines(outFile, report); return 1; }
            var dll = Path.Combine(Path.GetTempPath(), "glasloud-selftest.dll");
            using (var f = File.Create(dll)) src.CopyTo(f);

            Directory.CreateDirectory(LoudBoost.LevelDir);
            LoudBoost.WriteLevel(18);

            var mod = LoadLibraryW(dll);
            Check(mod != IntPtr.Zero, "Baustein laedt (LoadLibrary)");
            var entry = GetProcAddress(mod, "VSTPluginMain");
            Check(entry != IntPtr.Zero, "Einstiegspunkt VSTPluginMain vorhanden");
            HostCallback host = (_, op, _, _, _, _) => op == 1 ? (IntPtr)2400 : IntPtr.Zero; // audioMasterVersion
            var fx = Marshal.GetDelegateForFunctionPointer<MainProc>(entry)(host);
            Check(fx != IntPtr.Zero, "Effekt wird erzeugt");
            Check(Marshal.ReadInt32(fx, 0) == 0x56737450, "Kennung 'VstP' an der richtigen Stelle");
            Check(Marshal.ReadInt32(fx, 48) == 2 && Marshal.ReadInt32(fx, 52) == 2, "2 Ein- und 2 Ausgaenge");
            Check((Marshal.ReadInt32(fx, 56) & (1 << 4)) != 0, "processReplacing angeboten");
            var disp = Marshal.GetDelegateForFunctionPointer<DispatcherProc>(Marshal.ReadIntPtr(fx, 8));
            var proc = Marshal.GetDelegateForFunctionPointer<ProcessProc>(Marshal.ReadIntPtr(fx, 120));

            disp(fx, 0, 0, IntPtr.Zero, IntPtr.Zero, 0);            // effOpen
            disp(fx, 10, 0, IntPtr.Zero, IntPtr.Zero, 48000f);      // effSetSampleRate
            disp(fx, 11, 0, (IntPtr)480, IntPtr.Zero, 0);           // effSetBlockSize
            disp(fx, 12, 0, (IntPtr)1, IntPtr.Zero, 0);             // effMainsChanged(an)
            int delay = Marshal.ReadInt32(fx, 80);
            Check(delay > 0 && delay < 1000, $"Verzoegerung gemeldet: {delay} Samples ({delay / 48.0:0.0} ms)");
            Thread.Sleep(400);                                      // Lese-Thread holt den Wert

            const int sr = 48000, block = 480, total = sr * 4;
            var inL = new float[total]; var inR = new float[total];
            for (int i = 0; i < total; i++)
            {
                double t = (double)i / sr;
                double amp = i < total / 2 ? 0.05 : 0.95;           // 2 s leise, 2 s sehr laut
                inL[i] = (float)(amp * Math.Sin(2 * Math.PI * 440 * t));
                inR[i] = (float)(amp * Math.Sin(2 * Math.PI * 660 * t));
            }
            var outL = new float[total]; var outR = new float[total];
            IntPtr bufIn = Marshal.AllocHGlobal(block * 4 * 2), bufOut = Marshal.AllocHGlobal(block * 4 * 2);
            IntPtr ptrIn = Marshal.AllocHGlobal(IntPtr.Size * 2), ptrOut = Marshal.AllocHGlobal(IntPtr.Size * 2);
            try
            {
                Marshal.WriteIntPtr(ptrIn, 0, bufIn); Marshal.WriteIntPtr(ptrIn, IntPtr.Size, bufIn + block * 4);
                Marshal.WriteIntPtr(ptrOut, 0, bufOut); Marshal.WriteIntPtr(ptrOut, IntPtr.Size, bufOut + block * 4);
                var tmp = new float[block];
                for (int pos = 0; pos < total; pos += block)
                {
                    Marshal.Copy(inL, pos, bufIn, block);
                    Marshal.Copy(inR, pos, bufIn + block * 4, block);
                    proc(fx, ptrIn, ptrOut, block);
                    Marshal.Copy(bufOut, tmp, 0, block); Array.Copy(tmp, 0, outL, pos, block);
                    Marshal.Copy(bufOut + block * 4, tmp, 0, block); Array.Copy(tmp, 0, outR, pos, block);
                }
            }
            finally
            {
                Marshal.FreeHGlobal(bufIn); Marshal.FreeHGlobal(bufOut); Marshal.FreeHGlobal(ptrIn); Marshal.FreeHGlobal(ptrOut);
            }

            double Rms(float[] a, int from, int to) { double s = 0; for (int i = from; i < to; i++) s += a[i] * (double)a[i]; return Math.Sqrt(s / (to - from)); }
            double quietGain = 20 * Math.Log10(Rms(outL, sr / 2, total / 2) / Rms(inL, sr / 2, total / 2));
            double peak = 0; bool finite = true;
            for (int i = 0; i < total; i++)
            {
                peak = Math.Max(peak, Math.Max(Math.Abs(outL[i]), Math.Abs(outR[i])));
                finite &= float.IsFinite(outL[i]) && float.IsFinite(outR[i]);
            }
            double loudOut = 20 * Math.Log10(Rms(outL, total / 2 + sr / 2, total) / 0.707);
            var inv = CultureInfo.InvariantCulture;
            Check(finite, "keine ungueltigen Werte");
            Check(Math.Abs(quietGain - 18) < 0.5, string.Format(inv, "leise Musik +18 dB lauter (gemessen {0:+0.0} dB)", quietGain));
            Check(peak <= 0.8914, string.Format(inv, "nie ueber der Grenze -1 dBFS (Spitze {0:0.0000})", peak));
            Check(loudOut > -2.5, string.Format(inv, "laute Musik bleibt voll laut ({0:0.0} dBFS Effektivwert)", loudOut));

            LoudBoost.WriteLevel(0);
            Thread.Sleep(400);
            disp(fx, 1, 0, IntPtr.Zero, IntPtr.Zero, 0);            // effClose
            GC.KeepAlive(host);
            report.Add("OK   Baustein sauber geschlossen");
        }
        catch (Exception ex)
        {
            report.Add("FEHLER " + ex.GetType().Name + ": " + ex.Message);
            ok = false;
        }
        report.Insert(0, ok ? "LOUDTEST BESTANDEN" : "LOUDTEST FEHLGESCHLAGEN");
        File.WriteAllLines(outFile, report);
        return ok ? 0 : 1;
    }
}
