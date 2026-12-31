/*
 * h264sb - framed H.264 helper for the legacy OMX-NVIDIA shim.
 *
 * stdin:  BridgeInHdr followed by its payload (see bridgeproto.h)
 * stdout: BridgeOutHdr followed by one contiguous I420 frame
 *
 * The shim already delimits access units, so no parser is involved: complete
 * AU records go straight to the decoder and fragments are accumulated until
 * ENDOFFRAME.  Parameter-set-only records are held and prepended to the next
 * access unit that carries slices, never sent on their own.  A FLUSH record
 * throws away only staged bytes; the decoder keeps its reference frames, and
 * the shim discards late outputs by generation.  The generation travels in
 * the high half of the packet PTS and comes back unchanged in every output
 * header.
 *
 * Static ARMv7 soft-float helper.
 * usage: h264sb WIDTH HEIGHT [THREADS]
 */
#include <errno.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include <libavcodec/avcodec.h>
#include <libavutil/error.h>

#include "bridgeproto.h"

/* OMX nFlags values the shim forwards (ENDOFFRAME, SYNCFRAME). */
#define OMX_FLAG_ENDOFFRAME 0x10u
#define OMX_FLAG_SYNCFRAME  0x20u

/* A record or AU beyond these limits is a framing error, not video. */
#define MAX_RECORD_BYTES (32u * 1024u * 1024u)
#define MAX_AU_BYTES     (32u * 1024u * 1024u)
#define MAX_CONFIG_BYTES (4u * 1024u * 1024u)

#define MAX_DIM 8192

enum {
    EXIT_OK = 0,
    EXIT_USAGE = 2,
    EXIT_ALLOC = 3,
    EXIT_CODEC = 4,
    EXIT_PROTOCOL = 5,
    EXIT_OUTPUT = 6
};

typedef struct {
    int nals;
    int has_vcl;    /* NAL types 1..5 */
    int has_idr;    /* NAL type 5 */
    int has_sps;    /* NAL type 7 */
    int has_pps;    /* NAL type 8 */
} NalInfo;

typedef struct {
    int width, height;
    size_t frame_size;
    uint8_t *frame_buf;

    uint8_t *in_buf;            /* payload of the record being read */
    size_t in_cap;

    uint8_t *frag_buf;          /* AU being assembled from fragments */
    size_t frag_len, frag_cap;
    uint32_t frag_flags;

    uint8_t *cfg_buf;           /* held non-VCL access units */
    size_t cfg_len, cfg_cap;

    uint8_t *pkt_buf;           /* config prefix + current AU for avcodec */
    size_t pkt_cap;

    uint32_t last_gen, last_seq;    /* last AU handed to the decoder */
    int need_keyframe;              /* latched after any decode error */
    int skip_logged;                /* first dropped AU in this latch logged */

    uint64_t aus_in, aus_skipped, frames_out, corrupt_skipped, bad_frames;
    uint64_t decode_errors, flushes, nopts_frames;
} Helper;

static int grow_buf(uint8_t **buf, size_t *cap, size_t need)
{
    if (need <= *cap)
        return 0;
    size_t ncap = *cap ? *cap : 65536u;
    while (ncap < need) {
        if (ncap > SIZE_MAX / 2u) {
            ncap = need;
            break;
        }
        ncap *= 2u;
    }
    uint8_t *p = realloc(*buf, ncap);
    if (!p)
        return -1;
    *buf = p;
    *cap = ncap;
    return 0;
}

/* Returns 0 on success (with *got == n), -1 on a read error.  A short read
 * without error means the writer closed the pipe (EOF). */
static int read_exact(int fd, uint8_t *buf, size_t n, size_t *got)
{
    size_t off = 0;
    while (off < n) {
        ssize_t r = read(fd, buf + off, n - off);
        if (r < 0) {
            if (errno == EINTR)
                continue;
            *got = off;
            return -1;
        }
        if (r == 0)
            break;
        off += (size_t)r;
    }
    *got = off;
    return 0;
}

