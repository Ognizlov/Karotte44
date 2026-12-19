/* GlasDesign Lautstaerke-Booster als VST2-Effekt fuer Equalizer APO.
 *
 * Equalizer APO laedt diese DLL ueber "VSTPlugin: Library ..." aus der Datei glasdesign-bass.txt.
 * Die Staerke (0..24 dB) liest der Effekt laufend aus %ProgramData%\GlasDesign\loud.txt
 * (schreibt GlasDesign beim Ziehen des Reglers) -> der Regler wirkt sofort und ohne Aussetzer,
 * Equalizer APO muss dafuer nichts neu laden.
 *
 * Eigene, minimale Schnittstellen-Definition (binaer kompatibel zu VST 2.4), keine fremden Header.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include "loudcore.h"

typedef struct AEffect AEffect;
typedef intptr_t (*audioMasterCallback)(AEffect*, int32_t, int32_t, intptr_t, void*, float);
typedef intptr_t (*AEffectDispatcherProc)(AEffect*, int32_t, int32_t, intptr_t, void*, float);
typedef void (*AEffectProcessProc)(AEffect*, float**, float**, int32_t);
typedef void (*AEffectProcessDoubleProc)(AEffect*, double**, double**, int32_t);
typedef void (*AEffectSetParameterProc)(AEffect*, int32_t, float);
typedef float (*AEffectGetParameterProc)(AEffect*, int32_t);

struct AEffect
{
    int32_t magic;
    AEffectDispatcherProc dispatcher;
    AEffectProcessProc process;
    AEffectSetParameterProc setParameter;
    AEffectGetParameterProc getParameter;
    int32_t numPrograms;
    int32_t numParams;
    int32_t numInputs;
    int32_t numOutputs;
    int32_t flags;
    intptr_t resvd1;
    intptr_t resvd2;
    int32_t initialDelay;
    int32_t realQualities;
    int32_t offQualities;
    float ioRatio;
    void* object;
    void* user;
    int32_t uniqueID;
    int32_t version;
    AEffectProcessProc processReplacing;
    AEffectProcessDoubleProc processDoubleReplacing;
    char future[56];
};

#define kEffectMagic 0x56737450 /* 'VstP' */
enum
{
    effOpen = 0, effClose = 1, effGetProgramName = 5, effGetParamLabel = 6, effGetParamDisplay = 7,
    effGetParamName = 8, effSetSampleRate = 10, effSetBlockSize = 11, effMainsChanged = 12,
    effGetPlugCategory = 35, effGetEffectName = 45, effGetVendorString = 47, effGetProductString = 48,
    effGetVendorVersion = 49, effCanDo = 51, effGetTailSize = 52, effGetVstVersion = 58,
};
#define effFlagsCanReplacing (1 << 4)
#define kPlugCategEffect 1

typedef struct
{
    AEffect fx;                  /* muss vorne stehen */
    LoudCore core;
    volatile LONG targetDbX100;  /* gewuenschte Anhebung * 100 (vom Lese-Thread gesetzt) */
    HANDLE thread;
    HANDLE stop;
    WCHAR path[MAX_PATH];
} Plugin;

static void copy_str(void* dst, const char* src, int max)
{
    char* d = (char*)dst;
    int i = 0;
    for (; src[i] && i < max - 1; i++) d[i] = src[i];
    d[i] = 0;
}

/* "12.5" -> 1250 (ohne C-Bibliothek / Laendereinstellung) */
static LONG parse_x100(const char* s, int n)
{
    LONG whole = 0, frac = 0;
    int i = 0, digits = 0, fracDigits = 0, seen = 0;
    while (i < n && (s[i] == ' ' || s[i] == '\t' || s[i] == '\r' || s[i] == '\n' || (unsigned char)s[i] == 0xEF ||
                     (unsigned char)s[i] == 0xBB || (unsigned char)s[i] == 0xBF)) i++;
    for (; i < n; i++)
    {
        char ch = s[i];
        if (ch >= '0' && ch <= '9')
        {
            seen = 1;
            if (!digits) { if (whole < 100000) whole = whole * 10 + (ch - '0'); }
            else if (fracDigits < 2) { frac = frac * 10 + (ch - '0'); fracDigits++; }
        }
        else if ((ch == '.' || ch == ',') && !digits) digits = 1;
        else break;
    }
    if (!seen) return 0;
    if (fracDigits == 1) frac *= 10;
    LONG v = whole * 100 + frac;
    if (v < 0) v = 0;
    if (v > (LONG)(LC_MAXDB * 100)) v = (LONG)(LC_MAXDB * 100);
    return v;
}

