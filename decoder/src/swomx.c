/*
 * swomx - minimal legacy OpenMAX IL core/component "OMX.Nvidia.h264.decode"
 * for the 26er EntryNav CarPlay daemon.  Decoding is delegated to the static
 * ARMv7 soft-float helper h264sb through pipes; frames are I420 (0x13).
 *
 * The daemon dlopen()s this file instead of the stock libnvomx.so.  No stock
 * file is modified.  Build: see build_swomx.sh.
 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>
#include <signal.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#include "bridgeproto.h"

#define E_NONE          0
#define E_BADPARAM      0x80001005
#define E_INSUFFICIENT  0x80001000
#define E_NOTIMPL       0x80001006
#define E_UNSUPPORTED   0x80001001
#define E_NOTFOUND      0x80001003

#define OMX_StateInvalid 0
#define OMX_StateLoaded  1
#define OMX_StateIdle    2
#define OMX_StateExecuting 3

#define CMD_STATE_SET 0
#define CMD_FLUSH 1
#define CMD_PORT_DISABLE 2
#define CMD_PORT_ENABLE 3

#define BUF_STATE_CLIENT 0
#define BUF_STATE_QUEUED 1
#define BUF_STATE_WORKER 2

#define VIDX_H264DISABLEDPB  0x7f000001u
#define VIDX_VDECFULLFRAMEDATA 0x7f000002u

typedef struct {
    uint32_t nSize;
    uint32_t nVersion;
    uint8_t *pBuffer;
    uint32_t nAllocLen;
    uint32_t nFilledLen;
    uint32_t nOffset;
    void *pAppPrivate;
    void *pPlatformPrivate;
    void *pInputPortPrivate;
    void *pOutputPortPrivate;
    void *hMarkTargetComponent;
    void *pMarkData;
    uint32_t nTickCount;
    uint32_t _pad0;
    uint64_t nTimeStamp;
    uint32_t nFlags;
    uint32_t nOutputPortIndex;
    uint32_t nInputPortIndex;
    uint32_t _reserved;
} BufHdr;

#if defined(__arm__)
_Static_assert(sizeof(BufHdr) == 0x50, "BufHdr size");
#endif

typedef struct {
    int (*EventHandler)(void *h, void *app, int event, uint32_t data1, uint32_t data2);
    int (*EmptyBufferDone)(void *h, void *app, BufHdr *buf);
    int (*FillBufferDone)(void *h, void *app, BufHdr *buf);
} Callbacks;

typedef struct Node Node;
struct Node {
    BufHdr *hdr;
    Node *next;
};

typedef struct BufRec BufRec;
struct BufRec {
    BufHdr *hdr;
    uint32_t port;
    int state;
    int owned;
    uint32_t gen;
    BufRec *next;
};

typedef struct {
    uint32_t nSize;
    uint32_t nVersion;
    void *pComponentPrivate;
    void *pApplicationPrivate;
    int (*GetComponentVersion)(void *h, char *name, void *version, void *uuid);
    int (*SendCommand)(void *h, uint32_t cmd, uint32_t param1, void *data);
    int (*GetParameter)(void *h, uint32_t index, void *param);
    int (*SetParameter)(void *h, uint32_t index, void *param);
    int (*GetConfig)(void *h, uint32_t index, void *param);
    int (*SetConfig)(void *h, uint32_t index, void *param);
    int (*GetExtensionIndex)(void *h, const char *name, uint32_t *index);
    int (*GetState)(void *h, uint32_t *state);
    int (*ComponentTunnelRequest)(void *h, uint32_t port, void *tunnel);
    int (*UseBuffer)(void *h, BufHdr **pp, uint32_t port, void *app,
                     uint32_t size, uint8_t *buffer);
    int (*AllocateBuffer)(void *h, BufHdr **pp, uint32_t port, void *app,
                          uint32_t size);
    int (*FreeBuffer)(void *h, uint32_t port, BufHdr *buf);
    int (*EmptyThisBuffer)(void *h, BufHdr *buf);
    int (*FillThisBuffer)(void *h, BufHdr *buf);
    int (*SetCallbacks)(void *h, Callbacks *cbs, void *app);
    void *UseEGLImage;
    void *ComponentRoleEnum;
} Methods;

typedef struct Shim Shim;
struct Shim {
    Methods m;
    Callbacks cbs;
    void *app_data;
    int have_cbs;
    pthread_mutex_t lock;
    pthread_cond_t cv;
    uint32_t state;
    uint8_t portdef[2][96];
    uint32_t width;
    uint32_t height;
    int port_enabled[2];
    Node *in_head, *in_tail;
    Node *out_head, *out_tail;
    BufRec *bufs;
    pid_t helper_pid;
    int helper_in;
    int helper_out;
    pthread_t feeder_tid;
    pthread_t reader_tid;
    int threads_started;
    int stop;
    uint64_t frames_out;
    int trace;
    uint64_t in_buffers;
    uint64_t in_bytes;
    double last_fps_t;
    pthread_mutex_t write_lock;
    uint32_t generation;
    uint32_t in_seq;
    int flushing;
    int in_worker;
    int out_worker;
    int helper_error;
};

static int start_worker(Shim *s);

static double mono_sec(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1000000000.0;
}

static void shim_log(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    fputs("swomx: ", stderr);
    vfprintf(stderr, fmt, ap);
    fputc('\n', stderr);
    va_end(ap);
}

static uint32_t rd32(const void *p, unsigned off)
{
    uint32_t v;
    memcpy(&v, (const uint8_t *)p + off, sizeof(v));
    return v;
}

static void wr32(void *p, unsigned off, uint32_t v)
{
    memcpy((uint8_t *)p + off, &v, sizeof(v));
}

static uint32_t get_width(const Shim *s) { return s->width; }
static uint32_t get_height(const Shim *s) { return s->height; }

static void init_portdef(Shim *s, int port)
{
    uint8_t *d = s->portdef[port];
    uint32_t actual, min, size;
    memset(d, 0, 96);
    if (port == 0) {
        actual = 10;
        min = 10;
        size = 1566720u;
    } else {
        actual = 4;
        min = 4;
        size = 4194304u;
    }
    wr32(d, 0x00, 96);
    wr32(d, 0x04, 0x00000101u);
    wr32(d, 0x08, (uint32_t)port);
    wr32(d, 0x0c, (uint32_t)port);
    wr32(d, 0x10, actual);
    wr32(d, 0x14, min);
    wr32(d, 0x18, size);
    wr32(d, 0x1c, 1);                 /* bEnabled */
    wr32(d, 0x20, 0);                 /* bPopulated */
    wr32(d, 0x24, 1);                 /* eDomain = Video */
    wr32(d, 0x28, (uint32_t)(uintptr_t)"video/avc");
    wr32(d, 0x2c, 0);
    wr32(d, 0x30, get_width(s));
    wr32(d, 0x34, get_height(s));
    wr32(d, 0x38, get_width(s));      /* nStride */
    wr32(d, 0x3c, get_height(s));     /* nSliceHeight */
    wr32(d, 0x40, 0);                 /* nBitrate */
    wr32(d, 0x44, 30u << 16);         /* xFramerate Q16 */
    wr32(d, 0x48, 0);
    wr32(d, 0x4c, 0);
    wr32(d, 0x50, 0x13);              /* eColorFormat = I420 */
}