static int write_all(int fd, const void *buf, size_t n)
{
    const uint8_t *p = (const uint8_t *)buf;
    while (n) {
        ssize_t w = write(fd, p, n);
        if (w < 0) {
            if (errno == EINTR)
                continue;
            return -1;
        }
        if (w == 0) {
            errno = EIO;
            return -1;
        }
        p += (size_t)w;
        n -= (size_t)w;
    }
    return 0;
}

/* Classify the NAL units of an Annex-B buffer by their 5-bit header type.
 * Start codes found inside a conforming payload cannot occur because of
 * emulation prevention, so a plain 00 00 01 scan is sufficient here. */
static void scan_nals(const uint8_t *b, size_t n, NalInfo *ni)
{
    memset(ni, 0, sizeof(*ni));
    size_t i = 0;
    while (i + 3 <= n) {
        if (b[i] == 0 && b[i + 1] == 0 && b[i + 2] == 1) {
            size_t h = i + 3;
            if (h < n) {
                unsigned type = b[h] & 0x1fu;
                ni->nals++;
                if (type >= 1 && type <= 5)
                    ni->has_vcl = 1;
                if (type == 5)
                    ni->has_idr = 1;
                if (type == 7)
                    ni->has_sps = 1;
                if (type == 8)
                    ni->has_pps = 1;
            }
            i = h;
        } else {
            i++;
        }
    }
}

/* Drop held NAL units of the given types in place, keeping every other NAL
 * unit (and its start code) in order.  Used when a config-only AU refreshes
 * one parameter-set type: SPS-only and PPS-only AUs may arrive separately and
 * must not wipe each other. */
static void compact_cfg(Helper *h, int drop_sps, int drop_pps)
{
    uint8_t *b = h->cfg_buf;
    size_t n = h->cfg_len;
    size_t sc = 0;

    while (sc + 3 <= n && !(b[sc] == 0 && b[sc + 1] == 0 && b[sc + 2] == 1))
        sc++;
    if (sc + 3 > n) {
        h->cfg_len = 0;
        return;
    }
    /* Keep leading zero bytes that belong to the first 4-byte start code. */
    size_t first_start = sc;
    while (first_start > 0 && b[first_start - 1] == 0)
        first_start--;
    size_t out = 0;
    int first = 1;
    for (;;) {
        size_t p = sc + 3;
        size_t next = p;
        while (next + 3 <= n &&
               !(b[next] == 0 && b[next + 1] == 0 && b[next + 2] == 1))
            next++;
        size_t end = (next + 3 <= n) ? next : n;
        size_t chunk = first ? first_start : sc;
        unsigned type = (p < n) ? (b[p] & 0x1fu) : 0u;
        int keep = 1;
        if (type == 7 && drop_sps)
            keep = 0;
        if (type == 8 && drop_pps)
            keep = 0;
        if (keep) {
            if (out != chunk)
                memmove(b + out, b + chunk, end - chunk);
            out += end - chunk;
        }
        if (end >= n)
            break;
        sc = end;
        first = 0;
    }
    h->cfg_len = out;
}

/* Hold a non-VCL AU until the next AU with slices arrives.  A full SPS+PPS AU
 * replaces the whole held set; an SPS-only or PPS-only AU replaces just that
 * parameter-set type.  Other non-VCL AUs (AUD, SEI, ...) are appended. */
