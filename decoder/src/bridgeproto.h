/*
 * Framed protocol between the OMX shim (swomx.c) and the H.264 helper
 * (h264sb.c).  Both processes are little-endian ARM; sizes and field offsets
 * are asserted at compile time on both sides.
 *
 * Input records carry one complete access unit (flags & 0x10) plus the flush
 * generation.  FLUSH tells the helper to drop only partial input/parameter-set
 * staging; the decoder reference state is deliberately kept.  The shim marks
 * every access unit with a monotonically increasing seq and derives PTS from
 * generation and seq.  Output records carry that PTS back plus the generation
 * decoded from it, so the shim can discard late frames from before a flush.
 */
#ifndef CARPLAY_BRIDGE_PROTO_H
#define CARPLAY_BRIDGE_PROTO_H

#include <stdint.h>

#define BRIDGE_IN_MAGIC  0x31494e42u  /* bytes "BNI1" */
#define BRIDGE_OUT_MAGIC 0x314f5554u  /* bytes "TUO1" */

enum {
    BRIDGE_IN_AU = 0,
    BRIDGE_IN_FLUSH = 1
};

typedef struct {
    uint32_t magic;
    uint32_t type;
    uint32_t gen;
    uint32_t flags;
    uint32_t len;
    uint32_t seq;
} BridgeInHdr;

typedef struct {
    uint32_t magic;
    uint32_t gen;
    uint32_t size;
    uint32_t flags;
    uint64_t pts;
    uint32_t seq;
    uint32_t reserved;
} BridgeOutHdr;

_Static_assert(sizeof(BridgeInHdr) == 24, "BridgeInHdr size");
_Static_assert(sizeof(BridgeOutHdr) == 32, "BridgeOutHdr size");

#endif
