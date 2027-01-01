#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <EGL/egl.h>
#include <GLES2/gl2.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <stdlib.h>

static const char *VERT =
"attribute vec2 aPos;\n"
"attribute vec2 aUV;\n"
"varying vec2 vUV;\n"
"void main() {\n"
"  vUV = aUV;\n"
"  gl_Position = vec4(aPos, 0.0, 1.0);\n"
"}\n";

static const char *FRAG_YUV =
"precision mediump float;\n"
"varying vec2 vUV;\n"
"uniform sampler2D uY;\n"
"uniform sampler2D uU;\n"
"uniform sampler2D uV;\n"
"void main() {\n"
"  float y = 1.1643 * (texture2D(uY, vUV).r - 0.062745);\n"
"  float u = texture2D(uU, vUV).r - 0.5;\n"
"  float v = texture2D(uV, vUV).r - 0.5;\n"
"  float r = y + 1.5960 * v;\n"
"  float g = y - 0.3918 * u - 0.8130 * v;\n"
"  float b = y + 2.0172 * u;\n"
"  gl_FragColor = vec4(clamp(vec3(r, g, b), 0.0, 1.0), 1.0);\n"
"}\n";

static const char *FRAG_UV =
"precision mediump float;\n"
"varying vec2 vUV;\n"
"uniform sampler2D uY;\n"
"uniform sampler2D uUV;\n"
"void main() {\n"
"  vec2 uv = texture2D(uUV, vUV).ra - 0.5;\n"
"  float y = 1.1643 * (texture2D(uY, vUV).r - 0.062745);\n"
"  float r = y + 1.5960 * uv.y;\n"
"  float g = y - 0.3918 * uv.x - 0.8130 * uv.y;\n"
"  float b = y + 2.0172 * uv.x;\n"
"  gl_FragColor = vec4(clamp(vec3(r, g, b), 0.0, 1.0), 1.0);\n"
"}\n";

static GLuint compile_shader(GLenum type, const char *src, const char *label) {
    GLuint s = glCreateShader(type);
    glShaderSource(s, 1, &src, NULL);
    glCompileShader(s);
    GLint ok = 0;
    glGetShaderiv(s, GL_COMPILE_STATUS, &ok);
    char log[2048];
    GLsizei len = 0;
    glGetShaderInfoLog(s, sizeof(log) - 1, &len, log);
    log[len < (GLsizei)sizeof(log) ? len : (GLsizei)sizeof(log) - 1] = 0;
    fprintf(stderr, "[shader] %s compile ok=%d loglen=%d\n", label, ok, len);
    if (len > 0) fprintf(stderr, "[shader] %s log: %s\n", label, log);
    return s;
}

static void test_program(const char *frag_src, const char *label) {
    GLuint vs = compile_shader(GL_VERTEX_SHADER, VERT, "vert");
    GLuint fs = compile_shader(GL_FRAGMENT_SHADER, frag_src, label);
    GLuint p = glCreateProgram();
    glAttachShader(p, vs);
    glAttachShader(p, fs);
    glLinkProgram(p);
    GLint ok = 0;
    glGetProgramiv(p, GL_LINK_STATUS, &ok);
    char log[2048];
    GLsizei len = 0;
    glGetProgramInfoLog(p, sizeof(log) - 1, &len, log);
    log[len < (GLsizei)sizeof(log) ? len : (GLsizei)sizeof(log) - 1] = 0;
    fprintf(stderr, "[shader] program %s link ok=%d loglen=%d\n", label, ok, len);
    if (len > 0) fprintf(stderr, "[shader] program %s log: %s\n", label, log);
    fprintf(stderr, "[shader] aPos=%d aUV=%d uY=%d uU=%d uV=%d uUV=%d err=0x%x\n",
            glGetAttribLocation(p, "aPos"), glGetAttribLocation(p, "aUV"),
            glGetUniformLocation(p, "uY"), glGetUniformLocation(p, "uU"),
            glGetUniformLocation(p, "uV"), glGetUniformLocation(p, "uUV"), glGetError());
    glDeleteProgram(p);
    glDeleteShader(vs);
    glDeleteShader(fs);
}

int main(void) {
    Display *dpy = XOpenDisplay(":0.0");
    if (!dpy) return 2;
    Window root = DefaultRootWindow(dpy);
    Window win = XCreateSimpleWindow(dpy, root, 0, 0, 800, 480, 0, 0, 0);
    XMapWindow(dpy, win);
    XSync(dpy, False);
    EGLDisplay edpy = eglGetDisplay((EGLNativeDisplayType)dpy);
    EGLint maj, min;
    if (!eglInitialize(edpy, &maj, &min)) { fprintf(stderr, "eglInitialize failed\n"); return 3; }
    EGLint attrs[] = {
        EGL_SURFACE_TYPE, EGL_WINDOW_BIT, EGL_RENDERABLE_TYPE, EGL_OPENGL_ES2_BIT,
        EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_ALPHA_SIZE, 8, EGL_NONE
    };
    EGLConfig cfg; EGLint n = 0;
    if (!eglChooseConfig(edpy, attrs, &cfg, 1, &n) || n < 1) { fprintf(stderr, "eglChooseConfig failed\n"); return 4; }
    EGLint ctx_attrs[] = { EGL_CONTEXT_CLIENT_VERSION, 2, EGL_NONE };
    EGLContext ctx = eglCreateContext(edpy, cfg, EGL_NO_CONTEXT, ctx_attrs);
    EGLSurface surf = eglCreateWindowSurface(edpy, cfg, win, NULL);
    if (!eglMakeCurrent(edpy, surf, surf, ctx)) { fprintf(stderr, "eglMakeCurrent failed err=0x%x\n", eglGetError()); return 5; }
    fprintf(stderr, "[shader] GL_VERSION=%s\n", glGetString(GL_VERSION));
    fprintf(stderr, "[shader] GL_SHADING_LANGUAGE_VERSION=%s\n", glGetString(GL_SHADING_LANGUAGE_VERSION));
    test_program(FRAG_YUV, "frag_yuv");
    test_program(FRAG_UV, "frag_yuv_uv");
    fprintf(stderr, "done\n");
    return 0;
}