static int hold_config(Helper *h, const uint8_t *au, size_t au_len,
                       const NalInfo *ni, uint32_t gen, uint32_t seq)
{
    if (ni->has_sps && ni->has_pps)
        h->cfg_len = 0;
    else if (ni->has_sps)
        compact_cfg(h, 1, 0);
    else if (ni->has_pps)
        compact_cfg(h, 0, 1);
    if (au_len > MAX_CONFIG_BYTES) {
        fprintf(stderr, "h264sb: config gen=%u seq=%u too large (%zu bytes), dropped\n",
                gen, seq, au_len);
        return 0;
    }
    if (h->cfg_len + au_len > MAX_CONFIG_BYTES) {
        fprintf(stderr, "h264sb: held config exceeds %u bytes, keeping latest AU\n",
                (unsigned)MAX_CONFIG_BYTES);
        h->cfg_len = 0;
    }
    if (grow_buf(&h->cfg_buf, &h->cfg_cap, h->cfg_len + au_len) < 0) {
        fprintf(stderr, "h264sb: out of memory for config AU (%zu bytes)\n",
                h->cfg_len + au_len);
        return -1;
    }
    memcpy(h->cfg_buf + h->cfg_len, au, au_len);
    h->cfg_len += au_len;
    return 0;
}

/* Copy the held config NAL units into the packet, skipping SPS/PPS that the
 * AU itself already carries so the same parameter set is never written twice
 * into one packet. */
static void append_cfg_prefix(Helper *h, const NalInfo *au, size_t *len)
{
    const uint8_t *b = h->cfg_buf;
    size_t n = h->cfg_len;
    size_t sc = 0;

    while (sc + 3 <= n && !(b[sc] == 0 && b[sc + 1] == 0 && b[sc + 2] == 1))
        sc++;
    if (sc + 3 > n)
        return;
    size_t first_start = sc;
    while (first_start > 0 && b[first_start - 1] == 0)
        first_start--;
    int first = 1;

    for (;;) {
        size_t p = sc + 3;
        size_t next = p;
        while (next + 3 <= n &&
               !(b[next] == 0 && b[next + 1] == 0 && b[next + 2] == 1))
            next++;
        size_t end = (next + 3 <= n) ? next : n;
        size_t chunk = first ? first_start : sc;
        unsigned type = (p < n) ? (b[p] & 0x1fu) : 0u;
        int keep = 1;
        if (type == 7 && au->has_sps)
            keep = 0;
        if (type == 8 && au->has_pps)
            keep = 0;
        if (keep) {
            memcpy(h->pkt_buf + *len, b + chunk, end - chunk);
            *len += end - chunk;
        }
        if (end >= n)
            break;
        sc = end;
        first = 0;
    }
}

/* Assemble "held config + AU".  The held config is consumed here whether or
 * not it is needed: it belongs to this AU and must not leak into the next. */
static int build_packet(Helper *h, const uint8_t *au, size_t au_len,
                        const NalInfo *ni, size_t *out_len)
{
    size_t need = h->cfg_len + au_len;
    if (need < au_len || need > (size_t)MAX_AU_BYTES + MAX_CONFIG_BYTES) {
        fprintf(stderr, "h264sb: packet too large (%zu + %zu bytes)\n",
                h->cfg_len, au_len);
        return -1;
    }
    if (grow_buf(&h->pkt_buf, &h->pkt_cap, need) < 0) {
        fprintf(stderr, "h264sb: out of memory for packet (%zu bytes)\n", need);
        return -1;
    }
    size_t len = 0;
    if (h->cfg_len && !(ni->has_sps && ni->has_pps))
        append_cfg_prefix(h, ni, &len);
    h->cfg_len = 0;
    if (au_len) {
        memcpy(h->pkt_buf + len, au, au_len);
        len += au_len;
    }
    *out_len = len;
    return 0;
}

static void note_corrupt_frame(Helper *h, const AVFrame *f)
{
    h->corrupt_skipped++;
    if (!h->need_keyframe) {
        h->need_keyframe = 1;
        h->skip_logged = 0;
        fprintf(stderr, "h264sb: corrupt frame (flags=0x%x decode_error=0x%x), "
                "need_keyframe=1\n", f->flags, (unsigned)f->decode_error_flags);
    }
    if (h->corrupt_skipped <= 3 || (h->corrupt_skipped % 100) == 0)
        fprintf(stderr, "h264sb: skipped corrupt frame (total %llu)\n",
                (unsigned long long)h->corrupt_skipped);
}

