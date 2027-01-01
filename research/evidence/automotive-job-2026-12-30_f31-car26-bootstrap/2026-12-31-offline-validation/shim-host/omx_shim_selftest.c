#define _GNU_SOURCE
#include <errno.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define E_NONE 0
#define FRAME_W 800u
#define FRAME_H 480u
#define FRAME_BYTES (FRAME_W * FRAME_H * 3u / 2u)
#define FRAME_MAGIC 0x54455354u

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

extern int OMX_Init(void);
extern int OMX_Deinit(void);
extern int OMX_GetHandle(void **, char *, void *, Callbacks *);
extern int OMX_FreeHandle(void *);

typedef struct {
    pthread_mutex_t mu;
    pthread_cond_t cv;
    Methods *m;
    void *h;
    int auto_requeue;
    int cmd_done;
    int last_cmd;
    int last_d2;
    unsigned events;
    unsigned empty_done;
    unsigned valid_fills;
    unsigned zero_fills;
    unsigned fill_count[8];
    unsigned zero_count[8];
    unsigned zero_len_bad;
    unsigned bad_frame;
    uint32_t first_gen[32];
    unsigned n_first_gen;
} Ctx;

static int ev_cb(void *h, void *app, int event, uint32_t d1, uint32_t d2)
{
    Ctx *c = (Ctx *)app;
    (void)h;
    pthread_mutex_lock(&c->mu);
    c->events++;
    if (event == 0) {
        c->cmd_done = 1;
        c->last_cmd = (int)d1;
        c->last_d2 = (int)d2;
    }
    pthread_cond_broadcast(&c->cv);
    pthread_mutex_unlock(&c->mu);
    return 0;
}

static int empty_cb(void *h, void *app, BufHdr *buf)
{
    Ctx *c = (Ctx *)app;
    (void)h;
    (void)buf;
    pthread_mutex_lock(&c->mu);
    c->empty_done++;
    pthread_cond_broadcast(&c->cv);
    pthread_mutex_unlock(&c->mu);
    return 0;
}

static int fill_cb(void *h, void *app, BufHdr *buf)
{
    Ctx *c = (Ctx *)app;
    uintptr_t idx = (uintptr_t)buf->pAppPrivate;
    uint32_t magic = 0, gen = 0;
    int requeue;
    (void)h;
    pthread_mutex_lock(&c->mu);
    if (buf->nFilledLen == 0) {
        c->zero_fills++;
        if (idx >= 1 && idx <= 8)
            c->zero_count[idx - 1]++;
    } else if (buf->nFilledLen == FRAME_BYTES) {
        memcpy(&magic, buf->pBuffer, 4);
        memcpy(&gen, buf->pBuffer + 4, 4);
        if (magic != FRAME_MAGIC)
            c->bad_frame++;
        c->valid_fills++;
        if (idx >= 1 && idx <= 8)
            c->fill_count[idx - 1]++;
        if (c->n_first_gen < 32)
            c->first_gen[c->n_first_gen++] = gen;
    } else {
        c->zero_len_bad++;
    }
    requeue = c->auto_requeue;
    pthread_cond_broadcast(&c->cv);
    pthread_mutex_unlock(&c->mu);
    if (requeue && c->m && c->h)
        c->m->FillThisBuffer(c->h, buf);
    return 0;
}

static void deadline(struct timespec *ts, int seconds)
{
    clock_gettime(CLOCK_REALTIME, ts);
    ts->tv_sec += seconds;
}

static int wait_valid(Ctx *c, unsigned want, int seconds)
{
    struct timespec ts;
    int rc = 0;
    deadline(&ts, seconds);
    pthread_mutex_lock(&c->mu);
    while (c->valid_fills < want) {
        if (pthread_cond_timedwait(&c->cv, &c->mu, &ts) == ETIMEDOUT) {
            rc = -1;
            break;
        }
    }
    pthread_mutex_unlock(&c->mu);
    return rc;
}

