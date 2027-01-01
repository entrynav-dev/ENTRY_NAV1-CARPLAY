#define _GNU_SOURCE
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <EGL/egl.h>
#include <GLES2/gl2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int main(void){
    Display *dpy = XOpenDisplay(":0.0");
    if(!dpy){fprintf(stderr,"XOpenDisplay failed\n");return 2;}
    int screen=DefaultScreen(dpy);
    EGLDisplay edpy = eglGetDisplay((EGLNativeDisplayType)dpy);
    if(edpy==EGL_NO_DISPLAY){fprintf(stderr,"eglGetDisplay failed\n");return 3;}
    EGLint maj,min; if(!eglInitialize(edpy,&maj,&min)){fprintf(stderr,"eglInitialize failed 0x%x\n",eglGetError());return 4;}
    fprintf(stderr,"EGL %d.%d\n",maj,min);
    EGLint cfgattr[]={EGL_SURFACE_TYPE,EGL_WINDOW_BIT,EGL_RENDERABLE_TYPE,EGL_OPENGL_ES2_BIT,EGL_RED_SIZE,8,EGL_GREEN_SIZE,8,EGL_BLUE_SIZE,8,EGL_ALPHA_SIZE,8,EGL_NONE};
    EGLConfig cfg; EGLint n=0; if(!eglChooseConfig(edpy,cfgattr,&cfg,1,&n)||n<1){fprintf(stderr,"eglChooseConfig failed 0x%x\n",eglGetError());return 5;}
    EGLint vid=0; eglGetConfigAttrib(edpy,cfg,EGL_NATIVE_VISUAL_ID,&vid);
    XVisualInfo vinfo,*vi; int nvi=0; vinfo.visualid=(VisualID)vid; vi=XGetVisualInfo(dpy,VisualIDMask,&vinfo,&nvi);
    if(!vi||nvi<1){fprintf(stderr,"no X visual for 0x%x\n",vid);return 6;}
    Window root=RootWindow(dpy,screen);
    XSetWindowAttributes swa; memset(&swa,0,sizeof swa);
    swa.colormap=XCreateColormap(dpy,root,vi->visual,AllocNone);
    swa.event_mask=ExposureMask|StructureNotifyMask;
    Window win=XCreateWindow(dpy,root,0,0,800,480,0,vi->depth,InputOutput,vi->visual,CWColormap|CWEventMask,&swa);
    if(!win){fprintf(stderr,"XCreateWindow failed\n");return 7;}
    XStoreName(dpy,win,"EGL red test"); XMapWindow(dpy,win); XSync(dpy,False);
    EGLSurface es=eglCreateWindowSurface(edpy,cfg,(EGLNativeWindowType)win,NULL);
    if(es==EGL_NO_SURFACE){fprintf(stderr,"eglCreateWindowSurface failed 0x%x\n",eglGetError());return 8;}
    EGLint ctxattr[]={EGL_CONTEXT_CLIENT_VERSION,2,EGL_NONE};
    EGLContext ctx=eglCreateContext(edpy,cfg,EGL_NO_CONTEXT,ctxattr);
    if(ctx==EGL_NO_CONTEXT){fprintf(stderr,"eglCreateContext failed 0x%x\n",eglGetError());return 9;}
    if(!eglMakeCurrent(edpy,es,es,ctx)){fprintf(stderr,"eglMakeCurrent failed 0x%x\n",eglGetError());return 10;}
    fprintf(stderr,"GL_VERSION %s\n",glGetString(GL_VERSION));
    for(int i=0;i<300;i++){ glClearColor(1.0f,0.0f,0.0f,1.0f); glClear(GL_COLOR_BUFFER_BIT); eglSwapBuffers(edpy,es); usleep(50000); }
    fprintf(stderr,"done rc=%d\n",glGetError());
    eglMakeCurrent(edpy,EGL_NO_SURFACE,EGL_NO_SURFACE,EGL_NO_CONTEXT);
    eglDestroyContext(edpy,ctx); eglDestroySurface(edpy,es); eglTerminate(edpy);
    XDestroyWindow(dpy,win); XCloseDisplay(dpy);
    return 0;
}