static int handle_frame(Helper *h, const AVFrame *f)
{
    if ((f->flags & AV_FRAME_FLAG_CORRUPT) || f->decode_error_flags != 0) {
        note_corrupt_frame(h, f);
        return 0;
    }
    /* YUVJ420P has the same planar 8-bit 4:2:0 layout as YUV420P; the samples
     * are passed through unchanged so the daemon's own range conversion sees
     * exactly what the stream carried. */
    if (f->format != AV_PIX_FMT_YUV420P && f->format != AV_PIX_FMT_YUVJ420P) {
        h->bad_frames++;
        if (h->bad_frames <= 3 || (h->bad_frames % 100) == 0)
            fprintf(stderr, "h264sb: skipped frame with unsupported pix_fmt %d "
                    "(total %llu)\n", f->format, (unsigned long long)h->bad_frames);
        return 0;
    }
    if (f->width != h->width || f->height != h->height ||
        !f->data[0] || !f->data[1] || !f->data[2]) {
        h->bad_frames++;
        if (h->bad_frames <= 3 || (h->bad_frames % 100) == 0)
            fprintf(stderr, "h264sb: skipped frame %dx%d, expected %dx%d "
                    "(total %llu)\n", f->width, f->height, h->width, h->height,
                    (unsigned long long)h->bad_frames);
        return 0;
    }

    int64_t ts = f->pts;
    if (ts == AV_NOPTS_VALUE)
        ts = f->best_effort_timestamp;
    if (ts == AV_NOPTS_VALUE) {
        ts = (int64_t)(((uint64_t)h->last_gen << 32) | (uint64_t)h->last_seq);
        h->nopts_frames++;
        if (h->nopts_frames <= 3 || (h->nopts_frames % 100) == 0)
            fprintf(stderr, "h264sb: warning: frame without PTS, using last AU "
                    "gen=%u seq=%u (total %llu)\n", h->last_gen, h->last_seq,
                    (unsigned long long)h->nopts_frames);
    }
    uint64_t uts = (uint64_t)ts;

    uint8_t *dst = h->frame_buf;
    for (int y = 0; y < h->height; y++) {
        memcpy(dst, f->data[0] + (ptrdiff_t)y * f->linesize[0], (size_t)h->width);
        dst += h->width;
    }
    for (int y = 0; y < h->height / 2; y++) {
        memcpy(dst, f->data[1] + (ptrdiff_t)y * f->linesize[1], (size_t)(h->width / 2));
        dst += h->width / 2;
    }
    for (int y = 0; y < h->height / 2; y++) {
        memcpy(dst, f->data[2] + (ptrdiff_t)y * f->linesize[2], (size_t)(h->width / 2));
        dst += h->width / 2;
    }

    BridgeOutHdr oh;
    memset(&oh, 0, sizeof(oh));
    oh.magic = BRIDGE_OUT_MAGIC;
    oh.gen = (uint32_t)(uts >> 32);
    oh.size = (uint32_t)h->frame_size;
    oh.flags = 0;
    oh.pts = uts;
    oh.seq = (uint32_t)uts;

    if (write_all(1, &oh, sizeof(oh)) < 0 ||
        write_all(1, h->frame_buf, h->frame_size) < 0) {
        fprintf(stderr, "h264sb: stdout write failed: %s\n", strerror(errno));
        return -1;
    }
    h->frames_out++;
    return 0;
}

/* Returns -1 only when stdout is gone; decoder errors latch need_keyframe and
 * leave the helper reading the next record. */
static int drain_frames(Helper *h, AVCodecContext *ctx, AVFrame *frame)
{
    for (;;) {
        int r = avcodec_receive_frame(ctx, frame);
        if (r == AVERROR(EAGAIN))
            return 0;
        if (r == AVERROR_EOF)
            return 0;
        if (r < 0) {
            char err[128];
            av_strerror(r, err, sizeof(err));
            fprintf(stderr, "h264sb: receive_frame: %s (need_keyframe=1)\n", err);
            h->decode_errors++;
            if (!h->need_keyframe) {
                h->need_keyframe = 1;
                h->skip_logged = 0;
            }
            return 0;
        }
        int wr = handle_frame(h, frame);
        av_frame_unref(frame);
        if (wr < 0)
            return -1;
    }
}

