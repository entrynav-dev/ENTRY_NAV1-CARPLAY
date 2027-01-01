#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
typedef struct _XDisplay Display;
typedef struct _XImage XImage;
typedef unsigned long Window;
typedef unsigned long XID;
int main(int argc, char **argv) {
    const char *out = argc > 1 ? argv[1] : "/tmp/xroot.ppm";
    void *x11 = dlopen("libX11.so.6", RTLD_NOW | RTLD_GLOBAL);
    if (!x11) { fprintf(stderr, "dlopen: %s\n", dlerror()); return 2; }
    Display *(*pOpen)(const char *) = dlsym(x11, "XOpenDisplay");
    Window (*pRoot)(Display *, int) = dlsym(x11, "XDefaultRootWindow");
    int (*pW)(Display *, int) = dlsym(x11, "XDisplayWidth");
    int (*pH)(Display *, int) = dlsym(x11, "XDisplayHeight");
    XImage *(*pGetImage)(Display *, XID, int, int, unsigned int, unsigned int, unsigned long, int) = dlsym(x11, "XGetImage");
    unsigned long (*pGetPixel)(XImage *, int, int) = dlsym(x11, "XGetPixel");
    int (*pDestroy)(XImage *) = dlsym(x11, "XDestroyImage");
    Display *d = pOpen(":0.0");
    if (!d) { fprintf(stderr, "cannot open display\n"); return 3; }
    int screen = 0;
    Window root = pRoot(d, screen);
    int w = pW(d, screen), h = pH(d, screen);
    XImage *im = pGetImage(d, root, 0, 0, w, h, ~0UL, 2);
    if (!im) { fprintf(stderr, "XGetImage failed\n"); return 4; }
    FILE *f = fopen(out, "wb");
    if (!f) { perror("fopen"); return 5; }
    fprintf(f, "P6\n%d %d\n255\n", w, h);
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            unsigned long p = pGetPixel(im, x, y);
            unsigned char rgb[3] = { (unsigned char)((p >> 16) & 255), (unsigned char)((p >> 8) & 255), (unsigned char)(p & 255) };
            fwrite(rgb, 1, 3, f);
        }
    fclose(f);
    pDestroy(im);
    printf("wrote %s %dx%d\n", out, w, h);
    return 0;
}
