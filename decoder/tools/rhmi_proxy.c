/*
 * rhmi_proxy - diagnostic man-in-the-middle for the EntryNav CarPlay
 * plugin <-> daemon RHMI Unix stream.  Forwards bytes unchanged in both
 * directions, logs every chunk, and forwards lines written to an optional
 * FIFO to the daemon (for synthetic term_key tests).
 *
 * usage: rhmi_proxy <listen_path> <daemon_path> <inject_fifo>
 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/un.h>
#include <unistd.h>

static int send_all(int fd, const unsigned char *p, size_t n)
{
    while (n > 0) {
        ssize_t w = send(fd, p, n, MSG_NOSIGNAL);
        if (w < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        if (w == 0) return -1;
        p += (size_t)w;
        n -= (size_t)w;
    }
    return 0;
}

static void log_chunk(const char *tag, const unsigned char *p, size_t n)
{
    size_t i;
    fprintf(stdout, "%s(%zu): ", tag, n);
    for (i = 0; i < n; i++) {
        unsigned char c = p[i];
        if (c == '\n') fputc('\n', stdout);
        else if (c == '\r') fputs("\\r", stdout);
        else if (c >= 0x20 && c < 0x7f) fputc((int)c, stdout);
        else fprintf(stdout, "\\x%02x", (unsigned)c);
    }
    if (n == 0 || p[n - 1] != '\n') fputc('\n', stdout);
    fflush(stdout);
}

static int unix_connect(const char *path)
{
    int fd;
    struct sockaddr_un sa;
    memset(&sa, 0, sizeof(sa));
    sa.sun_family = AF_UNIX;
    if (strlen(path) >= sizeof(sa.sun_path)) return -1;
    strcpy(sa.sun_path, path);
    fd = socket(AF_UNIX, SOCK_STREAM, 0);
    if (fd < 0) return -1;
    if (connect(fd, (struct sockaddr *)&sa, sizeof(sa)) < 0) {
        close(fd);
        return -1;
    }
    return fd;
}

int main(int argc, char **argv)
{
    const char *listen_path, *daemon_path, *inject_path;
    int lfd, dfd, ifd, cfd;
    struct sockaddr_un sa;

    if (argc != 4) {
        fprintf(stderr, "usage: %s <listen_path> <daemon_path> <inject_fifo>\n", argv[0]);
        return 2;
    }
    listen_path = argv[1];
    daemon_path = argv[2];
    inject_path = argv[3];
    signal(SIGPIPE, SIG_IGN);
    setvbuf(stdout, NULL, _IOLBF, 0);

    lfd = socket(AF_UNIX, SOCK_STREAM, 0);
    if (lfd < 0) { perror("socket listen"); return 1; }
    memset(&sa, 0, sizeof(sa));
    sa.sun_family = AF_UNIX;
    if (strlen(listen_path) >= sizeof(sa.sun_path)) return 1;
    strcpy(sa.sun_path, listen_path);
    unlink(listen_path);
    if (bind(lfd, (struct sockaddr *)&sa, sizeof(sa)) < 0) { perror("bind"); return 1; }
    if (listen(lfd, 4) < 0) { perror("listen"); return 1; }

    /* Wait briefly for the daemon socket to appear. */
    dfd = -1;
    for (int i = 0; i < 50; i++) {
        dfd = unix_connect(daemon_path);
        if (dfd >= 0) break;
        usleep(100000);
    }
    if (dfd < 0) {
        fprintf(stdout, "cannot connect daemon %s: %s\n", daemon_path, strerror(errno));
        return 1;
    }
    fprintf(stdout, "PROXY_READY listen=%s daemon=%s\n", listen_path, daemon_path);

    if (mkfifo(inject_path, 0600) < 0 && errno != EEXIST) {
        fprintf(stdout, "mkfifo %s failed: %s\n", inject_path, strerror(errno));
    }
    ifd = open(inject_path, O_RDWR | O_NONBLOCK);
    if (ifd < 0) fprintf(stdout, "inject fifo open failed: %s\n", strerror(errno));

    cfd = -1;
    for (;;) {
        struct pollfd pf[4];
        int nf = 0;
        int rc;
        int idx_l, idx_d, idx_i, idx_c;
        memset(pf, 0, sizeof(pf));
        idx_l = nf; pf[nf].fd = lfd; pf[nf].events = POLLIN; nf++;
        idx_d = nf; pf[nf].fd = dfd; pf[nf].events = POLLIN; nf++;
        idx_i = -1;
        if (ifd >= 0) { idx_i = nf; pf[nf].fd = ifd; pf[nf].events = POLLIN; nf++; }
        idx_c = -1;
        if (cfd >= 0) { idx_c = nf; pf[nf].fd = cfd; pf[nf].events = POLLIN; nf++; }
        rc = poll(pf, (nfds_t)nf, -1);
        if (rc < 0) {
            if (errno == EINTR) continue;
            break;
        }
        if (pf[idx_l].revents & POLLIN) {
            int nfd = accept(lfd, NULL, NULL);
            if (nfd >= 0) {
                if (cfd >= 0) close(cfd);
                cfd = nfd;
                fprintf(stdout, "PLUGIN_CONNECTED\n");
            }
        }
        if (pf[idx_d].revents & (POLLIN | POLLHUP | POLLERR)) {
            unsigned char buf[2048];
            ssize_t n = recv(dfd, buf, sizeof(buf), 0);
            if (n <= 0) {
                fprintf(stdout, "DAEMON_CLOSED n=%zd errno=%d\n", n, errno);
                break;
            }
            log_chunk("D", buf, (size_t)n);
            if (cfd >= 0) {
                if (send_all(cfd, buf, (size_t)n) < 0) {
                    fprintf(stdout, "send to plugin failed: %s\n", strerror(errno));
                    close(cfd);
                    cfd = -1;
                }
            }
        }
        if (idx_i >= 0 && (pf[idx_i].revents & POLLIN)) {
            unsigned char buf[1024];
            ssize_t n = read(ifd, buf, sizeof(buf));
            if (n > 0) {
                log_chunk("I", buf, (size_t)n);
                if (send_all(dfd, buf, (size_t)n) < 0) {
                    fprintf(stdout, "send injection to daemon failed: %s\n", strerror(errno));
                    break;
                }
            }
        }
        if (idx_c >= 0 && (pf[idx_c].revents & (POLLIN | POLLHUP | POLLERR))) {
            unsigned char buf[1024];
            ssize_t n = recv(cfd, buf, sizeof(buf), 0);
            if (n <= 0) {
                fprintf(stdout, "PLUGIN_CLOSED n=%zd errno=%d\n", n, errno);
                close(cfd);
                cfd = -1;
            } else {
                log_chunk("P", buf, (size_t)n);
                if (send_all(dfd, buf, (size_t)n) < 0) {
                    fprintf(stdout, "send plugin data to daemon failed: %s\n", strerror(errno));
                    break;
                }
            }
        }
    }
    return 1;
}