static void ensure_dims_in_portdefs(Shim *s)
{
    int p;
    for (p = 0; p < 2; p++) {
        wr32(s->portdef[p], 0x30, s->width);
        wr32(s->portdef[p], 0x34, s->height);
        wr32(s->portdef[p], 0x38, s->width);
        wr32(s->portdef[p], 0x3c, s->height);
        wr32(s->portdef[p], 0x50, 0x13);
    }
}

static Shim *handle_to_shim(void *h)
{
    return (Shim *)h;
}

static int read_full(int fd, uint8_t *p, size_t n)
{
    while (n > 0) {
        ssize_t r = read(fd, p, n);
        if (r < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        if (r == 0) return -1;
        p += (size_t)r;
        n -= (size_t)r;
    }
    return 0;
}

static int write_full(int fd, const uint8_t *p, size_t n)
{
    while (n > 0) {
        ssize_t w = write(fd, p, n);
        if (w < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        if (w == 0) return -1;
        p += (size_t)w;
        n -= (size_t)w;
    }
    return 0;
}

static void drain_sigpipe(void)
{
#if defined(__APPLE__)
    sigset_t pending;
    int sig;
    if (sigpending(&pending) == 0 && sigismember(&pending, SIGPIPE) == 1)
        sigwait(&pending, &sig);
#else
    sigset_t set;
    struct timespec ts = {0, 0};
    sigemptyset(&set);
    sigaddset(&set, SIGPIPE);
    while (sigtimedwait(&set, NULL, &ts) == SIGPIPE) { }
#endif
}

static void enqueue_locked(Node **head, Node **tail, BufHdr *hdr)
{
    Node *n = malloc(sizeof(*n));
    if (!n) {
        shim_log("out of memory for queue node");
        return;
    }
    n->hdr = hdr;
    n->next = NULL;
    if (*tail) (*tail)->next = n;
    else *head = n;
    *tail = n;
}

static BufHdr *dequeue_locked(Node **head, Node **tail)
{
    Node *n = *head;
    BufHdr *h;
    if (!n) return NULL;
    *head = n->next;
    if (!*head) *tail = NULL;
    h = n->hdr;
    free(n);
    return h;
}

static void free_queue_nodes(Node **head, Node **tail)
{
    Node *n = *head;
    while (n) {
        Node *next = n->next;
        free(n);
        n = next;
    }
    *head = *tail = NULL;
}

static BufRec *find_rec_locked(Shim *s, BufHdr *hdr)
{
    BufRec *r;
    for (r = s->bufs; r; r = r->next) {
        if (r->hdr == hdr)
            return r;
    }
    return NULL;
}

static void *feeder_main(void *arg)
{
    Shim *s = (Shim *)arg;
    sigset_t set;
    sigemptyset(&set);
    sigaddset(&set, SIGPIPE);
    pthread_sigmask(SIG_BLOCK, &set, NULL);

    for (;;) {
        BufHdr *h;
        BufRec *rec;
        uint32_t gen;
        uint32_t seq;
        int helper_error;
        int failed = 0;

        pthread_mutex_lock(&s->lock);
        while (!s->stop && (s->flushing || !s->in_head))
            pthread_cond_wait(&s->cv, &s->lock);
        if (s->stop) {
            pthread_mutex_unlock(&s->lock);
            break;
        }
        h = dequeue_locked(&s->in_head, &s->in_tail);
        rec = find_rec_locked(s, h);
        if (rec)
            rec->state = BUF_STATE_WORKER;
        gen = rec ? rec->gen : s->generation;
        seq = ++s->in_seq;
        helper_error = s->helper_error;
        s->in_worker++;
        pthread_mutex_unlock(&s->lock);
        if (!h) {
            pthread_mutex_lock(&s->lock);
            s->in_worker--;
            pthread_cond_broadcast(&s->cv);
            pthread_mutex_unlock(&s->lock);
            continue;
        }

        if (!helper_error && h->pBuffer && h->nFilledLen) {
            BridgeInHdr ih;
            const uint8_t *p = h->pBuffer + h->nOffset;
            ih.magic = BRIDGE_IN_MAGIC;
            ih.type = BRIDGE_IN_AU;
            ih.gen = gen;
            ih.flags = h->nFlags;
            ih.len = h->nFilledLen;
            ih.seq = seq;
            pthread_mutex_lock(&s->write_lock);
            if (write_full(s->helper_in, (const uint8_t *)&ih, sizeof(ih)) < 0)
                failed = 1;
            if (!failed && write_full(s->helper_in, p, h->nFilledLen) < 0)
                failed = 1;
            pthread_mutex_unlock(&s->write_lock);
            if (failed) {
                int e = errno;
                int stopping;
                if (e == EPIPE) drain_sigpipe();
                pthread_mutex_lock(&s->lock);
                s->helper_error = 1;
                stopping = s->stop;
                pthread_mutex_unlock(&s->lock);
                if (!stopping)
                    shim_log("helper stdin write failed: %s", strerror(e));
            } else {
                pthread_mutex_lock(&s->lock);
                s->in_buffers++;
                s->in_bytes += h->nFilledLen;
                pthread_mutex_unlock(&s->lock);
                if (s->trace)
                    shim_log("TRACE WRITE t=%.3f hdr=%p gen=%u seq=%u len=%u flags=0x%x",
                             mono_sec(), (void *)h, (unsigned)gen, (unsigned)seq,
                             (unsigned)h->nFilledLen, (unsigned)h->nFlags);
            }
        }
        pthread_mutex_lock(&s->lock);
        if (rec)
            rec->state = BUF_STATE_CLIENT;
        pthread_mutex_unlock(&s->lock);
        if (s->have_cbs && s->cbs.EmptyBufferDone)
            s->cbs.EmptyBufferDone((void *)s, s->app_data, h);
        pthread_mutex_lock(&s->lock);
        s->in_worker--;
        pthread_cond_broadcast(&s->cv);
        pthread_mutex_unlock(&s->lock);
    }
    return NULL;
}

static int read_discard(int fd, uint32_t n)
{
    uint8_t buf[8192];
    while (n) {
        size_t want = n < sizeof(buf) ? n : sizeof(buf);
        if (read_full(fd, buf, want) < 0)
            return -1;
        n -= (uint32_t)want;
    }
    return 0;
}

static void *reader_main(void *arg)
{
    Shim *s = (Shim *)arg;
    size_t frame_bytes = (size_t)s->width * (size_t)s->height * 3u / 2u;
    for (;;) {
        BridgeOutHdr oh;
        BufHdr *h = NULL;
        BufRec *rec = NULL;
        int take = 0;
        int deliver = 0;
        int stopping;

        if (read_full(s->helper_out, (uint8_t *)&oh, sizeof(oh)) < 0) {
            if (!s->stop) {
                shim_log("helper output header EOF/error: %s", strerror(errno));
                pthread_mutex_lock(&s->lock);
                s->helper_error = 1;
                pthread_mutex_unlock(&s->lock);
            }
            break;
        }
        if (oh.magic != BRIDGE_OUT_MAGIC || oh.size == 0 || oh.size > 64u * 1024u * 1024u) {
            shim_log("bad helper output header magic=0x%x size=%u",
                     (unsigned)oh.magic, (unsigned)oh.size);
            pthread_mutex_lock(&s->lock);
            s->helper_error = 1;
            pthread_mutex_unlock(&s->lock);
            break;
        }
        pthread_mutex_lock(&s->lock);
        if (oh.gen == s->generation && oh.size == frame_bytes &&
            !s->flushing && !s->stop) {
            while (!s->stop && !s->flushing && oh.gen == s->generation &&
                   !s->out_head)
                pthread_cond_wait(&s->cv, &s->lock);
            if (!s->stop && !s->flushing && oh.gen == s->generation) {
                h = dequeue_locked(&s->out_head, &s->out_tail);
                if (h) {
                    rec = find_rec_locked(s, h);
                    if (rec)
                        rec->state = BUF_STATE_WORKER;
                    s->out_worker++;
                    take = 1;
                }
            }
        }
        pthread_mutex_unlock(&s->lock);
        if (!take) {
            if (s->trace)
                shim_log("TRACE DROP t=%.3f gen=%u current=%u size=%u",
                         mono_sec(), (unsigned)oh.gen, (unsigned)s->generation,
                         (unsigned)oh.size);
            if (read_discard(s->helper_out, oh.size) < 0) {
                if (!s->stop) {
                    shim_log("helper output payload EOF/error: %s", strerror(errno));
                    pthread_mutex_lock(&s->lock);
                    s->helper_error = 1;
                    pthread_mutex_unlock(&s->lock);
                }
                break;
            }
            continue;
        }
        if (read_full(s->helper_out, h->pBuffer, oh.size) < 0) {
            int e = errno;
            pthread_mutex_lock(&s->lock);
            s->helper_error = 1;
            stopping = s->stop;
            if (!stopping)
                shim_log("helper output payload read failed: %s", strerror(e));
            if (rec)
                rec->state = BUF_STATE_CLIENT;
            h->nFilledLen = 0;
            h->nOffset = 0;
            h->nFlags = 0;
            pthread_mutex_unlock(&s->lock);
            if (!stopping && s->have_cbs && s->cbs.FillBufferDone)
                s->cbs.FillBufferDone((void *)s, s->app_data, h);
            pthread_mutex_lock(&s->lock);
            s->out_worker--;
            pthread_cond_broadcast(&s->cv);
            pthread_mutex_unlock(&s->lock);
            break;
        }
        pthread_mutex_lock(&s->lock);
        deliver = (oh.gen == s->generation && !s->flushing && !s->stop);
        stopping = s->stop;
        if (rec)
            rec->state = BUF_STATE_CLIENT;
        h->nOffset = 0;
        h->nFlags = 0;
        h->nTimeStamp = 0;
        if (deliver) {
            h->nFilledLen = (uint32_t)frame_bytes;
            s->frames_out++;
        } else {
            h->nFilledLen = 0;
        }
        uint64_t fnum = s->frames_out;
        pthread_mutex_unlock(&s->lock);
        if (deliver) {
            if (s->trace) {
                uint64_t ib;
                uint64_t ibytes;
                double now = mono_sec();
                shim_log("TRACE OUT t=%.3f frame=%llu gen=%u hdr=%p",
                         now, (unsigned long long)fnum, (unsigned)oh.gen, (void *)h);
                if (fnum % 30 == 0) {
                    pthread_mutex_lock(&s->lock);
                    ib = s->in_buffers;
                    ibytes = s->in_bytes;
                    pthread_mutex_unlock(&s->lock);
                    shim_log("TRACE FPS t=%.3f frames=%llu fps=%.1f in_bufs=%llu in_bytes=%llu",
                             now, (unsigned long long)fnum,
                             (s->last_fps_t > 0.0 && now > s->last_fps_t) ?
                             30.0 / (now - s->last_fps_t) : 0.0,
                             (unsigned long long)ib, (unsigned long long)ibytes);
                    s->last_fps_t = now;
                }
            }
            if (fnum % 300 == 0)
                shim_log("frames %llu", (unsigned long long)fnum);
        } else if (s->trace) {
            shim_log("TRACE CANCEL t=%.3f gen=%u current=%u hdr=%p",
                     mono_sec(), (unsigned)oh.gen, (unsigned)s->generation, (void *)h);
        }
        if (!stopping && s->have_cbs && s->cbs.FillBufferDone)
            s->cbs.FillBufferDone((void *)s, s->app_data, h);
        pthread_mutex_lock(&s->lock);
        s->out_worker--;
        pthread_cond_broadcast(&s->cv);
        pthread_mutex_unlock(&s->lock);
    }
    return NULL;
}

static int spawn_helper(Shim *s)
{
    const char *path = getenv("CARPLAY_SWDEC_HELPER");
    const char *logpath = getenv("CARPLAY_SWDEC_HELPER_LOG");
    const char *threads = getenv("CARPLAY_SWDEC_THREADS");
    int inpipe[2], outpipe[2];
    pid_t pid;
    char ws[16], hs[16];

    if (!path || !*path) path = "/tmp/carplay130-sw/h264sb";
    if (!logpath || !*logpath) logpath = "/tmp/carplay130-sw/helper.log";
    if (!threads || !*threads) threads = "2";
    if (access(path, X_OK) != 0) {
        shim_log("helper %s not executable: %s", path, strerror(errno));
        return -1;
    }
    mkdir("/tmp/carplay130-sw", 0700);
    snprintf(ws, sizeof(ws), "%u", s->width);
    snprintf(hs, sizeof(hs), "%u", s->height);
    if (pipe(inpipe) < 0 || pipe(outpipe) < 0) {
        shim_log("pipe failed: %s", strerror(errno));
        return -1;
    }
    pid = fork();
    if (pid < 0) {
        shim_log("fork failed: %s", strerror(errno));
        close(inpipe[0]); close(inpipe[1]);
        close(outpipe[0]); close(outpipe[1]);
        return -1;
    }
    if (pid == 0) {
        int lf;
        dup2(inpipe[0], 0);
        dup2(outpipe[1], 1);
        lf = open(logpath, O_WRONLY | O_CREAT | O_APPEND, 0600);
        if (lf >= 0) {
            dup2(lf, 2);
            if (lf > 2) close(lf);
        }
        close(inpipe[0]); close(inpipe[1]); close(outpipe[0]); close(outpipe[1]);
        {
            char *args[5];
            args[0] = (char *)path;
            args[1] = ws;
            args[2] = hs;
            args[3] = (char *)threads;
            args[4] = NULL;
            execv(path, args);
        }
        _exit(127);
    }
    close(inpipe[0]);
    close(outpipe[1]);
    s->helper_pid = pid;
    s->helper_in = inpipe[1];
    s->helper_out = outpipe[0];
    shim_log("helper started pid=%d %sx%s threads=%s", (int)pid, ws, hs, threads);
    return 0;
}

static void shutdown_worker(Shim *s, Node **left_in, Node **left_out)
{
    int i;
    pthread_mutex_lock(&s->lock);
    s->stop = 1;
    pthread_cond_broadcast(&s->cv);
    pthread_mutex_unlock(&s->lock);
    if (s->helper_pid > 0) {
        kill(s->helper_pid, SIGTERM);
    }
    if (s->threads_started) {
        if (s->feeder_tid) pthread_join(s->feeder_tid, NULL);
        if (s->reader_tid) pthread_join(s->reader_tid, NULL);
    }
    s->feeder_tid = 0;
    s->reader_tid = 0;
    s->threads_started = 0;
    if (s->helper_pid > 0) {
        for (i = 0; i < 100; i++) {
            int st;
            pid_t r = waitpid(s->helper_pid, &st, WNOHANG);
            if (r == s->helper_pid) break;
            if (r < 0) break;
            usleep(5000);
        }
        if (i == 100) {
            kill(s->helper_pid, SIGKILL);
            waitpid(s->helper_pid, NULL, 0);
        }
        s->helper_pid = -1;
    }
    if (s->helper_in >= 0) close(s->helper_in);
    if (s->helper_out >= 0) close(s->helper_out);
    s->helper_in = -1;
    s->helper_out = -1;
    pthread_mutex_lock(&s->lock);
    if (left_in) {
        *left_in = s->in_head;
        s->in_head = s->in_tail = NULL;
    } else {
        Node *n;
        for (n = s->in_head; n; n = n->next) {
            BufRec *r = find_rec_locked(s, n->hdr);
            if (r) r->state = BUF_STATE_CLIENT;
        }
        free_queue_nodes(&s->in_head, &s->in_tail);
    }
    if (left_out) {
        *left_out = s->out_head;
        s->out_head = s->out_tail = NULL;
    } else {
        Node *n;
        for (n = s->out_head; n; n = n->next) {
            BufRec *r = find_rec_locked(s, n->hdr);
            if (r) r->state = BUF_STATE_CLIENT;
        }
        free_queue_nodes(&s->out_head, &s->out_tail);
    }
    s->in_worker = 0;
    s->out_worker = 0;
    s->flushing = 0;
    pthread_mutex_unlock(&s->lock);
}

static void stop_worker(Shim *s)
{
    shutdown_worker(s, NULL, NULL);
    shim_log("worker stopped, frames=%llu", (unsigned long long)s->frames_out);
}

static int send_flush_marker(Shim *s, uint32_t gen)
{
    BridgeInHdr ih;
    int rc = 0;
    int write_failed = 0;
    int write_errno = 0;
    sigset_t set, oldmask;
    if (s->helper_in < 0 || s->helper_error)
        return -1;
    ih.magic = BRIDGE_IN_MAGIC;
    ih.type = BRIDGE_IN_FLUSH;
    ih.gen = gen;
    ih.flags = 0;
    ih.len = 0;
    ih.seq = 0;
    sigemptyset(&set);
    sigaddset(&set, SIGPIPE);
    if (pthread_sigmask(SIG_BLOCK, &set, &oldmask) != 0) {
        shim_log("flush marker: cannot block SIGPIPE");
        return -1;
    }
    pthread_mutex_lock(&s->write_lock);
    if (write_full(s->helper_in, (const uint8_t *)&ih, sizeof(ih)) < 0) {
        write_failed = 1;
        write_errno = errno;
        if (write_errno == EPIPE)
            drain_sigpipe();
    }
    pthread_mutex_unlock(&s->write_lock);
    pthread_sigmask(SIG_SETMASK, &oldmask, NULL);
    if (write_failed) {
        shim_log("flush marker write failed: %s", strerror(write_errno));
        pthread_mutex_lock(&s->lock);
        s->helper_error = 1;
        pthread_mutex_unlock(&s->lock);
        rc = -1;
    }
    return rc;
}

static void deadline_in(struct timespec *ts, long seconds)
{
    clock_gettime(CLOCK_REALTIME, ts);
    ts->tv_sec += seconds;
}

static int flush_worker(Shim *s)
{
    Node *in_left = NULL, *out_left = NULL, *n;
    Node *in_left_tail = NULL, *keep_in_head = NULL, *keep_in_tail = NULL;
    uint32_t gen;
    int returned_in = 0, returned_out = 0, kept_in = 0;
    int timed_out = 0;
    int rc;

    pthread_mutex_lock(&s->lock);
    gen = ++s->generation;
    s->flushing = 1;
    pthread_cond_broadcast(&s->cv);
    {
        struct timespec deadline;
        deadline_in(&deadline, 5);
        while (!s->stop && (s->in_worker > 0 || s->out_worker > 0)) {
            if (pthread_cond_timedwait(&s->cv, &s->lock, &deadline) == ETIMEDOUT) {
                timed_out = 1;
                break;
            }
        }
    }
    /*
     * Only inputs submitted before generation++ belong to this flush.
     * Inputs can be enqueued while we wait for worker-owned buffers (the
     * feeder is paused by s->flushing); those carry the new generation and
     * must stay queued for the next helper stream, especially an SPS/PPS+IDR.
     */
    while (s->in_head) {
        Node *cur = s->in_head;
        BufRec *r;
        s->in_head = cur->next;
        cur->next = NULL;
        r = find_rec_locked(s, cur->hdr);
        if (r && r->gen >= gen) {
            if (keep_in_tail) keep_in_tail->next = cur;
            else keep_in_head = cur;
            keep_in_tail = cur;
            kept_in++;
        } else {
            if (r) r->state = BUF_STATE_CLIENT;
            if (in_left_tail) in_left_tail->next = cur;
            else in_left = cur;
            in_left_tail = cur;
        }
    }
    s->in_head = keep_in_head;
    s->in_tail = keep_in_tail;
    out_left = s->out_head;
    s->out_head = s->out_tail = NULL;
    for (n = out_left; n; n = n->next) {
        BufRec *r = find_rec_locked(s, n->hdr);
        if (r) r->state = BUF_STATE_CLIENT;
    }
    pthread_mutex_unlock(&s->lock);

    rc = send_flush_marker(s, gen);
    while ((n = in_left) != NULL) {
        in_left = n->next;
        n->hdr->nOffset = 0;
        n->hdr->nFilledLen = 0;
        if (s->have_cbs && s->cbs.EmptyBufferDone)
            s->cbs.EmptyBufferDone((void *)s, s->app_data, n->hdr);
        free(n);
        returned_in++;
    }
    while ((n = out_left) != NULL) {
        out_left = n->next;
        n->hdr->nOffset = 0;
        n->hdr->nFilledLen = 0;
        n->hdr->nFlags = 0;
        if (s->have_cbs && s->cbs.FillBufferDone)
            s->cbs.FillBufferDone((void *)s, s->app_data, n->hdr);
        free(n);
        returned_out++;
    }
    pthread_mutex_lock(&s->lock);
    s->flushing = 0;
    pthread_cond_broadcast(&s->cv);
    pthread_mutex_unlock(&s->lock);
    shim_log("flush: kept helper, gen=%u marker_rc=%d returned in=%d out=%d kept_in=%d timed_out=%d",
             (unsigned)gen, rc, returned_in, returned_out, kept_in, timed_out);
    return 0;
}

static int start_worker(Shim *s)
{
    pthread_mutex_lock(&s->lock);
    s->stop = 0;
    s->flushing = 0;
    s->in_worker = 0;
    s->out_worker = 0;
    s->helper_error = 0;
    s->in_seq = 0;
    pthread_mutex_unlock(&s->lock);
    s->helper_in = -1;
    s->helper_out = -1;
    s->helper_pid = -1;
    if (spawn_helper(s) < 0) return -1;
    s->threads_started = 1;
    if (pthread_create(&s->feeder_tid, NULL, feeder_main, s) != 0) {
        shim_log("pthread_create feeder failed");
        s->feeder_tid = 0;
        s->threads_started = 0;
        stop_worker(s);
        return -1;
    }
    if (pthread_create(&s->reader_tid, NULL, reader_main, s) != 0) {
        shim_log("pthread_create reader failed");
        s->reader_tid = 0;
        stop_worker(s);
        return -1;
    }
    s->last_fps_t = mono_sec();
    return 0;
}

static void emit_cmd_complete(Shim *s, uint32_t cmd, uint32_t d2)
{
    if (s->have_cbs && s->cbs.EventHandler)
        s->cbs.EventHandler((void *)s, s->app_data, 0, cmd, d2);
}

static int comp_get_version(void *h, char *name, void *version, void *uuid)
{
    (void)h; (void)version; (void)uuid;
    if (name) strncpy(name, "OMX.Nvidia.h264.decode", 127);
    return E_NONE;
}

static int comp_send_command(void *h, uint32_t cmd, uint32_t p1, void *data)
{
    Shim *s = handle_to_shim(h);
    int rc = E_NONE;
    (void)data;
    shim_log("SendCommand cmd=%u p1=%u state=%u", (unsigned)cmd, (unsigned)p1,
             (unsigned)s->state);
    if (cmd == CMD_STATE_SET) {
        uint32_t newstate = p1;
        if (newstate == OMX_StateExecuting && s->state != OMX_StateExecuting) {
            start_worker(s);
        } else if (newstate != OMX_StateExecuting && s->state == OMX_StateExecuting) {
            stop_worker(s);
        }
        s->state = newstate;
        emit_cmd_complete(s, cmd, newstate);
    } else if (cmd == CMD_FLUSH) {
        if (s->state == OMX_StateExecuting)
            flush_worker(s);
        else
            shim_log("flush ignored in state=%u", (unsigned)s->state);
        emit_cmd_complete(s, cmd, p1);
    } else if (cmd == CMD_PORT_DISABLE || cmd == CMD_PORT_ENABLE) {
        emit_cmd_complete(s, cmd, p1);
    } else {
        emit_cmd_complete(s, cmd, p1);
    }
    return rc;
}

static int comp_get_parameter(void *h, uint32_t index, void *param)
{
    Shim *s = handle_to_shim(h);
    uint32_t nsize;
    if (!param) return E_BADPARAM;
    nsize = rd32(param, 0);
    if (index == 0x02000001u) {
        uint32_t port = rd32(param, 8);
        if (port > 1) return E_BADPARAM;
        if (nsize < 96) return E_BADPARAM;
        pthread_mutex_lock(&s->lock);
        memcpy(param, s->portdef[port], 96);
        pthread_mutex_unlock(&s->lock);
        return E_NONE;
    }
    if (index == VIDX_H264DISABLEDPB || index == VIDX_VDECFULLFRAMEDATA) {
        if (nsize >= 12) {
            uint32_t v = 1;
            memcpy((uint8_t *)param + 8, &v, 4);
        }
        return E_NONE;
    }
    return E_UNSUPPORTED;
}

static int comp_set_parameter(void *h, uint32_t index, void *param)
{
    Shim *s = handle_to_shim(h);
    uint32_t nsize;
    if (!param) return E_BADPARAM;
    nsize = rd32(param, 0);
    if (index == 0x02000001u) {
        uint32_t port = rd32(param, 8);
        uint32_t w, hh, sz;
        if (port > 1) return E_BADPARAM;
        if (nsize < 96) return E_BADPARAM;
        pthread_mutex_lock(&s->lock);
        memcpy(s->portdef[port], param, 96);
        w = rd32(param, 0x30);
        hh = rd32(param, 0x34);
        if (w >= 64 && w <= 2048 && hh >= 64 && hh <= 2048) {
            if (w != s->width || hh != s->height) {
                s->width = w;
                s->height = hh;
                shim_log("dimensions set to %ux%u", (unsigned)w, (unsigned)hh);
            }
        }
        /* Keep the ASIC buffers large enough for a full I420 frame. */
        if (port == 1) {
            sz = rd32(s->portdef[1], 0x18);
            if (sz < 4194304u) wr32(s->portdef[1], 0x18, 4194304u);
        } else {
            sz = rd32(s->portdef[0], 0x18);
            if (sz < 1566720u) wr32(s->portdef[0], 0x18, 1566720u);
        }
        ensure_dims_in_portdefs(s);
        wr32(s->portdef[port], 0x1c, 1);
        pthread_mutex_unlock(&s->lock);
        return E_NONE;
    }
    if (index == VIDX_H264DISABLEDPB || index == VIDX_VDECFULLFRAMEDATA)
        return E_NONE;
    /* Accept other SetParameter calls as harmless no-ops for this limited
       decoder; the daemon only uses the port definition and the two vendor
       extension switches. */
    return E_NONE;
}

static int comp_get_extension_index(void *h, const char *name, uint32_t *index)
{
    (void)h;
    if (!name || !index) return E_BADPARAM;
    if (strcmp(name, "OMX.Nvidia.index.param.h264disabledpb") == 0) {
        *index = VIDX_H264DISABLEDPB;
        return E_NONE;
    }
    if (strcmp(name, "OMX.Nvidia.index.param.vdecfullframedata") == 0) {
        *index = VIDX_VDECFULLFRAMEDATA;
        return E_NONE;
    }
    return E_UNSUPPORTED;
}

static int comp_get_state(void *h, uint32_t *state)
{
    Shim *s = handle_to_shim(h);
    if (!state) return E_BADPARAM;
    *state = s->state;
    return E_NONE;
}

static int comp_allocate_buffer(void *h, BufHdr **pp, uint32_t port, void *app,
                                uint32_t size)
{
    Shim *s = handle_to_shim(h);
    BufHdr *hdr;
    uint32_t need;
    if (!pp || port > 1) return E_BADPARAM;
    need = size;
    if (port == 0) {
        if (need < 1566720u) need = 1566720u;
    } else {
        if (need < 4194304u) need = 4194304u;
    }
    hdr = calloc(1, sizeof(*hdr));
    if (!hdr) return E_INSUFFICIENT;
    hdr->pBuffer = calloc(1, need);
    if (!hdr->pBuffer) {
        free(hdr);
        return E_INSUFFICIENT;
    }
    hdr->nSize = 0x50;
    hdr->nVersion = 0x00000101u;
    hdr->nAllocLen = need;
    hdr->nFilledLen = 0;
    hdr->nOffset = 0;
    hdr->pAppPrivate = app;
    hdr->nTimeStamp = 0;
    hdr->nFlags = 0;
    hdr->nOutputPortIndex = (port == 1) ? 1u : 0xffffffffu;
    hdr->nInputPortIndex = (port == 0) ? 0u : 0xffffffffu;
    {
        BufRec *r = malloc(sizeof(*r));
        if (!r) {
            free(hdr->pBuffer);
            free(hdr);
            return E_INSUFFICIENT;
        }
        pthread_mutex_lock(&s->lock);
        r->hdr = hdr;
        r->port = port;
        r->state = BUF_STATE_CLIENT;
        r->owned = 1;
        r->gen = 0;
        r->next = s->bufs;
        s->bufs = r;
        pthread_mutex_unlock(&s->lock);
    }
    *pp = hdr;
    shim_log("AllocateBuffer port=%u size=%u", (unsigned)port, (unsigned)need);
    return E_NONE;
}

static int comp_use_buffer(void *h, BufHdr **pp, uint32_t port, void *app,
                           uint32_t size, uint8_t *buffer)
{
    Shim *s = handle_to_shim(h);
    BufHdr *hdr;
    if (!pp || !buffer || port > 1) return E_BADPARAM;
    hdr = calloc(1, sizeof(*hdr));
    if (!hdr) return E_INSUFFICIENT;
    hdr->nSize = 0x50;
    hdr->nVersion = 0x00000101u;
    hdr->pBuffer = buffer;
    hdr->nAllocLen = size;
    hdr->pAppPrivate = app;
    hdr->nOutputPortIndex = (port == 1) ? 1u : 0xffffffffu;
    hdr->nInputPortIndex = (port == 0) ? 0u : 0xffffffffu;
    {
        BufRec *r = malloc(sizeof(*r));
        if (!r) {
            free(hdr);
            return E_INSUFFICIENT;
        }
        pthread_mutex_lock(&s->lock);
        r->hdr = hdr;
        r->port = port;
        r->state = BUF_STATE_CLIENT;
        r->owned = 0;
        r->gen = 0;
        r->next = s->bufs;
        s->bufs = r;
        pthread_mutex_unlock(&s->lock);
    }
    *pp = hdr;
    shim_log("UseBuffer port=%u size=%u hdr=%p", (unsigned)port, (unsigned)size,
             (void *)hdr);
    return E_NONE;
}

static int comp_free_buffer(void *h, uint32_t port, BufHdr *buf)
{
    Shim *s = handle_to_shim(h);
    BufRec **pp;
    BufRec *r;
    int owned = 0;
    (void)port;
    if (!buf) return E_BADPARAM;
    pthread_mutex_lock(&s->lock);
    pp = &s->bufs;
    while (*pp && (*pp)->hdr != buf) pp = &(*pp)->next;
    r = *pp;
    if (r) {
        if (r->state != BUF_STATE_CLIENT) {
            pthread_mutex_unlock(&s->lock);
            shim_log("FreeBuffer of busy buffer %p state=%d", (void *)buf,
                     r ? r->state : -1);
            return E_BADPARAM;
        }
        *pp = r->next;
        owned = r->owned;
    }
    pthread_mutex_unlock(&s->lock);
    if (!r) {
        shim_log("FreeBuffer unknown %p", (void *)buf);
        return E_BADPARAM;
    }
    if (owned)
        free(buf->pBuffer);
    free(buf);
    free(r);
    return E_NONE;
}

static int comp_empty_this_buffer(void *h, BufHdr *buf)
{
    Shim *s = handle_to_shim(h);
    BufRec *rec;
    if (!buf) return E_BADPARAM;
    if (s->trace)
        shim_log("TRACE IN t=%.3f hdr=%p len=%u flags=0x%x",
                 mono_sec(), (void *)buf, (unsigned)buf->nFilledLen,
                 (unsigned)buf->nFlags);
    pthread_mutex_lock(&s->lock);
    rec = find_rec_locked(s, buf);
    if (rec) {
        if (rec->state != BUF_STATE_CLIENT) {
            pthread_mutex_unlock(&s->lock);
            shim_log("duplicate EmptyThisBuffer %p state=%d ignored",
                     (void *)buf, rec->state);
            return E_NONE;
        }
        rec->state = BUF_STATE_QUEUED;
        rec->gen = s->generation;
    }
    enqueue_locked(&s->in_head, &s->in_tail, buf);
    pthread_cond_broadcast(&s->cv);
    pthread_mutex_unlock(&s->lock);
    return E_NONE;
}

static int comp_fill_this_buffer(void *h, BufHdr *buf)
{
    Shim *s = handle_to_shim(h);
    BufRec *rec;
    if (!buf) return E_BADPARAM;
    pthread_mutex_lock(&s->lock);
    rec = find_rec_locked(s, buf);
    if (rec) {
        if (rec->state != BUF_STATE_CLIENT) {
            pthread_mutex_unlock(&s->lock);
            shim_log("duplicate FillThisBuffer %p state=%d ignored",
                     (void *)buf, rec->state);
            return E_NONE;
        }
        rec->state = BUF_STATE_QUEUED;
    }
    enqueue_locked(&s->out_head, &s->out_tail, buf);
    pthread_cond_broadcast(&s->cv);
    pthread_mutex_unlock(&s->lock);
    return E_NONE;
}

static int comp_set_callbacks(void *h, Callbacks *cbs, void *app)
{
    Shim *s = handle_to_shim(h);
    if (!cbs) return E_BADPARAM;
    s->cbs = *cbs;
    s->app_data = app;
    s->have_cbs = 1;
    return E_NONE;
}

int OMX_Init(void)
{
    return E_NONE;
}

int OMX_Deinit(void)
{
    return E_NONE;
}

int OMX_GetHandle(void **pHandle, char *name, void *app, Callbacks *cbs)
{
    Shim *s;
    if (!pHandle || !name) return E_BADPARAM;
    if (strcmp(name, "OMX.Nvidia.h264.decode") != 0) return E_NOTFOUND;
    s = calloc(1, sizeof(*s));
    if (!s) return E_INSUFFICIENT;
    s->m.nSize = sizeof(Methods);
    s->m.nVersion = 0x00000101u;
    s->m.pComponentPrivate = s;
    s->m.pApplicationPrivate = app;
    s->m.GetComponentVersion = comp_get_version;
    s->m.SendCommand = comp_send_command;
    s->m.GetParameter = comp_get_parameter;
    s->m.SetParameter = comp_set_parameter;
    s->m.GetExtensionIndex = comp_get_extension_index;
    s->m.GetState = comp_get_state;
    s->m.UseBuffer = comp_use_buffer;
    s->m.AllocateBuffer = comp_allocate_buffer;
    s->m.FreeBuffer = comp_free_buffer;
    s->m.EmptyThisBuffer = comp_empty_this_buffer;
    s->m.FillThisBuffer = comp_fill_this_buffer;
    s->m.SetCallbacks = comp_set_callbacks;
    if (cbs) {
        s->cbs = *cbs;
        s->have_cbs = 1;
    }
    s->app_data = app;
    pthread_mutex_init(&s->lock, NULL);
    pthread_cond_init(&s->cv, NULL);
    pthread_mutex_init(&s->write_lock, NULL);
    s->state = OMX_StateLoaded;
    s->width = 800;
    s->height = 480;
    s->port_enabled[0] = 1;
    s->port_enabled[1] = 1;
    s->helper_in = -1;
    s->helper_out = -1;
    s->helper_pid = -1;
    s->trace = getenv("SWOMX_TRACE") != NULL;
    init_portdef(s, 0);
    init_portdef(s, 1);
    *pHandle = (void *)s;
    shim_log("GetHandle -> %p", (void *)s);
    return E_NONE;
}

int OMX_FreeHandle(void *h)
{
    Shim *s = handle_to_shim(h);
    BufRec *r;
    if (!s) return E_BADPARAM;
    shim_log("FreeHandle state=%u", (unsigned)s->state);
    if (s->threads_started) stop_worker(s);
    if (s->helper_pid > 0) stop_worker(s);
    r = s->bufs;
    while (r) {
        BufRec *next = r->next;
        if (r->owned)
            free(r->hdr->pBuffer);
        free(r->hdr);
        free(r);
        r = next;
    }
    pthread_mutex_lock(&s->lock);
    free_queue_nodes(&s->in_head, &s->in_tail);
    free_queue_nodes(&s->out_head, &s->out_tail);
    pthread_mutex_unlock(&s->lock);
    pthread_cond_destroy(&s->cv);
    pthread_mutex_destroy(&s->lock);
    pthread_mutex_destroy(&s->write_lock);
    free(s);
    return E_NONE;
}
