/* carplay-en1: the EntryNav1's touchscreen to CarPlay (--touch), and read-only looks at it (--touch-probe/--touch-sniff).
 * SPDX-License-Identifier: GPL-3.0-only
 *
 * The EntryNav1's touch panel is an evdev device: the kernel image carries panjit_touch, the rootfs has no tslib and
 * no HMI touch UDP receiver like the EntryEvo (UDP 30567). The stock HMI reads /dev/input/event* directly.
 * What this file does:
 *   - find the touch event device by its EV_ABS (ABS_X/ABS_Y or ABS_MT_POSITION_X/Y) and EV_KEY (BTN_TOUCH or
 *     BTN_TOOL_FINGER) capabilities (EVIOCGBIT), never by a fixed event number;
 *   - read struct input_event (16 bytes on 32-bit ARM: timeval + type + code + value);
 *   - single-touch ABS_X/ABS_Y + BTN_TOUCH, or multi-touch protocol B (ABS_MT_SLOT / ABS_MT_TRACKING_ID /
 *     ABS_MT_POSITION_X/Y) if the device has them;
 *   - scale the panel's raw range (EVIOCGABS min/max) to the CarPlay screen (g_opt.width/height, minus the left margin
 *     as in cp_touch_evo.c);
 *   - while CarPlay is on the screen (--touch), EVIOCGRAB the device so the HMI does not get the touches too; the grab
 *     ends when the process closes the fd or dies. EN1_TOUCH_GRAB=0 keeps it shared.
 * To CarPlay: the same touchscreen HID device as cp_touch_evo.c (xcertplay layout: two contacts of
 * [id][tip][x u16][y u16], little endian), airplay_hid(HID_TOUCH, ...).
 *
 * Nothing here was run on a head unit yet: the event device name and axis ranges are unknown until the bench.
 * --touch-probe SECONDS is read only and does not grab.
 */
#include <errno.h>
#include <fcntl.h>
#include <linux/input.h>
#include <poll.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <unistd.h>
#include "cp.h"
#include "en1_hal.h"

#ifndef EVIOCGRAB
#define EVIOCGRAB _IOW('E', 0x90, int)
#endif

struct slot {
    int id, down, x, y;
};

static struct {
    int fd;
    char name[128];
    int have_mt, have_btn_touch, have_tool_finger;
    int minx, maxx, miny, maxy;
    struct slot slot[2];
    int current;       /* ABS_MT_SLOT */
    int raw_x, raw_y;
    int have_xy;
} g_t;

static int g_on, g_run;
static pthread_t g_thread;

/* ---- helpers ---- */

static int has_bit(const unsigned long* bits, int bit)
{
    return (bits[bit / (8 * (int)sizeof(unsigned long))] >> (bit % (8 * (int)sizeof(unsigned long)))) & 1UL;
}

static int abs_range(int fd, int code, int* min, int* max)
{
    struct input_absinfo a;
    if (ioctl(fd, EVIOCGABS(code), &a) < 0)
        return -1;
    *min = a.minimum;
    *max = a.maximum;
    return 0;
}

static int read_name(int fd, char* out, unsigned size)
{
    char buf[256];
    int n = ioctl(fd, EVIOCGNAME(sizeof(buf) - 1), buf);
    if (n < 0)
        return -1;
    buf[n] = 0;
    snprintf(out, size, "%s", buf);
    return 0;
}

static int is_touch(int fd)
{
    unsigned long evb[4] = {0}, absb[8] = {0}, keyb[8] = {0};
    int x, y;
    if (ioctl(fd, EVIOCGBIT(0, sizeof(evb)), evb) < 0)
        return 0;
    if (!has_bit(evb, EV_ABS) || !has_bit(evb, EV_KEY))
        return 0;
    if (ioctl(fd, EVIOCGBIT(EV_ABS, sizeof(absb)), absb) < 0 ||
        ioctl(fd, EVIOCGBIT(EV_KEY, sizeof(keyb)), keyb) < 0)
        return 0;
    x = has_bit(absb, ABS_X) || has_bit(absb, ABS_MT_POSITION_X);
    y = has_bit(absb, ABS_Y) || has_bit(absb, ABS_MT_POSITION_Y);
    if (!x || !y)
        return 0;
    return has_bit(keyb, BTN_TOUCH) || has_bit(keyb, BTN_TOOL_FINGER) || has_bit(absb, ABS_MT_TRACKING_ID);
}

/* /dev/input/event0..31; the first touch device wins; -1 if none */
static int open_touch(char* name, unsigned size)
{
    unsigned i;
    for (i = 0; i < 32; ++i) {
        char path[64];
        int fd;
        snprintf(path, sizeof(path), "/dev/input/event%u", i);
        fd = open(path, O_RDONLY | O_NONBLOCK);
        if (fd < 0)
            continue;
        if (!is_touch(fd)) {
            close(fd);
            continue;
        }
        snprintf(name, size, "/dev/input/event%u", i);
        return fd;
    }
    return -1;
}