/* Send one prepared packet.  *accepted is set when avcodec_send_packet()
 * returned 0; on a decode error the latch is set and the stream continues. */
static int submit_au(Helper *h, AVCodecContext *ctx, AVFrame *frame,
                     AVPacket *pkt, size_t pkt_len, uint32_t gen, uint32_t seq,
                     int *accepted)
{
    pkt->data = h->pkt_buf;
    pkt->size = (int)pkt_len;
    pkt->pts = pkt->dts = (int64_t)(((uint64_t)gen << 32) | (uint64_t)seq);
    pkt->flags = 0;
    pkt->pos = -1;
    *accepted = 0;

    int eagain = 0;
    for (;;) {
        int r = avcodec_send_packet(ctx, pkt);
        if (r != AVERROR(EAGAIN)) {
            if (r < 0) {
                char err[128];
                av_strerror(r, err, sizeof(err));
                fprintf(stderr, "h264sb: send_packet gen=%u seq=%u: %s "
                        "(need_keyframe=1)\n", gen, seq, err);
                h->decode_errors++;
                if (!h->need_keyframe) {
                    h->need_keyframe = 1;
                    h->skip_logged = 0;
                }
            } else {
                *accepted = 1;
            }
            break;
        }
        if (++eagain > 1000) {
            fprintf(stderr, "h264sb: send_packet gen=%u seq=%u: stuck on EAGAIN "
                    "(need_keyframe=1)\n", gen, seq);
            h->decode_errors++;
            if (!h->need_keyframe) {
                h->need_keyframe = 1;
                h->skip_logged = 0;
            }
            break;
        }
        if (drain_frames(h, ctx, frame) < 0) {
            av_packet_unref(pkt);
            return -1;
        }
    }
    av_packet_unref(pkt);
    return drain_frames(h, ctx, frame);
}

static int process_au(Helper *h, AVCodecContext *ctx, AVFrame *frame,
                      AVPacket *pkt, const uint8_t *au, size_t au_len,
                      uint32_t gen, uint32_t seq, uint32_t flags)
{
    NalInfo ni;

    h->aus_in++;
    if (au_len == 0) {
        fprintf(stderr, "h264sb: ignoring empty AU gen=%u seq=%u\n", gen, seq);
        return 0;
    }
    scan_nals(au, au_len, &ni);
    if (ni.nals == 0) {
        fprintf(stderr, "h264sb: corrupt AU gen=%u seq=%u flags=0x%x bytes=%zu: "
                "no Annex-B NAL unit (need_keyframe=1)\n", gen, seq, flags, au_len);
        h->decode_errors++;
        if (!h->need_keyframe) {
            h->need_keyframe = 1;
            h->skip_logged = 0;
        }
        return drain_frames(h, ctx, frame);
    }
    if ((flags & OMX_FLAG_SYNCFRAME) || ni.has_idr)
        fprintf(stderr, "h264sb: key gen=%u seq=%u flags=0x%x idr=%d bytes=%zu\n",
                gen, seq, flags, ni.has_idr, au_len);

    if (!ni.has_vcl) {
        if (hold_config(h, au, au_len, &ni, gen, seq) < 0)
            return -1;
        fprintf(stderr, "h264sb: config gen=%u seq=%u flags=0x%x bytes=%zu held=%zu "
                "sps=%d pps=%d\n", gen, seq, flags, au_len, h->cfg_len,
                ni.has_sps, ni.has_pps);
        return 0;
    }

    if (h->need_keyframe && !ni.has_idr) {
        h->aus_skipped++;
        if (!h->skip_logged) {
            h->skip_logged = 1;
            fprintf(stderr, "h264sb: need_keyframe: dropping non-IDR AUs until the "
                    "next IDR (first gen=%u seq=%u)\n", gen, seq);
        }
        /* Collect pending frame-thread results while dropping, otherwise
         * delayed frames of the previous generation would stall in FFmpeg. */
        return drain_frames(h, ctx, frame);
    }

    /* build_packet() consumes the held config here, before the packet is
     * submitted.  A failing send therefore cannot leave a stale config prefix
     * behind; config-only AUs that arrive while the IDR latch is set are kept
     * for the recovery AU instead. */
    size_t pkt_len = 0;
    if (build_packet(h, au, au_len, &ni, &pkt_len) < 0)
        return -1;

    int was_waiting = h->need_keyframe;
    uint64_t errors_before = h->decode_errors + h->corrupt_skipped;
    int accepted = 0;
    h->last_gen = gen;
    h->last_seq = seq;
    if (submit_au(h, ctx, frame, pkt, pkt_len, gen, seq, &accepted) < 0)
        return -1;

    if (was_waiting && ni.has_idr && accepted &&
        (h->decode_errors + h->corrupt_skipped) == errors_before) {
        h->need_keyframe = 0;
        h->skip_logged = 0;
        fprintf(stderr, "h264sb: IDR gen=%u seq=%u accepted, resuming after %llu "
                "dropped AUs\n", gen, seq, (unsigned long long)h->aus_skipped);
    }
    return 0;
}

