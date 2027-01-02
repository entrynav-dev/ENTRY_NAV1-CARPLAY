/*
 * jack_meter - briefly connect to two JACK source ports and report peak/RMS.
 *
 * usage: jack_meter SECONDS SOURCE_PORT_L SOURCE_PORT_R
 *
 * No JACK headers are needed: the client API is loaded at runtime from
 * libjack.so.0 and only the small C ABI surface needed here is declared.
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

typedef void jack_client_t;
typedef void jack_port_t;
typedef uint32_t jack_nframes_t;
typedef int (*JackProcessCallback)(jack_nframes_t, void *);
typedef jack_port_t *(*jack_port_register_fn)(jack_client_t *, const char *,
                                              const char *, unsigned long,
                                              unsigned long);
typedef void *(*jack_port_get_buffer_fn)(jack_port_t *, uint32_t);

#define JACK_DEFAULT_AUDIO_TYPE "32 bit float mono audio"
#define JackNoStartServer 0x01
#define JackPortIsInput 0x01

typedef void (*JackErrorFunction)(const char *);

static jack_port_t *g_left;
static jack_port_t *g_right;
static jack_port_get_buffer_fn g_get_buffer;
static int g_float_samples;
static volatile double g_peak;
static volatile double g_sumsq;
static volatile unsigned long long g_samples;

static void error_cb(const char *msg)
{
    fprintf(stderr, "jack_error: %s\n", msg ? msg : "(null)");
}

static int process_cb(jack_nframes_t nframes, void *arg)
{
    const void *lraw;
    const void *rraw;
    uint32_t i;
    (void)arg;
    lraw = g_get_buffer(g_left, nframes);
    rraw = g_get_buffer(g_right, nframes);
    if (!lraw || !rraw)
        return 0;
    for (i = 0; i < nframes; i++) {
        double lv, rv, a, b;
        if (g_float_samples) {
            lv = (double)((const float *)lraw)[i];
            rv = (double)((const float *)rraw)[i];
        } else {
            lv = (double)((const int16_t *)lraw)[i] / 32768.0;
            rv = (double)((const int16_t *)rraw)[i] / 32768.0;
        }
        a = fabs(lv);
        b = fabs(rv);
        if (a > g_peak) g_peak = a;
        if (b > g_peak) g_peak = b;
        g_sumsq += lv * lv + rv * rv;
    }
    g_samples += nframes;
    return 0;
}

int main(int argc, char **argv)
{
    void *lib;
    jack_client_t *client;
    jack_port_t *pl, *pr;
    jack_port_t *src_l;
    int status = 0;
    int seconds;
    const char *client_name;
    const char *type_name;
    char name[64];
    jack_port_register_fn port_register;
    jack_port_get_buffer_fn port_get_buffer;
    jack_client_t *(*client_open)(const char *, int, int *, ...);
    int (*set_cb)(jack_client_t *, JackProcessCallback, void *);
    const char *(*port_name)(const jack_port_t *);
    int (*connect_fn)(jack_client_t *, const char *, const char *);
    int (*activate)(jack_client_t *);
    jack_port_t *(*port_by_name)(jack_client_t *, const char *);
    const char *(*port_type)(const jack_port_t *);
    void (*set_error_fn)(JackErrorFunction);
    int rc;

    if (argc != 4) {
        fprintf(stderr, "usage: %s SECONDS SOURCE_PORT_L SOURCE_PORT_R\n", argv[0]);
        return 2;
    }
    seconds = atoi(argv[1]);
    if (seconds < 1 || seconds > 60)
        return 2;
    lib = dlopen("libjack.so.0", RTLD_NOW | RTLD_LOCAL);
    if (!lib) {
        fprintf(stderr, "dlopen libjack.so.0: %s\n", dlerror());
        return 3;
    }
#define LOAD(dst, type, sym) do { \
        *(void **)(&dst) = dlsym(lib, sym); \
        if (!dst) { fprintf(stderr, "missing %s\n", sym); return 3; } \
    } while (0)
    LOAD(client_open, jack_client_t *(*)(const char *, int, int *, ...), "jack_client_open");
    LOAD(set_cb, int (*)(jack_client_t *, JackProcessCallback, void *),
         "jack_set_process_callback");
    LOAD(port_register, jack_port_register_fn, "jack_port_register");
    LOAD(port_get_buffer, jack_port_get_buffer_fn, "jack_port_get_buffer");
    LOAD(port_name, const char *(*)(const jack_port_t *), "jack_port_name");
    LOAD(connect_fn, int (*)(jack_client_t *, const char *, const char *),
         "jack_connect");
    LOAD(activate, int (*)(jack_client_t *), "jack_activate");
    LOAD(port_by_name, jack_port_t *(*)(jack_client_t *, const char *),
         "jack_port_by_name");
    LOAD(port_type, const char *(*)(const jack_port_t *), "jack_port_type");
    LOAD(set_error_fn, void (*)(JackErrorFunction), "jack_set_error_function");
#undef LOAD
    g_get_buffer = port_get_buffer;
    set_error_fn(error_cb);

    snprintf(name, sizeof(name), "carplay_meter_%d", (int)getpid());
    client_name = name;
    client = client_open(client_name, JackNoStartServer, &status, NULL);
    if (!client) {
        fprintf(stderr, "jack_client_open failed status=0x%x\n", (unsigned)status);
        return 4;
    }
    if (set_cb(client, process_cb, NULL) != 0) {
        fprintf(stderr, "jack_set_process_callback failed\n");
        return 5;
    }
    src_l = port_by_name(client, argv[2]);
    type_name = src_l ? port_type(src_l) : NULL;
    fprintf(stderr, "source type: %s\n", type_name ? type_name : "(not found)");
    g_float_samples = type_name && strstr(type_name, "float") != NULL;
    pl = port_register(client, "in_L", type_name ? type_name : JACK_DEFAULT_AUDIO_TYPE,
                       JackPortIsInput, 0);
    fprintf(stderr, "register L -> %p\n", (void *)pl);
    pr = port_register(client, "in_R", type_name ? type_name : JACK_DEFAULT_AUDIO_TYPE,
                       JackPortIsInput, 0);
    fprintf(stderr, "register R -> %p\n", (void *)pr);
    if (!pl || !pr) {
        fprintf(stderr, "jack_port_register failed\n");
        return 5;
    }
    g_left = pl;
    g_right = pr;
    if (activate(client) != 0) {
        fprintf(stderr, "jack_activate failed\n");
        return 6;
    }
    rc = connect_fn(client, argv[2], port_name(pl));
    fprintf(stderr, "connect L %s -> %s: %d\n", argv[2], port_name(pl), rc);
    rc = connect_fn(client, argv[3], port_name(pr));
    fprintf(stderr, "connect R %s -> %s: %d\n", argv[3], port_name(pr), rc);
    sleep((unsigned)seconds);
    fprintf(stderr, "RESULT seconds=%d samples=%llu peak=%.6f rms=%.6f\n",
            seconds, g_samples, g_peak,
            g_samples ? sqrt(g_sumsq / (2.0 * (double)g_samples)) : 0.0);
    fflush(stderr);
    _exit(0);
}
