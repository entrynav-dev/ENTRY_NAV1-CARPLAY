/*
 * omx_flush_test - exercise buffered input/output and OMX Flush with the
 * framed helper protocol.  The input clips must use one slice per picture.
 *
 * usage: omx_flush_test <libnvomx.so> <long-clip> <short-clip> [outdir]
 *
 * A. Feed access units (AUs) from the long clip without any output buffer,
 *    so the helper blocks on its stdout pipe and inputs stay outstanding.
 *    Flush and require every submitted input buffer back.
 * B. Queue all outputs, feed AUs from the short clip and decode 10 frames.
 * C. Flush while outputs are live; require queued outputs back with zero
 *    length and let callbacks requeue them.
 * D. Continue with P AUs from the same GOP (no new IDR) to verify that the
 *    decoder reference state survives the flush; flush a second time.
 * E. Replay the short clip from its IDR; the first post-flush frame hash
 *    must equal the reference hash captured in B.
 *
 * Exits 0 only if every stage succeeds and no unexpected length appears.
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define EXPECT_W 800u
#define EXPECT_H 480u
#define EXPECT_FRAME (EXPECT_W * EXPECT_H * 3u / 2u)
#define N_IN 24
#define MAX_NALS 2048

typedef struct {
    uint32_t nSize, nVersion;
    uint8_t *pBuffer;
    uint32_t nAllocLen, nFilledLen, nOffset;
    void *pAppPrivate, *pPlatformPrivate, *pInputPortPrivate, *pOutputPortPrivate;
    void *hMarkTargetComponent, *pMarkData;
    uint32_t nTickCount, _pad0;
    uint64_t nTimeStamp;
    uint32_t nFlags, nOutputPortIndex, nInputPortIndex, _reserved;
} BufHdr;

typedef struct {
    int (*EventHandler)(void *h, void *app, int event, uint32_t d1, uint32_t d2);
    int (*EmptyBufferDone)(void *h, void *app, BufHdr *buf);
    int (*FillBufferDone)(void *h, void *app, BufHdr *buf);
} Callbacks;

typedef struct {
    uint32_t nSize, nVersion;
    void *pComponentPrivate, *pApplicationPrivate;
    void *GetComponentVersion;
    int (*SendCommand)(void *h, uint32_t cmd, uint32_t p1, void *data);
    int (*GetParameter)(void *h, uint32_t index, void *param);
    int (*SetParameter)(void *h, uint32_t index, void *param);
    void *GetConfig, *SetConfig;
    int (*GetExtensionIndex)(void *h, const char *name, uint32_t *index);
    int (*GetState)(void *h, uint32_t *state);
    void *ComponentTunnelRequest;
    int (*UseBuffer)(void *h, BufHdr **pp, uint32_t port, void *app, uint32_t size, uint8_t *buf);
    int (*AllocateBuffer)(void *h, BufHdr **pp, uint32_t port, void *app, uint32_t size);
    int (*FreeBuffer)(void *h, uint32_t port, BufHdr *buf);
    int (*EmptyThisBuffer)(void *h, BufHdr *buf);
    int (*FillThisBuffer)(void *h, BufHdr *buf);
    int (*SetCallbacks)(void *h, Callbacks *cbs, void *app);
    void *UseEGLImage, *ComponentRoleEnum;
} Methods;

#ifdef DIRECT_OMX
extern int OMX_Init(void);
extern int OMX_Deinit(void);
extern int OMX_GetHandle(void **, char *, void *, Callbacks *);
extern int OMX_FreeHandle(void *);
#endif

typedef struct {
    size_t start;
    int type;
} NalSpan;

typedef struct {
    size_t off;
    size_t len;
    uint32_t flags;
} AuSpan;

static int (*p_OMX_Init)(void);
static int (*p_OMX_Deinit)(void);
static int (*p_OMX_GetHandle)(void **, char *, void *, Callbacks *);
static int (*p_OMX_FreeHandle)(void *);
static Methods *g_m;
static void *g_h;

static pthread_mutex_t g_mu = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t g_cv = PTHREAD_COND_INITIALIZER;
static int g_cmd_done, g_last_cmd, g_last_value;
static unsigned g_frames, g_zero_fills, g_bad_lens;
static unsigned g_input_submitted, g_input_returned;
static int g_requeue;
static int g_capture_next;
static uint64_t g_captured_hash;
static uint64_t g_first_hash;
static int g_have_first_hash;

static void wr32(void *p, unsigned off, uint32_t v)
{
    memcpy((uint8_t *)p + off, &v, 4);
}

static uint64_t fnv1a64(const uint8_t *p, size_t n)
{
    uint64_t h = 1469598103934665603ULL;
    size_t i;
    for (i = 0; i < n; i++) {
        h ^= p[i];
        h *= 1099511628211ULL;
    }
    return h;
}

static int ev_cb(void *h, void *app, int event, uint32_t d1, uint32_t d2)
{
    (void)h; (void)app;
    pthread_mutex_lock(&g_mu);
    if (event == 0) {
        g_cmd_done = 1;
        g_last_cmd = (int)d1;
        g_last_value = (int)d2;
    }
    pthread_cond_broadcast(&g_cv);
    pthread_mutex_unlock(&g_mu);
    return 0;
}

static int empty_cb(void *h, void *app, BufHdr *buf)
{
    (void)h; (void)app; (void)buf;
    pthread_mutex_lock(&g_mu);
    g_input_returned++;
    pthread_cond_broadcast(&g_cv);
    pthread_mutex_unlock(&g_mu);
    return 0;
}

static int fill_cb(void *h, void *app, BufHdr *buf)
{
    int requeue;
    uint32_t len;
    (void)h; (void)app;
    pthread_mutex_lock(&g_mu);
    len = buf->nFilledLen;
    requeue = g_requeue;
    if (len == 0) {
        g_zero_fills++;
    } else if (len == EXPECT_FRAME) {
        if (g_capture_next) {
            g_captured_hash = fnv1a64(buf->pBuffer, len);
            g_capture_next = 0;
        }
        if (!g_have_first_hash) {
            g_first_hash = fnv1a64(buf->pBuffer, len);
            g_have_first_hash = 1;
        }
        g_frames++;
    } else {
        g_bad_lens++;
    }
    pthread_cond_broadcast(&g_cv);
    pthread_mutex_unlock(&g_mu);
    if (requeue)
        g_m->FillThisBuffer(g_h, buf);
    return 0;
}

static int send_state(uint32_t state, const char *name, int timeout_s)
{
    struct timespec ts;
    int rc;
    clock_gettime(CLOCK_REALTIME, &ts);
    ts.tv_sec += timeout_s;
    pthread_mutex_lock(&g_mu);
    g_cmd_done = 0;
    g_last_cmd = -1;
    g_last_value = -1;
    pthread_mutex_unlock(&g_mu);
    rc = g_m->SendCommand(g_h, 0, state, NULL);
    if (rc != 0) {
        fprintf(stderr, "[flush-test] StateSet %s rc=0x%x\n", name, (unsigned)rc);
        return -1;
    }
    pthread_mutex_lock(&g_mu);
    while (!g_cmd_done || g_last_cmd != 0 || g_last_value != (int)state) {
        if (pthread_cond_timedwait(&g_cv, &g_mu, &ts) == ETIMEDOUT) {
            fprintf(stderr, "[flush-test] TIMEOUT waiting for %s\n", name);
            pthread_mutex_unlock(&g_mu);
            return -1;
        }
    }
    pthread_mutex_unlock(&g_mu);
    return 0;
}

static int send_flush(const char *tag, unsigned timeout_s)
{
    struct timespec ts, t0, t1;
    int rc;
    long ms;
    clock_gettime(CLOCK_REALTIME, &ts);
    ts.tv_sec += (time_t)timeout_s;
    pthread_mutex_lock(&g_mu);
    g_cmd_done = 0;
    g_last_cmd = -1;
    g_last_value = -1;
    pthread_mutex_unlock(&g_mu);
    clock_gettime(CLOCK_MONOTONIC, &t0);
    rc = g_m->SendCommand(g_h, 1, 0xffffffffu, NULL);
    clock_gettime(CLOCK_MONOTONIC, &t1);
    ms = (t1.tv_sec - t0.tv_sec) * 1000L + (t1.tv_nsec - t0.tv_nsec) / 1000000L;
    if (rc != 0) {
        fprintf(stderr, "[flush-test] %s SendCommand rc=0x%x\n", tag, (unsigned)rc);
        return -1;
    }
    pthread_mutex_lock(&g_mu);
    while (!g_cmd_done || g_last_cmd != 1 || g_last_value != (int)0xffffffffu) {
        if (pthread_cond_timedwait(&g_cv, &g_mu, &ts) == ETIMEDOUT) {
            fprintf(stderr, "[flush-test] TIMEOUT waiting for %s completion\n", tag);
            pthread_mutex_unlock(&g_mu);
            return -1;
        }
    }
    pthread_mutex_unlock(&g_mu);
    fprintf(stderr, "[flush-test] %s flush done in %ld ms\n", tag, ms);
    return 0;
}

static int wait_frames(unsigned target, int timeout_s)
{
    struct timespec ts;
    clock_gettime(CLOCK_REALTIME, &ts);
    ts.tv_sec += timeout_s;
    pthread_mutex_lock(&g_mu);
    while (g_frames < target) {
        if (pthread_cond_timedwait(&g_cv, &g_mu, &ts) == ETIMEDOUT) {
            fprintf(stderr, "[flush-test] TIMEOUT frames %u/%u\n", g_frames, target);
            pthread_mutex_unlock(&g_mu);
            return -1;
        }
    }
    pthread_mutex_unlock(&g_mu);
    return 0;
}

static int wait_inputs(unsigned target, int timeout_s)
{
    struct timespec ts;
    clock_gettime(CLOCK_REALTIME, &ts);
    ts.tv_sec += timeout_s;
    pthread_mutex_lock(&g_mu);
    while (g_input_returned < target) {
        if (pthread_cond_timedwait(&g_cv, &g_mu, &ts) == ETIMEDOUT) {
            fprintf(stderr, "[flush-test] TIMEOUT input %u/%u returned\n",
                    g_input_returned, target);
            pthread_mutex_unlock(&g_mu);
            return -1;
        }
    }
    pthread_mutex_unlock(&g_mu);
    return 0;
}

static uint8_t *read_file(const char *path, long *len)
{
    FILE *f = fopen(path, "rb");
    uint8_t *p;
    long n;
    if (!f) {
        fprintf(stderr, "[flush-test] open %s: %s\n", path, strerror(errno));
        return NULL;
    }
    fseek(f, 0, SEEK_END);
    n = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (n <= 0) {
        fclose(f);
        return NULL;
    }
    p = malloc((size_t)n);
    if (!p || fread(p, 1, (size_t)n, f) != (size_t)n) {
        free(p);
        fclose(f);
        return NULL;
    }
    fclose(f);
    *len = n;
    return p;
}

/* Single-slice clips only: every VCL NAL starts one access unit. */
static int split_aus(const uint8_t *d, size_t n, AuSpan **out, int *out_count)
{
    NalSpan nals[MAX_NALS];
    int vcl[MAX_NALS];
    int nn = 0, nv = 0, v;
    size_t i = 0;
    AuSpan *aus;

    while (i + 3 < n) {
        size_t sc_len, hdr;
        if (d[i] == 0 && d[i + 1] == 0 && d[i + 2] == 1) {
            sc_len = 3;
        } else if (i + 3 < n && d[i] == 0 && d[i + 1] == 0 &&
                   d[i + 2] == 0 && d[i + 3] == 1) {
            sc_len = 4;
        } else {
            i++;
            continue;
        }
        hdr = i + sc_len;
        if (hdr >= n)
            break;
        if (nn >= MAX_NALS)
            return -1;
        nals[nn].start = i;
        nals[nn].type = d[hdr] & 0x1f;
        if (nals[nn].type >= 1 && nals[nn].type <= 5)
            vcl[nv++] = nn;
        nn++;
        i = hdr + 1;
    }
    if (nv == 0)
        return -1;
    aus = calloc((size_t)nv, sizeof(*aus));
    if (!aus)
        return -1;
    for (v = 0; v < nv; v++) {
        int cur = vcl[v];
        size_t start;
        if (v == 0) {
            start = nals[0].start;
        } else {
            int prev = vcl[v - 1];
            int k = prev + 1;
            while (k < cur && !(nals[k].type >= 1 && nals[k].type <= 5))
                k++;
            start = (k < cur) ? nals[k].start : nals[cur].start;
            aus[v - 1].len = start - aus[v - 1].off;
        }
        aus[v].off = start;
        aus[v].flags = (nals[cur].type == 5) ? 0x30u : 0x10u;
    }
    aus[nv - 1].len = n - aus[nv - 1].off;
    *out = aus;
    *out_count = nv;
    return 0;
}

