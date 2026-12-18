namespace GlasDesign;

/// Macht App-Symbole gleichmaessig (wie im iPhone-Homescreen):
///  - schneidet leere, durchsichtige Raender ab, damit alle Symbole gleich gross wirken
///  - entfernt den weissen Rahmen, den Windows um kleine, alte Symbole zeichnet (kleines Bild mitten im weissen Kasten)
///  - quadratische, volle Kacheln bekommen abgerundete Ecken (Squircle)
///  - ein weicher Schatten wird gleich eingebacken (statt eines teuren Schatten-Effekts pro Symbol)
/// Arbeitet nur mit Pixeln (BGRA, vormultipliziertes Alpha), ohne WPF.
internal static class IconNormalizer
{
    public const int Size = 128;
    private const int Margin = 10;               // Platz fuer den Schatten
    private const int TileSize = Size - 2 * Margin;
    private const int ShapeSize = 96;            // freie Formen etwas kleiner, damit sie optisch gleich gross wirken

    public static byte[] Normalize(byte[] src, int w, int h)
    {
        var px = (byte[])src.Clone();
        var bb = BBox(px, w, h, 0, 0, w, h, 20);
        if (bb.w <= 0) return Compose(px, w, h, (0, 0, w, h), tile: false);

        // kleines Symbol in einem hellen Kasten (Windows-Rahmen fuer Symbole ohne grosse Aufloesung)?
        if (FindFramed(px, w, h, bb, out var inner))
        {
            RemovePlate(px, w, h, inner);
            var again = BBox(px, w, h, inner.x, inner.y, inner.w, inner.h, 20);
            bb = again.w > 0 ? again : inner;
        }

        bool tile = IsFullTile(px, w, bb);
        return Compose(px, w, h, bb, tile);
    }

    // ---------------- Erkennung ----------------

    private static (int x, int y, int w, int h) BBox(byte[] px, int w, int h, int rx, int ry, int rw, int rh, int minA)
    {
        int x0 = int.MaxValue, y0 = int.MaxValue, x1 = -1, y1 = -1;
        for (int y = ry; y < ry + rh; y++)
            for (int x = rx; x < rx + rw; x++)
                if (px[(y * w + x) * 4 + 3] > minA)
                {
                    if (x < x0) x0 = x; if (x > x1) x1 = x;
                    if (y < y0) y0 = y; if (y > y1) y1 = y;
                }
        return x1 < 0 ? (0, 0, 0, 0) : (x0, y0, x1 - x0 + 1, y1 - y0 + 1);
    }

    /// Rahmen-Hintergrund: durchsichtig oder hell grau/weiss (deckend oder halb durchsichtig).
    private static bool PlateLike(byte[] px, int i)
    {
        int a = px[i + 3];
        if (a <= 24) return true;
        int b = px[i] * 255 / a, g = px[i + 1] * 255 / a, r = px[i + 2] * 255 / a;
        int max = Math.Max(r, Math.Max(g, b)), min = Math.Min(r, Math.Min(g, b));
        return min > 185 && max - min < 30;
    }

    /// Farbig oder dunkel – also echter Bildinhalt, keine hellgraue Kontur.
    private static bool Significant(byte[] px, int i)
    {
        int a = px[i + 3];
        if (a < 128) return false;
        int b = px[i] * 255 / a, g = px[i + 1] * 255 / a, r = px[i + 2] * 255 / a;
        int max = Math.Max(r, Math.Max(g, b)), min = Math.Min(r, Math.Min(g, b));
        return max - min >= 40 || (r * 3 + g * 6 + b) / 10 < 130;
    }