static int wait_cmd(Ctx *c, uint32_t cmd, uint32_t d2, int seconds)
{
    struct timespec ts;
    int rc = 0;
    pthread_mutex_lock(&c->mu);
    c->cmd_done = 0;
    c->last_cmd = -1;
    c->last_d2 = -1;
    pthread_mutex_unlock(&c->mu);
    deadline(&ts, seconds);
    int sent = c->m->SendCommand(c->h, cmd, d2, NULL);
    if (sent != 0)
        return -2;
    pthread_mutex_lock(&c->mu);
    while (!c->cmd_done || c->last_cmd != (int)cmd || c->last_d2 != (int)d2) {
        if (pthread_cond_timedwait(&c->cv, &c->mu, &ts) == ETIMEDOUT) {
            rc = -1;
            break;
        }
    }
    pthread_mutex_unlock(&c->mu);
    return rc;
}

static void sleep_ms(int ms)
{
    struct timespec ts = {ms / 1000, (long)(ms % 1000) * 1000000L};
    nanosleep(&ts, NULL);
}

static void set_env_ex(const char *delay, const char *pause_ms, const char *ready)
{
    setenv("CARPLAY_SWDEC_HELPER", "/tmp/shim-proto-test/fake_helper.py", 1);
    setenv("CARPLAY_SWDEC_HELPER_LOG", "/tmp/shim-proto-test/helper.log", 1);
    setenv("FAKE_OMX_DELAY", delay, 1);
    setenv("FAKE_OMX_PAUSE_MS", pause_ms, 1);
    setenv("FAKE_OMX_READY_FILE", ready, 1);
    setenv("SWOMX_TRACE", "1", 1);
}

static void set_env(const char *delay)
{
    set_env_ex(delay, "0", "");
}

static int setup(Ctx *c, Callbacks *cbs, BufHdr *in[4], BufHdr *out[4],
                 int n_in, int n_out)
{
    int i;
    memset(c, 0, sizeof(*c));
    pthread_mutex_init(&c->mu, NULL);
    pthread_cond_init(&c->cv, NULL);
    cbs->EventHandler = ev_cb;
    cbs->EmptyBufferDone = empty_cb;
    cbs->FillBufferDone = fill_cb;
    if (OMX_GetHandle(&c->h, (char *)"OMX.Nvidia.h264.decode", c, cbs) != 0)
        return -1;
    c->m = (Methods *)c->h;
    for (i = 0; i < n_in; i++) {
        in[i] = NULL;
        if (c->m->AllocateBuffer(c->h, &in[i], 0, (void *)(uintptr_t)(i + 1), 1566720u) != 0)
            return -2;
    }
    for (i = 0; i < n_out; i++) {
        out[i] = NULL;
        if (c->m->AllocateBuffer(c->h, &out[i], 1, (void *)(uintptr_t)(i + 1), 4194304u) != 0)
            return -2;
    }
    if (wait_cmd(c, 0, 2, 5) != 0) return -3;
    if (wait_cmd(c, 0, 3, 5) != 0) return -4;
    return 0;
}

static int teardown(Ctx *c, BufHdr *in[4], BufHdr *out[4], int n_in, int n_out)
{
    int i, rc = 0;
    if (wait_cmd(c, 0, 2, 5) != 0) rc = -1;
    if (wait_cmd(c, 0, 1, 5) != 0) rc = -2;
    for (i = 0; i < n_out; i++) {
        if (out[i] && c->m->FreeBuffer(c->h, 1, out[i]) != 0) rc = -3;
        out[i] = NULL;
    }
    for (i = 0; i < n_in; i++) {
        if (in[i] && c->m->FreeBuffer(c->h, 0, in[i]) != 0) rc = -4;
        in[i] = NULL;
    }
    if (OMX_FreeHandle(c->h) != 0) rc = -5;
    OMX_Deinit();
    pthread_cond_destroy(&c->cv);
    pthread_mutex_destroy(&c->mu);
    return rc;
}

