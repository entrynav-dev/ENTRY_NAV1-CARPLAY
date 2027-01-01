#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <dlfcn.h>
#include <unistd.h>
#include <stdint.h>

typedef unsigned int OMX_U32;
typedef int OMX_ERRORTYPE;
typedef void *OMX_HANDLETYPE;
typedef void *OMX_PTR;
typedef char *OMX_STRING;
typedef struct { OMX_ERRORTYPE (*EventHandler)(OMX_HANDLETYPE, OMX_PTR, int, OMX_U32, OMX_U32, OMX_PTR); OMX_ERRORTYPE (*EmptyBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); OMX_ERRORTYPE (*FillBufferDone)(OMX_HANDLETYPE, OMX_PTR, void *); } OMX_CALLBACKTYPE;
typedef OMX_ERRORTYPE (*GetHandleFn)(OMX_HANDLETYPE *, OMX_STRING, OMX_PTR, OMX_CALLBACKTYPE *);
typedef OMX_ERRORTYPE (*InitFn)(void);
static OMX_ERRORTYPE ev(OMX_HANDLETYPE h, OMX_PTR p, int e, OMX_U32 d1, OMX_U32 d2, OMX_PTR pd) { return 0; }
static OMX_ERRORTYPE ebd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
static OMX_ERRORTYPE fbd(OMX_HANDLETYPE h, OMX_PTR p, void *b) { return 0; }
int main(void) {
    void *lib = dlopen("libnvomx.so", RTLD_LAZY);
    if (!lib) { fprintf(stderr, "dlopen failed: %s\n", dlerror()); return 2; }
    InitFn init = (InitFn)dlsym(lib, "OMX_Init");
    GetHandleFn get = (GetHandleFn)dlsym(lib, "OMX_GetHandle");
    fprintf(stderr, "lib=%p init=%p get=%p\n", lib, (void*)init, (void*)get);
    fprintf(stderr, "OMX_Init -> 0x%x\n", (unsigned)init());
    OMX_HANDLETYPE h = NULL; OMX_CALLBACKTYPE cbs = { ev, ebd, fbd };
    fprintf(stderr, "OMX_GetHandle -> 0x%x h=%p\n", (unsigned)get(&h, "OMX.Nvidia.h264.decode", NULL, &cbs), h);
    if (!h) return 3;
    unsigned int *w = (unsigned int *)h;
    for (int i = 0; i < 24; i++) fprintf(stderr, "word[%02d] @0x%02x = 0x%08x\n", i, i*4, w[i]);
    for (int i = 4; i < 22; i++) {
        Dl_info di; memset(&di, 0, sizeof(di));
        if (dladdr((void *)(uintptr_t)w[i], &di) && di.dli_fbase)
            fprintf(stderr, "word[%02d] -> %s+0x%lx (base %p)\n", i, di.dli_fname ? di.dli_fname : "?", (unsigned long)((char *)(uintptr_t)w[i] - (char *)di.dli_fbase), di.dli_fbase);
        else
            fprintf(stderr, "word[%02d] -> (no dladdr)\n", i);
    }
    return 0;
}
