#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <stdint.h>
typedef unsigned int OMX_U32; typedef int OMX_ERRORTYPE; typedef void *OMX_HANDLETYPE; typedef void *OMX_PTR; typedef char *OMX_STRING;
typedef union { struct { unsigned char major, minor, revision, step; } s; OMX_U32 nVersion; } OMX_VERSIONTYPE;
typedef struct { OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_U32 nPortIndex; OMX_U32 nBufferCountActual; OMX_U32 nBufferCountMin; OMX_U32 nBufferSize; unsigned char bEnabled, bPopulated, bError, eDir; OMX_U32 nBufferAlignment; OMX_U32 eDomain; unsigned char rest[512]; } PORTDEF;
typedef struct { OMX_ERRORTYPE (*EventHandler)(OMX_HANDLETYPE, OMX_PTR, int, OMX_U32, OMX_U32, OMX_PTR); OMX_ERRORTYPE (*EmptyBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); OMX_ERRORTYPE (*FillBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); } OMX_CALLBACKTYPE;
typedef struct {
    OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_PTR pComponentPrivate; OMX_PTR pApplicationPrivate;
    OMX_ERRORTYPE (*GetComponentVersion)(OMX_HANDLETYPE, OMX_STRING, OMX_VERSIONTYPE *, OMX_VERSIONTYPE *, void *);
    OMX_ERRORTYPE (*SendCommand)(OMX_HANDLETYPE, OMX_U32, OMX_U32, OMX_PTR);
    OMX_ERRORTYPE (*GetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR);
    OMX_ERRORTYPE (*SetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR);
    void *GetConfig; void *SetConfig; void *GetExtensionIndex;
    OMX_ERRORTYPE (*GetState)(OMX_HANDLETYPE, OMX_U32 *);
    OMX_ERRORTYPE (*GetComponentName)(OMX_HANDLETYPE, OMX_STRING);
    OMX_ERRORTYPE (*SetCallbacks)(OMX_HANDLETYPE, OMX_CALLBACKTYPE *, OMX_PTR);
    void *UseBuffer; void *AllocateBuffer; void *FreeBuffer; void *EmptyThisBuffer; void *FillThisBuffer;
} OMX_COMPONENT;
extern OMX_ERRORTYPE OMX_Init(void); extern OMX_ERRORTYPE OMX_Deinit(void);
extern OMX_ERRORTYPE OMX_GetHandle(OMX_HANDLETYPE *, OMX_STRING, OMX_PTR, OMX_CALLBACKTYPE *); extern OMX_ERRORTYPE OMX_FreeHandle(OMX_HANDLETYPE);
static OMX_ERRORTYPE ev(OMX_HANDLETYPE h, OMX_PTR p, int e, OMX_U32 d1, OMX_U32 d2, OMX_PTR pd) { return 0; }
static OMX_ERRORTYPE ebd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
static OMX_ERRORTYPE fbd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
static void portdef(OMX_COMPONENT *c, OMX_HANDLETYPE h, const char *w) {
    PORTDEF pd; memset(&pd,0,sizeof(pd)); pd.nSize=176; pd.nVersion.nVersion=0x00020101u; pd.nPortIndex=0;
    OMX_ERRORTYPE rc=c->GetParameter(h,0x20001u,&pd);
    fprintf(stderr,"[p4] GetParameter(portdef,%s) -> 0x%x min=%u actual=%u size=%u\n",w,(unsigned)rc,pd.nBufferCountMin,pd.nBufferCountActual,pd.nBufferSize);
}
int main(void){
    OMX_ERRORTYPE rc=OMX_Init(); fprintf(stderr,"[p4] Init -> 0x%x\n",(unsigned)rc);
    OMX_HANDLETYPE h=NULL; OMX_CALLBACKTYPE cbs={ev,ebd,fbd};
    rc=OMX_GetHandle(&h,"OMX.Nvidia.h264.decode",NULL,&cbs); fprintf(stderr,"[p4] GetHandle -> 0x%x h=%p\n",(unsigned)rc,h);
    if(rc||!h) return 2;
    OMX_COMPONENT *c=(OMX_COMPONENT*)h;
    OMX_U32 *priv=(OMX_U32*)c->pComponentPrivate;
    fprintf(stderr,"[p4] priv=%p priv[0xdc]=0x%08x priv[0x204]=0x%08x priv[0x208]=0x%08x priv[0x20c]=0x%08x\n",
            (void*)priv, priv[0xdc/4], priv[0x204/4], priv[0x208/4], priv[0x20c/4]);
    char name[128]; memset(name,0,sizeof(name));
    rc=c->GetComponentName(h,name); fprintf(stderr,"[p4] GetComponentName -> 0x%x name='%s'\n",(unsigned)rc,name);
    OMX_VERSIONTYPE cv, sv; memset(&cv,0,sizeof(cv)); memset(&sv,0,sizeof(sv)); char cname[128]; memset(cname,0,sizeof(cname));
    rc=c->GetComponentVersion(h,cname,&cv,&sv,NULL);
    fprintf(stderr,"[p4] GetComponentVersion -> 0x%x comp='%s' ver=0x%x spec=0x%x\n",(unsigned)rc,cname,cv.nVersion,sv.nVersion);
    portdef(c,h,"before setcallbacks");
    rc=c->SetCallbacks(h,&cbs,NULL); fprintf(stderr,"[p4] SetCallbacks -> 0x%x\n",(unsigned)rc);
    portdef(c,h,"after setcallbacks");
    OMX_U32 st=0xdead; rc=c->GetState(h,&st); fprintf(stderr,"[p4] GetState -> 0x%x state=0x%x\n",(unsigned)rc,st);
    rc=c->SendCommand(h,0x103u,2u,NULL); fprintf(stderr,"[p4] SendCommand(Idle) -> 0x%x\n",(unsigned)rc);
    portdef(c,h,"after idle");
    fprintf(stderr,"[p4] FreeHandle -> 0x%x\n",(unsigned)OMX_FreeHandle(h));
    fprintf(stderr,"[p4] Deinit -> 0x%x\n",(unsigned)OMX_Deinit());
    return 0;
}
