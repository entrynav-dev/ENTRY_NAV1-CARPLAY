#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef int (*f0)(void);
typedef int (*fgetl)(uint32_t,int*,uint32_t**);
typedef int (*fcreate)(uint32_t*,uint32_t,uint32_t);
typedef int (*fvis)(uint32_t,int);
typedef int (*fremove)(uint32_t);
typedef int (*ford)(uint32_t,uint32_t*,uint32_t);
typedef int (*fcommit)(void);
static const uint32_t OUR_LAYER=0x800A0000u;
static const char *ORIG_FILE="/tmp/ilm_orig_layers.txt";
static void *H; static f0 init_,destroy_,commit_; static fgetl getl_; static fcreate create_; static fvis lvis_; static fremove lremove_; static ford order_;
static int load(void){ H=dlopen("libilmClient.so",RTLD_LAZY|RTLD_LOCAL); if(!H){fprintf(stderr,"dlopen %s\n",dlerror());return 1;} init_=dlsym(H,"ilm_init"); destroy_=dlsym(H,"ilm_destroy"); commit_=dlsym(H,"ilm_commitChanges"); getl_=dlsym(H,"ilm_getLayerIDsOnScreen"); create_=dlsym(H,"ilm_layerCreateWithDimension"); lvis_=dlsym(H,"ilm_layerSetVisibility"); lremove_=dlsym(H,"ilm_layerRemove"); order_=dlsym(H,"ilm_displaySetRenderOrder"); if(!init_||!commit_||!getl_||!create_||!lvis_||!lremove_||!order_){fprintf(stderr,"missing syms\n");return 1;} return 0; }
int main(int argc,char**argv){ if(argc<2){fprintf(stderr,"usage: %s on|off\n",argv[0]);return 2;} if(load())return 1; int rc=init_(); printf("init rc=%d\n",rc); int len=0; uint32_t *arr=NULL; rc=getl_(0,&len,&arr); printf("getl rc=%d len=%d\n",rc,len); if(rc||!arr){return 1;} if(!strcmp(argv[1],"on")){ FILE*f=fopen(ORIG_FILE,"w"); for(int i=0;i<len;i++) fprintf(f,"%u\n",arr[i]); fclose(f); uint32_t id=OUR_LAYER; rc=create_(&id,800,480); printf("layerCreate rc=%d id=0x%08X\n",rc,id); if(rc==0){ rc=lvis_(id,1); printf("layerVis(true) rc=%d\n",rc); uint32_t *narr=malloc((len+1)*sizeof(uint32_t)); for(int i=0;i<len;i++) narr[i]=arr[i]; narr[len]=OUR_LAYER; rc=order_(0,narr,len+1); printf("displaySetRenderOrder(count=%d, our last) rc=%d\n",len+1,rc); rc=commit_(); printf("commit rc=%d\n",rc); free(narr);} } else if(!strcmp(argv[1],"off")){ FILE*f=fopen(ORIG_FILE,"r"); if(f){ uint32_t *oarr=malloc((len+1)*sizeof(uint32_t)); int n=0; unsigned v; while(n<len+1 && fscanf(f,"%u",&v)==1) oarr[n++]=(uint32_t)v; fclose(f); if(n>0){ rc=order_(0,oarr,n); printf("restore displaySetRenderOrder(count=%d) rc=%d\n",n,rc);} free(oarr);} rc=lremove_(OUR_LAYER); printf("layerRemove rc=%d\n",rc); rc=commit_(); printf("commit rc=%d\n",rc); } else { fprintf(stderr,"bad arg\n"); }
 free(arr); if(destroy_) rc=destroy_(); printf("destroy rc=%d\n",rc); return 0; }
