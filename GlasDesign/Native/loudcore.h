/* GlasDesign Lautstaerke-Booster: Kern (reines C, ohne Windows-Abhaengigkeiten, damit er auch
 * ausserhalb von Windows getestet werden kann).
 *
 * Prinzip: Verstaerkung + Begrenzer mit 5 ms Vorausschau. Jede Spitze, die ueber die Obergrenze
 * (-1 dBFS) kaeme, wird schon VOR ihrem Eintreffen weich heruntergeregelt (Minimum ueber das
 * Vorausschau-Fenster + gleitender Mittelwert gleicher Laenge). Damit kann das Signal die Grenze
 * mathematisch nicht ueberschreiten -> kein Uebersteuern, kein Klirren, egal wie hoch der Regler steht.
 * Leise Stellen werden voll angehoben, laute nur so weit wie moeglich. Unterhalb der Grenze bleibt der
 * Klang unveraendert (nur 5 ms Verzoegerung).
 */
#ifndef GLASDESIGN_LOUDCORE_H
#define GLASDESIGN_LOUDCORE_H

#define LC_MAXLA 4096   /* max. Vorausschau in Samples (5 ms bei bis zu 768 kHz) */
#define LC_MAXCH 8
#define LC_MAXDB 24.0f

typedef struct
{
    float sr;
    int L;                       /* Laenge des Vorausschau-Fensters */
    int D;                       /* Verzoegerung des Signals (= L - 1) */
    float delay[LC_MAXCH][LC_MAXLA];
    int dpos;
    /* gleitendes Minimum (monotone Warteschlange) */
    float qv[LC_MAXLA + 1];
    long long qi[LC_MAXLA + 1];
    int qh, qn;
    long long n;
    /* Rueckstellung + gleitender Mittelwert */
    float h;                     /* schnelle Regelung (kurze Spitzen) */
    float hs;                    /* langsame Regelung (dauerhafte Lautstaerke) */
    float box[LC_MAXLA];
    double boxsum;
    int bpos;
    int resum;
    /* Verstaerkung (linear), weich nachgefuehrt */
    float gain;
    float rel;                   /* schnelle Rueckstellung */
    float rels;                  /* langsame Rueckstellung */
    float atts;                  /* langsames Einregeln */
    float gk;                    /* Glaettung der Reglerbewegung */
    float ceil;
} LoudCore;

/* exp(x) ohne C-Bibliothek (ausreichend genau fuer Koeffizienten, |x| < 30) */
static float lc_exp(float x)
{
    int k = 0;
    while (x > 0.5f) { x *= 0.5f; k++; }
    while (x < -0.5f) { x *= 0.5f; k++; }
    /* Taylor bis x^8 */
    float t = 1.0f, s = 1.0f;
    for (int i = 1; i <= 8; i++) { t *= x / (float)i; s += t; }
    while (k-- > 0) s *= s;
    return s;
}

/* dB -> linear */
static float lc_db2lin(float db) { return lc_exp(db * 0.11512925465f); /* ln(10)/20 */ }

static void lc_reset(LoudCore* c)
{
    for (int ch = 0; ch < LC_MAXCH; ch++)
        for (int i = 0; i < LC_MAXLA; i++) c->delay[ch][i] = 0.0f;
    for (int i = 0; i < LC_MAXLA; i++) c->box[i] = 1.0f;
    c->boxsum = (double)c->L;
    c->bpos = 0;
    c->dpos = 0;
    c->qh = 0; c->qn = 0; c->n = 0;
    c->h = 1.0f;
    c->hs = 1.0f;
    c->resum = 0;
}

