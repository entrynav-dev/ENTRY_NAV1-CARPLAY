/* host test of the EntryNav1 HAL helpers (en1_parse_screen_size, en1_scale_axis) */
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include "cp.h"
#include "en1_hal.h"

struct cp_options g_opt;
volatile int g_stop;

void say(const char* fmt, ...)
{
    va_list a;
    va_start(a, fmt);
    vprintf(fmt, a);
    va_end(a);
    putchar('\n');
}

long long ms_now(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1000LL + t.tv_nsec / 1000000;
}

void sleep_ms(unsigned ms) { (void)ms; }
int file_read(const char* path, void* buf, unsigned size) { (void)path, (void)buf, (void)size; return -1; }
void airplay_hid(unsigned uid, const unsigned char* r, unsigned n) { (void)uid, (void)r, (void)n; }

static int fails;

static void check(int ok, const char* what)
{
    printf("%s: %s\n", ok ? "ok  " : "FAIL", what);
    if (!ok)
        ++fails;
}

int main(void)
{
    unsigned w = 0, h = 0;
    check(en1_parse_screen_size("1280,480\n", &w, &h) == 0 && w == 1280 && h == 480, "virtual_size 1280,480");
    check(en1_parse_screen_size("U:800x480p-0\n", &w, &h) == 0 && w == 800 && h == 480, "modes U:800x480p-0");
    check(en1_parse_screen_size("1024,600", &w, &h) == 0 && w == 1024 && h == 600, "virtual_size 1024,600");
    check(en1_parse_screen_size("1280x480", &w, &h) == -1, "bare 1280x480 refused");
    check(en1_parse_screen_size("100,50", &w, &h) == -1, "too small refused");
    check(en1_parse_screen_size("4096,2160", &w, &h) == -1, "too large refused");
    check(en1_parse_screen_size("", &w, &h) == -1, "empty refused");
    check(en1_scale_axis(0, 0, 4095, 1280) == 0, "scale 0 -> 0");
    check(en1_scale_axis(4095, 0, 4095, 1280) == 1279, "scale max -> 1279");
    check(en1_scale_axis(2048, 0, 4095, 1280) == 640, "scale middle -> 640");
    check(en1_scale_axis(-100, 0, 4095, 1280) == 0, "scale below -> 0");
    check(en1_scale_axis(9999, 0, 4095, 1280) == 1279, "scale above -> 1279");
    check(en1_scale_axis(480, 0, 480, 480) == 479, "scale y 480 -> 479");
    check(en1_scale_axis(5, 0, 0, 800) == 5, "degenerate range kept");
    if (!fails)
        printf("EN1 HAL TEST OK\n");
    return fails ? 1 : 0;
}
