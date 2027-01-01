#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
typedef int (*f0)(void);
typedef int (*fres)(uint32_t,uint32_t*,uint32_t*);
typedef int (*fcreate)(uint32_t*,uint32_t,uint32_t);
typedef int (*fgetl)(uint32_t,int*,uint32_t**);
typedef int (*fsurfcreate)(uintptr_t,int,int,int,uint32_t*);
typedef int (*fadd)(uint32_t,uint32_t);
typedef int (*frect)(uint32_t,int,int,int,int);
typedef int (*fsurfvis)(uint32_t,int);
typedef int (*fremove)(uint32_t);
typedef int (*fvis)(uint32_t,int);
typedef int (*fcommit)(void);
typedef int (*ford)(uint32_t,uint32_t*,uint32_t);
int main(void){
  void*h=dlopen("libilmClient.so",RTLD_LAZY|RTLD_LOCAL); if(!h){fprintf(stderr,"dlopen %s\n",dlerror());return 2;}
  f0 init=dlsym(h,"ilm_init"),destroy=dlsym(h,"ilm_destroy"),commit=dlsym(h,"ilm_commitChanges");
  fres res=dlsym(h,"ilm_getScreenResolution");
  fcreate lcreate=dlsym(h,"ilm_layerCreateWithDimension");
  fgetl getl=dlsym(h,"ilm_getLayerIDsOnScreen");
  fsurfcreate screate=dlsym(h,"ilm_surfaceCreate");
  fadd ladd=dlsym(h,"ilm_layerAddSurface");
  frect ssrc=dlsym(h,"ilm_surfaceSetSourceRectangle"), sdst=dlsym(h,"ilm_surfaceSetDestinationRectangle");
  fsurfvis svis=dlsym(h,"ilm_surfaceSetVisibility");
  fremove sremove=dlsym(h,"ilm_surfaceRemove"), lremove=dlsym(h,"ilm_layerRemove");
  fvis lvis=dlsym(h,"ilm_layerSetVisibility");
  ford dord=dlsym(h,"ilm_displaySetRenderOrder");
  printf("syms init=%p destroy=%p commit=%p res=%p lcreate=%p getl=%p screate=%p ladd=%p ssrc=%p sdst=%p svis=%p sremove=%p lremove=%p lvis=%p dord=%p\n",init,destroy,commit,res,lcreate,getl,screate,ladd,ssrc,sdst,svis,sremove,lremove,lvis,dord);
  if(!init||!commit||!lcreate||!screate||!ladd||!ssrc||!sdst||!svis||!sremove||!lremove||!lvis) return 3;
  int rc=init(); printf("init rc=%d\n",rc);
  uint32_t w=0,ht=0; rc=res(0,&w,&ht); printf("res rc=%d %ux%u\n",rc,w,ht);
  if(getl){ int len=-1; uint32_t*arr=NULL; rc=getl(0,&len,&arr); printf("getLayerIDsOnScreen rc=%d len=%d arr=%p\n",rc,len,(void*)arr); if(arr){for(int i=0;i<len&&i<24;i++) printf("  layer[%d]=0x%08X\n",i,arr[i]); free(arr);} }
  uint32_t id=0x800A0000u; rc=lcreate(&id,800,480); printf("layerCreate rc=%d id=0x%08X\n",rc,id);
  if(rc==0){
    rc=lvis(id,0); printf("layerVis(false) rc=%d\n",rc);
    uint32_t sid=0x00100000u; rc=screate(0,800,480,2,&sid); printf("surfaceCreate(nh=0,800,480,RGBA8888) rc=%d sid=0x%08X\n",rc,sid);
    if(rc==0){
      rc=ladd(id,sid); printf("layerAddSurface rc=%d\n",rc);
      rc=ssrc(sid,0,0,800,480); printf("surfaceSetSourceRect rc=%d\n",rc);
      rc=sdst(sid,0,0,800,480); printf("surfaceSetDestRect rc=%d\n",rc);
      rc=svis(sid,0); printf("surfaceVis(false) rc=%d\n",rc);
      rc=commit(); printf("commit1 rc=%d\n",rc);
      rc=sremove(sid); printf("surfaceRemove rc=%d\n",rc);
    }
    rc=commit(); printf("commit2 rc=%d\n",rc);
    rc=lremove(id); printf("layerRemove rc=%d\n",rc);
    rc=commit(); printf("commit3 rc=%d\n",rc);
  }
  if(destroy) rc=destroy(); printf("destroy rc=%d\n",rc);
  return 0;
}