int en1_scale_axis(int value, int min, int max, int screen)
{
    long long s;
    if (screen < 1)
        screen = 1;
    if (max <= min)
        return value;
    s = (long long)(value - min) * screen / (long long)(max - min);
    if (s < 0)
        s = 0;
    if (s > screen - 1)
        s = screen - 1;
    return (int)s;
}

static int scale(int v, int min, int max, int screen)
{
    return en1_scale_axis(v, min, max, screen);
}

static int scale_x(int v)
{
    const int m = g_opt.margin_x > 0 ? g_opt.margin_x : 0;
    const int full = g_opt.screen_w > 0 ? g_opt.screen_w : g_opt.width + 2 * m;
    int x = scale(v, g_t.minx, g_t.maxx, full) - m;
    if (x < 0)
        x = 0;
    if (x > g_opt.width - 1)
        x = g_opt.width - 1;
    return x;
}

static void report(void)
{
    unsigned char r[12];
    int i;
    memset(r, 0, sizeof(r));
    for (i = 0; i < 2; ++i) {
        unsigned char* p = r + i * 6;
        p[0] = (unsigned char)i;
        p[1] = (unsigned char)(g_t.slot[i].down ? 1 : 0);
        p[2] = (unsigned char)g_t.slot[i].x;
        p[3] = (unsigned char)(g_t.slot[i].x >> 8);
        p[4] = (unsigned char)g_t.slot[i].y;
        p[5] = (unsigned char)(g_t.slot[i].y >> 8);
    }
    airplay_hid(HID_TOUCH, r, sizeof(r));
}

/* ---- one event ---- */

static void handle(const struct input_event* e, int verbose)
{
    int changed = 0;
    if (e->type == EV_ABS) {
        switch (e->code) {
        case ABS_X:
            g_t.raw_x = e->value;
            g_t.have_xy = 1;
            g_t.slot[0].x = scale_x(e->value);
            g_t.slot[0].y = scale(g_t.raw_y, g_t.miny, g_t.maxy, g_opt.height);
            if (g_t.slot[0].down)
                changed = 1;
            break;
        case ABS_Y:
            g_t.raw_y = e->value;
            g_t.have_xy = 1;
            g_t.slot[0].x = scale_x(g_t.raw_x);
            g_t.slot[0].y = scale(e->value, g_t.miny, g_t.maxy, g_opt.height);
            if (g_t.slot[0].down)
                changed = 1;
            break;
        case ABS_MT_SLOT:
            g_t.current = e->value;
            break;
        case ABS_MT_POSITION_X:
            if (g_t.current >= 0 && g_t.current < 2) {
                g_t.slot[g_t.current].x = scale_x(e->value);
                if (g_t.slot[g_t.current].down)
                    changed = 1;
            }
            break;
        case ABS_MT_POSITION_Y:
            if (g_t.current >= 0 && g_t.current < 2) {
                g_t.slot[g_t.current].y = scale(e->value, g_t.miny, g_t.maxy, g_opt.height);
                if (g_t.slot[g_t.current].down)
                    changed = 1;
            }
            break;
        case ABS_MT_TRACKING_ID:
            if (g_t.current >= 0 && g_t.current < 2) {
                const int down = e->value >= 0;
                if (down != g_t.slot[g_t.current].down) {
                    g_t.slot[g_t.current].down = down;
                    changed = 1;
                }
            }
            break;
        default:
            break;
        }
    } else if (e->type == EV_KEY) {
        if (e->code == BTN_TOUCH || e->code == BTN_TOOL_FINGER) {
            const int down = e->value != 0;
            if (down != g_t.slot[0].down) {
                g_t.slot[0].down = down;
                if (down) {
                    g_t.slot[0].x = scale_x(g_t.raw_x);
                    g_t.slot[0].y = scale(g_t.raw_y, g_t.miny, g_t.maxy, g_opt.height);
                }
                changed = 1;
            }
        }
    }
    if (verbose) {
        if (e->type == EV_ABS && (e->code == ABS_X || e->code == ABS_Y || e->code == ABS_MT_POSITION_X ||
                                  e->code == ABS_MT_POSITION_Y || e->code == ABS_MT_TRACKING_ID))
            say("touch: abs %u = %d", e->code, e->value);
        else if (e->type == EV_KEY && (e->code == BTN_TOUCH || e->code == BTN_TOOL_FINGER))
            say("touch: key %u = %d", e->code, e->value);
    }
    if (changed && g_on && !verbose)
        report();
}

/* ---- --touch-probe / --touch-sniff (read only) ---- */

