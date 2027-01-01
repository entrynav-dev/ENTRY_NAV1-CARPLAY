#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <stdlib.h>

typedef unsigned int OMX_U32;
typedef int OMX_ERRORTYPE;
typedef void *OMX_HANDLETYPE;
typedef void *OMX_PTR;
typedef char *OMX_STRING;

typedef union { struct { unsigned char major, minor, revision, step; } s; OMX_U32 nVersion; } OMX_VERSIONTYPE;
typedef struct { OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_U32 nPorts; OMX_U32 nStartPortNumber; } PORT_PARAM;
typedef struct { OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_U32 nPortIndex; OMX_U32 nIndex; OMX_U32 eCompressionFormat; OMX_U32 eColorFormat; OMX_U32 xFramerate; } VIDEO_PORTFORMAT;
typedef struct { OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_U32 nPortIndex; OMX_U32 nBufferCountActual; OMX_U32 nBufferCountMin; OMX_U32 nBufferSize; unsigned char bEnabled, bPopulated, bError, eDir; OMX_U32 nBufferAlignment; OMX_U32 eDomain; unsigned char rest[512]; } PORTDEF;
typedef struct { OMX_ERRORTYPE (*EventHandler)(OMX_HANDLETYPE, OMX_PTR, int, OMX_U32, OMX_U32, OMX_PTR); OMX_ERRORTYPE (*EmptyBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); OMX_ERRORTYPE (*FillBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); } OMX_CALLBACKTYPE;
typedef struct {
    OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_PTR pComponentPrivate; OMX_PTR pApplicationPrivate;
    void *GetComponentVersion; OMX_ERRORTYPE (*SendCommand)(OMX_HANDLETYPE, OMX_U32, OMX_U32, OMX_PTR);
    OMX_ERRORTYPE (*GetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR);
    OMX_ERRORTYPE (*SetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR);
    void *GetConfig; void *SetConfig; void *GetExtensionIndex;
    OMX_ERRORTYPE (*GetState)(OMX_HANDLETYPE, OMX_U32 *);
    void *GetComponentName;
} OMX_COMPONENT;

extern OMX_ERRORTYPE OMX_Init(void);
extern OMX_ERRORTYPE OMX_Deinit(void);
extern OMX_ERRORTYPE OMX_GetHandle(OMX_HANDLETYPE *, OMX_STRING, OMX_PTR, OMX_CALLBACKTYPE *);
extern OMX_ERRORTYPE OMX_FreeHandle(OMX_HANDLETYPE);
static OMX_ERRORTYPE ev(OMX_HANDLETYPE h, OMX_PTR p, int e, OMX_U32 d1, OMX_U32 d2, OMX_PTR pd) { (void)h; (void)p; (void)e; (void)d1; (void)d2; (void)pd; return 0; }
static OMX_ERRORTYPE ebd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { (void)h; (void)p; (void)b; return 0; }
static OMX_ERRORTYPE fbd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { (void)h; (void)p; (void)b; return 0; }

static void show_state(OMX_COMPONENT *c, OMX_HANDLETYPE h, const char *where) {
    OMX_U32 st = 0xdeadbeef;
    OMX_ERRORTYPE rc = c->GetState(h, &st);
    fprintf(stderr, "[omxprobe2] GetState(%s) -> 0x%x state=0x%x\n", where, (unsigned)rc, st);
}

static void get_portdef(OMX_COMPONENT *c, OMX_HANDLETYPE h, const char *where) {
    PORTDEF pd; memset(&pd, 0, sizeof(pd));
    pd.nSize = 176; pd.nVersion.nVersion = 0x00020101u; pd.nPortIndex = 0;
    OMX_ERRORTYPE rc = c->GetParameter(h, 0x20001u, &pd);
    fprintf(stderr, "[omxprobe2] GetParameter(portdef,0,%s) -> 0x%x min=%u actual=%u bufsize=%u dir=%u\n",
            where, (unsigned)rc, pd.nBufferCountMin, pd.nBufferCountActual, pd.nBufferSize, (unsigned)pd.eDir);
}

int main(void) {
    OMX_ERRORTYPE rc = OMX_Init();
    fprintf(stderr, "[omxprobe2] OMX_Init -> 0x%x\n", (unsigned)rc);
    OMX_HANDLETYPE h = NULL;
    OMX_CALLBACKTYPE cbs = { ev, ebd, fbd };
    rc = OMX_GetHandle(&h, "OMX.Nvidia.h264.decode", NULL, &cbs);
    fprintf(stderr, "[omxprobe2] OMX_GetHandle -> 0x%x handle=%p\n", (unsigned)rc, h);
    if (rc != 0 || !h) return 2;
    OMX_COMPONENT *c = (OMX_COMPONENT *)h;
    show_state(c, h, "after get");

    PORT_PARAM pi; memset(&pi, 0, sizeof(pi)); pi.nSize = sizeof(pi); pi.nVersion.nVersion = 0x00020101u;
    rc = c->GetParameter(h, 0x20100u, &pi);
    fprintf(stderr, "[omxprobe2] GetParameter(VideoInit) -> 0x%x nPorts=%u start=%u\n", (unsigned)rc, pi.nPorts, pi.nStartPortNumber);

    for (OMX_U32 port = 0; port <= 1; port++) {
        VIDEO_PORTFORMAT vf; memset(&vf, 0, sizeof(vf)); vf.nSize = sizeof(vf); vf.nVersion.nVersion = 0x00020101u; vf.nPortIndex = port; vf.nIndex = 0;
        rc = c->GetParameter(h, 0x20101u, &vf);
        fprintf(stderr, "[omxprobe2] GetParameter(VideoPortFormat,port=%u) -> 0x%x size=%u idx=%u comp=0x%x color=0x%x\n",
                port, (unsigned)rc, vf.nSize, vf.nIndex, vf.eCompressionFormat, vf.eColorFormat);
    }
    get_portdef(c, h, "loaded");

    rc = c->SendCommand(h, 0x103u, 2u, NULL);
    fprintf(stderr, "[omxprobe2] SendCommand(StateSet,Idle) -> 0x%x\n", (unsigned)rc);
    usleep(500000);
    show_state(c, h, "after idle cmd");
    get_portdef(c, h, "after idle");
    for (OMX_U32 port = 0; port <= 1; port++) {
        VIDEO_PORTFORMAT vf; memset(&vf, 0, sizeof(vf)); vf.nSize = sizeof(vf); vf.nVersion.nVersion = 0x00020101u; vf.nPortIndex = port; vf.nIndex = 0;
        rc = c->GetParameter(h, 0x20101u, &vf);
        fprintf(stderr, "[omxprobe2] GetParameter(VideoPortFormat,port=%u,after idle) -> 0x%x size=%u idx=%u comp=0x%x color=0x%x\n",
                port, (unsigned)rc, vf.nSize, vf.nIndex, vf.eCompressionFormat, vf.eColorFormat);
    }
    rc = c->SendCommand(h, 0x103u, 1u, NULL);
    fprintf(stderr, "[omxprobe2] SendCommand(StateSet,Loaded) -> 0x%x\n", (unsigned)rc);
    usleep(200000);
    show_state(c, h, "after loaded cmd");
    fprintf(stderr, "[omxprobe2] OMX_FreeHandle -> 0x%x\n", (unsigned)OMX_FreeHandle(h));
    fprintf(stderr, "[omxprobe2] OMX_Deinit -> 0x%x\n", (unsigned)OMX_Deinit());
    return 0;
}