/* EOF: pass NULL so frame-threaded decoders release every delayed frame,
 * then read until AVERROR_EOF. */
static int finish_decode(Helper *h, AVCodecContext *ctx, AVFrame *frame)
{
    int tries = 0;
    for (;;) {
        int r = avcodec_send_packet(ctx, NULL);
        if (r == AVERROR(EAGAIN)) {
            if (++tries > 1000) {
                fprintf(stderr, "h264sb: drain send_packet: stuck on EAGAIN\n");
                return 0;
            }
            if (drain_frames(h, ctx, frame) < 0)
                return -1;
            continue;
        }
        if (r < 0 && r != AVERROR_EOF) {
            char err[128];
            av_strerror(r, err, sizeof(err));
            fprintf(stderr, "h264sb: drain send_packet: %s\n", err);
            h->decode_errors++;
        }
        break;
    }

    int errors_in_row = 0;
    for (;;) {
        int r = avcodec_receive_frame(ctx, frame);
        if (r == AVERROR_EOF)
            break;
        if (r == AVERROR(EAGAIN)) {
            /* Cannot happen once NULL was accepted; never spin on it. */
            break;
        }
        if (r < 0) {
            char err[128];
            av_strerror(r, err, sizeof(err));
            fprintf(stderr, "h264sb: receive_frame (drain): %s\n", err);
            h->decode_errors++;
            if (++errors_in_row > 1000) {
                fprintf(stderr, "h264sb: drain: too many consecutive errors\n");
                break;
            }
            continue;
        }
        errors_in_row = 0;
        int wr = handle_frame(h, frame);
        av_frame_unref(frame);
        if (wr < 0)
            return -1;
    }
    return 0;
}

static void usage(void)
{
    fprintf(stderr, "usage: h264sb WIDTH HEIGHT [THREADS]\n");
}

