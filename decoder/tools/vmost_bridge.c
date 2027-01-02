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
 * Audio routing is an explicit, gated one-shot action.  The legacy "audio"
 * third argument is rejected (ignored with a warning) because it sent the
 * obsolete PhysicalAllocate function 0x0100 with the wrong op type and
 * payload.  A caller must pass every value:
 *
 *   --audio-alloc <source> <edsp-cmd> <handle>
 *       PhysicalAllocateEvo: FBlock 0xF4, instance 1, function 0x0107,
 *       op 6 (StartResultAck), 5-byte payload [handle u16][source u16][cmd u8]
 *   --audio-dealloc <source> <handle>
 *       PhysicalDeallocate: FBlock 0xF4, instance 1, function 0x0101,
 *       op 6, 4-byte payload [handle u16][source u16]
 *
 * No audio message is sent at startup unless one of these options is given.
 *
 * usage: vmost_bridge [inject-fifo|-] [exit-request-file|-]
 *                     [--audio-alloc SOURCE EDSP HNDL | --audio-dealloc SOURCE HNDL]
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
#define F4_ALLOC_EVO 0x0107u
#define F4_DEALLOCATE 0x0101u
#define VM_OP_STARTRESULT_ACK 0x06u
#define VM_OP_ERROR_ACK 0x09u
#define VM_OP_PROCESSING_ACK 0x0au
#define VM_OP_RESULT 0x0cu
#define VM_OP_RESULT_ACK 0x0du
#define F4_EDSP_CMD_MAX 0x83u

struct audio_action {
    int set;
    int is_alloc;
    uint16_t source;
    uint8_t edsp_cmd;
    uint16_t handle;
};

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
static unsigned long g_f4_replies;
static struct audio_action g_audio_action;
static volatile sig_atomic_t g_terminate;

static void usage(FILE *out, const char *name)
{
    fprintf(out,
            "usage: %s [inject-fifo|-] [exit-request-file|-]\n"
            "       %s ... --audio-alloc <source> <edsp-cmd> <handle>\n"
            "       %s ... --audio-dealloc <source> <handle>\n"
            "No audio action is sent unless an option is given.  Numbers may be decimal or 0x-prefixed.\n",
            name, name, name);
}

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

static const char *op_name(uint32_t op)
{
    switch (op) {
    case VM_OP_ERROR_ACK: return "ErrorAck";
    case VM_OP_PROCESSING_ACK: return "ProcessingAck";
    case VM_OP_RESULT: return "Result";
    case VM_OP_RESULT_ACK: return "ResultAck";
    default: return "unknown";
    }
}