    private static bool FindFramed(byte[] px, int w, int h, (int x, int y, int w, int h) bb, out (int x, int y, int w, int h) inner)
    {
        inner = bb;
        if (bb.w < 24 || bb.h < 24) return false;
        int t = Math.Max(2, (int)(Math.Min(bb.w, bb.h) * 0.08));
        int total = 0, plate = 0;
        for (int y = bb.y; y < bb.y + bb.h; y++)
            for (int x = bb.x; x < bb.x + bb.w; x++)
            {
                int dx = Math.Min(x - bb.x, bb.x + bb.w - 1 - x), dy = Math.Min(y - bb.y, bb.y + bb.h - 1 - y);
                int d = Math.Min(dx, dy);
                if (d < 1 || d > t) continue; // aeusserste Linie (graue Kontur) auslassen
                total++;
                if (PlateLike(px, (y * w + x) * 4)) plate++;
            }
        if (total == 0 || plate < total * 0.8) return false;

        // was nicht nach Rahmen aussieht, ist das eigentliche Symbol
        int m = Math.Max(2, t / 2);
        int x0 = int.MaxValue, y0 = int.MaxValue, x1 = -1, y1 = -1, significant = 0;
        for (int y = bb.y + m; y < bb.y + bb.h - m; y++)
            for (int x = bb.x + m; x < bb.x + bb.w - m; x++)
            {
                int i = (y * w + x) * 4;
                if (PlateLike(px, i)) continue;
                if (x < x0) x0 = x; if (x > x1) x1 = x;
                if (y < y0) y0 = y; if (y > y1) y1 = y;
                if (Significant(px, i)) significant++;
            }
        if (x1 < 0) return false;
        // nur graue Linien uebrig (z. B. leeres weisses Dokument-Symbol)? Dann ist das Weisse das Symbol selbst.
        if (significant < Math.Max(30, (x1 - x0 + 1) * (y1 - y0 + 1) * 0.08)) return false;
        int iw = x1 - x0 + 1, ih = y1 - y0 + 1;
        // nur wenn das Symbol deutlich kleiner als der Kasten ist (sonst ist es eine echte weisse Kachel)
        if (Math.Max(iw, ih) > Math.Max(bb.w, bb.h) * 0.75) return false;
        inner = (x0, y0, iw, ih);
        return true;
    }

    /// Macht alles ausserhalb des Symbols durchsichtig: Rahmen weg, helle Ecken um runde Symbole per Flutfuellung weg.
    private static void RemovePlate(byte[] px, int w, int h, (int x, int y, int w, int h) inner)
    {
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                if (x < inner.x || x >= inner.x + inner.w || y < inner.y || y >= inner.y + inner.h)
                    Clear(px, (y * w + x) * 4);

        var stack = new Stack<(int x, int y)>();
        var seen = new bool[w * h];
        for (int x = inner.x; x < inner.x + inner.w; x++) { stack.Push((x, inner.y)); stack.Push((x, inner.y + inner.h - 1)); }
        for (int y = inner.y; y < inner.y + inner.h; y++) { stack.Push((inner.x, y)); stack.Push((inner.x + inner.w - 1, y)); }
        while (stack.Count > 0)
        {
            var (x, y) = stack.Pop();
            if (x < inner.x || y < inner.y || x >= inner.x + inner.w || y >= inner.y + inner.h) continue;
            int k = y * w + x;
            if (seen[k]) continue;
            seen[k] = true;
            int i = k * 4;
            if (!PlateLike(px, i)) continue;
            Clear(px, i);
            stack.Push((x + 1, y)); stack.Push((x - 1, y)); stack.Push((x, y + 1)); stack.Push((x, y - 1));
        }
    }

    private static void Clear(byte[] px, int i) { px[i] = px[i + 1] = px[i + 2] = px[i + 3] = 0; }

    /// Fast vollstaendig deckendes, ungefaehr quadratisches Bild = Kachel.
    private static bool IsFullTile(byte[] px, int w, (int x, int y, int w, int h) bb)
    {
        double aspect = (double)bb.w / bb.h;
        if (aspect < 0.85 || aspect > 1.18) return false;
        int solid = 0;
        for (int y = bb.y; y < bb.y + bb.h; y++)
            for (int x = bb.x; x < bb.x + bb.w; x++)
                if (px[(y * w + x) * 4 + 3] > 230) solid++;
        return solid >= bb.w * bb.h * 0.9;
    }