static int feed_range(BufHdr *h, const uint8_t *data, const AuSpan *aus,
                      int first, int last, unsigned target_frames, int *fed_out)
{
    int i;
    for (i = first; i < last; i++) {
        unsigned frames, target;
        pthread_mutex_lock(&g_mu);
        frames = g_frames;
        pthread_mutex_unlock(&g_mu);
        if (frames >= target_frames)
            break;
        if (aus[i].len > h->nAllocLen) {
            fprintf(stderr, "[flush-test] AU %d too large: %zu\n", i, aus[i].len);
            return -1;
        }
        memcpy(h->pBuffer, data + aus[i].off, aus[i].len);
        h->nFilledLen = (uint32_t)aus[i].len;
        h->nOffset = 0;
        h->nFlags = aus[i].flags;
        pthread_mutex_lock(&g_mu);
        g_input_submitted++;
        target = g_input_submitted;
        pthread_mutex_unlock(&g_mu);
        if (g_m->EmptyThisBuffer(g_h, h) != 0) {
            fprintf(stderr, "[flush-test] EmptyThisBuffer AU %d failed\n", i);
            return -1;
        }
        if (wait_inputs(target, 20) != 0)
            return -1;
    }
    if (fed_out)
        *fed_out = i;
    return 0;
}

static int feed_until(BufHdr *h, const uint8_t *data, const AuSpan *aus,
                      int naus, unsigned target_frames, int *fed_out)
{
    return feed_range(h, data, aus, 0, naus, target_frames, fed_out);
}

