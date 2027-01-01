#include <stdio.h>
#include <string.h>
#include <stdint.h>

typedef unsigned int OMX_U32;
typedef int OMX_ERRORTYPE;
typedef void *OMX_HANDLETYPE;
typedef void *OMX_PTR;
typedef char *OMX_STRING;

typedef union {
    struct { unsigned char major, minor, revision, step; } s;
    OMX_U32 nVersion;
} OMX_VERSIONTYPE;

typedef struct {
    OMX_U32 nSize;
    OMX_VERSIONTYPE nVersion;
    OMX_U32 nPortIndex;
    OMX_U32 nBufferCountActual;
    OMX_U32 nBufferCountMin;
    OMX_U32 nBufferSize;
    unsigned char bEnabled;
    unsigned char bPopulated;
    unsigned char bError;
    unsigned char eDir;
    OMX_U32 nBufferAlignment;
    OMX_U32 eDomain;
    unsigned char rest[512];
} PORTDEF;

typedef struct {
    OMX_ERRORTYPE (*EventHandler)(OMX_HANDLETYPE, OMX_PTR, int, OMX_U32, OMX_U32, OMX_PTR);
    OMX_ERRORTYPE (*EmptyBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *);
    OMX_ERRORTYPE (*FillBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *);
} OMX_CALLBACKTYPE;

typedef struct {
    OMX_U32 nSize;
    OMX_VERSIONTYPE nVersion;
    OMX_PTR pComponentPrivate;
    OMX_PTR pApplicationPrivate;
    void *GetComponentVersion;
    void *SendCommand;
    OMX_ERRORTYPE (*GetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR);
    OMX_ERRORTYPE (*SetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR);
    void *GetConfig;
    void *SetConfig;
    void *GetExtensionIndex;
    void *GetState;
    void *GetComponentName;
} OMX_COMPONENT;

extern OMX_ERRORTYPE OMX_Init(void);
extern OMX_ERRORTYPE OMX_Deinit(void);
extern OMX_ERRORTYPE OMX_GetHandle(OMX_HANDLETYPE *, OMX_STRING, OMX_PTR, OMX_CALLBACKTYPE *);
extern OMX_ERRORTYPE OMX_FreeHandle(OMX_HANDLETYPE);

static OMX_ERRORTYPE ev(OMX_HANDLETYPE h, OMX_PTR p, int e, OMX_U32 d1, OMX_U32 d2, OMX_PTR pd) { (void)h; (void)p; (void)e; (void)d1; (void)d2; (void)pd; return 0; }
static OMX_ERRORTYPE ebd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { (void)h; (void)p; (void)b; return 0; }
static OMX_ERRORTYPE fbd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { (void)h; (void)p; (void)b; return 0; }

int main(void) {
    OMX_ERRORTYPE rc = OMX_Init();
    fprintf(stderr, "[omxprobe] OMX_Init -> 0x%x\n", (unsigned)rc);
    OMX_HANDLETYPE h = NULL;
    OMX_CALLBACKTYPE cbs = { ev, ebd, fbd };
    rc = OMX_GetHandle(&h, "OMX.Nvidia.h264.decode", NULL, &cbs);
    fprintf(stderr, "[omxprobe] OMX_GetHandle -> 0x%x handle=%p\n", (unsigned)rc, h);
    if (rc != 0 || !h) { return 2; }
    OMX_COMPONENT *c = (OMX_COMPONENT *)h;
    fprintf(stderr, "[omxprobe] vtable: GetParameter=%p SetParameter=%p GetState=%p\n",
            (void *)c->GetParameter, (void *)c->SetParameter, c->GetState);

    OMX_U32 versions[] = { 0x00020101u, 0x00010101u, 0x00000101u, 0x00000100u, 0x00000000u };
    for (unsigned vi = 0; vi < sizeof(versions) / sizeof(versions[0]); vi++) {
        for (OMX_U32 port = 0; port <= 1; port++) {
            PORTDEF pd;
            memset(&pd, 0, sizeof(pd));
            pd.nSize = 176;
            pd.nVersion.nVersion = versions[vi];
            pd.nPortIndex = port;
            rc = c->GetParameter(h, 0x20001u, &pd);
            fprintf(stderr, "[omxprobe] GetParameter(portdef) ver=0x%08x port=%u -> 0x%x size=%u min=%u actual=%u bufsize=%u dir=%u\n",
                    versions[vi], port, (unsigned)rc, pd.nSize, pd.nBufferCountMin, pd.nBufferCountActual,
                    pd.nBufferSize, (unsigned)pd.eDir);
            if (rc == 0) {
                fprintf(stderr, "[omxprobe]   words: %08x %08x %08x %08x %08x %08x %08x %08x\n",
                        ((OMX_U32 *)&pd)[0], ((OMX_U32 *)&pd)[1], ((OMX_U32 *)&pd)[2], ((OMX_U32 *)&pd)[3],
                        ((OMX_U32 *)&pd)[4], ((OMX_U32 *)&pd)[5], ((OMX_U32 *)&pd)[6], ((OMX_U32 *)&pd)[7]);
            }
        }
    }
    fprintf(stderr, "[omxprobe] OMX_FreeHandle -> 0x%x\n", (unsigned)OMX_FreeHandle(h));
    fprintf(stderr, "[omxprobe] OMX_Deinit -> 0x%x\n", (unsigned)OMX_Deinit());
    return 0;
}
