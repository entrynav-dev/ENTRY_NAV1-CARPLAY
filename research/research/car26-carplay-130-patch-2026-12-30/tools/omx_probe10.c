#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <unistd.h>
typedef unsigned int OMX_U32; typedef int OMX_ERRORTYPE; typedef void *OMX_HANDLETYPE; typedef void *OMX_PTR; typedef char *OMX_STRING;
typedef union { struct { unsigned char major, minor, revision, step; } s; OMX_U32 nVersion; } OMX_VERSIONTYPE;
typedef struct { OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_U32 nPortIndex; OMX_U32 eDir; OMX_U32 nBufferCountActual; OMX_U32 nBufferCountMin; OMX_U32 nBufferSize; unsigned char bEnabled, bPopulated, bError, pad; OMX_U32 eDomain; unsigned char rest[512]; } PORTDEF;
typedef struct { OMX_ERRORTYPE (*EventHandler)(OMX_HANDLETYPE, OMX_PTR, int, OMX_U32, OMX_U32, OMX_PTR); OMX_ERRORTYPE (*EmptyBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); OMX_ERRORTYPE (*FillBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); } OMX_CALLBACKTYPE;
typedef struct {
    OMX_U32 nSize; OMX_VERSIONTYPE nVersion; OMX_PTR pComponentPrivate; OMX_PTR pApplicationPrivate;
    void *GetComponentVersion; OMX_ERRORTYPE (*SendCommand)(OMX_HANDLETYPE, OMX_U32, OMX_U32, OMX_PTR);
    OMX_ERRORTYPE (*GetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR); OMX_ERRORTYPE (*SetParameter)(OMX_HANDLETYPE, OMX_U32, OMX_PTR);
    void *GetConfig; void *SetConfig; void *GetExtensionIndex; OMX_ERRORTYPE (*GetState)(OMX_HANDLETYPE, OMX_U32 *);
    void *ComponentTunnelRequest; OMX_ERRORTYPE (*UseBuffer)(OMX_HANDLETYPE, void **, OMX_U32, OMX_PTR, OMX_U32, void *);
    OMX_ERRORTYPE (*AllocateBuffer)(OMX_HANDLETYPE, void **, OMX_U32, OMX_PTR, OMX_U32); OMX_ERRORTYPE (*FreeBuffer)(OMX_HANDLETYPE, void *);
    void *EmptyThisBuffer; void *FillThisBuffer; OMX_ERRORTYPE (*SetCallbacks)(OMX_HANDLETYPE, OMX_CALLBACKTYPE *, OMX_PTR);
} OMX_COMPONENT;
extern OMX_ERRORTYPE OMX_Init(void); extern OMX_ERRORTYPE OMX_Deinit(void);
extern OMX_ERRORTYPE OMX_GetHandle(OMX_HANDLETYPE *, OMX_STRING, OMX_PTR, OMX_CALLBACKTYPE *); extern OMX_ERRORTYPE OMX_FreeHandle(OMX_HANDLETYPE);
static volatile int ev_count;
static OMX_ERRORTYPE ev(OMX_HANDLETYPE h, OMX_PTR p, int e, OMX_U32 d1, OMX_U32 d2, OMX_PTR pd) { ev_count++; fprintf(stderr,"[p10] EVENT e=%d d1=0x%x d2=0x%x\n",e,d1,d2); return 0; }
static OMX_ERRORTYPE ebd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
static OMX_ERRORTYPE fbd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
static OMX_ERRORTYPE getdef(OMX_COMPONENT *c, OMX_HANDLETYPE h, OMX_U32 port, OMX_U32 *min, OMX_U32 *size, OMX_U32 *pop) {
    PORTDEF pd; memset(&pd,0,sizeof(pd)); pd.nSize=96; pd.nVersion.nVersion=0x00020101u; pd.nPortIndex=port;
    OMX_ERRORTYPE rc=c->GetParameter(h,0x02000001u,&pd); *min=pd.nBufferCountMin; *size=pd.nBufferSize; *pop=pd.bPopulated;
    fprintf(stderr,"[p10] GetParameter(port=%u) -> 0x%x dir=%u actual=%u min=%u size=%u enabled=%u populated=%u\n",port,(unsigned)rc,pd.eDir,pd.nBufferCountActual,pd.nBufferCountMin,pd.nBufferSize,pd.bEnabled,pd.bPopulated);
    return rc;
}
static void st(OMX_COMPONENT *c, OMX_HANDLETYPE h, const char *w){ OMX_U32 s=0xdead; OMX_ERRORTYPE r=c->GetState(h,&s); fprintf(stderr,"[p10] GetState(%s) -> 0x%x state=0x%x\n",w,(unsigned)r,s); }
int main(void){
    OMX_ERRORTYPE rc=OMX_Init(); fprintf(stderr,"[p10] Init -> 0x%x\n",(unsigned)rc);
    OMX_HANDLETYPE h=NULL; OMX_CALLBACKTYPE cbs={ev,ebd,fbd};
    rc=OMX_GetHandle(&h,"OMX.Nvidia.h264.decode",NULL,&cbs); fprintf(stderr,"[p10] GetHandle -> 0x%x h=%p\n",(unsigned)rc,h);
    if(rc||!h) return 2;
    OMX_COMPONENT *c=(OMX_COMPONENT*)h; st(c,h,"after get");
    OMX_U32 min0=0,size0=0,pop0=0,min1=0,size1=0,pop1=0;
    getdef(c,h,0,&min0,&size0,&pop0); getdef(c,h,1,&min1,&size1,&pop1);
    rc=c->SetCallbacks(h,&cbs,NULL); fprintf(stderr,"[p10] SetCallbacks -> 0x%x\n",(unsigned)rc);
    void *b0[32], *b1[32]; memset(b0,0,sizeof(b0)); memset(b1,0,sizeof(b1));
    for(OMX_U32 i=0;i<min0 && i<32;i++){ rc=c->AllocateBuffer(h,&b0[i],0,NULL,size0); if(rc) fprintf(stderr,"[p10] AllocateBuffer(port0 #%u) -> 0x%x\n",i,(unsigned)rc); }
    for(OMX_U32 i=0;i<min1 && i<32;i++){ rc=c->AllocateBuffer(h,&b1[i],1,NULL,size1); if(rc) fprintf(stderr,"[p10] AllocateBuffer(port1 #%u) -> 0x%x\n",i,(unsigned)rc); }
    fprintf(stderr,"[p10] allocated %u input and %u output buffers\n",min0,min1);
    getdef(c,h,0,&min0,&size0,&pop0); getdef(c,h,1,&min1,&size1,&pop1);
    rc=c->SendCommand(h,0u,2u,NULL); fprintf(stderr,"[p10] SendCommand(StateSet=0,Idle=2) -> 0x%x\n",(unsigned)rc);
    for(int i=0;i<30;i++){ usleep(100000); OMX_U32 stt=0xdead; c->GetState(h,&stt); if(stt!=1){ fprintf(stderr,"[p10] state after %d ms = 0x%x\n",(i+1)*100,stt); break; } if(i==29) fprintf(stderr,"[p10] state still Loaded after 3000 ms, events=%d\n",ev_count); }
    rc=c->SendCommand(h,0u,3u,NULL); fprintf(stderr,"[p10] SendCommand(StateSet=0,Executing=3) -> 0x%x\n",(unsigned)rc);
    for(int i=0;i<20;i++){ usleep(100000); OMX_U32 stt=0xdead; c->GetState(h,&stt); if(stt!=1){ fprintf(stderr,"[p10] state after exec %d ms = 0x%x\n",(i+1)*100,stt); break; } if(i==19) fprintf(stderr,"[p10] state still Loaded after exec 2000 ms, events=%d\n",ev_count); }
    for(OMX_U32 i=0;i<min0 && i<32;i++) if(b0[i]) { rc=c->FreeBuffer(h,b0[i]); if(rc) fprintf(stderr,"[p10] FreeBuffer(port0 #%u) -> 0x%x\n",i,(unsigned)rc); }
    for(OMX_U32 i=0;i<min1 && i<32;i++) if(b1[i]) { rc=c->FreeBuffer(h,b1[i]); if(rc) fprintf(stderr,"[p10] FreeBuffer(port1 #%u) -> 0x%x\n",i,(unsigned)rc); }
    rc=c->SendCommand(h,0u,1u,NULL); fprintf(stderr,"[p10] SendCommand(StateSet=0,Loaded=1) -> 0x%x\n",(unsigned)rc);
    fprintf(stderr,"[p10] FreeHandle -> 0x%x\n",(unsigned)OMX_FreeHandle(h));
    fprintf(stderr,"[p10] Deinit -> 0x%x\n",(unsigned)OMX_Deinit());
    return 0;
}