int main(int argc, char **argv)
{
    void *lib = NULL;
    const char *libpath, *longclip, *shortclip, *outdir = NULL;
    uint8_t *longdata = NULL, *shortdata = NULL;
    long longlen = 0, shortlen = 0;
    AuSpan *longaus = NULL, *shortaus = NULL;
    int nlongaus = 0, nshortaus = 0;
    BufHdr *in[N_IN], *out[10];
    uint8_t pd[176];
    Callbacks cbs;
    int i, rc = 1, stage_rc;
    int b_next = 0, next_idr, k;
    unsigned frames1, zero0, submitted;
    struct timespec pause = {0, 500000000};

    if (argc != 4 && argc != 5) {
        fprintf(stderr, "usage: %s <libnvomx.so> <long-clip> <short-clip> [outdir]\n",
                argv[0]);
        return 2;
    }
    libpath = argv[1];
    longclip = argv[2];
    shortclip = argv[3];
    if (argc == 5)
        outdir = argv[4];

    longdata = read_file(longclip, &longlen);
    shortdata = read_file(shortclip, &shortlen);
    if (!longdata || !shortdata)
        return 3;
    if (split_aus(longdata, (size_t)longlen, &longaus, &nlongaus) != 0 ||
        split_aus(shortdata, (size_t)shortlen, &shortaus, &nshortaus) != 0) {
        fprintf(stderr, "[flush-test] cannot split clips into single-slice AUs\n");
        goto cleanup_data;
    }
    fprintf(stderr, "[flush-test] clips: AUs=%d/%d bytes=%ld/%ld\n",
            nlongaus, nshortaus, longlen, shortlen);

#ifdef DIRECT_OMX
    p_OMX_Init = OMX_Init;
    p_OMX_Deinit = OMX_Deinit;
    p_OMX_GetHandle = OMX_GetHandle;
    p_OMX_FreeHandle = OMX_FreeHandle;
    (void)lib;
    (void)libpath;
#else
    lib = dlopen(libpath, RTLD_NOW | RTLD_LOCAL);
    if (!lib) {
        fprintf(stderr, "[flush-test] dlopen(%s) failed: %s\n", libpath, dlerror());
        return 3;
    }
    *(void **)(&p_OMX_Init) = dlsym(lib, "OMX_Init");
    *(void **)(&p_OMX_Deinit) = dlsym(lib, "OMX_Deinit");
    *(void **)(&p_OMX_GetHandle) = dlsym(lib, "OMX_GetHandle");
    *(void **)(&p_OMX_FreeHandle) = dlsym(lib, "OMX_FreeHandle");
    if (!p_OMX_Init || !p_OMX_Deinit || !p_OMX_GetHandle || !p_OMX_FreeHandle) {
        fprintf(stderr, "[flush-test] missing OMX symbols in %s\n", libpath);
        return 3;
    }
#endif

    fprintf(stderr, "[flush-test] OMX_Init -> 0x%x\n", (unsigned)p_OMX_Init());
    memset(&cbs, 0, sizeof(cbs));
    cbs.EventHandler = ev_cb;
    cbs.EmptyBufferDone = empty_cb;
    cbs.FillBufferDone = fill_cb;
    if (p_OMX_GetHandle(&g_h, "OMX.Nvidia.h264.decode", NULL, &cbs) != 0 || !g_h) {
        fprintf(stderr, "[flush-test] OMX_GetHandle failed\n");
        return 4;
    }
    g_m = (Methods *)g_h;

    for (i = 0; i < 2; i++) {
        memset(pd, 0, sizeof(pd));
        wr32(pd, 0, 96);
        wr32(pd, 4, 0x00020101u);
        wr32(pd, 8, (uint32_t)i);
        g_m->GetParameter(g_h, 0x02000001u, pd);
    }
    memset(pd, 0, sizeof(pd));
    wr32(pd, 0, 96);
    wr32(pd, 4, 0x00020101u);
    wr32(pd, 8, 0);
    wr32(pd, 0x10, 10);
    wr32(pd, 0x14, 10);
    wr32(pd, 0x18, 1566720u);
    wr32(pd, 0x30, EXPECT_W);
    wr32(pd, 0x34, EXPECT_H);
    wr32(pd, 0x38, EXPECT_W);
    wr32(pd, 0x3c, EXPECT_H);
    wr32(pd, 0x4c, 7);
    if (g_m->SetParameter(g_h, 0x02000001u, pd) != 0)
        goto cleanup_omx;
    memset(pd, 0, sizeof(pd));
    wr32(pd, 0, 96);
    wr32(pd, 4, 0x00020101u);
    wr32(pd, 8, 1);
    wr32(pd, 0x10, 10);
    wr32(pd, 0x14, 4);
    wr32(pd, 0x18, 4194304u);
    wr32(pd, 0x30, EXPECT_W);
    wr32(pd, 0x34, EXPECT_H);
    wr32(pd, 0x38, EXPECT_W);
    wr32(pd, 0x3c, EXPECT_H);
    wr32(pd, 0x50, 0x13);
    if (g_m->SetParameter(g_h, 0x02000001u, pd) != 0)
        goto cleanup_omx;

    for (i = 0; i < N_IN; i++)
        if (g_m->AllocateBuffer(g_h, &in[i], 0, NULL, 1566720u) != 0)
            goto cleanup_omx;
    for (i = 0; i < 10; i++)
        if (g_m->AllocateBuffer(g_h, &out[i], 1, NULL, 4194304u) != 0)
            goto cleanup_omx;
    if (send_state(2, "Idle", 5) != 0)
        goto cleanup_omx;
    if (send_state(3, "Executing", 10) != 0)
        goto cleanup_omx;

    /* A: no output buffers, feed valid AUs until inputs stay outstanding. */
    pthread_mutex_lock(&g_mu);
    g_requeue = 0;
    pthread_mutex_unlock(&g_mu);
    submitted = 0;
    for (i = 0; i < nlongaus && submitted < N_IN; i++) {
        BufHdr *h = in[submitted];
        if (longaus[i].len > h->nAllocLen)
            goto cleanup_omx;
        memcpy(h->pBuffer, longdata + longaus[i].off, longaus[i].len);
        h->nFilledLen = (uint32_t)longaus[i].len;
        h->nOffset = 0;
        h->nFlags = longaus[i].flags;
        pthread_mutex_lock(&g_mu);
        g_input_submitted++;
        pthread_mutex_unlock(&g_mu);
        if (g_m->EmptyThisBuffer(g_h, h) != 0) {
            fprintf(stderr, "[flush-test] EmptyThisBuffer input %u failed\n", submitted);
            goto cleanup_omx;
        }
        submitted++;
    }
    nanosleep(&pause, NULL);
    pthread_mutex_lock(&g_mu);
    fprintf(stderr, "[flush-test] A blocked: submitted=%u returned=%u frames=%u\n",
            g_input_submitted, g_input_returned, g_frames);
    stage_rc = (g_input_returned < g_input_submitted) ? 0 : -1;
    pthread_mutex_unlock(&g_mu);
    if (stage_rc != 0) {
        fprintf(stderr, "[flush-test] feeder was not blocked; stage A not exercised\n");
        goto cleanup_omx;
    }
    if (send_flush("A(blocked-input)", 10) != 0)
        goto cleanup_omx;
    if (wait_inputs(g_input_submitted, 10) != 0)
        goto cleanup_omx;
    pthread_mutex_lock(&g_mu);
    fprintf(stderr, "[flush-test] after A: returned=%u/%u zero_fills=%u\n",
            g_input_returned, g_input_submitted, g_zero_fills);
    stage_rc = (g_input_returned == g_input_submitted && g_zero_fills == 0) ? 0 : -1;
    pthread_mutex_unlock(&g_mu);
    if (stage_rc != 0) {
        fprintf(stderr, "[flush-test] stage A did not return all inputs cleanly\n");
        goto cleanup_omx;
    }
    if (in[0] == NULL)
        goto cleanup_omx;

    /* B: queue all outputs, decode the short clip AU by AU. */
    pthread_mutex_lock(&g_mu);
    g_requeue = 1;
    g_capture_next = 1;
    pthread_mutex_unlock(&g_mu);
    for (i = 0; i < 10; i++)
        if (g_m->FillThisBuffer(g_h, out[i]) != 0)
            goto cleanup_omx;
    if (feed_until(in[0], shortdata, shortaus, nshortaus, 10, &b_next) != 0)
        goto cleanup_omx;
    if (wait_frames(10, 20) != 0)
        goto cleanup_omx;
    pthread_mutex_lock(&g_mu);
    fprintf(stderr, "[flush-test] after B: frames=%u first_hash=%llu captured=%llu\n",
            g_frames, (unsigned long long)g_first_hash,
            (unsigned long long)g_captured_hash);
    stage_rc = (g_captured_hash == g_first_hash && g_have_first_hash) ? 0 : -1;
    pthread_mutex_unlock(&g_mu);
    if (stage_rc != 0) {
        fprintf(stderr, "[flush-test] stage B reference hash mismatch\n");
        goto cleanup_omx;
    }

    /* C: flush with live output buffers; they must come back. */
    pthread_mutex_lock(&g_mu);
    zero0 = g_zero_fills;
    pthread_mutex_unlock(&g_mu);
    if (send_flush("B(live-outputs)", 10) != 0)
        goto cleanup_omx;
    if (wait_inputs(g_input_submitted, 10) != 0)
        goto cleanup_omx;
    pthread_mutex_lock(&g_mu);
    frames1 = g_frames;
    fprintf(stderr, "[flush-test] after C flush: zero_fills=%u -> %u, frames=%u\n",
            zero0, g_zero_fills, frames1);
    stage_rc = (g_zero_fills > zero0 && g_input_returned == g_input_submitted) ? 0 : -1;
    pthread_mutex_unlock(&g_mu);
    if (stage_rc != 0) {
        fprintf(stderr, "[flush-test] live flush did not return all buffers\n");
        goto cleanup_omx;
    }

    /* D: continue mid-GOP with P AUs after the flush (preserved DPB). */
    next_idr = nshortaus;
    for (k = b_next; k < nshortaus; k++) {
        if (shortaus[k].flags == 0x30u) {
            next_idr = k;
            break;
        }
    }
    if (next_idr <= b_next + 1 || next_idr - b_next < 3) {
        fprintf(stderr, "[flush-test] clip provides no P AUs after AU %d for mid-GOP test\n",
                b_next);
        goto cleanup_omx;
    }
    if (feed_range(in[0], shortdata, shortaus, b_next, next_idr, frames1 + 3, &k) != 0)
        goto cleanup_omx;
    if (wait_frames(frames1 + 3, 20) != 0) {
        fprintf(stderr, "[flush-test] mid-GOP continuation after flush produced no frames\n");
        goto cleanup_omx;
    }
    pthread_mutex_lock(&g_mu);
    fprintf(stderr, "[flush-test] after D mid-GOP: frames=%u (was %u), next AU=%d, next IDR=%d\n",
            g_frames, frames1, b_next, next_idr);
    pthread_mutex_unlock(&g_mu);
    if (send_flush("C(mid-GOP)", 10) != 0)
        goto cleanup_omx;
    if (wait_inputs(g_input_submitted, 10) != 0)
        goto cleanup_omx;
    pthread_mutex_lock(&g_mu);
    frames1 = g_frames;
    pthread_mutex_unlock(&g_mu);

    /* E: replay from the IDR after the flush; frame 0 must match. */
    pthread_mutex_lock(&g_mu);
    g_captured_hash = 0;
    g_capture_next = 1;
    pthread_mutex_unlock(&g_mu);
    if (feed_until(in[0], shortdata, shortaus, nshortaus, frames1 + 15, NULL) != 0)
        goto cleanup_omx;
    if (wait_frames(frames1 + 15, 20) != 0)
        goto cleanup_omx;
    pthread_mutex_lock(&g_mu);
    fprintf(stderr, "[flush-test] after E replay: frames=%u captured_hash=%llu first_hash=%llu\n",
            g_frames, (unsigned long long)g_captured_hash,
            (unsigned long long)g_first_hash);
    stage_rc = (g_captured_hash == g_first_hash && g_have_first_hash) ? 0 : -1;
    if (stage_rc == 0 && g_bad_lens != 0) {
        fprintf(stderr, "[flush-test] unexpected filled lengths: %u\n", g_bad_lens);
        stage_rc = -1;
    }
    pthread_mutex_unlock(&g_mu);
    if (stage_rc != 0) {
        fprintf(stderr, "[flush-test] post-flush hash mismatch\n");
        goto cleanup_omx;
    }
    rc = 0;

cleanup_omx:
    pthread_mutex_lock(&g_mu);
    g_requeue = 0;
    pthread_mutex_unlock(&g_mu);
    send_state(2, "Idle", 5);
    send_state(1, "Loaded", 5);
    for (i = 0; i < 10; i++)
        if (out[i])
            g_m->FreeBuffer(g_h, 1, out[i]);
    for (i = 0; i < N_IN; i++)
        if (in[i])
            g_m->FreeBuffer(g_h, 0, in[i]);
    p_OMX_FreeHandle(g_h);
    p_OMX_Deinit();
#ifndef DIRECT_OMX
    if (lib)
        dlclose(lib);
#endif
    if (rc == 0 && outdir) {
        char hp[600];
        FILE *hf;
        mkdir(outdir, 0755);
        snprintf(hp, sizeof(hp), "%s/hashes.txt", outdir);
        hf = fopen(hp, "w");
        if (hf) {
            fprintf(hf, "flush-test frames=%u first=%llu last=%llu\n",
                    g_frames, (unsigned long long)g_first_hash,
                    (unsigned long long)g_captured_hash);
            fclose(hf);
        }
    }
    fprintf(stderr, "[flush-test] RESULT %s (frames=%u zero_fills=%u bad_lens=%u)\n",
            rc == 0 ? "PASS" : "FAIL", g_frames, g_zero_fills, g_bad_lens);
cleanup_data:
    free(longaus);
    free(shortaus);
    free(longdata);
    free(shortdata);
    return rc;
}
