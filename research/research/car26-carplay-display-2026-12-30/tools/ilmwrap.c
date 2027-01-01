#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>

static void *realh;
static void *sym(const char *n) {
    if (!realh) realh = dlopen("/usr/lib/libilmClient.so", RTLD_LAZY | RTLD_LOCAL);
    if (!realh) { fprintf(stderr, "[wrap] real dlopen failed: %s\n", dlerror()); return NULL; }
    return dlsym(realh, n);
}
#define LOAD(n) static __typeof__(n) *fn; if (!fn) fn = (__typeof__(n) *)sym(#n); if (!fn) { fprintf(stderr, "[wrap] missing real %s\n", #n); return -1; }
int ilm_init(void) { int(*f)(void)=sym("ilm_init"); int r=f?f():-1; fprintf(stderr,"[wrap] ilm_init -> %d\n",r); return r; }
int ilm_destroy(void) { int(*f)(void)=sym("ilm_destroy"); int r=f?f():-1; fprintf(stderr,"[wrap] ilm_destroy -> %d\n",r); return r; }
int ilm_commitChanges(void) { int(*f)(void)=sym("ilm_commitChanges"); int r=f?f():-1; fprintf(stderr,"[wrap] ilm_commitChanges -> %d\n",r); return r; }
int ilm_getScreenResolution(uint32_t s,uint32_t*w,uint32_t*h){int(*f)(uint32_t,uint32_t*,uint32_t*)=sym("ilm_getScreenResolution");int r=f?f(s,w,h):-1;fprintf(stderr,"[wrap] getScreenResolution(%u) -> %d %ux%u\n",s,r,f?*w:0,f?*h:0);return r;}
int ilm_getLayerIDsOnScreen(uint32_t s,int*l,uint32_t**a){int(*f)(uint32_t,int*,uint32_t**)=sym("ilm_getLayerIDsOnScreen");int r=f?f(s,l,a):-1;fprintf(stderr,"[wrap] getLayerIDsOnScreen(%u) -> %d len=%d\n",s,r,f?*l:0);return r;}
int ilm_displaySetRenderOrder(uint32_t d,uint32_t*a,uint32_t n){int(*f)(uint32_t,uint32_t*,uint32_t)=sym("ilm_displaySetRenderOrder");int r=f?f(d,a,n):-1;fprintf(stderr,"[wrap] displaySetRenderOrder(display=%u,count=%u) -> %d\n",d,n,r);return r;}
int ilm_layerCreateWithDimension(uint32_t*id,uint32_t w,uint32_t h){int(*f)(uint32_t*,uint32_t,uint32_t)=sym("ilm_layerCreateWithDimension");int r=f?f(id,w,h):-1;fprintf(stderr,"[wrap] layerCreateWithDimension(in=0x%08X,w=%u,h=%u) -> %d id=0x%08X\n",id?*id:0,w,h,r,id?*id:0);return r;}
int ilm_layerSetVisibility(uint32_t id,int v){int(*f)(uint32_t,int)=sym("ilm_layerSetVisibility");int r=f?f(id,v):-1;fprintf(stderr,"[wrap] layerSetVisibility(0x%08X,%d) -> %d\n",id,v,r);return r;}
int ilm_layerSetOpacity(uint32_t id,double v){int(*f)(uint32_t,double)=sym("ilm_layerSetOpacity");int r=f?f(id,v):-1;fprintf(stderr,"[wrap] layerSetOpacity(0x%08X,%.2f) -> %d\n",id,v,r);return r;}
int ilm_layerSetSourceRectangle(uint32_t id,int x,int y,int w,int h){int(*f)(uint32_t,int,int,int,int)=sym("ilm_layerSetSourceRectangle");int r=f?f(id,x,y,w,h):-1;fprintf(stderr,"[wrap] layerSetSourceRectangle(0x%08X,%d,%d,%d,%d) -> %d\n",id,x,y,w,h,r);return r;}
int ilm_layerSetDestinationRectangle(uint32_t id,int x,int y,int w,int h){int(*f)(uint32_t,int,int,int,int)=sym("ilm_layerSetDestinationRectangle");int r=f?f(id,x,y,w,h):-1;fprintf(stderr,"[wrap] layerSetDestinationRectangle(0x%08X,%d,%d,%d,%d) -> %d\n",id,x,y,w,h,r);return r;}
int ilm_layerAddSurface(uint32_t l,uint32_t s){int(*f)(uint32_t,uint32_t)=sym("ilm_layerAddSurface");int r=f?f(l,s):-1;fprintf(stderr,"[wrap] layerAddSurface(layer=0x%08X,surface=0x%08X) -> %d\n",l,s,r);return r;}
int ilm_layerSetRenderOrder(uint32_t l,uint32_t*a,int n){int(*f)(uint32_t,uint32_t*,int)=sym("ilm_layerSetRenderOrder");int r=f?f(l,a,n):-1;fprintf(stderr,"[wrap] layerSetRenderOrder(0x%08X,count=%d) -> %d\n",l,n,r);return r;}
int ilm_layerRemove(uint32_t id){int(*f)(uint32_t)=sym("ilm_layerRemove");int r=f?f(id):-1;fprintf(stderr,"[wrap] layerRemove(0x%08X) -> %d\n",id,r);return r;}
int ilm_layerAddNotification(uint32_t id,void*cb){int(*f)(uint32_t,void*)=sym("ilm_layerAddNotification");int r=f?f(id,cb):-1;fprintf(stderr,"[wrap] layerAddNotification(0x%08X) -> %d\n",id,r);return r;}
int ilm_surfaceCreate(uintptr_t nh,int w,int h,int fmt,uint32_t*id){int(*f)(uintptr_t,int,int,int,uint32_t*)=sym("ilm_surfaceCreate");int r=f?f(nh,w,h,fmt,id):-1;fprintf(stderr,"[wrap] surfaceCreate(nh=0x%llX,w=%d,h=%d,fmt=%d) -> %d sid=0x%08X\n",(unsigned long long)nh,w,h,fmt,r,id?*id:0);return r;}
int ilm_surfaceRemove(uint32_t id){int(*f)(uint32_t)=sym("ilm_surfaceRemove");int r=f?f(id):-1;fprintf(stderr,"[wrap] surfaceRemove(0x%08X) -> %d\n",id,r);return r;}
int ilm_surfaceSetVisibility(uint32_t id,int v){int(*f)(uint32_t,int)=sym("ilm_surfaceSetVisibility");int r=f?f(id,v):-1;fprintf(stderr,"[wrap] surfaceSetVisibility(0x%08X,%d) -> %d\n",id,v,r);return r;}
int ilm_surfaceSetOpacity(uint32_t id,double v){int(*f)(uint32_t,double)=sym("ilm_surfaceSetOpacity");int r=f?f(id,v):-1;fprintf(stderr,"[wrap] surfaceSetOpacity(0x%08X,%.2f) -> %d\n",id,v,r);return r;}
int ilm_surfaceSetSourceRectangle(uint32_t id,int x,int y,int w,int h){int(*f)(uint32_t,int,int,int,int)=sym("ilm_surfaceSetSourceRectangle");int r=f?f(id,x,y,w,h):-1;fprintf(stderr,"[wrap] surfaceSetSourceRectangle(0x%08X,%d,%d,%d,%d) -> %d\n",id,x,y,w,h,r);return r;}
int ilm_surfaceSetDestinationRectangle(uint32_t id,int x,int y,int w,int h){int(*f)(uint32_t,int,int,int,int)=sym("ilm_surfaceSetDestinationRectangle");int r=f?f(id,x,y,w,h):-1;fprintf(stderr,"[wrap] surfaceSetDestinationRectangle(0x%08X,%d,%d,%d,%d) -> %d\n",id,x,y,w,h,r);return r;}