static void log_f4_message(uint8_t inst, uint16_t fkt, uint32_t op,
                           const uint8_t *data, uint16_t len)
{
    char hex[3 * 64 + 4];
    size_t off = 0;
    unsigned i, show = len < 64 ? len : 64;

    hex[0] = '\0';
    for (i = 0; i < show; i++) {
        int n = snprintf(hex + off, sizeof(hex) - off, "%s%02x", i ? " " : "", data[i]);
        if (n < 0 || (size_t)n >= sizeof(hex) - off)
            break;
        off += (size_t)n;
    }
    if (len > show)
        snprintf(hex + off, sizeof(hex) - off, " ...");
    g_f4_replies++;
    fprintf(stderr,
            "vmost_bridge: F4.%02x.%03x reply op=0x%02x(%s) len=%u data=[%s]",
            inst, (unsigned)fkt, (unsigned)op, op_name(op), (unsigned)len, hex);
    if (op == VM_OP_ERROR_ACK && len >= 3) {
        fprintf(stderr, " handle=0x%04x error=0x%02x",
                (unsigned)le16(data), (unsigned)data[2]);
    } else if (op == VM_OP_PROCESSING_ACK && len >= 2) {
        fprintf(stderr, " handle=0x%04x", (unsigned)le16(data));
    } else if (op == VM_OP_RESULT_ACK && len >= 4) {
        fprintf(stderr, " handle=0x%04x value=0x%04x",
                (unsigned)le16(data), (unsigned)le16(data + 2));
    }
    fputc('\n', stderr);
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
    if (len > 4096 || (len && !data)) return;
    if (fblock == FB_AUDIO_ROUTE) {
        log_f4_message(inst, fkt, op, data, len);
        return;
    }
    if (fblock != FB_CONTROLLER) return;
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

static int send_audio_alloc_evo(uint16_t source, uint8_t edsp_cmd, uint16_t handle)
{
    uint8_t data[5];
    struct vmost_out m;
    int rc;
    data[0] = (uint8_t)(handle & 0xff);
    data[1] = (uint8_t)(handle >> 8);
    data[2] = (uint8_t)(source & 0xff);
    data[3] = (uint8_t)(source >> 8);
    data[4] = edsp_cmd;
    memset(&m, 0, sizeof(m));
    m.addr = 0;
    m.fblock = FB_AUDIO_ROUTE;
    m.inst = 0x01;
    m.fkt = F4_ALLOC_EVO;
    m.op = VM_OP_STARTRESULT_ACK;
    m.len = sizeof(data);
    m.data = data;
    rc = vm_send ? vm_send(&m) : -1;
    fprintf(stderr,
            "vmost_bridge: F4.01.%03x PhysicalAllocateEvo op=6 source=0x%04x edsp=0x%02x handle=0x%04x -> %s\n",
            (unsigned)F4_ALLOC_EVO, (unsigned)source, (unsigned)edsp_cmd,
            (unsigned)handle, rc ? "refused/error" : "sent");
    return rc;
}

static int send_audio_deallocate(uint16_t source, uint16_t handle)
{
    uint8_t data[4];
    struct vmost_out m;
    int rc;
    data[0] = (uint8_t)(handle & 0xff);
    data[1] = (uint8_t)(handle >> 8);
    data[2] = (uint8_t)(source & 0xff);
    data[3] = (uint8_t)(source >> 8);
    memset(&m, 0, sizeof(m));
    m.addr = 0;
    m.fblock = FB_AUDIO_ROUTE;
    m.inst = 0x01;
    m.fkt = F4_DEALLOCATE;
    m.op = VM_OP_STARTRESULT_ACK;
    m.len = sizeof(data);
    m.data = data;
    rc = vm_send ? vm_send(&m) : -1;
    fprintf(stderr,
            "vmost_bridge: F4.01.%03x PhysicalDeallocate op=6 source=0x%04x handle=0x%04x -> %s\n",
            (unsigned)F4_DEALLOCATE, (unsigned)source, (unsigned)handle,
            rc ? "refused/error" : "sent");
    return rc;
}

static int parse_number(const char *s, unsigned long max, unsigned long *out)
{
    char *end = NULL;
    unsigned long v;
    if (!s || !*s || *s == '-')
        return -1;
    errno = 0;
    v = strtoul(s, &end, 0);
    if (errno != 0 || end == s || *end != '\0' || v > max)
        return -1;
    *out = v;
    return 0;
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
    unsigned long value;
    int argi;

    signal(SIGPIPE, SIG_IGN);
    signal(SIGTERM, handle_term);
    signal(SIGINT, handle_term);
    if (argc >= 2) g_fifo = argv[1];
    if (argc >= 3) g_exit_file = argv[2];
    for (argi = 3; argi < argc; argi++) {
        if (strcmp(argv[argi], "audio") == 0) {
            fprintf(stderr,
                    "vmost_bridge: legacy 'audio' argument ignored; no audio action is sent. "
                    "Use --audio-alloc/--audio-dealloc with explicit parameters.\n");
        } else if (strcmp(argv[argi], "--audio-alloc") == 0) {
            if (g_audio_action.set || argi + 3 >= argc) {
                usage(stderr, argv[0]);
                return 64;
            }
            if (parse_number(argv[argi + 1], 0xffffUL, &value) != 0)
                goto bad_audio_arg;
            g_audio_action.source = (uint16_t)value;
            if (parse_number(argv[argi + 2], F4_EDSP_CMD_MAX, &value) != 0)
                goto bad_audio_arg;
            g_audio_action.edsp_cmd = (uint8_t)value;
            if (parse_number(argv[argi + 3], 0xffffUL, &value) != 0)
                goto bad_audio_arg;
            g_audio_action.handle = (uint16_t)value;
            g_audio_action.set = 1;
            g_audio_action.is_alloc = 1;
            argi += 3;
        } else if (strcmp(argv[argi], "--audio-dealloc") == 0) {
            if (g_audio_action.set || argi + 2 >= argc) {
                usage(stderr, argv[0]);
                return 64;
            }
            if (parse_number(argv[argi + 1], 0xffffUL, &value) != 0)
                goto bad_audio_arg;
            g_audio_action.source = (uint16_t)value;
            if (parse_number(argv[argi + 2], 0xffffUL, &value) != 0)
                goto bad_audio_arg;
            g_audio_action.handle = (uint16_t)value;
            g_audio_action.set = 1;
            g_audio_action.is_alloc = 0;
            argi += 2;
        } else if (strcmp(argv[argi], "--help") == 0 || strcmp(argv[argi], "-h") == 0) {
            usage(stdout, argv[0]);
            return 0;
        } else {
            fprintf(stderr, "vmost_bridge: unknown argument: %s\n", argv[argi]);
            usage(stderr, argv[0]);
            return 64;
        }
    }
    if (0) {
bad_audio_arg:
        fprintf(stderr, "vmost_bridge: invalid audio parameter (source/handle 0..0xffff, edsp-cmd 0..0x83)\n");
        usage(stderr, argv[0]);
        return 64;
    }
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
    if (g_audio_action.set) {
        if (g_audio_action.is_alloc)
            send_audio_alloc_evo(g_audio_action.source, g_audio_action.edsp_cmd,
                                 g_audio_action.handle);
        else
            send_audio_deallocate(g_audio_action.source, g_audio_action.handle);
    }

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
    fprintf(stderr, "vmost_bridge: stopped raw=%lu events=%lu injected=%lu f4_replies=%lu\n",
            g_raw, g_events, g_injected, g_f4_replies);
    return 0;
}
