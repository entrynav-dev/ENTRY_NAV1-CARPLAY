#define _GNU_SOURCE
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/reboot.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

static void dump_file(const char *path, int maxlines)
{
    FILE *f = fopen(path, "r");
    char line[1024];
    int n = 0;
    if (!f) { printf("CANNOT_OPEN %s\n", path); return; }
    printf("=== %s ===\n", path);
    while (fgets(line, sizeof(line), f) && n < maxlines) { fputs(line, stdout); n++; }
    fclose(f);
    printf("=== END %s ===\n", path);
}

static long fsize(const char *path)
{
    struct stat st;
    if (stat(path, &st) != 0) return -1;
    return (long)st.st_size;
}

int main(void)
{
    pid_t p;
    int st = 0, i;
    setbuf(stdout, NULL);
    setbuf(stderr, NULL);
    printf("OMXTEST_INIT_START\n");
    setenv("CARPLAY_SWDEC_HELPER", "/h264sb", 1);
    setenv("CARPLAY_SWDEC_HELPER_LOG", "/helper.log", 1);
    p = fork();
    if (p == 0) {
        char *args[] = {"/omx_test", "/nonexistent", "/test.h264", "60", "/out", NULL};
        execv("/omx_test", args);
        perror("execv");
        _exit(127);
    }
    for (i = 0; i < 120; i++) {
        if (waitpid(p, &st, WNOHANG) == p) break;
        sleep(1);
    }
    if (i == 120) {
        printf("OMXTEST_INIT_TIMEOUT\n");
        kill(p, SIGKILL);
        waitpid(p, NULL, 0);
    }
    printf("OMXTEST_INIT_DONE exited=%d status=0x%x elapsed=%ds\n",
           WIFEXITED(st) ? WEXITSTATUS(st) : -1, st, i);
    printf("hashes_size=%ld frame0_size=%ld frame30_size=%ld\n",
           fsize("/out/hashes.txt"), fsize("/out/frame-0000.yuv"), fsize("/out/frame-0030.yuv"));
    dump_file("/helper.log", 120);
    dump_file("/out/hashes.txt", 70);
    sync();
    reboot(RB_POWER_OFF);
    return 0;
}
