/*
 * Offline mock of libvmostclient.so.1 for the vmost_bridge host tests.
 * It records every vmostMostMsgSend call verbatim and can deliver a
 * pre-recorded list of incoming vMOST frames through the event callback.
 * It never talks to vmostd or any real hardware.
 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

struct vmost_out {
    uint16_t addr;
    uint8_t fblock, inst;
    uint16_t fkt, reserved;
    uint32_t op;
    uint16_t len, reserved2;
    const uint8_t *data;
    uint32_t channel;
};

static void (*g_cb)(void *, void *);
static void *g_user;
static int g_pipe[2] = {-1, -1};
static FILE *g_log;
static int g_rx_loaded;

struct rx_frame {
    uint8_t *buf;
    size_t size;
    struct rx_frame *next;
};
static struct rx_frame *g_rx_head, *g_rx_tail;

static void hex_line(FILE *f, const uint8_t *p, size_t n)
{
    size_t i;
    for (i = 0; i < n; i++)
        fprintf(f, "%02x", p[i]);
}

static int hexval(int c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static void load_rx_file(void)
{
    const char *path = getenv("BRIDGE_MOCK_RX");
    FILE *f;
    char line[8192];
    if (g_rx_loaded)
        return;
    g_rx_loaded = 1;
    if (!path || !*path)
        return;
    f = fopen(path, "r");
    if (!f)
        return;
    while (fgets(line, sizeof(line), f)) {
        size_t n = strlen(line), i, len;
        uint8_t *raw;
        struct rx_frame *fr;
        while (n && (line[n - 1] == '\n' || line[n - 1] == '\r'))
            line[--n] = '\0';
        if (n < 48 || (n & 1))
            continue;
        raw = malloc(n / 2);
        if (!raw)
            break;
        for (i = 0; i < n / 2; i++) {
            int hi = hexval(line[i * 2]), lo = hexval(line[i * 2 + 1]);
            if (hi < 0 || lo < 0)
                break;
            raw[i] = (uint8_t)((hi << 4) | lo);
        }
        if (i != n / 2) {
            free(raw);
            continue;
        }
        len = (size_t)(raw[12] | (raw[13] << 8));
        if (len > 4096 || n / 2 != 24 + len) {
            free(raw);
            continue;
        }
        fr = calloc(1, sizeof(*fr));
        if (!fr) {
            free(raw);
            break;
        }
        fr->buf = raw;
        fr->size = n / 2;
        if (g_rx_tail) {
            g_rx_tail->next = fr;
            g_rx_tail = fr;
        } else {
            g_rx_head = g_rx_tail = fr;
        }
    }
    fclose(f);
}

int vmostConnect(void (*cb)(void *, void *), void *user, int flags)
{
    const char *log_path = getenv("BRIDGE_MOCK_LOG");
    (void)flags;
    g_cb = cb;
    g_user = user;
    if (pipe(g_pipe) != 0)
        return -1;
    (void)fcntl(g_pipe[0], F_SETFL, fcntl(g_pipe[0], F_GETFL, 0) | O_NONBLOCK);
    g_log = fopen(log_path && *log_path ? log_path : "mock-sent.log", "w");
    if (!g_log)
        return -1;
    load_rx_file();
    fflush(g_log);
    return 0;
}

int vmostFblockShadowRegister(uint8_t fblock, uint8_t inst)
{
    (void)fblock;
    (void)inst;
    return 0;
}

int vmostFblockShadowDeregister(uint8_t fblock, uint8_t inst)
{
    (void)fblock;
    (void)inst;
    return 0;
}

int vmostFileDescriptorGet(int *fd)
{
    if (!fd || g_pipe[0] < 0)
        return -1;
    *fd = g_pipe[0];
    return 0;
}

int vmostMostMsgSend(void *msg)
{
    const struct vmost_out *m = (const struct vmost_out *)msg;
    uint8_t hdr[24];
    if (!m || !g_log)
        return -1;
    /* Rebuild the canonical 24-byte target wire header.  On the 64-bit host
     * the C struct has an 8-byte pointer and padding, so logging its memory
     * directly would not represent the 32-bit ARM vmost_out ABI. */
    memset(hdr, 0, sizeof(hdr));
    hdr[0] = (uint8_t)(m->addr & 0xff);
    hdr[1] = (uint8_t)(m->addr >> 8);
    hdr[2] = m->fblock;
    hdr[3] = m->inst;
    hdr[4] = (uint8_t)(m->fkt & 0xff);
    hdr[5] = (uint8_t)(m->fkt >> 8);
    hdr[6] = (uint8_t)(m->reserved & 0xff);
    hdr[7] = (uint8_t)(m->reserved >> 8);
    hdr[8] = (uint8_t)(m->op & 0xff);
    hdr[9] = (uint8_t)((m->op >> 8) & 0xff);
    hdr[10] = (uint8_t)((m->op >> 16) & 0xff);
    hdr[11] = (uint8_t)((m->op >> 24) & 0xff);
    hdr[12] = (uint8_t)(m->len & 0xff);
    hdr[13] = (uint8_t)(m->len >> 8);
    hdr[14] = (uint8_t)(m->reserved2 & 0xff);
    hdr[15] = (uint8_t)(m->reserved2 >> 8);
    /* bytes 16..19 are the runtime data pointer on ARM; zero placeholder */
    hdr[20] = (uint8_t)(m->channel & 0xff);
    hdr[21] = (uint8_t)((m->channel >> 8) & 0xff);
    hdr[22] = (uint8_t)((m->channel >> 16) & 0xff);
    hdr[23] = (uint8_t)((m->channel >> 24) & 0xff);
    fprintf(g_log, "SEND hdr=");
    hex_line(g_log, hdr, sizeof(hdr));
    fprintf(g_log, " payload=");
    if (m->len && m->data)
        hex_line(g_log, m->data, m->len);
    fputc('\n', g_log);
    fflush(g_log);
    if (m->fblock == 0xf4 && g_pipe[1] >= 0) {
        /* Wake the bridge's poll loop so it calls vmostProcessMessages. */
        uint8_t b = 1;
        (void)write(g_pipe[1], &b, 1);
    }
    return 0;
}

int vmostProcessMessages(void)
{
    uint8_t drain[64];
    while (read(g_pipe[0], drain, sizeof(drain)) > 0)
        ;
    while (g_rx_head) {
        struct rx_frame *fr = g_rx_head;
        g_rx_head = fr->next;
        if (!g_rx_head)
            g_rx_tail = NULL;
        if (g_cb && fr->size >= 24) {
            /* Deliver a host-ABI header: an 8-byte data pointer at offset 16.
             * The bridge reads sizeof(const uint8_t *) bytes there; the target
             * ARM build reads the 4-byte pointer at the same offset. */
            uint8_t *host = calloc(1, 32);
            uint8_t *p = fr->buf + 24;
            if (host) {
                memcpy(host, fr->buf, 16);
                memcpy(host + 16, &p, sizeof(p));
                g_cb(host, g_user);
                free(host);
            }
        }
        free(fr->buf);
        free(fr);
    }
    return 0;
}

int vmostDisconnect(void)
{
    if (g_log) {
        fclose(g_log);
        g_log = NULL;
    }
    return 0;
}