    // ---------------- Zusammensetzen ----------------

    private static byte[] Compose(byte[] px, int w, int h, (int x, int y, int w, int h) bb, bool tile)
    {
        int target = tile ? TileSize : ShapeSize;
        // winzige Symbole nicht mehr als 3-fach vergroessern (sonst nur noch Matsch)
        double s = Math.Min((double)target / Math.Max(bb.w, bb.h), 3.0);
        int dw = Math.Max(1, (int)Math.Round(bb.w * s)), dh = Math.Max(1, (int)Math.Round(bb.h * s));
        var scaled = Resample(px, w, bb, dw, dh);
        if (tile) Squircle(scaled, dw, dh);

        var outPx = new byte[Size * Size * 4];
        int ox = (Size - dw) / 2, oy = (Size - dh) / 2 - 2;

        // weicher Schatten aus der Form des Symbols
        var shadow = new float[Size * Size];
        for (int y = 0; y < dh; y++)
            for (int x = 0; x < dw; x++)
            {
                int tx = ox + x, ty = oy + y + 3;
                if ((uint)tx < Size && (uint)ty < Size) shadow[ty * Size + tx] = scaled[(y * dw + x) * 4 + 3] / 255f;
            }
        for (int pass = 0; pass < 3; pass++) BoxBlur(shadow, Size, 3);
        for (int i = 0; i < shadow.Length; i++)
            outPx[i * 4 + 3] = (byte)Math.Clamp(shadow[i] * 0.38f * 255, 0, 255);

        // Symbol darueber (vormultipliziert: src + dst * (1 - srcA))
        for (int y = 0; y < dh; y++)
            for (int x = 0; x < dw; x++)
            {
                int tx = ox + x, ty = oy + y;
                if ((uint)tx >= Size || (uint)ty >= Size) continue;
                int si = (y * dw + x) * 4, di = (ty * Size + tx) * 4;
                int sa = scaled[si + 3];
                if (sa == 0) continue;
                int inv = 255 - sa;
                for (int c = 0; c < 4; c++)
                    outPx[di + c] = (byte)Math.Min(255, scaled[si + c] + outPx[di + c] * inv / 255);
            }
        return outPx;
    }

    /// Hochwertiges Skalieren (vormultipliziert): verkleinern = Flaechenmittel, vergroessern = Catmull-Rom (scharf).
    private static byte[] Resample(byte[] px, int w, (int x, int y, int w, int h) bb, int dw, int dh)
    {
        var dst = new byte[dw * dh * 4];
        double sx = (double)bb.w / dw, sy = (double)bb.h / dh;
        if (sx >= 1 && sy >= 1)
        {
            for (int y = 0; y < dh; y++)
            {
                double fy0 = bb.y + y * sy, fy1 = fy0 + sy;
                for (int x = 0; x < dw; x++)
                {
                    double fx0 = bb.x + x * sx, fx1 = fx0 + sx;
                    double acc0 = 0, acc1 = 0, acc2 = 0, acc3 = 0, wsum = 0;
                    for (int yy = (int)fy0; yy < Math.Ceiling(fy1); yy++)
                    {
                        double wy = Math.Min(fy1, yy + 1) - Math.Max(fy0, yy);
                        if (wy <= 0) continue;
                        for (int xx = (int)fx0; xx < Math.Ceiling(fx1); xx++)
                        {
                            double wx = Math.Min(fx1, xx + 1) - Math.Max(fx0, xx);
                            if (wx <= 0) continue;
                            double wt = wx * wy;
                            int i = (yy * w + xx) * 4;
                            acc0 += px[i] * wt; acc1 += px[i + 1] * wt; acc2 += px[i + 2] * wt; acc3 += px[i + 3] * wt;
                            wsum += wt;
                        }
                    }
                    int d = (y * dw + x) * 4;
                    Store(dst, d, acc0 / wsum, acc1 / wsum, acc2 / wsum, acc3 / wsum);
                }
            }
            return dst;
        }
        for (int y = 0; y < dh; y++)
        {
            double fy = bb.y + (y + 0.5) * sy - 0.5;
            int iy = (int)Math.Floor(fy);
            double ty = fy - iy;
            for (int x = 0; x < dw; x++)
            {
                double fx = bb.x + (x + 0.5) * sx - 0.5;
                int ix = (int)Math.Floor(fx);
                double tx = fx - ix;
                double a0 = 0, a1 = 0, a2 = 0, a3 = 0;
                for (int m = -1; m <= 2; m++)
                {
                    double wy = Cubic(m - ty);
                    int yy = Math.Clamp(iy + m, bb.y, bb.y + bb.h - 1);
                    for (int n = -1; n <= 2; n++)
                    {
                        double wt = wy * Cubic(n - tx);
                        int xx = Math.Clamp(ix + n, bb.x, bb.x + bb.w - 1);
                        int i = (yy * w + xx) * 4;
                        a0 += px[i] * wt; a1 += px[i + 1] * wt; a2 += px[i + 2] * wt; a3 += px[i + 3] * wt;
                    }
                }
                Store(dst, (y * dw + x) * 4, a0, a1, a2, a3);
            }
        }
        return dst;
    }

