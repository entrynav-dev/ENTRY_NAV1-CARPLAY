#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <EGL/egl.h>
#include <GLES2/gl2.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    Display *dpy = XOpenDisplay(":0.0");
    if (!dpy) { fprintf(stderr, "XOpenDisplay failed\n"); return 2; }
    int screen = DefaultScreen(dpy);
    Window root = RootWindow(dpy, screen);
    fprintf(stderr, "X default depth=%d root=0x%lx\n", DefaultDepth(dpy, screen), root);

    Window win = XCreateSimpleWindow(dpy, root, 0, 0, 800, 480, 0, 0, 0);
    fprintf(stderr, "XCreateSimpleWindow -> 0x%lx\n", win);
    XMapWindow(dpy, win);
    XSync(dpy, False);

    EGLDisplay edpy = eglGetDisplay((EGLNativeDisplayType)dpy);
    fprintf(stderr, "eglGetDisplay -> %p\n", (void *)edpy);
    EGLint maj = 0, min = 0;
    EGLBoolean ok = eglInitialize(edpy, &maj, &min);
    fprintf(stderr, "eglInitialize -> %d (%d.%d) err=0x%x\n", ok, maj, min, eglGetError());

    EGLint attrs[] = {
        EGL_SURFACE_TYPE, EGL_WINDOW_BIT,
        EGL_RENDERABLE_TYPE, EGL_OPENGL_ES2_BIT,
        EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_ALPHA_SIZE, 8,
        EGL_NONE
    };
    EGLConfig cfg;
    EGLint n = 0;
    ok = eglChooseConfig(edpy, attrs, &cfg, 1, &n);
    fprintf(stderr, "eglChooseConfig -> %d n=%d err=0x%x\n", ok, n, eglGetError());
    if (!ok || n < 1) return 3;
    EGLint vid = 0, depth = 0;
    eglGetConfigAttrib(edpy, cfg, EGL_NATIVE_VISUAL_ID, &vid);
    eglGetConfigAttrib(edpy, cfg, EGL_DEPTH_SIZE, &depth);
    fprintf(stderr, "config native visual=0x%x depth=%d\n", vid, depth);

    EGLint ctx_attrs[] = { EGL_CONTEXT_CLIENT_VERSION, 2, EGL_NONE };
    EGLContext ctx = eglCreateContext(edpy, cfg, EGL_NO_CONTEXT, ctx_attrs);
    fprintf(stderr, "eglCreateContext -> %p err=0x%x\n", (void *)ctx, eglGetError());

    EGLSurface s1 = eglCreateWindowSurface(edpy, cfg, win, NULL);
    fprintf(stderr, "eglCreateWindowSurface(simple window) -> %p err=0x%x\n", (void *)s1, eglGetError());

    XVisualInfo *vi = NULL;
    XVisualInfo tmpl;
    memset(&tmpl, 0, sizeof(tmpl));
    tmpl.visualid = (VisualID)vid;
    int nvi = 0;
    vi = XGetVisualInfo(dpy, VisualIDMask, &tmpl, &nvi);
    Window win2 = 0;
    Colormap cmap = 0;
    if (vi && nvi > 0) {
        XSetWindowAttributes swa;
        memset(&swa, 0, sizeof(swa));
        swa.colormap = cmap = XCreateColormap(dpy, root, vi->visual, AllocNone);
        swa.border_pixel = 0;
        swa.event_mask = 0;
        win2 = XCreateWindow(dpy, root, 0, 0, 800, 480, 0, vi->depth, InputOutput, vi->visual,
                             CWColormap | CWBorderPixel | CWEventMask, &swa);
        XMapWindow(dpy, win2);
        XSync(dpy, False);
        fprintf(stderr, "XCreateWindow(config visual) -> 0x%lx depth=%d\n", win2, vi->depth);
        EGLSurface s2 = eglCreateWindowSurface(edpy, cfg, win2, NULL);
        fprintf(stderr, "eglCreateWindowSurface(config visual window) -> %p err=0x%x\n", (void *)s2, eglGetError());
    } else {
        fprintf(stderr, "no XVisualInfo for 0x%x\n", vid);
    }

    if (ctx != EGL_NO_CONTEXT) {
        EGLSurface use = (s1 != EGL_NO_SURFACE) ? s1 : EGL_NO_SURFACE;
        EGLBoolean mc = eglMakeCurrent(edpy, use, use, ctx);
        fprintf(stderr, "eglMakeCurrent -> %d err=0x%x\n", mc, eglGetError());
        if (mc) {
            fprintf(stderr, "GL_VERSION=%s\n", glGetString(GL_VERSION));
            eglMakeCurrent(edpy, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
        }
    }
    fprintf(stderr, "done\n");
    return 0;
}