static void fill_input(BufHdr *h, uint32_t marker, uint32_t flags)
{
    memset(h->pBuffer, 0x5a, 4096);
    memcpy(h->pBuffer, &marker, 4);
    h->nOffset = 0;
    h->nFilledLen = 4096;
    h->nFlags = flags;
}

static int test_input_dedup(Ctx *c)
{
    Callbacks cbs;
    BufHdr *in[4] = {0}, *out[4] = {0};
    int i, rc;
    set_env("0");
    c->auto_requeue = 1;
    rc = setup(c, &cbs, in, out, 2, 4);
    if (rc != 0) { fprintf(stderr, "input-dedup setup failed %d\n", rc); return 1; }
    c->auto_requeue = 1;
    for (i = 0; i < 4; i++) {
        if (c->m->FillThisBuffer(c->h, out[i]) != 0)
            fprintf(stderr, "fill initial failed\n");
    }
    fill_input(in[0], 0x11111111u, 0x30);
    if (c->m->EmptyThisBuffer(c->h, in[0]) != 0) { fprintf(stderr, "empty1 failed\n"); return 2; }
    if (c->m->EmptyThisBuffer(c->h, in[0]) != 0) { fprintf(stderr, "empty2 failed\n"); return 2; }
    if (wait_valid(c, 1, 3) != 0) { fprintf(stderr, "input-dedup: no frame\n"); return 3; }
    sleep_ms(600);
    pthread_mutex_lock(&c->mu);
    fprintf(stderr, "input-dedup: valid=%u empty=%u\n", c->valid_fills, c->empty_done);
    rc = (c->valid_fills == 1 && c->empty_done == 1) ? 0 : 4;
    pthread_mutex_unlock(&c->mu);
    if (teardown(c, in, out, 2, 4) != 0) fprintf(stderr, "input-dedup teardown rc\n");
    return rc;
}

static int test_output_dedup(Ctx *c)
{
    Callbacks cbs;
    BufHdr *in[4] = {0}, *out[4] = {0};
    int i, rc, ret = 0;
    set_env("0");
    rc = setup(c, &cbs, in, out, 4, 4);
    if (rc != 0) { fprintf(stderr, "output-dedup setup failed %d\n", rc); return 1; }
    c->auto_requeue = 0;
    if (c->m->FillThisBuffer(c->h, out[0]) != 0) ret = 2;
    if (c->m->FillThisBuffer(c->h, out[0]) != 0) ret = 2;
    if (c->m->FillThisBuffer(c->h, out[1]) != 0) ret = 2;
    for (i = 0; i < 3; i++) {
        fill_input(in[i], 0x20000000u + (uint32_t)i, 0x10);
        if (c->m->EmptyThisBuffer(c->h, in[i]) != 0) ret = 3;
    }
    if (wait_valid(c, 2, 3) != 0) ret = 4;
    sleep_ms(500);
    pthread_mutex_lock(&c->mu);
    fprintf(stderr, "output-dedup after 3 inputs: valid=%u fills0=%u fills1=%u fills2=%u\n",
            c->valid_fills, c->fill_count[0], c->fill_count[1], c->fill_count[2]);
    if (c->valid_fills != 2 || c->fill_count[0] != 1 || c->fill_count[1] != 1) ret = 5;
    pthread_mutex_unlock(&c->mu);
    if (ret == 0 && c->m->FillThisBuffer(c->h, out[2]) != 0) ret = 6;
    if (ret == 0 && wait_valid(c, 3, 3) != 0) ret = 7;
    sleep_ms(200);
    pthread_mutex_lock(&c->mu);
    fprintf(stderr, "output-dedup final: valid=%u fills0=%u fills1=%u fills2=%u\n",
            c->valid_fills, c->fill_count[0], c->fill_count[1], c->fill_count[2]);
    if (c->valid_fills != 3) ret = 8;
    pthread_mutex_unlock(&c->mu);
    if (teardown(c, in, out, 4, 4) != 0) fprintf(stderr, "output-dedup teardown rc\n");
    return ret;
}

