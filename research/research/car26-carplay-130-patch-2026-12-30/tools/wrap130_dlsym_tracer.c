#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <unistd.h>
#include <X11/Xlib.h>
#include <EGL/egl.h>
#include <GLES2/gl2.h>

static void *(*real_dlsym_fn)(void *, const char *);
static int in_dlsym;
static void *h_x11, *h_egl, *h_gles;

static void init_real(void) {
    if (real_dlsym_fn) return;
    real_dlsym_fn = (void *(*)(void *, const char *))dlvsym(RTLD_NEXT, "dlsym", "GLIBC_2.4");
    if (!real_dlsym_fn) real_dlsym_fn = (void *(*)(void *, const char *))dlvsym(RTLD_NEXT, "dlsym", "GLIBC_2.0");
    if (!real_dlsym_fn) { fprintf(stderr, "[wrap130] cannot resolve real dlsym\n"); _exit(99); }
}
static void *libsym(void **lib, const char *libname, const char *sym) {
    init_real();
    if (!*lib) *lib = dlopen(libname, RTLD_LAZY | RTLD_LOCAL);
    if (!*lib) { fprintf(stderr, "[wrap130] dlopen(%s) failed: %s\n", libname, dlerror()); return NULL; }
    return real_dlsym_fn(*lib, sym);
}
#define DEF(name) static __typeof__(name) *real_##name
#define GET(name, lib, libname) do { if (!real_##name) real_##name = libsym(&lib, libname, #name); if (!real_##name) { fprintf(stderr, "[wrap130] missing %s\n", #name); _exit(98); } } while (0)


DEF(XOpenDisplay); DEF(XDefaultRootWindow); DEF(XCreateSimpleWindow); DEF(XMapWindow); DEF(XSync);
DEF(XDestroyWindow); DEF(XCloseDisplay); DEF(XInitThreads);

Display *XOpenDisplay(const char *n) { GET(XOpenDisplay, h_x11, "libX11.so.6"); Display *r = real_XOpenDisplay(n); fprintf(stderr, "[wrap130] XOpenDisplay(%s) -> %p\n", n ? n : "(null)", (void *)r); return r; }
Window XDefaultRootWindow(Display *d) { GET(XDefaultRootWindow, h_x11, "libX11.so.6"); Window r = real_XDefaultRootWindow(d); fprintf(stderr, "[wrap130] XDefaultRootWindow(%p) -> 0x%lx\n", (void *)d, r); return r; }
Window XCreateSimpleWindow(Display *d, Window parent, int x, int y, unsigned w, unsigned h, unsigned bw, unsigned long bp, unsigned long bg) {
    GET(XCreateSimpleWindow, h_x11, "libX11.so.6");
    Window r = real_XCreateSimpleWindow(d, parent, x, y, w, h, bw, bp, bg);
    fprintf(stderr, "[wrap130] XCreateSimpleWindow(dpy=%p parent=0x%lx x=%d y=%d w=%u h=%u bw=%u bp=0x%lx bg=0x%lx) -> 0x%lx\n", (void *)d, parent, x, y, w, h, bw, bp, bg, r);
    return r;
}
int XMapWindow(Display *d, Window w) { GET(XMapWindow, h_x11, "libX11.so.6"); int r = real_XMapWindow(d, w); fprintf(stderr, "[wrap130] XMapWindow(0x%lx) -> %d\n", w, r); return r; }
int XSync(Display *d, int discard) { GET(XSync, h_x11, "libX11.so.6"); int r = real_XSync(d, discard); fprintf(stderr, "[wrap130] XSync(%d) -> %d\n", discard, r); return r; }
int XDestroyWindow(Display *d, Window w) { GET(XDestroyWindow, h_x11, "libX11.so.6"); int r = real_XDestroyWindow(d, w); fprintf(stderr, "[wrap130] XDestroyWindow(0x%lx) -> %d\n", w, r); return r; }
int XCloseDisplay(Display *d) { GET(XCloseDisplay, h_x11, "libX11.so.6"); int r = real_XCloseDisplay(d); fprintf(stderr, "[wrap130] XCloseDisplay -> %d\n", r); return r; }
int XInitThreads(void) { GET(XInitThreads, h_x11, "libX11.so.6"); int r = real_XInitThreads(); fprintf(stderr, "[wrap130] XInitThreads -> %d\n", r); return r; }

