#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <unistd.h>
typedef unsigned int OMX_U32; typedef int OMX_ERRORTYPE; typedef void *OMX_HANDLETYPE; typedef void *OMX_PTR; typedef char *OMX_STRING;
typedef union { struct { unsigned char major, minor, revision, step; } s; OMX_U32 nVersion; } OMX_VERSIONTYPE;
typedef struct { OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_U32 nPortIndex; OMX_U32 nBufferCountActual; OMX_U32 nBufferCountMin; OMX_U32 nBufferSize; unsigned char bEnabled, bPopulated, bError, eDir; OMX_U32 nBufferAlignment; OMX_U32 eDomain; unsigned char rest[512]; } PORTDEF;
typedef struct { OMX_ERRORTYPE (*EventHandler)(OMX_HANDLETYPE, OMX_PTR, int, OMX_U32, OMX_U32, OMX_PTR); OMX_ERRORTYPE (*EmptyBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); OMX_ERRORTYPE (*FillBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); } OMX_CALLBACKTYPE;
typedef struct {
    OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_PTR pComponentPrivate; OMX_PTR pApplicationPrivate;
    void *GetComponentVersion; OMX_ERRORTYPE (*SendCommand)(OMX_HANDLETYPE, OMX_U32, OMX_U32, OMX_PTR);
    OMX_ERRORTYPE (*GetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR);
    OMX_ERRORTYPE (*SetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR);
    void *GetConfig; void *SetConfig; void *GetExtensionIndex;
    OMX_ERRORTYPE (*GetState)(OMX_HANDLETYPE, OMX_U32 *);
    void *GetComponentName; OMX_ERRORTYPE (*SetCallbacks)(OMX_HANDLETYPE, OMX_CALLBACKTYPE *, OMX_PTR);
} OMX_COMPONENT;
extern OMX_ERRORTYPE OMX_Init(void); extern OMX_ERRORTYPE OMX_Deinit(void);
extern OMX_ERRORTYPE OMX_GetHandle(OMX_HANDLETYPE *, OMX_STRING, OMX_PTR, OMX_CALLBACKTYPE *); extern OMX_ERRORTYPE OMX_FreeHandle(OMX_HANDLETYPE);
static OMX_ERRORTYPE ev(OMX_HANDLETYPE h, OMX_PTR p, int e, OMX_U32 d1, OMX_U32 d2, OMX_PTR pd) { fprintf(stderr,"[p6] EVENT e=%d d1=0x%x d2=0x%x\n",e,d1,d2); return 0; }
static OMX_ERRORTYPE ebd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
static OMX_ERRORTYPE fbd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
static void getp(OMX_COMPONENT *c, OMX_HANDLETYPE h, OMX_U32 size, OMX_U32 ver, OMX_U32 port) {
    PORTDEF pd; memset(&pd,0,sizeof(pd)); pd.nSize=size; pd.nVersion.nVersion=ver; pd.nPortIndex=port;
    OMX_ERRORTYPE rc=c->GetParameter(h,0x02000001u,&pd);
    fprintf(stderr,"[p6] GetParameter(portdef,size=%u,ver=0x%08x,port=%u) -> 0x%x min=%u actual=%u bufsize=%u en=%u dir=%u\n",
            size,ver,port,(unsigned)rc,pd.nBufferCountMin,pd.nBufferCountActual,pd.nBufferSize,pd.bEnabled,pd.eDir);
    if (rc==0) fprintf(stderr,"[p6]   words: %08x %08x %08x %08x %08x %08x %08x %08x\n",
            ((OMX_U32*)&pd)[0],((OMX_U32*)&pd)[1],((OMX_U32*)&pd)[2],((OMX_U32*)&pd)[3],
            ((OMX_U32*)&pd)[4],((OMX_U32*)&pd)[5],((OMX_U32*)&pd)[6],((OMX_U32*)&pd)[7]);
}
static void setp(OMX_COMPONENT *c, OMX_HANDLETYPE h, OMX_U32 size, OMX_U32 ver, OMX_U32 port) {
    PORTDEF pd; memset(&pd,0,sizeof(pd)); pd.nSize=size; pd.nVersion.nVersion=ver; pd.nPortIndex=port;
    pd.nBufferCountActual=4; pd.nBufferCountMin=2; pd.nBufferSize=0x40000; pd.bEnabled=1; pd.eDir=(port==0)?0:1; pd.nBufferAlignment=0; pd.eDomain=1;
    OMX_ERRORTYPE rc=c->SetParameter(h,0x02000001u,&pd);
    fprintf(stderr,"[p6] SetParameter(portdef,size=%u,ver=0x%08x,port=%u) -> 0x%x\n",size,ver,port,(unsigned)rc);
}
static void state(OMX_COMPONENT *c, OMX_HANDLETYPE h, const char *w) {
    OMX_U32 st=0xdead; OMX_ERRORTYPE rc=c->GetState(h,&st); fprintf(stderr,"[p6] GetState(%s) -> 0x%x state=0x%x\n",w,(unsigned)rc,st);
}
int main(void){
    OMX_ERRORTYPE rc=OMX_Init(); fprintf(stderr,"[p6] Init -> 0x%x\n",(unsigned)rc);
    OMX_HANDLETYPE h=NULL; OMX_CALLBACKTYPE cbs={ev,ebd,fbd};
    rc=OMX_GetHandle(&h,"OMX.Nvidia.h264.decode",NULL,&cbs); fprintf(stderr,"[p6] GetHandle -> 0x%x h=%p\n",(unsigned)rc,h);
    if(rc||!h) return 2;
    OMX_COMPONENT *c=(OMX_COMPONENT*)h;
    state(c,h,"after get");
    getp(c,h,96,0x00000101u,0);
    getp(c,h,96,0x00000101u,1);
    getp(c,h,176,0x00020101u,0);
    getp(c,h,96,0x00020101u,0);
    getp(c,h,176,0x00000101u,0);
    setp(c,h,96,0x00000101u,0);
    setp(c,h,96,0x00000101u,1);
    rc=c->SetCallbacks(h,&cbs,NULL); fprintf(stderr,"[p6] SetCallbacks -> 0x%x\n",(unsigned)rc);
    rc=c->SendCommand(h,0u,2u,NULL); fprintf(stderr,"[p6] SendCommand(StateSet=0,Idle=2) -> 0x%x\n",(unsigned)rc);
    usleep(200000);
    state(c,h,"after idle");
    getp(c,h,96,0x00000101u,0);
    rc=c->SendCommand(h,0u,3u,NULL); fprintf(stderr,"[p6] SendCommand(StateSet=0,Executing=3) -> 0x%x\n",(unsigned)rc);
    usleep(200000);
    state(c,h,"after executing");
    rc=c->SendCommand(h,0u,1u,NULL); fprintf(stderr,"[p6] SendCommand(StateSet=0,Loaded=1) -> 0x%x\n",(unsigned)rc);
    fprintf(stderr,"[p6] FreeHandle -> 0x%x\n",(unsigned)OMX_FreeHandle(h));
    fprintf(stderr,"[p6] Deinit -> 0x%x\n",(unsigned)OMX_Deinit());
    return 0;
}
