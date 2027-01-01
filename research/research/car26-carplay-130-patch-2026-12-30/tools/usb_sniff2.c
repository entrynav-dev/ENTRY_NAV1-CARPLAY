#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <time.h>
#include <arpa/inet.h>
#include <net/if.h>
#include <sys/socket.h>
#include <linux/if_packet.h>
#include <linux/if_ether.h>
#include <netinet/ip.h>
#include <netinet/ip6.h>
#include <netinet/tcp.h>

static void print_tcp(const char *ver, const void *src, const void *dst, const unsigned char *tcp, int len) {
    if (len < 20) return;
    const struct tcphdr *th = (const struct tcphdr *)tcp;
    int sport = ntohs(th->source), dport = ntohs(th->dest);
    if (sport != 7000 && dport != 7000) return;
    char s[INET6_ADDRSTRLEN], d[INET6_ADDRSTRLEN];
    inet_ntop(strcmp(ver, "v6") == 0 ? AF_INET6 : AF_INET, src, s, sizeof(s));
    inet_ntop(strcmp(ver, "v6") == 0 ? AF_INET6 : AF_INET, dst, d, sizeof(d));
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    int hl = th->doff * 4;
    const unsigned char *payload = tcp + hl;
    int plen = len - hl;
    fprintf(stderr, "[sniff] %ld.%03ld %s %s:%d -> %s:%d flags=%c%c%c%c len=%d plen=%d\n",
            (long)ts.tv_sec, ts.tv_nsec / 1000000, ver, s, sport, d, dport,
            th->syn ? 'S' : '.', th->ack ? 'A' : '.', th->fin ? 'F' : '.', th->rst ? 'R' : '.', len, plen);
    if (plen > 0) {
        int n = plen > 180 ? 180 : plen;
        fprintf(stderr, "[sniff]   payload: ");
        for (int i = 0; i < n; i++) {
            unsigned char c = payload[i];
            fputc((c >= 32 && c < 127) ? c : '.', stderr);
        }
        fputc('\n', stderr);
    }
    fflush(stderr);
}
int main(int argc, char **argv) {
    const char *ifname = argc > 1 ? argv[1] : "usb0";
    int secs = argc > 2 ? atoi(argv[2]) : 30;
    int fd = socket(AF_PACKET, SOCK_RAW, htons(ETH_P_ALL));
    if (fd < 0) { perror("socket"); return 2; }
    int idx = if_nametoindex(ifname);
    if (!idx) { perror("if_nametoindex"); return 3; }
    struct sockaddr_ll sll; memset(&sll, 0, sizeof(sll));
    sll.sll_family = AF_PACKET; sll.sll_protocol = htons(ETH_P_ALL); sll.sll_ifindex = idx;
    if (bind(fd, (struct sockaddr *)&sll, sizeof(sll)) < 0) { perror("bind"); return 4; }
    time_t end = time(NULL) + secs;
    unsigned char buf[2048];
    fprintf(stderr, "[sniff] listening on %s for %d s\n", ifname, secs); fflush(stderr);
    while (time(NULL) < end) {
        ssize_t n = recv(fd, buf, sizeof(buf), 0);
        if (n < 14) continue;
        unsigned short et = (buf[12] << 8) | buf[13];
        if (et == 0x86DD && n >= 14 + 40) {
            const struct ip6_hdr *ip6 = (const struct ip6_hdr *)(buf + 14);
            unsigned char nh = ip6->ip6_nxt;
            const unsigned char *p = buf + 14 + 40;
            int rem = (int)n - 14 - 40;
            if (nh == 6) print_tcp("v6", &ip6->ip6_src, &ip6->ip6_dst, p, rem);
        } else if (et == 0x0800 && n >= 14 + 20) {
            const struct iphdr *ip = (const struct iphdr *)(buf + 14);
            int ihl = ip->ihl * 4;
            if (ihl >= 20 && n >= 14 + ihl && ip->protocol == 6)
                print_tcp("v4", &ip->saddr, &ip->daddr, buf + 14 + ihl, (int)n - 14 - ihl);
        }
    }
    return 0;
}