static int test_flush_gen(Ctx *c)
{
    Callbacks cbs;
    BufHdr *in[4] = {0}, *out[4] = {0};
    int i, rc, ret = 0;
    set_env("1");
    rc = setup(c, &cbs, in, out, 4, 4);
    if (rc != 0) { fprintf(stderr, "flush-gen setup failed %d\n", rc); return 1; }
    c->auto_requeue = 0;
    for (i = 0; i < 3; i++)
        if (c->m->FillThisBuffer(c->h, out[i]) != 0) ret = 2;
    fill_input(in[0], 0x30000000u, 0x30);
    fill_input(in[1], 0x30000001u, 0x10);
    if (c->m->EmptyThisBuffer(c->h, in[0]) != 0) ret = 3;
    if (c->m->EmptyThisBuffer(c->h, in[1]) != 0) ret = 3;
    if (wait_valid(c, 1, 3) != 0) ret = 4;
    pthread_mutex_lock(&c->mu);
    fprintf(stderr, "flush-gen before flush: valid=%u zero=%u gens=%u\n",
            c->valid_fills, c->zero_fills, c->n_first_gen);
    if (c->valid_fills != 1 || c->first_gen[0] != 0) ret = 5;
    pthread_mutex_unlock(&c->mu);
    if (ret == 0 && wait_cmd(c, 1, 0xffffffffu, 5) != 0) ret = 6;
    pthread_mutex_lock(&c->mu);
    fprintf(stderr, "flush-gen after flush: valid=%u zero=%u\n",
            c->valid_fills, c->zero_fills);
    if (c->valid_fills != 1 || c->zero_fills < 2) ret = 7;
    pthread_mutex_unlock(&c->mu);
    if (ret == 0) {
        for (i = 0; i < 3; i++)
            if (c->m->FillThisBuffer(c->h, out[i]) != 0) ret = 8;
        fill_input(in[2], 0x30000002u, 0x30);
        fill_input(in[3], 0x30000003u, 0x10);
        if (c->m->EmptyThisBuffer(c->h, in[2]) != 0) ret = 9;
        if (c->m->EmptyThisBuffer(c->h, in[3]) != 0) ret = 9;
        if (wait_valid(c, 2, 3) != 0) ret = 10;
        sleep_ms(600);
    }
    pthread_mutex_lock(&c->mu);
    fprintf(stderr, "flush-gen final: valid=%u zero=%u gens=", c->valid_fills, c->zero_fills);
    for (i = 0; i < (int)c->n_first_gen && i < 32; i++)
        fprintf(stderr, "%s%u", i ? "," : "", c->first_gen[i]);
    fprintf(stderr, "\n");
    if (c->valid_fills != 2 || c->first_gen[0] != 0 || c->first_gen[1] != 1) ret = 11;
    if (c->bad_frame || c->zero_len_bad) ret = 12;
    pthread_mutex_unlock(&c->mu);
    if (teardown(c, in, out, 4, 4) != 0) fprintf(stderr, "flush-gen teardown rc\n");
    return ret;
}

typedef struct {
    Ctx *c;
    uint32_t d2;
    int rc;
} FlushThreadArgs;

static void *flush_thread_main(void *p)
{
    FlushThreadArgs *a = (FlushThreadArgs *)p;
    a->rc = wait_cmd(a->c, 1, a->d2, 15);
    return NULL;
}

/* A new-generation input submitted while a flush is waiting must survive
   in the input queue.  The fake helper writes a frame header, waits before
   the payload (so the reader holds an output buffer), and replies with a
   window in which the client submits a second input after generation++. */
