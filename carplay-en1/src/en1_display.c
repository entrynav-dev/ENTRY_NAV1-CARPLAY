/* carplay-en1: the CarPlay picture on the EntryNav1's own screen.
 * SPDX-License-Identifier: GPL-3.0-only
 *
 * The EntryNav1 has no libxsvideo/omapdrm/LayerManagerControl (that is the EntryEvo). It has NVIDIA Tegra
 * OpenMAX IL and GStreamer 0.10 under /opt/media:
 *   /opt/media/bin/gst-launch-0.10
 *   /opt/media/lib/gstreamer-0.10/libgstomx.so  (nv_omx_h264dec, nv_gl_eglimagesink, nv_omx_videosink)
 *   /opt/media/lib/libgstreamer-0.10.so.0
 * The picture is handed to gst-launch as an Annex B H.264 stream on a pipe:
 *   fdsrc fd=0 ! video/x-h264,stream-format=byte-stream,alignment=au ! nv_omx_h264dec ! nv_gl_eglimagesink
 * nv_gl_eglimagesink draws through X11/EGL (the X server runs on :0.0); the pipeline can be replaced with
 * EN1_DISPLAY_PIPELINE. Every fork/exec failure only means "no picture": the CarPlay session goes on.
 *
 * The child-process protocol is the same as the EntryEvo's (cp_screen.c calls display_child_*):
 *   "CPAU", params length, access unit length, key flag (4 bytes little endian each), then params and the AU.
 * display_open() is used by --show (a file) and --show-pipe (the helper process of a session).
 *
 * Nothing here was run on a head unit yet. The X11/EGL sink and the OMX decoder are only known from the
 * libraries and gst-inspect under qemu; /dev/nvhost-ctrl is missing there, so the decoder could not be opened.
 */
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <pthread.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>
#include "cp.h"
#include "en1_hal.h"

#define GST_DEFAULT "/opt/media/bin/gst-launch-0.10"
#define GST_DEFAULT_BLOCKSIZE 4096
#define MAX_ARGS 64

static pid_t g_gst = -1;
static int g_gst_in = -1;
static int g_epipe_said;
static unsigned g_gst_w = 800, g_gst_h = 480, g_gst_fps = 30;

static int write_all(int fd, const unsigned char* p, size_t n)
{
    while (n) {
        const ssize_t w = write(fd, p, n);
        if (w < 0 && errno == EINTR)
            continue;
        if (w <= 0)
            return -1;
        p += w;
        n -= (size_t)w;
    }
    return 0;
}

static void put32le_(unsigned char* p, uint32_t v)
{
    p[0] = (unsigned char)v;
    p[1] = (unsigned char)(v >> 8);
    p[2] = (unsigned char)(v >> 16);
    p[3] = (unsigned char)(v >> 24);
}