int main(int argc, char **argv)
{
    int width = 800, height = 480, threads = 2;
    Helper h;
    memset(&h, 0, sizeof(h));

    if (argc == 2) {
        usage();
        return EXIT_USAGE;
    }
    if (argc >= 3) {
        char *e1 = NULL, *e2 = NULL;
        long w = strtol(argv[1], &e1, 10);
        long hh = strtol(argv[2], &e2, 10);
        if (e1 == argv[1] || *e1 || e2 == argv[2] || *e2 ||
            w < 1 || hh < 1 || w > MAX_DIM || hh > MAX_DIM ||
            (w & 1) || (hh & 1)) {
            fprintf(stderr, "h264sb: invalid dimensions %s x %s "
                    "(need positive even values <= %d)\n", argv[1], argv[2], MAX_DIM);
            return EXIT_USAGE;
        }
        width = (int)w;
        height = (int)hh;
    }
    if (argc >= 4) {
        char *e3 = NULL;
        long t = strtol(argv[3], &e3, 10);
        if (e3 == argv[3] || *e3 || t < 0 || t > 1024) {
            fprintf(stderr, "h264sb: invalid thread count '%s'\n", argv[3]);
            return EXIT_USAGE;
        }
        threads = (int)t;
    }
    if (threads < 1)
        threads = 1;
    h.width = width;
    h.height = height;
    h.frame_size = (size_t)width * (size_t)height * 3u / 2u;
    h.frame_buf = malloc(h.frame_size);
    if (!h.frame_buf) {
        fprintf(stderr, "h264sb: no memory for frame buffer\n");
        return EXIT_ALLOC;
    }

    const AVCodec *codec = avcodec_find_decoder(AV_CODEC_ID_H264);
    if (!codec) {
        fprintf(stderr, "h264sb: no h264 decoder\n");
        free(h.frame_buf);
        return EXIT_ALLOC;
    }
    AVCodecContext *ctx = avcodec_alloc_context3(codec);
    AVFrame *frame = av_frame_alloc();
    AVPacket *pkt = av_packet_alloc();
    if (!ctx || !frame || !pkt) {
        fprintf(stderr, "h264sb: alloc failed\n");
        av_packet_free(&pkt);
        av_frame_free(&frame);
        avcodec_free_context(&ctx);
        free(h.frame_buf);
        return EXIT_ALLOC;
    }

    ctx->thread_count = threads;
    ctx->thread_type = threads > 1 ? FF_THREAD_FRAME : 0;
    ctx->flags |= AV_CODEC_FLAG_OUTPUT_CORRUPT;
    if (threads == 1)
        ctx->flags |= AV_CODEC_FLAG_LOW_DELAY;

    int r = avcodec_open2(ctx, codec, NULL);
    if (r < 0) {
        char err[128];
        av_strerror(r, err, sizeof(err));
        fprintf(stderr, "h264sb: avcodec_open2: %s\n", err);
        av_packet_free(&pkt);
        av_frame_free(&frame);
        avcodec_free_context(&ctx);
        free(h.frame_buf);
        return EXIT_CODEC;
    }
    fprintf(stderr, "h264sb: %dx%d threads=%d active_thread_type=%d\n",
            width, height, ctx->thread_count, ctx->active_thread_type);

    /* The shim may be gone; a dead stdout pipe must end the helper, not kill
     * it with SIGPIPE while it still owes a log line. */
    signal(SIGPIPE, SIG_IGN);

    int rc = EXIT_OK;
    int clean_eof = 0;

    for (;;) {
        BridgeInHdr ih;
        size_t got = 0;

        if (read_exact(0, (uint8_t *)&ih, sizeof(ih), &got) < 0) {
            fprintf(stderr, "h264sb: read stdin: %s\n", strerror(errno));
            rc = EXIT_PROTOCOL;
            break;
        }
        if (got == 0) {
            clean_eof = 1;
            break;
        }
        if (got != sizeof(ih)) {
            fprintf(stderr, "h264sb: truncated input header at EOF (%zu of %zu bytes)\n",
                    got, sizeof(ih));
            rc = EXIT_PROTOCOL;
            break;
        }
        if (ih.magic != BRIDGE_IN_MAGIC) {
            fprintf(stderr, "h264sb: bad input magic 0x%08x (expected 0x%08x)\n",
                    ih.magic, (unsigned)BRIDGE_IN_MAGIC);
            rc = EXIT_PROTOCOL;
            break;
        }
        if (ih.type != BRIDGE_IN_AU && ih.type != BRIDGE_IN_FLUSH) {
            fprintf(stderr, "h264sb: bad input type %u\n", ih.type);
            rc = EXIT_PROTOCOL;
            break;
        }
        if (ih.len > MAX_RECORD_BYTES) {
            fprintf(stderr, "h264sb: oversized input record type=%u len=%u (max %u)\n",
                    ih.type, ih.len, (unsigned)MAX_RECORD_BYTES);
            rc = EXIT_PROTOCOL;
            break;
        }
        if (ih.type == BRIDGE_IN_FLUSH && ih.len != 0)
            fprintf(stderr, "h264sb: warning: flush record carries %u payload bytes, "
                    "ignored\n", ih.len);

        if (ih.len) {
            if (grow_buf(&h.in_buf, &h.in_cap, ih.len) < 0) {
                fprintf(stderr, "h264sb: out of memory for %u byte record\n", ih.len);
                rc = EXIT_ALLOC;
                break;
            }
            got = 0;
            if (read_exact(0, h.in_buf, ih.len, &got) < 0) {
                fprintf(stderr, "h264sb: read stdin payload: %s\n", strerror(errno));
                rc = EXIT_PROTOCOL;
                break;
            }
            if (got != ih.len) {
                fprintf(stderr, "h264sb: truncated input payload at EOF "
                        "(%zu of %u bytes)\n", got, ih.len);
                rc = EXIT_PROTOCOL;
                break;
            }
        }

        if (ih.type == BRIDGE_IN_FLUSH) {
            h.flushes++;
            fprintf(stderr, "h264sb: flush gen=%u frag=%zu cfg=%zu frames=%llu\n",
                    ih.gen, h.frag_len, h.cfg_len,
                    (unsigned long long)h.frames_out);
            h.frag_len = 0;
            h.frag_flags = 0;
            h.cfg_len = 0;
            continue;
        }

        if (ih.len) {
            if (h.frag_len + (size_t)ih.len > MAX_AU_BYTES) {
                fprintf(stderr, "h264sb: input AU exceeds %u bytes "
                        "(frag=%zu len=%u)\n", (unsigned)MAX_AU_BYTES,
                        h.frag_len, ih.len);
                rc = EXIT_PROTOCOL;
                break;
            }
            if (grow_buf(&h.frag_buf, &h.frag_cap, h.frag_len + ih.len) < 0) {
                fprintf(stderr, "h264sb: out of memory for AU (%zu bytes)\n",
                        h.frag_len + ih.len);
                rc = EXIT_ALLOC;
                break;
            }
            memcpy(h.frag_buf + h.frag_len, h.in_buf, ih.len);
            h.frag_len += ih.len;
        }
        h.frag_flags |= ih.flags;

        if (!(ih.flags & OMX_FLAG_ENDOFFRAME))
            continue;

        /* The record that carries ENDOFFRAME owns the AU's gen/seq: its seq
         * is the identity the shim expects to see on the decoded frame. */
        int pr = process_au(&h, ctx, frame, pkt, h.frag_buf, h.frag_len,
                            ih.gen, ih.seq, h.frag_flags);
        h.frag_len = 0;
        h.frag_flags = 0;
        if (pr < 0) {
            rc = EXIT_OUTPUT;
            break;
        }
    }

    if (clean_eof) {
        if (finish_decode(&h, ctx, frame) < 0)
            rc = EXIT_OUTPUT;
        fprintf(stderr, "h264sb: eof frames=%llu aus=%llu dropped_wait=%llu "
                "corrupt=%llu bad=%llu decode_errors=%llu flushes=%llu\n",
                (unsigned long long)h.frames_out,
                (unsigned long long)h.aus_in,
                (unsigned long long)h.aus_skipped,
                (unsigned long long)h.corrupt_skipped,
                (unsigned long long)h.bad_frames,
                (unsigned long long)h.decode_errors,
                (unsigned long long)h.flushes);
    }
    if (rc != EXIT_OK)
        fprintf(stderr, "h264sb: exit %d\n", rc);

    av_packet_free(&pkt);
    av_frame_free(&frame);
    avcodec_free_context(&ctx);
    free(h.frame_buf);
    free(h.in_buf);
    free(h.frag_buf);
    free(h.cfg_buf);
    free(h.pkt_buf);
    return rc;
}