static void read_level(Plugin* p)
{
    HANDLE f = CreateFileW(p->path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, NULL,
                           OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (f == INVALID_HANDLE_VALUE) return;   /* Wert behalten (z. B. waehrend GlasDesign gerade schreibt) */
    char buf[64];
    DWORD got = 0;
    if (ReadFile(f, buf, sizeof(buf) - 1, &got, NULL) && got > 0)
        InterlockedExchange(&p->targetDbX100, parse_x100(buf, (int)got));
    CloseHandle(f);
}

static DWORD WINAPI reader(LPVOID arg)
{
    Plugin* p = (Plugin*)arg;
    do read_level(p);
    while (WaitForSingleObject(p->stop, 120) == WAIT_TIMEOUT);
    return 0;
}

static void start_reader(Plugin* p)
{
    if (p->thread) return;
    p->stop = CreateEventW(NULL, TRUE, FALSE, NULL);
    if (!p->stop) return;
    p->thread = CreateThread(NULL, 64 * 1024, reader, p, STACK_SIZE_PARAM_IS_A_RESERVATION, NULL);
    if (p->thread) SetThreadPriority(p->thread, THREAD_PRIORITY_BELOW_NORMAL);
}

static void stop_reader(Plugin* p)
{
    if (p->thread)
    {
        SetEvent(p->stop);
        WaitForSingleObject(p->thread, 2000);
        CloseHandle(p->thread);
        p->thread = NULL;
    }
    if (p->stop) { CloseHandle(p->stop); p->stop = NULL; }
}

static void process_replacing(AEffect* fx, float** in, float** out, int32_t frames)
{
    Plugin* p = (Plugin*)fx;
    float db = (float)p->targetDbX100 / 100.0f;
    /* in kleinen Stuecken, falls der Host riesige Bloecke schickt */
    int done = 0;
    while (done < frames)
    {
        int n = frames - done;
        if (n > 4096) n = 4096;
        float* ii[2] = { in[0] + done, in[1] + done };
        float* oo[2] = { out[0] + done, out[1] + done };
        lc_process(&p->core, ii, oo, 2, n, db);
        done += n;
    }
}

static void process_old(AEffect* fx, float** in, float** out, int32_t frames)
{
    /* alte Schnittstelle (addiert ins Ziel) – praktisch ungenutzt; sicherheitshalber durchreichen */
    (void)fx;
    for (int ch = 0; ch < 2; ch++)
        for (int i = 0; i < frames; i++) out[ch][i] += in[ch][i];
}

static void set_param(AEffect* fx, int32_t index, float value) { (void)fx; (void)index; (void)value; }
static float get_param(AEffect* fx, int32_t index) { (void)fx; (void)index; return 0.0f; }

static intptr_t dispatcher(AEffect* fx, int32_t op, int32_t index, intptr_t value, void* ptr, float opt)
{
    Plugin* p = (Plugin*)fx;
    (void)index; (void)value;
    switch (op)
    {
    case effOpen:
        start_reader(p);
        return 0;
    case effClose:
        stop_reader(p);
        VirtualFree(p, 0, MEM_RELEASE);
        return 0;
    case effSetSampleRate:
        lc_init(&p->core, opt);
        fx->initialDelay = p->core.D;
        return 0;
    case effSetBlockSize:
        return 0;
    case effMainsChanged:
        if (value) lc_reset(&p->core);
        return 0;
    case effGetPlugCategory:
        return kPlugCategEffect;
    case effGetEffectName:
    case effGetProductString:
        if (ptr) copy_str(ptr, "GlasDesign Laut", 32);
        return 1;
    case effGetVendorString:
        if (ptr) copy_str(ptr, "GlasDesign", 64);
        return 1;
    case effGetVendorVersion:
        return 1000;
    case effGetVstVersion:
        return 2400;
    case effGetTailSize:
        return p->core.D > 0 ? p->core.D : 1;
    case effCanDo:
        return 0;
    case effGetProgramName:
    case effGetParamLabel:
    case effGetParamDisplay:
    case effGetParamName:
        if (ptr) ((char*)ptr)[0] = 0;
        return 0;
    default:
        return 0;
    }
}

__declspec(dllexport) AEffect* VSTPluginMain(audioMasterCallback host)
{
    (void)host;
    /* gross (Verzoegerungspuffer) -> direkt vom System, mit Nullen gefuellt */
    Plugin* p = (Plugin*)VirtualAlloc(NULL, sizeof(Plugin), MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (!p) return NULL;
    p->fx.magic = kEffectMagic;
    p->fx.dispatcher = dispatcher;
    p->fx.process = process_old;
    p->fx.setParameter = set_param;
    p->fx.getParameter = get_param;
    p->fx.numPrograms = 0;
    p->fx.numParams = 0;
    p->fx.numInputs = 2;
    p->fx.numOutputs = 2;
    p->fx.flags = effFlagsCanReplacing;
    p->fx.ioRatio = 1.0f;
    p->fx.object = p;
    p->fx.uniqueID = 0x47444C44; /* 'GDLD' */
    p->fx.version = 1000;
    p->fx.processReplacing = process_replacing;
    p->fx.processDoubleReplacing = NULL;

    WCHAR pd[MAX_PATH];
    DWORD n = GetEnvironmentVariableW(L"ProgramData", pd, MAX_PATH);
    const WCHAR* base = (n > 0 && n < MAX_PATH - 40) ? pd : L"C:\\ProgramData";
    int i = 0;
    for (; base[i] && i < MAX_PATH - 40; i++) p->path[i] = base[i];
    const WCHAR* tail = L"\\GlasDesign\\loud.txt";
    for (int k = 0; tail[k]; k++) p->path[i++] = tail[k];
    p->path[i] = 0;

    p->core.gain = 0;
    lc_init(&p->core, 48000.0f);
    p->fx.initialDelay = p->core.D;
    read_level(p);                /* gleich mit dem richtigen Wert anfangen */
    p->core.gain = lc_db2lin((float)p->targetDbX100 / 100.0f);
    return &p->fx;
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) DisableThreadLibraryCalls(inst);
    return TRUE;
}