int touch_probe(int seconds)
{
    char name[128];
    int fd = open_touch(name, sizeof(name));
    long long end;
    struct pollfd pf;
    if (fd < 0) {
        say("touch: no evdev touch device under /dev/input (read only)");
        return -1;
    }
    read_name(fd, g_t.name, sizeof(g_t.name));
    if (abs_range(fd, ABS_X, &g_t.minx, &g_t.maxx) && abs_range(fd, ABS_MT_POSITION_X, &g_t.minx, &g_t.maxx)) {
        g_t.minx = 0;
        g_t.maxx = g_opt.touch_panel_w > 0 ? g_opt.touch_panel_w : g_opt.width;
    }
    if (abs_range(fd, ABS_Y, &g_t.miny, &g_t.maxy) && abs_range(fd, ABS_MT_POSITION_Y, &g_t.miny, &g_t.maxy)) {
        g_t.miny = 0;
        g_t.maxy = g_opt.touch_panel_h > 0 ? g_opt.touch_panel_h : g_opt.height;
    }
    say("touch: %s (%s), x %d..%d, y %d..%d, %d s read only", name, g_t.name, g_t.minx, g_t.maxx, g_t.miny, g_t.maxy,
        seconds);
    end = ms_now() + seconds * 1000LL;
    while (!g_stop && ms_now() < end) {
        struct input_event ev[16];
        ssize_t r, i;
        pf.fd = fd;
        pf.events = POLLIN;
        pf.revents = 0;
        if (poll(&pf, 1, 200) <= 0)
            continue;
        r = read(fd, ev, sizeof(ev));
        if (r < 0) {
            if (errno == EINTR || errno == EAGAIN)
                continue;
            break;
        }
        for (i = 0; i + (ssize_t)sizeof(struct input_event) <= r; ++i)
            handle(&ev[i / (ssize_t)sizeof(struct input_event)], 1);
    }
    close(fd);
    return 0;
}

int touch_sniff(int seconds)
{
    return touch_probe(seconds);
}

/* ---- --touch: to CarPlay while the session runs ---- */

static void* touch_thread(void* arg)
{
    struct pollfd pf;
    (void)arg;
    pf.fd = g_t.fd;
    pf.events = POLLIN;
    while (g_run && !g_stop) {
        struct input_event ev[16];
        ssize_t r, i;
        pf.revents = 0;
        if (poll(&pf, 1, 200) <= 0)
            continue;
        if (pf.revents & (POLLERR | POLLHUP | POLLNVAL))
            break;
        r = read(g_t.fd, ev, sizeof(ev));
        if (r < 0) {
            if (errno == EINTR || errno == EAGAIN)
                continue;
            break;
        }
        for (i = 0; i + (ssize_t)sizeof(struct input_event) <= r; ++i)
            handle(&ev[i / (ssize_t)sizeof(struct input_event)], 0);
    }
    return 0;
}

void touch_start(void)
{
    int grab;
    if (g_on)
        return;
    memset(&g_t, 0, sizeof(g_t));
    g_t.fd = -1;
    g_t.fd = open_touch(g_t.name, sizeof(g_t.name));
    if (g_t.fd < 0) {
        say("touch: no evdev touch device: no touch to CarPlay");
        return;
    }
    read_name(g_t.fd, g_t.name, sizeof(g_t.name));
    if (abs_range(g_t.fd, ABS_X, &g_t.minx, &g_t.maxx) && abs_range(g_t.fd, ABS_MT_POSITION_X, &g_t.minx, &g_t.maxx)) {
        g_t.minx = 0;
        g_t.maxx = g_opt.touch_panel_w > 0 ? g_opt.touch_panel_w : g_opt.width;
    }
    if (abs_range(g_t.fd, ABS_Y, &g_t.miny, &g_t.maxy) && abs_range(g_t.fd, ABS_MT_POSITION_Y, &g_t.miny, &g_t.maxy)) {
        g_t.miny = 0;
        g_t.maxy = g_opt.touch_panel_h > 0 ? g_opt.touch_panel_h : g_opt.height;
    }
    grab = !getenv("EN1_TOUCH_GRAB") || strcmp(getenv("EN1_TOUCH_GRAB"), "0");
    if (grab && ioctl(g_t.fd, EVIOCGRAB, 1) < 0)
        say("touch: EVIOCGRAB failed: %s (touches stay shared with the HMI)", strerror(errno));
    g_run = 1;
    g_on = !pthread_create(&g_thread, 0, touch_thread, 0);
    if (g_on)
        say("touch: on (%s %s, x %d..%d, y %d..%d, %s)", g_t.name, g_t.name, g_t.minx, g_t.maxx, g_t.miny, g_t.maxy,
            grab ? "grabbed" : "shared");
    else {
        g_run = 0;
        close(g_t.fd);
        g_t.fd = -1;
    }
}

void touch_stop(void)
{
    if (!g_on)
        return;
    g_run = 0;
    pthread_join(g_thread, 0);
    g_on = 0;
    if (g_t.slot[0].down || g_t.slot[1].down) {
        g_t.slot[0].down = g_t.slot[1].down = 0;
        report();
    }
    if (g_t.fd >= 0) {
        close(g_t.fd);   /* EVIOCGRAB ends with the fd */
        g_t.fd = -1;
    }
    say("touch: off (the HMI has its touches back)");
}

/* ---- the EntryEvo UDP decoder's API, kept for the core's tests (unused on the EntryNav1) ---- */

void touch_reset(struct touch_dec* d)
{
    memset(d, 0, sizeof(*d));
}

int touch_feed(struct touch_dec* d, const unsigned char* p, unsigned n, struct touch_contact* out, int max, int* got)
{
    (void)d, (void)p, (void)n, (void)out, (void)max;
    if (got)
        *got = -1;
    return -1;
}