static int test_flush_race(Ctx *c)
{
    Callbacks cbs;
    BufHdr *in[2] = {0}, *out[2] = {0};
    pthread_t th;
    FlushThreadArgs fa;
    int i, rc, ret = 0;
    const char *ready = "/tmp/shim-proto-test/ready";

    set_env_ex("0", "3000", ready);
    unlink(ready);
    rc = setup(c, &cbs, in, out, 2, 2);
    if (rc != 0) { fprintf(stderr, "flush-race setup failed %d\n", rc); return 1; }
    c->auto_requeue = 1;
    for (i = 0; i < 2; i++)
        if (c->m->FillThisBuffer(c->h, out[i]) != 0) ret = 2;
    fill_input(in[0], 0x70000000u, 0x30);
    if (c->m->EmptyThisBuffer(c->h, in[0]) != 0) ret = 3;
    for (i = 0; i < 400 && access(ready, F_OK) != 0; i++)
        sleep_ms(10);
    if (i == 400) {
        fprintf(stderr, "flush-race: helper never reached payload pause\n");
        ret = 4;
    }
    sleep_ms(150);
    pthread_mutex_lock(&c->mu);
    if (c->valid_fills != 0) {
        fprintf(stderr, "flush-race: old frame was already delivered\n");
        ret = 5;
    }
    pthread_mutex_unlock(&c->mu);

    fa.c = c;
    fa.d2 = 0xffffffffu;
    fa.rc = -99;
    if (ret == 0 && pthread_create(&th, NULL, flush_thread_main, &fa) != 0)
        ret = 6;
    if (ret == 0) {
        sleep_ms(350); /* flush has incremented the generation and waits */
        fill_input(in[1], 0x70000001u, 0x30);
        if (c->m->EmptyThisBuffer(c->h, in[1]) != 0) ret = 7;
        pthread_join(th, NULL);
        if (fa.rc != 0) {
            fprintf(stderr, "flush-race: flush rc=%d\n", fa.rc);
            ret = 8;
        }
    }
    if (ret == 0 && wait_valid(c, 1, 10) != 0) {
        fprintf(stderr, "flush-race: new-generation input produced no frame\n");
        ret = 9;
    }
    sleep_ms(150);
    pthread_mutex_lock(&c->mu);
    fprintf(stderr, "flush-race: valid=%u zero=%u gens=", c->valid_fills, c->zero_fills);
    for (i = 0; i < (int)c->n_first_gen && i < 32; i++)
        fprintf(stderr, "%s%u", i ? "," : "", c->first_gen[i]);
    fprintf(stderr, "\n");
    if (c->valid_fills != 1 || c->n_first_gen != 1 || c->first_gen[0] != 1)
        ret = 10;
    if (c->bad_frame || c->zero_len_bad) ret = 11;
    pthread_mutex_unlock(&c->mu);
    if (teardown(c, in, out, 2, 2) != 0) fprintf(stderr, "flush-race teardown rc\n");
    return ret;
}

int main(int argc, char **argv)
{
    Ctx c;
    int rc;
    if (argc != 2) {
        fprintf(stderr, "usage: %s input-dedup|output-dedup|flush-gen|flush-race\n", argv[0]);
        return 2;
    }
    if (OMX_Init() != 0) return 3;
    if (!strcmp(argv[1], "input-dedup"))
        rc = test_input_dedup(&c);
    else if (!strcmp(argv[1], "output-dedup"))
        rc = test_output_dedup(&c);
    else if (!strcmp(argv[1], "flush-gen"))
        rc = test_flush_gen(&c);
    else if (!strcmp(argv[1], "flush-race"))
        rc = test_flush_race(&c);
    else
        rc = 2;
    fprintf(stderr, "SELFTEST %s %s rc=%d\n", argv[1], rc == 0 ? "PASS" : "FAIL", rc);
    return rc != 0;
}