DEF(eglGetDisplay); DEF(eglInitialize); DEF(eglChooseConfig); DEF(eglCreateContext); DEF(eglCreateWindowSurface);
DEF(eglMakeCurrent); DEF(eglSwapBuffers); DEF(eglDestroySurface); DEF(eglDestroyContext); DEF(eglTerminate); DEF(eglGetError);
DEF(eglBindAPI);

void *eglGetDisplay(void *native) { GET(eglGetDisplay, h_egl, "libEGL.so"); void *r = real_eglGetDisplay(native); fprintf(stderr, "[wrap130] eglGetDisplay(%p) -> %p\n", native, r); return r; }
unsigned int eglInitialize(void *dpy, int *maj, int *min) { GET(eglInitialize, h_egl, "libEGL.so"); unsigned int r = real_eglInitialize(dpy, maj, min); fprintf(stderr, "[wrap130] eglInitialize(%p) -> %u maj=%d min=%d err=0x%x\n", dpy, r, maj ? *maj : -1, min ? *min : -1, real_eglGetError ? real_eglGetError() : 0); return r; }
unsigned int eglBindAPI(unsigned int api) { GET(eglBindAPI, h_egl, "libEGL.so"); unsigned int r = real_eglBindAPI(api); fprintf(stderr, "[wrap130] eglBindAPI(0x%x) -> %u\n", api, r); return r; }
unsigned int eglChooseConfig(void *dpy, const int *attribs, void **configs, int size, int *num) {
    GET(eglChooseConfig, h_egl, "libEGL.so");
    fprintf(stderr, "[wrap130] eglChooseConfig(dpy=%p size=%d attribs:", dpy, size);
    if (attribs) for (int i = 0; attribs[i] != 0x3038 && i < 40; i += 2) fprintf(stderr, " 0x%x=0x%x", attribs[i], attribs[i + 1]);
    fprintf(stderr, ")\n");
    unsigned int r = real_eglChooseConfig(dpy, attribs, configs, size, num);
    fprintf(stderr, "[wrap130] eglChooseConfig -> %u num=%d err=0x%x\n", r, num ? *num : -1, real_eglGetError ? real_eglGetError() : 0);
    return r;
}
void *eglCreateContext(void *dpy, void *cfg, void *share, const int *attribs) {
    GET(eglCreateContext, h_egl, "libEGL.so");
    fprintf(stderr, "[wrap130] eglCreateContext(dpy=%p cfg=%p share=%p attribs:", dpy, cfg, share);
    if (attribs) for (int i = 0; attribs[i] != 0x3038 && i < 20; i += 2) fprintf(stderr, " 0x%x=0x%x", attribs[i], attribs[i + 1]);
    fprintf(stderr, ")\n");
    void *r = real_eglCreateContext(dpy, cfg, share, attribs);
    fprintf(stderr, "[wrap130] eglCreateContext -> %p err=0x%x\n", r, real_eglGetError ? real_eglGetError() : 0);
    return r;
}
void *eglCreateWindowSurface(void *dpy, void *cfg, unsigned long win, const int *attribs) {
    GET(eglCreateWindowSurface, h_egl, "libEGL.so");
    fprintf(stderr, "[wrap130] eglCreateWindowSurface(dpy=%p cfg=%p win=0x%lx attribs=%p)\n", dpy, cfg, win, (const void *)attribs);
    void *r = real_eglCreateWindowSurface(dpy, cfg, win, attribs);
    fprintf(stderr, "[wrap130] eglCreateWindowSurface -> %p err=0x%x\n", r, real_eglGetError ? real_eglGetError() : 0);
    return r;
}
unsigned int eglMakeCurrent(void *dpy, void *draw, void *read, void *ctx) { GET(eglMakeCurrent, h_egl, "libEGL.so"); unsigned int r = real_eglMakeCurrent(dpy, draw, read, ctx); fprintf(stderr, "[wrap130] eglMakeCurrent -> %u err=0x%x\n", r, real_eglGetError ? real_eglGetError() : 0); return r; }
unsigned int eglSwapBuffers(void *dpy, void *surf) { GET(eglSwapBuffers, h_egl, "libEGL.so"); unsigned int r = real_eglSwapBuffers(dpy, surf); static int n; if (n++ < 5) fprintf(stderr, "[wrap130] eglSwapBuffers -> %u err=0x%x\n", r, real_eglGetError ? real_eglGetError() : 0); return r; }
unsigned int eglDestroySurface(void *dpy, void *surf) { GET(eglDestroySurface, h_egl, "libEGL.so"); unsigned int r = real_eglDestroySurface(dpy, surf); fprintf(stderr, "[wrap130] eglDestroySurface -> %u\n", r); return r; }
unsigned int eglDestroyContext(void *dpy, void *ctx) { GET(eglDestroyContext, h_egl, "libEGL.so"); unsigned int r = real_eglDestroyContext(dpy, ctx); fprintf(stderr, "[wrap130] eglDestroyContext -> %u\n", r); return r; }
unsigned int eglTerminate(void *dpy) { GET(eglTerminate, h_egl, "libEGL.so"); unsigned int r = real_eglTerminate(dpy); fprintf(stderr, "[wrap130] eglTerminate -> %u\n", r); return r; }

