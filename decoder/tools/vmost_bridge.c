/*
 * vmost_bridge - turn EntryNav1 iDrive-controller events (vMOST FBlock 0xE5)
 * into OMX/RHMI term_key commands for the 130.026.001 CarPlay daemon.
 *
 * This is a workaround for the 130 HMI plugin: vmostd hands every shadow
 * client a copy of the controller's messages, so the physical controls stay
 * usable even though the plugin does not receive them.  The bridge reads
 * the controller's function status and sends Get requests for the E5
 * functions it subscribes to.
 *
 * The optional third argument "audio" activates the A4A audio sources
 * 30/31 (FBlock 0xF4, instance 1, function 0x100) on startup and deactivates
 * them on MENU or SIGTERM.  This replaces the daemon's vMOST mode, which
 * rebooted the EntryNav1 under test when it was started.
 *
 * usage: vmost_bridge [inject-fifo|-] [exit-request-file|-] [audio]
 *
 * MENU writes the exit-request file; the supervisor/watchdog then restores
 * the stock HMI.  All other decoded keys become {"ev":"term_key",...} lines
 * for the RHMI diagnostic proxy's injection FIFO.
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define FB_CONTROLLER 0xe5u
#define FB_AUDIO_ROUTE 0xf4u
#define AUDIO_SOURCE_MAIN 0x1eu
#define AUDIO_SOURCE_MIX 0x1fu

struct vmost_out {
    uint16_t addr;
    uint8_t fblock, inst;
    uint16_t fkt, reserved;
    uint32_t op;
    uint16_t len, reserved2;
    const uint8_t *data;
    uint32_t channel;
};

static int (*vm_connect)(void (*)(void *, void *), void *, int);
static int (*vm_shadow_register)(uint8_t, uint8_t);
static int (*vm_shadow_deregister)(uint8_t, uint8_t);
static int (*vm_fd_get)(int *);
static int (*vm_process)(void);
static int (*vm_send)(void *);
static int (*vm_disconnect)(void);

static const char *g_fifo = "/tmp/carplay130-sw/rhmi-inject.fifo";
static const char *g_exit_file = "/tmp/carplay130-sw/exit-request";
static int g_exit_requested;
static int g_old_pos = -1;
static int g_old_push;
static int g_old_tilt;
static unsigned char g_old_keys[7];
static unsigned long g_events;
static unsigned long g_injected;
static unsigned long g_raw;
static int g_audio_route;
static int g_audio_attempted;
static int g_audio_active;
static volatile sig_atomic_t g_terminate;

static void audio_set(int active);

static void handle_term(int sig)
{
    (void)sig;
    g_terminate = 1;
}

static long long now_ms(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)ts.tv_sec * 1000LL + ts.tv_nsec / 1000000LL;
}

static uint16_t le16(const uint8_t *p)
{
    return (uint16_t)(p[0] | ((uint16_t)p[1] << 8));
}

static uint32_t le32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

static void emit_key(unsigned code, const char *why)
{
    char line[160];
    int fd;
    size_t off, n;

    g_events++;
    if (g_exit_requested) {
        fprintf(stderr, "vmost_bridge: suppressed %s (exit requested)\n", why);
        return;
    }
    snprintf(line, sizeof(line),
             "{\"ev\":\"term_key\",\"code\":%u,\"pressed\":1,\"long\":0}\n", code);
    fprintf(stderr, "vmost_bridge: t=%lld EVENT %s -> code=%u\n",
            now_ms(), why, code);
    if (strcmp(g_fifo, "-") == 0)
        return;
    fd = open(g_fifo, O_WRONLY | O_NONBLOCK | O_CLOEXEC);
    if (fd < 0) {
        fprintf(stderr, "vmost_bridge: open %s failed: %s\n", g_fifo, strerror(errno));
        return;
    }
    off = 0;
    n = strlen(line);
    while (off < n) {
        ssize_t w = write(fd, line + off, n - off);
        if (w < 0) {
            if (errno == EINTR) continue;
            fprintf(stderr, "vmost_bridge: write fifo failed: %s\n", strerror(errno));
            break;
        }
        off += (size_t)w;
    }
    close(fd);
    g_injected++;
}

static void request_exit(const char *why)
{
    int fd;
    if (g_exit_requested) return;
    g_exit_requested = 1;
    fprintf(stderr, "vmost_bridge: t=%lld EXIT REQUEST (%s)\n", now_ms(), why);
    audio_set(0);
    if (strcmp(g_exit_file, "-") == 0) return;
    fd = open(g_exit_file, O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0644);
    if (fd < 0) {
        fprintf(stderr, "vmost_bridge: open %s failed: %s\n", g_exit_file, strerror(errno));
        return;
    }
    {
        ssize_t wr = write(fd, "MENU\n", 5);
        (void)wr;
    }
    close(fd);
}

static int tilt_code(unsigned bits)
{
    switch (bits) {
    case 1: return 8;   /* up */
    case 4: return 9;   /* down */
    case 8: return 10;  /* left */
    case 2: return 11;  /* right */
    default: return 0;
    }
}

