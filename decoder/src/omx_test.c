/*
 * omx_test - standalone client for the swomx OMX shim (libnvomx.so).
 * Mirrors the 130.026.001 daemon's legacy OMX calls closely enough to test
 * the shim and the h264sb helper without a phone, USB or HMI.
 *
 * usage: omx_test <libnvomx.so> <clip.h264> <expect_frames> <output-dir>
 *
 * The first <expect_frames> I420 frames are hashed (FNV-1a 64) and frames
 * 0 and 30 are dumped as raw 800x480 I420 for visual inspection.
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>


#define OK 0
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

#ifdef DIRECT_OMX
extern int OMX_Init(void);
extern int OMX_Deinit(void);
extern int OMX_GetHandle(void **, char *, void *, Callbacks *);
extern int OMX_FreeHandle(void *);
#endif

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
static int g_cmd_done, g_last_cmd = -1, g_last_state = -1, g_events;
static unsigned g_empty_done;
static unsigned g_fill_count;
static int g_fill_error;
static unsigned g_expect;
static FILE *g_hashes;
static char g_outdir[512];

static uint32_t rd32(const void *p, unsigned off)
{
    uint32_t v;
    memcpy(&v, (const uint8_t *)p + off, 4);
    return v;
}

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
    g_events++;
    if (event == 0) {
        g_cmd_done = 1;
        g_last_cmd = (int)d1;
        g_last_state = (int)d2;
    }
    pthread_cond_broadcast(&g_cv);
    pthread_mutex_unlock(&g_mu);
    fprintf(stderr, "[test] event=%d d1=%u d2=%u\n", event, d1, d2);
    return 0;
}

static int empty_cb(void *h, void *app, BufHdr *buf)
{
    (void)h; (void)app; (void)buf;
    pthread_mutex_lock(&g_mu);
    g_empty_done++;
    pthread_cond_broadcast(&g_cv);
    pthread_mutex_unlock(&g_mu);
    return 0;
}

static int fill_cb(void *h, void *app, BufHdr *buf)
{
    unsigned idx;
    int requeue;
    uint64_t hash;
    (void)h; (void)app;
    pthread_mutex_lock(&g_mu);
    idx = g_fill_count;
    if (buf->nFilledLen != EXPECT_FRAME)
        g_fill_error = (int)buf->nFilledLen;
    if (idx < 256) {
        hash = fnv1a64(buf->pBuffer, buf->nFilledLen);
        if (g_hashes)
            fprintf(g_hashes, "%u %llu %u\n", idx, (unsigned long long)hash,
                    (unsigned)buf->nFilledLen);
        if (idx == 0 || idx == 30) {
            char path[600];
            FILE *f;
            snprintf(path, sizeof(path), "%s/frame-%04u.yuv", g_outdir, idx);
            f = fopen(path, "wb");
            if (f) {
                fwrite(buf->pBuffer, 1, buf->nFilledLen, f);
                fclose(f);
            }
        }
        fprintf(stderr, "[test] fill %u len=%u hash=%llu\n", idx,
                (unsigned)buf->nFilledLen, (unsigned long long)hash);
    }
    g_fill_count++;
    requeue = (g_fill_count < g_expect);
    pthread_cond_broadcast(&g_cv);
    pthread_mutex_unlock(&g_mu);
    if (requeue && g_m && g_h)
        g_m->FillThisBuffer(g_h, buf);
    return 0;
}

static int wait_cond(int want_state, int timeout_s)
{
    struct timespec ts;
    clock_gettime(CLOCK_REALTIME, &ts);
    ts.tv_sec += timeout_s;
    while (!g_cmd_done || (want_state >= 0 && g_last_state != want_state)) {
        if (pthread_cond_timedwait(&g_cv, &g_mu, &ts) == ETIMEDOUT)
            return -1;
    }
    return 0;
}

static int send_state(uint32_t state, const char *name, int timeout_s)
{
    int rc, waited;
    pthread_mutex_lock(&g_mu);
    g_cmd_done = 0;
    g_last_cmd = -1;
    g_last_state = -1;
    pthread_mutex_unlock(&g_mu);
    rc = g_m->SendCommand(g_h, 0, state, NULL);
    fprintf(stderr, "[test] StateSet %s -> rc=0x%x\n", name, (unsigned)rc);
    if (rc != 0) return -1;
    pthread_mutex_lock(&g_mu);
    waited = wait_cond((int)state, timeout_s);
    if (waited == 0)
        waited = (g_last_cmd == 0 && g_last_state == (int)state) ? 0 : -1;
    pthread_mutex_unlock(&g_mu);
    if (waited != 0)
        fprintf(stderr, "[test] TIMEOUT waiting for %s\n", name);
    return waited;
}

#define MAX_NALS 2048

typedef struct {
    size_t start;
    int type;
} NalSpan;

typedef struct {
    size_t off;
    size_t len;
    uint32_t flags;
} AuSpan;

/* The testsrc clip is single-slice: one VCL NAL per picture.  Non-VCL NALs
   between two pictures are attached to the following picture, matching the
   daemon's one-complete-access-unit-per-input-buffer mode. */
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