static void lc_init(LoudCore* c, float sampleRate)
{
    if (!(sampleRate >= 8000.0f && sampleRate <= 800000.0f)) sampleRate = 48000.0f;
    c->sr = sampleRate;
    int L = (int)(sampleRate * 0.005f + 0.5f);
    if (L < 1) L = 1;
    if (L > LC_MAXLA) L = LC_MAXLA;
    c->L = L;
    c->D = L - 1;
    /* Zwei Regelungen: kurze Spitzen (Kick, Snare) erholen sich schnell (60 ms) -> deutlich lauter;
     * dauerhaft laute Passagen fuehrt eine langsame Regelung ruhig nach (80 ms rein, 700 ms raus)
     * -> kein Pumpen, keine Verzerrung im Bass. */
    c->rel = 1.0f - lc_exp(-1.0f / (sampleRate * 0.06f));
    c->atts = 1.0f - lc_exp(-1.0f / (sampleRate * 0.08f));
    c->rels = 1.0f - lc_exp(-1.0f / (sampleRate * 0.70f));
    c->gk = 1.0f - lc_exp(-1.0f / (sampleRate * 0.03f));    /* Regler-Aenderung in ~30 ms */
    c->ceil = 0.8912509f;                                   /* -1 dBFS */
    if (!(c->gain > 0.0f)) c->gain = 1.0f;
    lc_reset(c);
}

/* Verarbeitet `frames` Samples. in/out: je Kanal ein Zeiger (in == out erlaubt).
 * targetDb: gewuenschte Anhebung 0..24 dB. */
static void lc_process(LoudCore* c, float** in, float** out, int channels, int frames, float targetDb)
{
    if (channels > LC_MAXCH) channels = LC_MAXCH;
    if (channels < 1 || frames <= 0) return;
    if (!(targetDb >= 0.0f)) targetDb = 0.0f;
    if (targetDb > LC_MAXDB) targetDb = LC_MAXDB;
    const float target = lc_db2lin(targetDb);
    const int L = c->L, D = c->D;
    const float ceil = c->ceil;
    const int cap = LC_MAXLA + 1;

    for (int i = 0; i < frames; i++)
    {
        c->gain += (target - c->gain) * c->gk;
        const float g = c->gain;

        /* Spitze ueber alle Kanaele (gemeinsame Regelung -> Stereobild bleibt stabil) */
        float peak = 0.0f;
        for (int ch = 0; ch < channels; ch++)
        {
            float x = in[ch][i];
            if (!(x == x)) x = 0.0f;               /* NaN abfangen */
            float a = x < 0 ? -x : x;
            if (a > peak) peak = a;
        }
        peak *= g;
        float r = peak > ceil ? ceil / peak : 1.0f;

        /* gleitendes Minimum von r ueber die letzten L Samples */
        while (c->qn > 0)
        {
            int back = (c->qh + c->qn - 1) % cap;
            if (c->qv[back] >= r) c->qn--; else break;
        }
        {
            int pos = (c->qh + c->qn) % cap;
            c->qv[pos] = r; c->qi[pos] = c->n; c->qn++;
        }
        while (c->qn > 0 && c->qi[c->qh] <= c->n - L) { c->qh = (c->qh + 1) % cap; c->qn--; }
        float m = c->qv[c->qh];
        c->n++;

        /* schnell: sofort runter, zuegig wieder hoch */
        if (m < c->h) c->h = m;
        else c->h += (m - c->h) * c->rel;
        /* langsam: folgt nur dem, was laenger anhaelt */
        c->hs += (m - c->hs) * (m < c->hs ? c->atts : c->rels);
        /* das Strengere gilt (bleibt immer <= m, also sicher unter der Grenze) */
        float hh = c->h < c->hs ? c->h : c->hs;

        /* gleitender Mittelwert ueber L: erreicht den Zielwert genau, wenn die Spitze ankommt */
        c->boxsum += (double)hh - (double)c->box[c->bpos];
        c->box[c->bpos] = hh;
        if (++c->bpos >= L) c->bpos = 0;
        if (++c->resum >= 65536)
        {
            double s = 0; for (int k = 0; k < L; k++) s += c->box[k];
            c->boxsum = s; c->resum = 0;
        }
        float gr = (float)(c->boxsum / (double)L);
        if (gr > 1.0f) gr = 1.0f;

        for (int ch = 0; ch < channels; ch++)
        {
            float x = in[ch][i];
            if (!(x == x)) x = 0.0f;
            x *= g;
            float d;
            if (D > 0) { d = c->delay[ch][c->dpos]; c->delay[ch][c->dpos] = x; }
            else d = x;
            float y = d * gr;
            /* Sicherheitsnetz (greift praktisch nie) */
            if (y > ceil) y = ceil; else if (y < -ceil) y = -ceil;
            out[ch][i] = y;
        }
        if (D > 0 && ++c->dpos >= D) c->dpos = 0;
    }
}

#endif