static void handle_older_c20(const uint8_t *p, unsigned n)
{
    int down;
    unsigned i;
    if (n < 7) return;
    if (p[2] == 0xff || p[3] > 2) return;
    down = p[3] != 0;

    if (p[5] == 0x1e && p[6] == 1) {
        if (down != g_old_push) {
            g_old_push = down;
            if (down) emit_key(1, "push");
            else fprintf(stderr, "vmost_bridge: push release\n");
        }
        return;
    }
    if (p[5] == 0x1d) {
        int code = down && p[4] ? tilt_code(p[4]) : 0;
        if (code != g_old_tilt) {
            g_old_tilt = code;
            if (code) emit_key((unsigned)code, code == 8 ? "tilt up" : code == 9 ? "tilt down" :
                                      code == 10 ? "tilt left" : "tilt right");
            else fprintf(stderr, "vmost_bridge: tilt release\n");
        }
        return;
    }
    if (p[5] == 0x00) {
        for (i = 0; i < 7; i++) {
            unsigned bit = 1u << i;
            int is_down;
            if (!(p[6] & bit)) {
                if (g_old_keys[i]) {
                    g_old_keys[i] = 0;
                    if (i == 0) fprintf(stderr, "vmost_bridge: MENU up\n");
                    else if (i == 1) fprintf(stderr, "vmost_bridge: BACK up\n");
                }
                continue;
            }
            is_down = down;
            if (is_down == g_old_keys[i]) continue;
            g_old_keys[i] = (unsigned char)is_down;
            if (!is_down) continue;
            if (i == 0) request_exit("MENU");
            else if (i == 1) emit_key(2, "BACK");
            else fprintf(stderr, "vmost_bridge: hardkey bit=0x%02x ignored\n", bit);
        }
    }
}

static void handle_older_c10(const uint8_t *p, unsigned n)
{
    int pos, delta;
    if (n < 7) return;
    if (p[2] == 0xff || p[5] != 0x1e) {
        g_old_pos = -1;
        return;
    }
    pos = (p[3] << 8) | p[4];
    if (p[6] || g_old_pos < 0) {
        g_old_pos = pos;
        return;
    }
    delta = (int)(int16_t)(uint16_t)(pos - g_old_pos);
    g_old_pos = pos;
    if (!delta) return;
    {
        int mag = delta < 0 ? -delta : delta;
        unsigned code;
        if (mag > 8) mag = 8;
        /* code 13 = one HID direction, 14 = the other; magnitude in high 16 bits */
        code = ((unsigned)mag << 16) | (delta > 0 ? 13u : 14u);
        emit_key(code, delta > 0 ? "turn right/+" : "turn left/-");
    }
}

static void on_message(void *msg, void *user)
{
    const uint8_t *b = (const uint8_t *)msg;
    uint8_t fblock, inst;
    uint16_t fkt, len;
    uint32_t op;
    const uint8_t *data;
    (void)user;
    if (!b) return;
    g_raw++;
    fblock = b[2];
    inst = b[3];
    fkt = le16(b + 4);
    op = le32(b + 8);
    len = le16(b + 12);
    memcpy(&data, b + 16, sizeof(data));
    if (fblock != FB_CONTROLLER) return;
    if (len > 4096 || (len && !data)) return;
    if (op != 0x0c) return;   /* Status */
    if (inst == 0x01 && fkt == 0xc20) {
        handle_older_c20(data, len);
    } else if (inst == 0x01 && fkt == 0xc10) {
        handle_older_c10(data, len);
    } else if (fkt != 0xc10 && fkt != 0xc20) {
        fprintf(stderr, "vmost_bridge: unsupported E5.%02x function %#x\n", inst, (unsigned)fkt);
    }
}

static void send_get(uint8_t inst, uint16_t fkt)
{
    static const uint8_t none[4];
    struct vmost_out m;
    int rc;
    memset(&m, 0, sizeof(m));
    m.addr = 0xffff;
    m.fblock = FB_CONTROLLER;
    m.inst = inst;
    m.fkt = fkt;
    m.op = 1;   /* Get */
    m.len = 0;
    m.data = none;
    rc = vm_send ? vm_send(&m) : -1;
    fprintf(stderr, "vmost_bridge: Get E5.%02x.%03x -> %s\n", inst, (unsigned)fkt,
            rc ? "refused/error" : "sent");
}

static int send_audio_source(uint8_t source, int active)
{
    uint8_t data[1];
    struct vmost_out m;
    int rc;
    data[0] = source;
    memset(&m, 0, sizeof(m));
    m.addr = 0;
    m.fblock = FB_AUDIO_ROUTE;
    m.inst = 0x01;
    m.fkt = active ? 0x0100 : 0x0101;
    m.op = 0;
    m.len = 1;
    m.data = data;
    rc = vm_send ? vm_send(&m) : -1;
    fprintf(stderr, "vmost_bridge: audio source 0x%02x %s -> %s\n", source,
            active ? "activate" : "deactivate", rc ? "refused/error" : "sent");
    return rc;
}

