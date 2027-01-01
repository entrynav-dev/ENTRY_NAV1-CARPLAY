#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdint.h>
static void *h;
static void *sym(const char*n){ if(!h) h=dlopen("/usr/lib/libnvomx.so",RTLD_LAZY|RTLD_LOCAL); if(!h){fprintf(stderr,"[omxwrap] dlopen %s\n",dlerror());return NULL;} return dlsym(h,n); }
int OMX_Init(void){int(*f)(void)=sym("OMX_Init");int r=f?f():-1;fprintf(stderr,"[omxwrap] OMX_Init -> %d\n",r);return r;}
int OMX_Deinit(void){int(*f)(void)=sym("OMX_Deinit");int r=f?f():-1;fprintf(stderr,"[omxwrap] OMX_Deinit -> %d\n",r);return r;}
int OMX_GetHandle(void **hnd,const char*name,void*app,void*cbs){int(*f)(void**,const char*,void*,void*)=sym("OMX_GetHandle");int r=f?f(hnd,name,app,cbs):-1;fprintf(stderr,"[omxwrap] OMX_GetHandle('%s') -> %d handle=%p\n",name?name:"(null)",r,hnd?*hnd:0);return r;}
int OMX_FreeHandle(void *comp){int(*f)(void*)=sym("OMX_FreeHandle");int r=f?f(comp):-1;fprintf(stderr,"[omxwrap] OMX_FreeHandle(%p) -> %d\n",comp,r);return r;}
