/*
 * h264sb - stdin: raw H.264 Annex-B, stdout: raw I420 frames (width*height*3/2)
 * Static ARMv7 soft-float helper for the legacy OMX-NVIDIA shim.
 *
 * usage: h264sb WIDTH HEIGHT [THREADS]
 */
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include <libavcodec/avcodec.h>
#include <libavutil/error.h>

static int W = 800;
static int H = 480;
static uint8_t *frame_buf;
static size_t frame_size;

static int write_all(int fd, const void *buf, size_t n)
{
    const uint8_t *p = (const uint8_t *)buf;
    while (n) {
        ssize_t w = write(fd, p, n);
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

static int emit_frame(const AVFrame *f)
{
    /*
     * The real iPhone CarPlay stream has video_full_range_flag set; FFmpeg
     * then reports AV_PIX_FMT_YUVJ420P (J = full/JPEG range) even though the
     * memory layout is the same planar 8-bit 4:2:0 as YUV420P.  Pass the
     * samples through unchanged so the daemon's full-range GL conversion gets
     * the values the iPhone sent.  The synthetic benchmark clips use
     * limited-range AV_PIX_FMT_YUV420P and must keep working too.
     */
    if (f->format != AV_PIX_FMT_YUV420P && f->format != AV_PIX_FMT_YUVJ420P) {
        fprintf(stderr, "h264sb: unsupported pix_fmt %d\n", f->format);
        return -1;
    }
    if (f->width != W || f->height != H) {
        fprintf(stderr, "h264sb: frame %dx%d != expected %dx%d\n",
                f->width, f->height, W, H);
        return -1;
    }
    uint8_t *dst = frame_buf;
    for (int y = 0; y < H; y++) {
        memcpy(dst, f->data[0] + y * f->linesize[0], (size_t)W);
        dst += W;
    }
    for (int y = 0; y < H / 2; y++) {
        memcpy(dst, f->data[1] + y * f->linesize[1], (size_t)(W / 2));
        dst += W / 2;
    }
    for (int y = 0; y < H / 2; y++) {
        memcpy(dst, f->data[2] + y * f->linesize[2], (size_t)(W / 2));
        dst += W / 2;
    }
    if (write_all(1, frame_buf, frame_size) < 0)
        return -1;
    return 0;
}

static int drain_frames(AVCodecContext *ctx, AVFrame *frame, int *eof_out)
{
    for (;;) {
        int r = avcodec_receive_frame(ctx, frame);
        if (r == AVERROR(EAGAIN)) return 0;
        if (r == AVERROR_EOF) {
            if (eof_out) *eof_out = 1;
            return 0;
        }
        if (r < 0) {
            char err[128];
            av_strerror(r, err, sizeof(err));
            fprintf(stderr, "h264sb: receive_frame: %s\n", err);
            return -1;
        }
        int wr = emit_frame(frame);
        av_frame_unref(frame);
        if (wr < 0) return -1;
    }
}

static int process_packet(AVCodecContext *ctx, AVPacket *pkt, AVFrame *frame)
{
    for (;;) {
        int r = avcodec_send_packet(ctx, pkt);
        if (r == AVERROR(EAGAIN)) {
            if (drain_frames(ctx, frame, NULL) < 0) return -1;
            continue;
        }
        if (r < 0 && r != AVERROR_EOF) {
            char err[128];
            av_strerror(r, err, sizeof(err));
            fprintf(stderr, "h264sb: send_packet: %s\n", err);
            return -1;
        }
        if (r < 0) return 0;
        return drain_frames(ctx, frame, NULL);
    }
}

int main(int argc, char **argv)
{
    int threads = 2;
    if (argc >= 3) {
        W = atoi(argv[1]);
        H = atoi(argv[2]);
    }
    if (argc >= 4) threads = atoi(argv[3]);
    if (W <= 0 || H <= 0 || (W & 1) || (H & 1)) {
        fprintf(stderr, "h264sb: invalid dimensions %dx%d\n", W, H);
        return 2;
    }
    if (threads < 1) threads = 1;
    frame_size = (size_t)W * (size_t)H * 3u / 2u;
    frame_buf = malloc(frame_size);
    if (!frame_buf) {
        fprintf(stderr, "h264sb: no memory for frame buffer\n");
        return 3;
    }

    const AVCodec *codec = avcodec_find_decoder(AV_CODEC_ID_H264);
    if (!codec) {
        fprintf(stderr, "h264sb: no h264 decoder\n");
        return 3;
    }
    AVCodecContext *ctx = avcodec_alloc_context3(codec);
    AVFrame *frame = av_frame_alloc();
    AVPacket *pkt = av_packet_alloc();
    AVCodecParserContext *parser = av_parser_init(AV_CODEC_ID_H264);
    if (!ctx || !frame || !pkt || !parser) {
        fprintf(stderr, "h264sb: alloc failed\n");
        return 3;
    }
    ctx->thread_count = threads;
    ctx->thread_type = FF_THREAD_FRAME;
    int r = avcodec_open2(ctx, codec, NULL);
    if (r < 0) {
        char err[128];
        av_strerror(r, err, sizeof(err));
        fprintf(stderr, "h264sb: avcodec_open2: %s\n", err);
        return 4;
    }
    fprintf(stderr, "h264sb: %dx%d threads=%d active_thread_type=%d\n",
            W, H, ctx->thread_count, ctx->active_thread_type);

    enum { IN_CHUNK = 65536 };
    uint8_t inbuf[IN_CHUNK + AV_INPUT_BUFFER_PADDING_SIZE];
    int eof_out = 0;
    for (;;) {
        ssize_t n = read(0, inbuf, IN_CHUNK);
        if (n < 0) {
            if (errno == EINTR) continue;
            perror("h264sb: read");
            break;
        }
        if (n == 0) break;
        memset(inbuf + n, 0, AV_INPUT_BUFFER_PADDING_SIZE);
        const uint8_t *p = inbuf;
        ssize_t left = n;
        while (left > 0) {
            uint8_t *out = NULL;
            int outsize = 0;
            int used = av_parser_parse2(parser, ctx, &out, &outsize,
                                        p, (int)left, AV_NOPTS_VALUE, AV_NOPTS_VALUE, 0);
            if (used < 0) {
                fprintf(stderr, "h264sb: parser error\n");
                break;
            }
            p += used;
            left -= used;
            if (outsize > 0) {
                pkt->data = out;
                pkt->size = outsize;
                pkt->pts = AV_NOPTS_VALUE;
                pkt->dts = AV_NOPTS_VALUE;
                if (process_packet(ctx, pkt, frame) < 0) goto out;
            }
            if (used == 0) break;
        }
    }

    /* Flush the parser, then the decoder. */
    for (;;) {
        uint8_t *out = NULL;
        int outsize = 0;
        int used = av_parser_parse2(parser, ctx, &out, &outsize,
                                    NULL, 0, AV_NOPTS_VALUE, AV_NOPTS_VALUE, 0);
        if (used < 0) break;
        if (outsize > 0) {
            pkt->data = out;
            pkt->size = outsize;
            pkt->pts = AV_NOPTS_VALUE;
            pkt->dts = AV_NOPTS_VALUE;
            if (process_packet(ctx, pkt, frame) < 0) break;
        }
        if (used == 0 && outsize == 0) break;
    }
    avcodec_send_packet(ctx, NULL);
    drain_frames(ctx, frame, &eof_out);

out:
    av_parser_close(parser);
    av_packet_free(&pkt);
    av_frame_free(&frame);
    avcodec_free_context(&ctx);
    free(frame_buf);
    return 0;
}