static void audio_set(int active)
{
    if (!g_audio_route)
        return;
    if (active) {
        g_audio_attempted = 1;
        send_audio_source(AUDIO_SOURCE_MAIN, 1);
        send_audio_source(AUDIO_SOURCE_MIX, 1);
        g_audio_active = 1;
    } else if (g_audio_attempted) {
        send_audio_source(AUDIO_SOURCE_MIX, 0);
        send_audio_source(AUDIO_SOURCE_MAIN, 0);
        g_audio_active = 0;
    }
}

static int load_vmost(void)
{
    static const char *paths[] = {"libvmostclient.so.1", "/usr/lib/libvmostclient.so.1"};
    void *lib = NULL;
    unsigned i;
    for (i = 0; i < sizeof(paths) / sizeof(paths[0]); i++) {
        lib = dlopen(paths[i], RTLD_NOW | RTLD_LOCAL);
        if (lib) {
            fprintf(stderr, "vmost_bridge: %s loaded\n", paths[i]);
            break;
        }
    }
    if (!lib) {
        fprintf(stderr, "vmost_bridge: libvmostclient.so.1 not loadable: %s\n", dlerror());
        return -1;
    }
#define LOAD(name, var) do { *(void **)(&var) = dlsym(lib, name); if (!(var)) { \
        fprintf(stderr, "vmost_bridge: missing %s\n", name); return -1; } } while (0)
    LOAD("vmostConnect", vm_connect);
    LOAD("vmostFblockShadowRegister", vm_shadow_register);
    LOAD("vmostFblockShadowDeregister", vm_shadow_deregister);
    LOAD("vmostFileDescriptorGet", vm_fd_get);
    LOAD("vmostProcessMessages", vm_process);
    LOAD("vmostMostMsgSend", vm_send);
    LOAD("vmostDisconnect", vm_disconnect);
#undef LOAD
    return 0;
}

int main(int argc, char **argv)
{
    static const uint8_t insts[] = {0x01, 0x03, 0x05};
    int fd = -1, rc;
    unsigned registered = 0, i;

    signal(SIGPIPE, SIG_IGN);
    signal(SIGTERM, handle_term);
    signal(SIGINT, handle_term);
    if (argc >= 2) g_fifo = argv[1];
    if (argc >= 3) g_exit_file = argv[2];
    if (argc >= 4 && strcmp(argv[3], "audio") == 0) g_audio_route = 1;
    if (load_vmost() != 0) return 2;
    memset(&g_old_keys, 0, sizeof(g_old_keys));
    g_old_pos = -1;

    rc = vm_connect(on_message, NULL, 0);
    fprintf(stderr, "vmost_bridge: vmostConnect -> %d\n", rc);
    if (rc != 0) return 3;
    if (vm_fd_get(&fd) != 0 || fd < 0) {
        fprintf(stderr, "vmost_bridge: vmostFileDescriptorGet failed\n");
        return 4;
    }
    fprintf(stderr, "vmost_bridge: fd=%d reading=%s exit=%s\n", fd, g_fifo, g_exit_file);
    for (i = 0; i < sizeof(insts) / sizeof(insts[0]); i++) {
        rc = vm_shadow_register(FB_CONTROLLER, insts[i]);
        fprintf(stderr, "vmost_bridge: shadow E5.%02x -> %d\n", insts[i], rc);
        if (rc == 0) registered++;
    }
    if (!registered) {
        fprintf(stderr, "vmost_bridge: no controller shadow registered\n");
        return 5;
    }
    send_get(0x01, 0xc10);
    send_get(0x01, 0xc20);
    send_get(0x03, 0xc46);
    send_get(0x03, 0xc47);
    send_get(0x03, 0xc4f);
    fprintf(stderr, "vmost_bridge: READY t=%lld\n", now_ms());
    audio_set(1);

    while (!g_exit_requested && !g_terminate) {
        struct pollfd pfd;
        pfd.fd = fd;
        pfd.events = POLLIN;
        pfd.revents = 0;
        rc = poll(&pfd, 1, 100);
        if (rc < 0) {
            if (errno == EINTR) continue;
            fprintf(stderr, "vmost_bridge: poll failed: %s\n", strerror(errno));
            break;
        }
        if (rc > 0 && (pfd.revents & (POLLERR | POLLHUP | POLLNVAL))) {
            fprintf(stderr, "vmost_bridge: vmostd closed the connection\n");
            break;
        }
        if (rc > 0 && (pfd.revents & POLLIN)) {
            if (vm_process() != 0) {
                fprintf(stderr, "vmost_bridge: vmostProcessMessages failed\n");
                break;
            }
        }
    }
    if (g_audio_active)
        audio_set(0);
    fprintf(stderr, "vmost_bridge: stopped raw=%lu events=%lu injected=%lu\n",
            g_raw, g_events, g_injected);
    return 0;
}
