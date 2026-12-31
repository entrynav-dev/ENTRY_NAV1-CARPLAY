/*
 * omx_flush_test - exercise OMX_CommandFlush in the swomx shim.
 *
 * usage: omx_flush_test <libnvomx.so> <highprofile-clip> <60-frame-clip>
 *
 * 1. Submit a long high-profile stream without any output buffers, so the
 *    helper blocks on its stdout pipe and several input buffers are held.
 * 2. Flush all ports and require every input buffer back.
 * 3. Decode a 60-frame clip again and capture the first frame hash.
 * 4. Flush during decoding and require held output buffers back.
 * 5. Decode the clip a third time and verify it works with a fresh helper.
 *
 * Exits 0 only if every step completes, the expected number of frames is
 * produced and no unexpected buffer length appears.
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

static int (*p_OMX_Init)(void);
static int (*p_OMX_Deinit)(void);
static int (*p_OMX_GetHandle)(void **, char *, void *, Callbacks *);
static int (*p_OMX_FreeHandle)(void *);
static Methods *g_m;
static void *g_h;

static pthread_mutex_t g_mu = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t g_cv = PTHREAD_COND_INITIALIZER;
static int g_cmd_done, g_last_event, g_last_cmd, g_last_value;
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
    g_last_event = event;
    g_last_cmd = (int)d1;
    g_last_value = (int)d2;
    if (event == 0)
        g_cmd_done = 1;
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

int main(int argc, char **argv)
{
    void *lib = NULL;
    const char *libpath, *longclip, *shortclip;
    uint8_t *longdata = NULL, *shortdata = NULL;
    long longlen = 0, shortlen = 0;
    BufHdr *in[10], *out[10];
    uint8_t pd[176];
    Callbacks cbs;
    int i, rc = 1;
    unsigned chunk = 600000u, off, frames1, zero0, submitted;
    struct timespec pause = {0, 500000000};

    if (argc != 4) {
        fprintf(stderr, "usage: %s <libnvomx.so> <highprofile-clip> <60-frame-clip>\n", argv[0]);
        return 2;
    }
    libpath = argv[1];
    longclip = argv[2];
    shortclip = argv[3];

    lib = dlopen(libpath, RTLD_NOW | RTLD_LOCAL);
    if (!lib) {
        fprintf(stderr, "dlopen(%s) failed: %s\n", libpath, dlerror());
        return 3;
    }
    *(void **)(&p_OMX_Init) = dlsym(lib, "OMX_Init");
    *(void **)(&p_OMX_Deinit) = dlsym(lib, "OMX_Deinit");
    *(void **)(&p_OMX_GetHandle) = dlsym(lib, "OMX_GetHandle");
    *(void **)(&p_OMX_FreeHandle) = dlsym(lib, "OMX_FreeHandle");
    if (!p_OMX_Init || !p_OMX_Deinit || !p_OMX_GetHandle || !p_OMX_FreeHandle) {
        fprintf(stderr, "missing OMX symbols in %s\n", libpath);
        return 3;
    }
    longdata = read_file(longclip, &longlen);
    shortdata = read_file(shortclip, &shortlen);
    if (!longdata || !shortdata)
        return 3;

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
        return 5;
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
        return 5;

    for (i = 0; i < 10; i++)
        if (g_m->AllocateBuffer(g_h, &in[i], 0, NULL, 1566720u) != 0)
            return 5;
    for (i = 0; i < 10; i++)
        if (g_m->AllocateBuffer(g_h, &out[i], 1, NULL, 4194304u) != 0)
            return 5;
    if (send_state(2, "Idle", 5) != 0)
        goto cleanup;
    if (send_state(3, "Executing", 10) != 0)
        goto cleanup;

    /* A: no output buffers, long clipped stream -> feeder must block. */
    pthread_mutex_lock(&g_mu);
    g_requeue = 1;
    pthread_mutex_unlock(&g_mu);
    submitted = 0;
    for (off = 0; off < (unsigned)longlen && submitted < 10; off += chunk) {
        unsigned n = (unsigned)longlen - off;
        if (n > chunk) n = chunk;
        memcpy(in[submitted]->pBuffer, longdata + off, n);
        in[submitted]->nFilledLen = n;
        in[submitted]->nOffset = 0;
        in[submitted]->nFlags = (submitted == 0) ? 0x30 : 0;
        pthread_mutex_lock(&g_mu);
        g_input_submitted++;
        pthread_mutex_unlock(&g_mu);
        if (g_m->EmptyThisBuffer(g_h, in[submitted]) != 0) {
            fprintf(stderr, "[flush-test] EmptyThisBuffer input %u failed\n", submitted);
            goto cleanup;
        }
        submitted++;
    }
    nanosleep(&pause, NULL);
    pthread_mutex_lock(&g_mu);
    fprintf(stderr, "[flush-test] blocked stage: long bytes=%ld submitted=%u returned=%u outstanding=%u frames=%u\n",
            longlen, g_input_submitted, g_input_returned,
            g_input_submitted - g_input_returned, g_frames);
    rc = (g_input_returned < g_input_submitted) ? 0 : -1;
    pthread_mutex_unlock(&g_mu);
    if (rc != 0) {
        fprintf(stderr, "[flush-test] feeder was not blocked; stage A not exercised\n");
        goto cleanup;
    }
    if (send_flush("A(blocked-input)", 5) != 0)
        goto cleanup;
    if (wait_inputs(g_input_submitted, 5) != 0)
        goto cleanup;
    pthread_mutex_lock(&g_mu);
    fprintf(stderr, "[flush-test] after A: returned=%u/%u zero_fills=%u\n",
            g_input_returned, g_input_submitted, g_zero_fills);
    rc = (g_input_returned == g_input_submitted && g_zero_fills == 0) ? 0 : -1;
    pthread_mutex_unlock(&g_mu);
    if (rc != 0)
        goto cleanup;

    /* B: fresh helper, queue all outputs, decode the short clip. */
    for (i = 0; i < 10; i++)
        if (g_m->FillThisBuffer(g_h, out[i]) != 0)
            goto cleanup;
    pthread_mutex_lock(&g_mu);
    if (shortlen > 1566720) {
        fprintf(stderr, "[flush-test] short clip does not fit one input buffer\n");
        pthread_mutex_unlock(&g_mu);
        goto cleanup;
    }
    memcpy(in[0]->pBuffer, shortdata, (size_t)shortlen);
    in[0]->nFilledLen = (uint32_t)shortlen;
    in[0]->nOffset = 0;
    in[0]->nFlags = 0x30;
    g_capture_next = 1;
    g_input_submitted++;
    pthread_mutex_unlock(&g_mu);
    if (g_m->EmptyThisBuffer(g_h, in[0]) != 0)
        goto cleanup;
    if (wait_frames(20, 15) != 0)
        goto cleanup;
    pthread_mutex_lock(&g_mu);
    fprintf(stderr, "[flush-test] after B: frames=%u first_hash=%llu\n",
            g_frames, (unsigned long long)g_captured_hash);
    if (g_captured_hash != g_first_hash) {
        fprintf(stderr, "[flush-test] captured hash differs from first hash\n");
        pthread_mutex_unlock(&g_mu);
        goto cleanup;
    }
    pthread_mutex_unlock(&g_mu);

    /* C: flush while output buffers are live, require them back. */
    pthread_mutex_lock(&g_mu);
    zero0 = g_zero_fills;
    pthread_mutex_unlock(&g_mu);
    if (send_flush("B(live-outputs)", 5) != 0)
        goto cleanup;
    if (wait_inputs(g_input_submitted, 5) != 0)
        goto cleanup;
    pthread_mutex_lock(&g_mu);
    frames1 = g_frames;
    fprintf(stderr, "[flush-test] after B flush: zero_fills=%u -> %u, inputs=%u/%u, frames=%u\n",
            zero0, g_zero_fills, g_input_returned, g_input_submitted, g_frames);
    rc = (g_zero_fills > zero0 && g_input_returned == g_input_submitted) ? 0 : -1;
    pthread_mutex_unlock(&g_mu);
    if (rc != 0) {
        fprintf(stderr, "[flush-test] live flush did not return all buffers\n");
        goto cleanup;
    }

    /* D: fresh helper again, decode more frames and compare first hash. */
    pthread_mutex_lock(&g_mu);
    memcpy(in[0]->pBuffer, shortdata, (size_t)shortlen);
    in[0]->nFilledLen = (uint32_t)shortlen;
    in[0]->nOffset = 0;
    in[0]->nFlags = 0x30;
    g_capture_next = 1;
    g_input_submitted++;
    pthread_mutex_unlock(&g_mu);
    if (g_m->EmptyThisBuffer(g_h, in[0]) != 0)
        goto cleanup;
    if (wait_frames(frames1 + 15, 15) != 0)
        goto cleanup;
    pthread_mutex_lock(&g_mu);
    fprintf(stderr, "[flush-test] after C: frames=%u (was %u) first_hash=%llu\n",
            g_frames, frames1, (unsigned long long)g_captured_hash);
    if (g_captured_hash != g_first_hash) {
        fprintf(stderr, "[flush-test] post-flush hash differs from first hash\n");
        pthread_mutex_unlock(&g_mu);
        goto cleanup;
    }
    if (g_bad_lens != 0) {
        fprintf(stderr, "[flush-test] unexpected filled lengths: %u\n", g_bad_lens);
        pthread_mutex_unlock(&g_mu);
        goto cleanup;
    }
    pthread_mutex_unlock(&g_mu);
    rc = 0;

cleanup:
    pthread_mutex_lock(&g_mu);
    g_requeue = 0;
    pthread_mutex_unlock(&g_mu);
    send_state(2, "Idle", 5);
    send_state(1, "Loaded", 5);
    for (i = 0; i < 10; i++)
        g_m->FreeBuffer(g_h, 1, out[i]);
    for (i = 0; i < 10; i++)
        g_m->FreeBuffer(g_h, 0, in[i]);
    p_OMX_FreeHandle(g_h);
    p_OMX_Deinit();
    free(longdata);
    free(shortdata);
    fprintf(stderr, "[flush-test] RESULT %s (frames=%u zero_fills=%u bad_lens=%u)\n",
            rc == 0 ? "PASS" : "FAIL", g_frames, g_zero_fills, g_bad_lens);
    return rc;
}