    private static double Cubic(double x)
    {
        x = Math.Abs(x);
        if (x < 1) return 1.5 * x * x * x - 2.5 * x * x + 1;
        if (x < 2) return -0.5 * x * x * x + 2.5 * x * x - 4 * x + 2;
        return 0;
    }

    private static void Store(byte[] dst, int d, double b, double g, double r, double a)
    {
        int A = (int)Math.Clamp(Math.Round(a), 0, 255);
        dst[d + 3] = (byte)A;
        dst[d] = (byte)Math.Clamp(Math.Round(b), 0, A);
        dst[d + 1] = (byte)Math.Clamp(Math.Round(g), 0, A);
        dst[d + 2] = (byte)Math.Clamp(Math.Round(r), 0, A);
    }

    /// Abgerundete Ecken wie bei iPhone-Symbolen (Superellipse), kantengeglaettet.
    private static void Squircle(byte[] px, int w, int h)
    {
        double ax = w / 2.0, ay = h / 2.0;
        const double n = 5;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                double nx = Math.Abs((x + 0.5 - ax) / ax), ny = Math.Abs((y + 0.5 - ay) / ay);
                double f = Math.Pow(Math.Pow(nx, n) + Math.Pow(ny, n), 1 / n);
                double v = Math.Clamp((1 - f) * Math.Min(ax, ay) + 0.5, 0, 1);
                if (v >= 1) continue;
                int i = (y * w + x) * 4;
                for (int c = 0; c < 4; c++) px[i + c] = (byte)(px[i + c] * v);
            }
    }

    private static void BoxBlur(float[] a, int size, int r)
    {
        var tmp = new float[a.Length];
        for (int y = 0; y < size; y++)
        {
            float sum = 0;
            for (int x = -r; x <= r; x++) sum += a[y * size + Math.Clamp(x, 0, size - 1)];
            for (int x = 0; x < size; x++)
            {
                tmp[y * size + x] = sum / (2 * r + 1);
                sum += a[y * size + Math.Min(size - 1, x + r + 1)] - a[y * size + Math.Max(0, x - r)];
            }
        }
        for (int x = 0; x < size; x++)
        {
            float sum = 0;
            for (int y = -r; y <= r; y++) sum += tmp[Math.Clamp(y, 0, size - 1) * size + x];
            for (int y = 0; y < size; y++)
            {
                a[y * size + x] = sum / (2 * r + 1);
                sum += tmp[Math.Min(size - 1, y + r + 1) * size + x] - tmp[Math.Max(0, y - r) * size + x];
            }
        }
    }
}
