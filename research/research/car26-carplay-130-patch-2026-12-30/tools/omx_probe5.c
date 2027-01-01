#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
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
static OMX_ERRORTYPE ev(OMX_HANDLETYPE h, OMX_PTR p, int e, OMX_U32 d1, OMX_U32 d2, OMX_PTR pd) { return 0; }
static OMX_ERRORTYPE ebd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
static OMX_ERRORTYPE fbd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
static void test(OMX_COMPONENT *c, OMX_HANDLETYPE h, OMX_U32 size, OMX_U32 ver, OMX_U32 port, int set) {
    PORTDEF pd; memset(&pd,0,sizeof(pd)); pd.nSize=size; pd.nVersion.nVersion=ver; pd.nPortIndex=port;
    if (set) {
        pd.nBufferCountActual=4; pd.nBufferCountMin=2; pd.nBufferSize=0x40000; pd.bEnabled=1; pd.bPopulated=0; pd.bError=0; pd.eDir=(port==0)?0:1; pd.nBufferAlignment=0; pd.eDomain=1;
        OMX_ERRORTYPE rc=c->SetParameter(h,0x20001u,&pd);
        fprintf(stderr,"[p5] SetParameter(size=%u ver=0x%08x port=%u) -> 0x%x\n",size,ver,port,(unsigned)rc);
    } else {
        OMX_ERRORTYPE rc=c->GetParameter(h,0x20001u,&pd);
        fprintf(stderr,"[p5] GetParameter(size=%u ver=0x%08x port=%u) -> 0x%x min=%u actual=%u bufsize=%u enabled=%u dir=%u\n",
                size,ver,port,(unsigned)rc,pd.nBufferCountMin,pd.nBufferCountActual,pd.nBufferSize,pd.bEnabled,pd.eDir);
        if (rc==0) fprintf(stderr,"[p5]   words: %08x %08x %08x %08x %08x %08x %08x %08x\n",
                ((OMX_U32*)&pd)[0],((OMX_U32*)&pd)[1],((OMX_U32*)&pd)[2],((OMX_U32*)&pd)[3],
                ((OMX_U32*)&pd)[4],((OMX_U32*)&pd)[5],((OMX_U32*)&pd)[6],((OMX_U32*)&pd)[7]);
    }
}
int main(void){
    OMX_ERRORTYPE rc=OMX_Init(); fprintf(stderr,"[p5] Init -> 0x%x\n",(unsigned)rc);
    OMX_HANDLETYPE h=NULL; OMX_CALLBACKTYPE cbs={ev,ebd,fbd};
    rc=OMX_GetHandle(&h,"OMX.Nvidia.h264.decode",NULL,&cbs); fprintf(stderr,"[p5] GetHandle -> 0x%x h=%p\n",(unsigned)rc,h);
    if(rc||!h) return 2;
    OMX_COMPONENT *c=(OMX_COMPONENT*)h;
    test(c,h,96,0x00000101u,0,0);
    test(c,h,96,0x00000101u,1,0);
    test(c,h,96,0x00020101u,0,0);
    test(c,h,176,0x00000101u,0,0);
    test(c,h,176,0x00020101u,0,0);
    test(c,h,96,0x00000101u,0,1);
    rc=c->SetCallbacks(h,&cbs,NULL); fprintf(stderr,"[p5] SetCallbacks -> 0x%x\n",(unsigned)rc);
    rc=c->SendCommand(h,0x103u,2u,NULL); fprintf(stderr,"[p5] SendCommand(Idle) -> 0x%x\n",(unsigned)rc);
    OMX_U32 st=0xdead; rc=c->GetState(h,&st); fprintf(stderr,"[p5] GetState -> 0x%x state=0x%x\n",(unsigned)rc,st);
    test(c,h,96,0x00000101u,0,0);
    fprintf(stderr,"[p5] FreeHandle -> 0x%x\n",(unsigned)OMX_FreeHandle(h));
    fprintf(stderr,"[p5] Deinit -> 0x%x\n",(unsigned)OMX_Deinit());
    return 0;
}