int main(int argc, char **argv)
{
    void *lib = NULL;
    const char *libpath, *clippath;
    uint8_t pd[176];
    uint8_t *clip = NULL;
    long clip_len;
    FILE *fc;
    BufHdr *in[10], *out[10];
    int i, rc;
    AuSpan *aus = NULL;
    int naus = 0, pass, ai, feed_abort = 0;
    int expect;
    Callbacks cbs;
    struct timespec deadline;
    struct stat st;

    if (argc != 5) {
        fprintf(stderr, "usage: %s <libnvomx.so> <clip.h264> <expect_frames> <outdir>\n", argv[0]);
        return 2;
    }
    libpath = argv[1];
    clippath = argv[2];
    expect = atoi(argv[3]);
    snprintf(g_outdir, sizeof(g_outdir), "%s", argv[4]);
    if (expect < 1) return 2;
    mkdir(g_outdir, 0755);

#ifdef DIRECT_OMX
    p_OMX_Init = OMX_Init;
    p_OMX_Deinit = OMX_Deinit;
    p_OMX_GetHandle = OMX_GetHandle;
    p_OMX_FreeHandle = OMX_FreeHandle;
    (void)libpath;
    (void)lib;
#else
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
#endif
    fprintf(stderr, "[test] OMX_Init -> 0x%x\n", (unsigned)p_OMX_Init());
    memset(&cbs, 0, sizeof(cbs));
    cbs.EventHandler = ev_cb;
    cbs.EmptyBufferDone = empty_cb;
    cbs.FillBufferDone = fill_cb;
    rc = p_OMX_GetHandle(&g_h, "OMX.Nvidia.h264.decode", NULL, &cbs);
    fprintf(stderr, "[test] OMX_GetHandle -> 0x%x handle=%p\n", (unsigned)rc, g_h);
    if (rc != 0 || !g_h) return 4;
    g_m = (Methods *)g_h;

    /* Read both port definitions exactly like the v2-patched daemon (nSize=96). */
    for (i = 0; i < 2; i++) {
        memset(pd, 0, sizeof(pd));
        wr32(pd, 0, 96);
        wr32(pd, 4, 0x00020101u);
        wr32(pd, 8, (uint32_t)i);
        rc = g_m->GetParameter(g_h, 0x02000001u, pd);
        fprintf(stderr, "[test] GetParameter port %d rc=0x%x:", i, (unsigned)rc);
        if (rc == 0) {
            int w;
            for (w = 0; w < 24; w++) fprintf(stderr, " %08x", rd32(pd, (unsigned)w * 4));
        }
        fprintf(stderr, "\n");
    }

    /* Input port: the daemon's 800x480 setup plus its 10-buffer clamp. */
    memset(pd, 0, sizeof(pd));
    wr32(pd, 0, 96);
    wr32(pd, 4, 0x00020101u);
    wr32(pd, 8, 0);
    wr32(pd, 0x0c, 0);
    wr32(pd, 0x10, 10);
    wr32(pd, 0x14, 10);
    wr32(pd, 0x18, 1566720u);
    wr32(pd, 0x30, EXPECT_W);
    wr32(pd, 0x34, EXPECT_H);
    wr32(pd, 0x38, EXPECT_W);
    wr32(pd, 0x3c, EXPECT_H);
    wr32(pd, 0x4c, 7);              /* AVC coding on the input port */
    rc = g_m->SetParameter(g_h, 0x02000001u, pd);
    fprintf(stderr, "[test] SetParameter input rc=0x%x\n", (unsigned)rc);

    /* Output port: 10 buffers (daemon maxes output min with input count). */
    memset(pd, 0, sizeof(pd));
    wr32(pd, 0, 96);
    wr32(pd, 4, 0x00020101u);
    wr32(pd, 8, 1);
    wr32(pd, 0x0c, 1);
    wr32(pd, 0x10, 10);
    wr32(pd, 0x14, 4);
    wr32(pd, 0x18, 4194304u);
    wr32(pd, 0x30, EXPECT_W);
    wr32(pd, 0x34, EXPECT_H);
    wr32(pd, 0x38, EXPECT_W);
    wr32(pd, 0x3c, EXPECT_H);
    wr32(pd, 0x50, 0x13);           /* I420 planar */
    rc = g_m->SetParameter(g_h, 0x02000001u, pd);
    fprintf(stderr, "[test] SetParameter output rc=0x%x\n", (unsigned)rc);

    for (i = 0; i < 10; i++) {
        in[i] = (BufHdr *)0x1;
        rc = g_m->AllocateBuffer(g_h, &in[i], 0, NULL, 1566720u);
        fprintf(stderr, "[test] AllocateBuffer in[%d] rc=0x%x hdr=%p\n", i,
                (unsigned)rc, (void *)in[i]);
        if (rc != 0) return 5;
    }
    for (i = 0; i < 10; i++) {
        out[i] = (BufHdr *)0x1;
        rc = g_m->AllocateBuffer(g_h, &out[i], 1, NULL, 4194304u);
        fprintf(stderr, "[test] AllocateBuffer out[%d] rc=0x%x hdr=%p\n", i,
                (unsigned)rc, (void *)out[i]);
        if (rc != 0) return 5;
    }

    if (send_state(2, "Idle", 5) != 0) return 6;
    if (send_state(3, "Executing", 10) != 0) return 7;

    for (i = 0; i < 10; i++) {
        rc = g_m->FillThisBuffer(g_h, out[i]);
        if (rc != 0) fprintf(stderr, "[test] FillThisBuffer out[%d] rc=0x%x\n", i, (unsigned)rc);
    }

    fc = fopen(clippath, "rb");
    if (!fc) { perror("clip"); return 8; }
    fseek(fc, 0, SEEK_END);
    clip_len = ftell(fc);
    fseek(fc, 0, SEEK_SET);
    if (clip_len <= 0) return 8;
    clip = malloc((size_t)clip_len);
    if (!clip) return 8;
    if (fread(clip, 1, (size_t)clip_len, fc) != (size_t)clip_len) return 8;
    fclose(fc);
    if (split_aus(clip, (size_t)clip_len, &aus, &naus) != 0) {
        fprintf(stderr, "[test] could not split clip into access units\n");
        return 8;
    }
    fprintf(stderr, "[test] clip %ld bytes split into %d single-slice AUs\n",
            clip_len, naus);

    pthread_mutex_lock(&g_mu);
    g_expect = (unsigned)expect;
    g_fill_count = 0;
    g_fill_error = 0;
    g_empty_done = 0;
    pthread_mutex_unlock(&g_mu);
    {
        char hp[600];
        snprintf(hp, sizeof(hp), "%s/hashes.txt", g_outdir);
        g_hashes = fopen(hp, "w");
    }
    for (pass = 0; pass < 2 && !feed_abort; pass++) {
        for (ai = 0; ai < naus; ai++) {
            unsigned before_empty;
            int done;
            struct timespec fts;
            pthread_mutex_lock(&g_mu);
            if (g_fill_count >= (unsigned)expect) {
                pthread_mutex_unlock(&g_mu);
                break;
            }
            before_empty = g_empty_done;
            pthread_mutex_unlock(&g_mu);
            if (aus[ai].len > in[0]->nAllocLen) {
                fprintf(stderr, "[test] AU %d too large: %zu\n", ai, aus[ai].len);
                feed_abort = 1;
                break;
            }
            memcpy(in[0]->pBuffer, clip + aus[ai].off, aus[ai].len);
            in[0]->nFilledLen = (uint32_t)aus[ai].len;
            in[0]->nOffset = 0;
            in[0]->nFlags = aus[ai].flags;
            rc = g_m->EmptyThisBuffer(g_h, in[0]);
            if (rc != 0) {
                fprintf(stderr, "[test] EmptyThisBuffer -> 0x%x\n", (unsigned)rc);
                feed_abort = 1;
                break;
            }
            clock_gettime(CLOCK_REALTIME, &fts);
            fts.tv_sec += 20;
            pthread_mutex_lock(&g_mu);
            while (g_empty_done == before_empty &&
                   g_fill_count < (unsigned)expect) {
                if (pthread_cond_timedwait(&g_cv, &g_mu, &fts) == ETIMEDOUT) {
                    fprintf(stderr,
                            "[test] TIMEOUT waiting EmptyBufferDone after pass %d AU %d\n",
                            pass, ai);
                    break;
                }
            }
            done = (g_empty_done != before_empty) ||
                   (g_fill_count >= (unsigned)expect);
            pthread_mutex_unlock(&g_mu);
            if (!done) {
                feed_abort = 1;
                break;
            }
        }
    }
    fprintf(stderr, "[test] AU feed finished (pass=%d abort=%d)\n",
            pass, feed_abort);

    clock_gettime(CLOCK_REALTIME, &deadline);
    deadline.tv_sec += 40;
    pthread_mutex_lock(&g_mu);
    while (g_fill_count < (unsigned)expect) {
        if (pthread_cond_timedwait(&g_cv, &g_mu, &deadline) == ETIMEDOUT) {
            fprintf(stderr, "[test] TIMEOUT: got %u/%u frames, empty_done=%u\n",
                    g_fill_count, (unsigned)expect, g_empty_done);
            break;
        }
    }
    fprintf(stderr, "[test] result: frames=%u/%u empty_done=%u events=%d fill_error=%d\n",
            g_fill_count, (unsigned)expect, g_empty_done, g_events, g_fill_error);
    pthread_mutex_unlock(&g_mu);
    if (g_hashes) fclose(g_hashes);

    /* Stop worker before freeing buffers, like the daemon teardown. */
    send_state(2, "Idle", 5);
    send_state(1, "Loaded", 5);
    for (i = 0; i < 10; i++) {
        rc = g_m->FreeBuffer(g_h, 1, out[i]);
        if (rc != 0) fprintf(stderr, "[test] FreeBuffer out[%d] rc=0x%x\n", i, (unsigned)rc);
    }
    for (i = 0; i < 10; i++) {
        rc = g_m->FreeBuffer(g_h, 0, in[i]);
        if (rc != 0) fprintf(stderr, "[test] FreeBuffer in[%d] rc=0x%x\n", i, (unsigned)rc);
    }
    fprintf(stderr, "[test] OMX_FreeHandle -> 0x%x\n", (unsigned)p_OMX_FreeHandle(g_h));
    fprintf(stderr, "[test] OMX_Deinit -> 0x%x\n", (unsigned)p_OMX_Deinit());
    (void)stat(g_outdir, &st);
    free(clip);
    free(aus);
    return (g_fill_count >= (unsigned)expect && g_fill_error == 0) ? 0 : 9;
}