DEF(glViewport); DEF(glClearColor); DEF(glClear); DEF(glPixelStorei); DEF(glGenTextures); DEF(glDeleteTextures);
DEF(glActiveTexture); DEF(glBindTexture); DEF(glTexParameteri); DEF(glTexImage2D); DEF(glTexSubImage2D);
DEF(glCreateShader); DEF(glShaderSource); DEF(glCompileShader); DEF(glGetShaderiv); DEF(glDeleteShader);
DEF(glCreateProgram); DEF(glAttachShader); DEF(glLinkProgram); DEF(glGetProgramiv); DEF(glUseProgram);
DEF(glDeleteProgram); DEF(glGetAttribLocation); DEF(glGetUniformLocation); DEF(glEnableVertexAttribArray);
DEF(glVertexAttribPointer); DEF(glUniform1i); DEF(glDrawArrays);

void glViewport(int x, int y, int w, int h) { GET(glViewport, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glViewport(%d,%d,%d,%d)\n", x, y, w, h); real_glViewport(x, y, w, h); }
void glClearColor(float r, float g, float b, float a) { GET(glClearColor, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glClearColor(%f,%f,%f,%f)\n", r, g, b, a); real_glClearColor(r, g, b, a); }
void glClear(unsigned int m) { GET(glClear, h_gles, "libGLESv2.so"); static int n; if (n++ < 5) fprintf(stderr, "[wrap130] glClear(0x%x)\n", m); real_glClear(m); }
void glPixelStorei(unsigned int p, int v) { GET(glPixelStorei, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glPixelStorei(0x%x,%d)\n", p, v); real_glPixelStorei(p, v); }
void glGenTextures(int n, unsigned int *t) { GET(glGenTextures, h_gles, "libGLESv2.so"); real_glGenTextures(n, t); fprintf(stderr, "[wrap130] glGenTextures(%d) -> %u\n", n, t ? t[0] : 0); }
void glDeleteTextures(int n, const unsigned int *t) { GET(glDeleteTextures, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glDeleteTextures(%d)\n", n); real_glDeleteTextures(n, t); }
void glActiveTexture(unsigned int t) { GET(glActiveTexture, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glActiveTexture(0x%x)\n", t); real_glActiveTexture(t); }
void glBindTexture(unsigned int target, unsigned int t) { GET(glBindTexture, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glBindTexture(0x%x,%u)\n", target, t); real_glBindTexture(target, t); }
void glTexParameteri(unsigned int target, unsigned int p, int v) { GET(glTexParameteri, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glTexParameteri(0x%x,0x%x,0x%x)\n", target, p, v); real_glTexParameteri(target, p, v); }
void glTexImage2D(unsigned int target, int level, int internal, int w, int h, int border, unsigned int format, unsigned int type, const void *data) { GET(glTexImage2D, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glTexImage2D(target=0x%x level=%d internal=0x%x %dx%d format=0x%x type=0x%x)\n", target, level, internal, w, h, format, type); real_glTexImage2D(target, level, internal, w, h, border, format, type, data); }
void glTexSubImage2D(unsigned int target, int level, int x, int y, int w, int h, unsigned int format, unsigned int type, const void *data) { GET(glTexSubImage2D, h_gles, "libGLESv2.so"); static int n; if (n++ < 3) fprintf(stderr, "[wrap130] glTexSubImage2D(%dx%d format=0x%x type=0x%x)\n", w, h, format, type); real_glTexSubImage2D(target, level, x, y, w, h, format, type, data); }
unsigned int glCreateShader(unsigned int type) { GET(glCreateShader, h_gles, "libGLESv2.so"); unsigned int r = real_glCreateShader(type); fprintf(stderr, "[wrap130] glCreateShader(0x%x) -> %u\n", type, r); return r; }
void glShaderSource(unsigned int s, int count, const char *const *str, const int *len) { GET(glShaderSource, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glShaderSource(%u count=%d)\n", s, count); if (count > 0 && str && str[0]) fprintf(stderr, "[wrap130] shader[%u]=%.120s\n", s, str[0]); real_glShaderSource(s, count, str, len); }
void glCompileShader(unsigned int s) { GET(glCompileShader, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glCompileShader(%u)\n", s); real_glCompileShader(s); }
void glGetShaderiv(unsigned int s, unsigned int p, int *v) { GET(glGetShaderiv, h_gles, "libGLESv2.so"); real_glGetShaderiv(s, p, v); fprintf(stderr, "[wrap130] glGetShaderiv(%u,0x%x) -> %d\n", s, p, v ? *v : 0); }
void glDeleteShader(unsigned int s) { GET(glDeleteShader, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glDeleteShader(%u)\n", s); real_glDeleteShader(s); }
unsigned int glCreateProgram(void) { GET(glCreateProgram, h_gles, "libGLESv2.so"); unsigned int r = real_glCreateProgram(); fprintf(stderr, "[wrap130] glCreateProgram -> %u\n", r); return r; }
void glAttachShader(unsigned int p, unsigned int s) { GET(glAttachShader, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glAttachShader(%u,%u)\n", p, s); real_glAttachShader(p, s); }
void glLinkProgram(unsigned int p) { GET(glLinkProgram, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glLinkProgram(%u)\n", p); real_glLinkProgram(p); }
void glGetProgramiv(unsigned int p, unsigned int pname, int *v) { GET(glGetProgramiv, h_gles, "libGLESv2.so"); real_glGetProgramiv(p, pname, v); fprintf(stderr, "[wrap130] glGetProgramiv(%u,0x%x) -> %d\n", p, pname, v ? *v : 0); }
void glUseProgram(unsigned int p) { GET(glUseProgram, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glUseProgram(%u)\n", p); real_glUseProgram(p); }
void glDeleteProgram(unsigned int p) { GET(glDeleteProgram, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glDeleteProgram(%u)\n", p); real_glDeleteProgram(p); }
int glGetAttribLocation(unsigned int p, const char *n) { GET(glGetAttribLocation, h_gles, "libGLESv2.so"); int r = real_glGetAttribLocation(p, n); fprintf(stderr, "[wrap130] glGetAttribLocation(%u,%s) -> %d\n", p, n ? n : "(null)", r); return r; }
int glGetUniformLocation(unsigned int p, const char *n) { GET(glGetUniformLocation, h_gles, "libGLESv2.so"); int r = real_glGetUniformLocation(p, n); fprintf(stderr, "[wrap130] glGetUniformLocation(%u,%s) -> %d\n", p, n ? n : "(null)", r); return r; }
void glEnableVertexAttribArray(unsigned int i) { GET(glEnableVertexAttribArray, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glEnableVertexAttribArray(%u)\n", i); real_glEnableVertexAttribArray(i); }
void glVertexAttribPointer(unsigned int i, int size, unsigned int type, unsigned char norm, int stride, const void *ptr) { GET(glVertexAttribPointer, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glVertexAttribPointer(%u size=%d type=0x%x stride=%d ptr=%p)\n", i, size, type, stride, ptr); real_glVertexAttribPointer(i, size, type, norm, stride, ptr); }
void glUniform1i(int loc, int v) { GET(glUniform1i, h_gles, "libGLESv2.so"); fprintf(stderr, "[wrap130] glUniform1i(%d,%d)\n", loc, v); real_glUniform1i(loc, v); }
void glDrawArrays(unsigned int m, int first, int count) { GET(glDrawArrays, h_gles, "libGLESv2.so"); static int n; if (n++ < 5) fprintf(stderr, "[wrap130] glDrawArrays(0x%x,%d,%d)\n", m, first, count); real_glDrawArrays(m, first, count); }

static void *pick(const char *s) {
    if (!strcmp(s, "XOpenDisplay")) return (void *)XOpenDisplay;
    if (!strcmp(s, "XDefaultRootWindow")) return (void *)XDefaultRootWindow;
    if (!strcmp(s, "XCreateSimpleWindow")) return (void *)XCreateSimpleWindow;
    if (!strcmp(s, "XMapWindow")) return (void *)XMapWindow;
    if (!strcmp(s, "XSync")) return (void *)XSync;
    if (!strcmp(s, "XDestroyWindow")) return (void *)XDestroyWindow;
    if (!strcmp(s, "XCloseDisplay")) return (void *)XCloseDisplay;
    if (!strcmp(s, "XInitThreads")) return (void *)XInitThreads;
    if (!strcmp(s, "eglGetDisplay")) return (void *)eglGetDisplay;
    if (!strcmp(s, "eglInitialize")) return (void *)eglInitialize;
    if (!strcmp(s, "eglBindAPI")) return (void *)eglBindAPI;
    if (!strcmp(s, "eglChooseConfig")) return (void *)eglChooseConfig;
    if (!strcmp(s, "eglCreateContext")) return (void *)eglCreateContext;
    if (!strcmp(s, "eglCreateWindowSurface")) return (void *)eglCreateWindowSurface;
    if (!strcmp(s, "eglMakeCurrent")) return (void *)eglMakeCurrent;
    if (!strcmp(s, "eglSwapBuffers")) return (void *)eglSwapBuffers;
    if (!strcmp(s, "eglDestroySurface")) return (void *)eglDestroySurface;
    if (!strcmp(s, "eglDestroyContext")) return (void *)eglDestroyContext;
    if (!strcmp(s, "eglTerminate")) return (void *)eglTerminate;
    if (!strcmp(s, "glViewport")) return (void *)glViewport;
    if (!strcmp(s, "glClearColor")) return (void *)glClearColor;
    if (!strcmp(s, "glClear")) return (void *)glClear;
    if (!strcmp(s, "glPixelStorei")) return (void *)glPixelStorei;
    if (!strcmp(s, "glGenTextures")) return (void *)glGenTextures;
    if (!strcmp(s, "glDeleteTextures")) return (void *)glDeleteTextures;
    if (!strcmp(s, "glActiveTexture")) return (void *)glActiveTexture;
    if (!strcmp(s, "glBindTexture")) return (void *)glBindTexture;
    if (!strcmp(s, "glTexParameteri")) return (void *)glTexParameteri;
    if (!strcmp(s, "glTexImage2D")) return (void *)glTexImage2D;
    if (!strcmp(s, "glTexSubImage2D")) return (void *)glTexSubImage2D;
    if (!strcmp(s, "glCreateShader")) return (void *)glCreateShader;
    if (!strcmp(s, "glShaderSource")) return (void *)glShaderSource;
    if (!strcmp(s, "glCompileShader")) return (void *)glCompileShader;
    if (!strcmp(s, "glGetShaderiv")) return (void *)glGetShaderiv;
    if (!strcmp(s, "glDeleteShader")) return (void *)glDeleteShader;
    if (!strcmp(s, "glCreateProgram")) return (void *)glCreateProgram;
    if (!strcmp(s, "glAttachShader")) return (void *)glAttachShader;
    if (!strcmp(s, "glLinkProgram")) return (void *)glLinkProgram;
    if (!strcmp(s, "glGetProgramiv")) return (void *)glGetProgramiv;
    if (!strcmp(s, "glUseProgram")) return (void *)glUseProgram;
    if (!strcmp(s, "glDeleteProgram")) return (void *)glDeleteProgram;
    if (!strcmp(s, "glGetAttribLocation")) return (void *)glGetAttribLocation;
    if (!strcmp(s, "glGetUniformLocation")) return (void *)glGetUniformLocation;
    if (!strcmp(s, "glEnableVertexAttribArray")) return (void *)glEnableVertexAttribArray;
    if (!strcmp(s, "glVertexAttribPointer")) return (void *)glVertexAttribPointer;
    if (!strcmp(s, "glUniform1i")) return (void *)glUniform1i;
    if (!strcmp(s, "glDrawArrays")) return (void *)glDrawArrays;
    return NULL;
}

void *dlsym(void *handle, const char *symbol) {
    init_real();
    if (in_dlsym) return real_dlsym_fn(handle, symbol);
    in_dlsym = 1;
    void *w = symbol ? pick(symbol) : NULL;
    void *r = w ? w : real_dlsym_fn(handle, symbol);
    if (symbol && (symbol[0] == 'X' || !strncmp(symbol, "egl", 3) || !strncmp(symbol, "gl", 2)))
        fprintf(stderr, "[wrap130] dlsym(%s) -> %p%s\n", symbol, r, w ? " (wrapped)" : "");
    in_dlsym = 0;
    return r;
}
