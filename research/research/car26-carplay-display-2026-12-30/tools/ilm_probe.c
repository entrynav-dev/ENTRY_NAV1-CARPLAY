#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdint.h>
#include <unistd.h>

typedef int (*fn_void_t)(void);
typedef int (*fn_res_t)(uint32_t, uint32_t *, uint32_t *);
typedef int (*fn_create_t)(uint32_t *, uint32_t, uint32_t);
typedef int (*fn_vis_t)(uint32_t, int);
typedef int (*fn_remove_t)(uint32_t);
typedef int (*fn_order_t)(const uint32_t *, uint32_t);

int main(void) {
    void *h = dlopen("libilmClient.so", RTLD_LAZY | RTLD_LOCAL);
    if (!h) { fprintf(stderr, "dlopen: %s\n", dlerror()); return 2; }
    fn_void_t ilm_init = (fn_void_t)dlsym(h, "ilm_init");
    fn_void_t ilm_destroy = (fn_void_t)dlsym(h, "ilm_destroy");
    fn_void_t ilm_commit = (fn_void_t)dlsym(h, "ilm_commitChanges");
    fn_res_t ilm_res = (fn_res_t)dlsym(h, "ilm_getScreenResolution");
    fn_create_t ilm_create = (fn_create_t)dlsym(h, "ilm_layerCreateWithDimension");
    fn_vis_t ilm_vis = (fn_vis_t)dlsym(h, "ilm_layerSetVisibility");
    fn_remove_t ilm_remove = (fn_remove_t)dlsym(h, "ilm_layerRemove");
    fn_order_t ilm_order = (fn_order_t)dlsym(h, "ilm_layerSetRenderOrder");
    printf("syms init=%p destroy=%p commit=%p res=%p create=%p vis=%p remove=%p order=%p\n",
           ilm_init, ilm_destroy, ilm_commit, ilm_res, ilm_create, ilm_vis, ilm_remove, ilm_order);
    if (!ilm_init || !ilm_res || !ilm_create || !ilm_vis || !ilm_commit || !ilm_remove) return 3;
    int rc;
    rc = ilm_init(); printf("ilm_init rc=%d\n", rc); fflush(stdout);
    uint32_t w = 0, ht = 0;
    rc = ilm_res(0, &w, &ht); printf("getScreenResolution rc=%d w=%u h=%u\n", rc, w, ht);
    uint32_t id = 0x800A0000u;
    rc = ilm_create(&id, 800, 480); printf("layerCreateWithDimension(0x800A0000) rc=%d id=0x%08X\n", rc, id);
    if (rc == 0) {
        rc = ilm_vis(id, 0); printf("layerSetVisibility(false) rc=%d\n", rc);
        rc = ilm_commit(); printf("commit1 rc=%d\n", rc);
        rc = ilm_remove(id); printf("layerRemove rc=%d\n", rc);
        rc = ilm_commit(); printf("commit2 rc=%d\n", rc);
    }
    rc = ilm_destroy(); printf("ilm_destroy rc=%d\n", rc);
    return 0;
}