static uint32_t get32le_(const unsigned char* p)
{
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

/* ---- gst-launch child ---- */

static const char* gst_path(void)
{
    const char* e = getenv("EN1_GST_LAUNCH");
    if (e && *e)
        return e;
    if (!access(GST_DEFAULT, X_OK))
        return GST_DEFAULT;
    if (!access("/opt/media/bin/gst-launch", X_OK))
        return "/opt/media/bin/gst-launch";
    return "gst-launch-0.10";
}

/* The media services of the unit run with /opt/media/etc/environment; an SSH shell does not. Set what is missing. */
static void gst_env(void)
{
    const char* lp = getenv("LD_LIBRARY_PATH");
    if (!getenv("DISPLAY"))
        setenv("DISPLAY", ":0.0", 0);
    if (!getenv("GST_PLUGIN_PATH"))
        setenv("GST_PLUGIN_PATH", "/opt/media/lib/gstreamer-0.10", 0);
    if (!getenv("GST_REGISTRY"))
        setenv("GST_REGISTRY", "/opt/media/etc/gstreamer/registry.arm.bin", 0);
    if (!getenv("GST_PLUGIN_SCANNER") && !access("/opt/media/libexec/gstreamer-0.10/gst-plugin-scanner", X_OK))
        setenv("GST_PLUGIN_SCANNER", "/opt/media/libexec/gstreamer-0.10/gst-plugin-scanner", 0);
    if (!lp || !strstr(lp, "/opt/media/lib")) {
        char buf[1024];
        snprintf(buf, sizeof(buf), "%s%s/opt/media/lib", lp && *lp ? lp : "", lp && *lp ? ":" : "");
        setenv("LD_LIBRARY_PATH", buf, 1);
    }
}

/* 0: gst-launch started; -1: nothing to try */
static int spawn_gst(void)
{
    int p[2];
    pid_t pid;
    const char* exe = gst_path();
    const char* line = getenv("EN1_DISPLAY_PIPELINE");
    char buf[1024];
    char default_line[256];
    char* av[MAX_ARGS];
    unsigned n = 0;
    char* tok;
    if (!line || !*line) {
        snprintf(default_line, sizeof(default_line),
                 "fdsrc fd=0 blocksize=%d ! video/x-h264,stream-format=byte-stream,alignment=au,"
                 "width=%u,height=%u,framerate=%u/1 ! nv_omx_h264dec ! nv_gl_eglimagesink",
                 GST_DEFAULT_BLOCKSIZE, g_gst_w, g_gst_h, g_gst_fps);
        line = default_line;
    }
    snprintf(buf, sizeof(buf), "%s", line);
    av[n++] = (char*)exe;
    for (tok = strtok(buf, " \t"); tok && n + 1 < MAX_ARGS; tok = strtok(0, " \t"))
        av[n++] = tok;
    av[n] = 0;
    if (n < 2) {
        say("display: EN1_DISPLAY_PIPELINE is empty");
        return -1;
    }
    if (pipe(p))
        return -1;
    pid = fork();
    if (pid < 0) {
        close(p[0]);
        close(p[1]);
        return -1;
    }
    if (pid == 0) {
        int fd;
        dup2(p[0], 0);
        close(p[0]);
        close(p[1]);
        for (fd = 3; fd < 1024; ++fd)
            close(fd);
        signal(SIGPIPE, SIG_DFL);
        signal(SIGTERM, SIG_DFL);
        signal(SIGINT, SIG_DFL);
        gst_env();
        if (strchr(exe, '/'))
            execv(exe, av);
        else
            execvp(exe, av);
        _exit(127);
    }
    close(p[0]);
    g_gst = pid;
    g_gst_in = p[1];
    fcntl(g_gst_in, F_SETFD, FD_CLOEXEC);
    g_epipe_said = 0;
    say("display: gst-launch %d started (%s)", (int)pid, line);
    return 0;
}

static void gst_stop(void)
{
    int i, st = 0;
    if (g_gst_in >= 0) {
        close(g_gst_in);
        g_gst_in = -1;
    }
    if (g_gst <= 0)
        return;
    for (i = 0; i < 60; ++i) {   /* 3 s */
        if (waitpid(g_gst, &st, WNOHANG) == g_gst) {
            g_gst = -1;
            return;
        }
        usleep(50000);
    }
    kill(g_gst, SIGTERM);
    for (i = 0; i < 20; ++i) {
        if (waitpid(g_gst, &st, WNOHANG) == g_gst) {
            g_gst = -1;
            say("display: gst-launch ended after SIGTERM");
            return;
        }
        usleep(50000);
    }
    kill(g_gst, SIGKILL);
    waitpid(g_gst, &st, 0);
    g_gst = -1;
    say("display: gst-launch had to be killed");
}

/* ---- the screen's size, read only ---- */

int en1_parse_screen_size(const char* text, unsigned* w, unsigned* h)
{
    unsigned a = 0, b = 0;
    const char* x;
    if (!text || !*text)
        return -1;
    if (strchr(text, ',')) {
        if (sscanf(text, "%u,%u", &a, &b) != 2)
            return -1;
    } else {
        x = strchr(text, ':');
        if (!x || sscanf(x + 1, "%ux%u", &a, &b) != 2)
            return -1;
    }
    if (a < 320 || a > 1920 || b < 240 || b > 1080)
        return -1;
    *w = a;
    *h = b;
    return 0;
}

/* /sys/class/graphics/fb0/virtual_size is "1280,480"; modes is e.g. "U:1280x480p-0". 0: read; -1: not usable */
int display_screen_size(unsigned* w, unsigned* h)
{
    static const char* const names[] = {"virtual_size", "modes"};
    const char* base = getenv("EN1_FB0");
    unsigned k;
    for (k = 0; k < sizeof(names) / sizeof(names[0]); ++k) {
        char path[256], buf[128];
        unsigned a = 0, b = 0;
        int n;
        snprintf(path, sizeof(path), "%s/%s", base && *base ? base : "/sys/class/graphics/fb0", names[k]);
        n = file_read(path, buf, sizeof(buf) - 1);
        if (n <= 0)
            continue;
        buf[n] = 0;
        if (!en1_parse_screen_size(buf, &a, &b)) {
            *w = a;
            *h = b;
            say("display: screen size %ux%u from %s", a, b, path);
            return 0;
        }
    }
    say("display: screen size not read from /sys/class/graphics/fb0 (use --width/--height)");
    return -1;
}

/* ---- one access unit (Annex B); params (SPS/PPS) go before a key frame ---- */

int display_open(unsigned w, unsigned h)
{
    g_gst_w = w;
    g_gst_h = h;
    g_gst_fps = g_opt.fps > 0 ? (unsigned)g_opt.fps : 30;
    if (g_gst > 0 || g_gst_in >= 0)
        return 0;
    return spawn_gst();
}

void display_au(const unsigned char* params, unsigned pn, const unsigned char* au, unsigned an, int key)
{
    if (g_gst_in < 0)
        return;
    if ((key && pn && write_all(g_gst_in, params, pn)) || write_all(g_gst_in, au, an)) {
        if (!g_epipe_said++)
            say("display: gst-launch does not take pictures any more (%s): no picture", strerror(errno));
        close(g_gst_in);
        g_gst_in = -1;
    }
}

void display_close(void)
{
    gst_stop();
}

/* ---- --show FILE: a recorded Annex B stream, without the iPhone ---- */

static unsigned next_start(const unsigned char* d, unsigned n, unsigned i, unsigned* sc)
{
    for (; i + 3 < n; ++i)
        if (d[i] == 0 && d[i + 1] == 0) {
            if (d[i + 2] == 1) {
                *sc = 3;
                return i;
            }
            if (d[i + 2] == 0 && d[i + 3] == 1) {
                *sc = 4;
                return i;
            }
        }
    *sc = 0;
    return n;
}

int display_file(const char* path, unsigned w, unsigned h, int seconds)
{
    FILE* f = fopen(path, "rb");
    unsigned char* d;
    long size;
    unsigned n, i, sc, start, aus = 0, keys = 0, loops = 0;
    long long t0, next;
    if (!f) {
        say("display: %s: %s", path, strerror(errno));
        return -1;
    }
    fseek(f, 0, SEEK_END);
    size = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (size <= 0 || size > 64L * 1024 * 1024 || !(d = (unsigned char*)malloc((size_t)size))) {
        fclose(f);
        say("display: %s: size %ld not usable", path, size);
        return -1;
    }
    n = (unsigned)fread(d, 1, (size_t)size, f);
    fclose(f);
    if (display_open(w, h)) {
        free(d);
        return -1;
    }
    say("display: showing %s (%u bytes) for %d s", path, n, seconds);
    t0 = ms_now();
    next = t0;
    while (!g_stop && ms_now() - t0 < seconds * 1000LL) {
        start = next_start(d, n, 0, &sc);
        while (start < n && !g_stop && ms_now() - t0 < seconds * 1000LL) {
            unsigned end = start, key = 0;
            i = start;
            for (;;) {
                unsigned nal = i + sc;
                unsigned s2;
                unsigned j = next_start(d, n, nal, &s2);
                const unsigned type = nal < n ? d[nal] & 0x1f : 0;
                if (type == 5)
                    key = 1;
                end = j;
                if (j >= n)
                    break;
                if ((d[j + s2] & 0x1f) == 9)
                    break;
                i = j;
                sc = s2;
            }
            while (ms_now() < next)
                sleep_ms(2);
            next += 33;
            display_au(0, 0, d + start, end - start, (int)key);
            ++aus;
            keys += key;
            start = end;
            next_start(d, n, start, &sc);
        }
        ++loops;
    }
    say("display: %u pictures (%u key) shown in %u pass(es) of the file", aus, keys, loops);
    free(d);
    display_close();
    return 0;
}

/* ---- the picture through a process of its own (--display in a session) ----
 * The session starts this program again with --show-pipe: a clean process that opens the screen and shows each
 * access unit it reads from its standard input. A dead helper only means no picture: the session goes on. */

static int g_pipe = -1;
static pid_t g_child = -1;

static int read_all(int fd, unsigned char* p, size_t n)
{
    while (n) {
        struct pollfd pf;
        ssize_t r;
        pf.fd = fd;
        pf.events = POLLIN;
        pf.revents = 0;
        if (g_stop)
            return -1;
        if (poll(&pf, 1, 200) <= 0)
            continue;
        r = read(fd, p, n);
        if (r < 0 && errno == EINTR)
            continue;
        if (r <= 0)
            return -1;
        p += r;
        n -= (size_t)r;
    }
    return 0;
}

int display_child_open(unsigned w, unsigned h)
{
    int fds[2];
    char ws[16], hs[16], ls[16], exe[512];
    ssize_t en;
    if (g_pipe >= 0)
        return 0;
    en = readlink("/proc/self/exe", exe, sizeof(exe) - 1);
    if (en <= 0)
        return -1;
    exe[en] = 0;
    if (pipe(fds))
        return -1;
    snprintf(ws, sizeof(ws), "%u", w);
    snprintf(hs, sizeof(hs), "%u", h);
    snprintf(ls, sizeof(ls), "%d", g_opt.margin_x > 0 ? g_opt.margin_x : 0);
    g_child = fork();
    if (g_child < 0) {
        close(fds[0]);
        close(fds[1]);
        return -1;
    }
    if (g_child == 0) {
        sigset_t none;
        int fd;
        dup2(fds[0], 0);
        for (fd = 3; fd < 1024; ++fd)
            close(fd);
        sigemptyset(&none);
        sigprocmask(SIG_SETMASK, &none, 0);
        signal(SIGPIPE, SIG_DFL);
        signal(SIGTERM, SIG_DFL);
        signal(SIGINT, SIG_DFL);
        execl(exe, "en1_carplay", "--show-pipe", "--width", ws, "--height", hs, "--left", ls, (char*)0);
        _exit(127);
    }
    close(fds[0]);
    g_pipe = fds[1];
    fcntl(g_pipe, F_SETFD, FD_CLOEXEC);
    say("display: helper process %d started for the picture", (int)g_child);
    return 0;
}

void display_child_au(const unsigned char* params, unsigned pn, const unsigned char* au, unsigned an, int key)
{
    unsigned char head[16];
    if (g_pipe < 0)
        return;
    memcpy(head, "CPAU", 4);
    put32le_(head + 4, pn);
    put32le_(head + 8, an);
    put32le_(head + 12, (uint32_t)(key != 0));
    if (write_all(g_pipe, head, sizeof(head)) || (pn && write_all(g_pipe, params, pn)) || write_all(g_pipe, au, an)) {
        say("display: the helper process does not take pictures any more (%s): no picture", strerror(errno));
        close(g_pipe);
        g_pipe = -1;
    }
}

void display_child_close(void)
{
    int i, st = 0;
    if (g_pipe >= 0) {
        close(g_pipe);
        g_pipe = -1;
    }
    if (g_child <= 0)
        return;
    for (i = 0; i < 100; ++i) {   /* 5 s */
        if (waitpid(g_child, &st, WNOHANG) == g_child) {
            g_child = -1;
            return;
        }
        usleep(50000);
    }
    kill(g_child, SIGTERM);
    waitpid(g_child, &st, 0);
    say("display: the helper process had to be stopped");
    g_child = -1;
}

int display_pipe(unsigned w, unsigned h)
{
    static unsigned char params[4096];
    unsigned char head[16];
    unsigned char* au = 0;
    unsigned cap = 0;
    unsigned long long n = 0;
    signal(SIGPIPE, SIG_IGN);
    if (display_open(w, h))
        return -1;
    while (!g_stop) {
        uint32_t pn, an;
        if (read_all(0, head, sizeof(head)) || memcmp(head, "CPAU", 4))
            break;
        pn = get32le_(head + 4);
        an = get32le_(head + 8);
        if (pn > sizeof(params) || an > (8u << 20))
            break;
        if (an > cap) {
            unsigned char* b = (unsigned char*)realloc(au, an);
            if (!b)
                break;
            au = b;
            cap = an;
        }
        if ((pn && read_all(0, params, pn)) || read_all(0, au, an))
            break;
        display_au(params, pn, au, an, (int)get32le_(head + 12));
        ++n;
    }
    free(au);
    say("display: helper: %llu pictures read, stream ended", n);
    display_close();
    return 0;
}
