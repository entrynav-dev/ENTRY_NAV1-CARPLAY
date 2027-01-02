/* Encode a file as a .lzma (LZMA1 alone) stream with a known uncompressed
 * size and NO end-of-payload marker.  Python's lzma module writes an EOPM and
 * cannot produce this format; liblzma's LZMA1EXT filter can.
 *
 * Usage: lzma1_noeos INPUT OUTPUT [PRESET]
 */
#include <lzma.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void fail(const char *what, lzma_ret ret) {
    fprintf(stderr, "%s failed (liblzma code %d)\n", what, (int)ret);
    exit(1);
}

int main(int argc, char **argv) {
    if (argc < 3 || argc > 4) {
        fprintf(stderr, "usage: %s INPUT OUTPUT [PRESET]\n", argv[0]);
        return 2;
    }
    uint32_t preset = argc == 4 ? (uint32_t)strtoul(argv[3], NULL, 10) : 6;
    FILE *in = fopen(argv[1], "rb");
    if (!in) { perror("input"); return 2; }
    if (fseek(in, 0, SEEK_END) != 0) { perror("seek"); return 2; }
    long long fsz = ftell(in);
    if (fsz < 0) { perror("tell"); return 2; }
    uint64_t in_size = (uint64_t)fsz;
    rewind(in);
    FILE *out = fopen(argv[2], "wb");
    if (!out) { perror("output"); return 2; }

    /* .lzma header: properties, dictionary size (LE32), uncompressed size (LE64). */
    const uint32_t dict_size = 8u << 20;
    uint8_t header[13];
    header[0] = 0x5d; /* lc=3, lp=0, pb=2 */
    header[1] = (uint8_t)(dict_size & 0xff);
    header[2] = (uint8_t)((dict_size >> 8) & 0xff);
    header[3] = (uint8_t)((dict_size >> 16) & 0xff);
    header[4] = (uint8_t)((dict_size >> 24) & 0xff);
    for (int i = 0; i < 8; i++) header[5 + i] = (uint8_t)((in_size >> (8 * i)) & 0xff);
    if (fwrite(header, 1, sizeof(header), out) != sizeof(header)) { perror("write header"); return 2; }

    lzma_options_lzma opt;
    if (lzma_lzma_preset(&opt, preset)) {
        fprintf(stderr, "unsupported preset %u\n", preset);
        return 2;
    }
    opt.dict_size = dict_size;
    opt.lc = 3;
    opt.lp = 0;
    opt.pb = 2;
    opt.ext_flags = 0; /* no EOPM: known size is stored in the header */
    lzma_filter filters[2] = {
        { LZMA_FILTER_LZMA1EXT, &opt },
        { LZMA_VLI_UNKNOWN, NULL },
    };
    lzma_stream strm = LZMA_STREAM_INIT;
    lzma_ret ret = lzma_raw_encoder(&strm, filters);
    if (ret != LZMA_OK) fail("lzma_raw_encoder", ret);

    uint8_t ibuf[1 << 20];
    uint8_t obuf[1 << 20];
    for (;;) {
        size_t got = fread(ibuf, 1, sizeof(ibuf), in);
        if (ferror(in)) { perror("read"); return 2; }
        strm.next_in = ibuf;
        strm.avail_in = got;
        lzma_action action = feof(in) ? LZMA_FINISH : LZMA_RUN;
        do {
            strm.next_out = obuf;
            strm.avail_out = sizeof(obuf);
            ret = lzma_code(&strm, action);
            if (ret != LZMA_OK && ret != LZMA_STREAM_END) fail("lzma_code", ret);
            size_t have = sizeof(obuf) - strm.avail_out;
            if (have && fwrite(obuf, 1, have, out) != have) { perror("write"); return 2; }
        } while (strm.avail_out == 0);
        if (action == LZMA_FINISH) break;
    }
    uint64_t out_bytes = strm.total_out;
    lzma_end(&strm);
    if (fclose(out) != 0) { perror("close"); return 2; }
    fclose(in);
    fprintf(stderr, "encoded %llu bytes -> %llu byte raw LZMA1 stream (+13 byte header)\n",
            (unsigned long long)in_size, (unsigned long long)out_bytes);
    return 0;
}
