# 130.026.001 CarPlay daemon patches

The 130.026.001 CarPlay daemon in the native CarPlay bundle needs two binary
patches before it can drive the test unit's OMX stack and the software
decoder. These scripts apply the patches reproducibly and verify both the
input and output SHA-256. They contain no BMW code: only offsets, expected
bytes, replacement bytes and hashes.

The base daemon is **not** included. Obtain the 130.026.001 native CarPlay
bundle from its author/community, verify the original daemon hash below, and
run the patches on your own copy.

## Why two patches

1. **OMX port-definition size 176 -> 96.** The daemon was built against a
   176-byte `OMX_PARAM_PORTDEFINITIONTYPE`; the older `libnvomx` on this unit
   expects 96 bytes. `GetParameter(OMX_IndexParamPortDefinition)` with
   `nSize=176` returns `OMX_ErrorBadParameter` (0x80001005), and the daemon
   exits with `video: backend unavailable (rc=-4)`. Six `mov r3, #176`
   instructions become `mov r3, #96`.
2. **Input buffer clamp 8 -> 10.** Port 0 reports `nBufferCountMin=10`, but
   the daemon clamped `nBufferCountActual` to 8, allocated eight buffers,
   never populated the port and timed out in Loaded -> Idle. The clamp becomes
   10. The daemon's OMX app structure already has room for ten input buffer
   pointers.

After those two fixes the daemon reaches `video: backend=1 ready (800x480)`
and completes the Idle/Executing transitions. The stock TVMR decoder still
cannot decode the CarPlay H.264 High Profile stream; the software decoder
shim (`decoder/`) is a separate step.

The `alloc4m` patch is the third piece: the daemon asked for a 38,016-byte
output buffer for the first frame, but an 800x480 I420 frame is 576,000
bytes. `SetParameter` for a larger `nBufferSize` is accepted but ignored by
the old `libnvomx`, so the patch redirects the first output-buffer size load
to a small code cave that requests 4 MB. The cave overwrites the
`--video-shm` help string, so that option no longer works in the patched
daemon; the tegra video backend does not use it.

## Hashes

| Stage | SHA-256 |
|---|---|
| Original 130.026.001 daemon `entrynav_carplayd_entrynav` | `43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe` |
| After `patch_130_daemon.py` (v2) | `0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695` |
| After `patch_130_daemon_alloc4m.py` | `d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26` |

The final hash is the daemon used in the 2026-12-31 software-decoder tests.

## Usage

```sh
python3 daemon-patch/patch_130_daemon.py \
    /path/to/original/entrynav_carplayd_entrynav \
    /path/to/entrynav_carplayd.v2

python3 daemon-patch/patch_130_daemon_alloc4m.py \
    /path/to/entrynav_carplayd.v2 \
    /path/to/entrynav_carplayd_entrynav.alloc4m
```

Both scripts refuse unexpected input bytes or hashes and never modify the
input. The alloc4m script expects the v2 output of the first script.

## What the patches do not fix

- H.264 High Profile/CABAC/8x8 decoding (use the software decoder path).
- Audio. CarPlay sessions currently have no audio.
- The IPv6 firewall rule for AirPlay port 7000.
- The HMI plugin, pairing, or session stability.
- Any stock file. Nothing here flashes firmware or modifies the car coding.

See [../docs/REPRODUCE.md](../docs/REPRODUCE.md) for the full sequence and
[../docs/SOFTWARE-DECODER.md](../docs/SOFTWARE-DECODER.md) for the decoder.

## Origin

These scripts were written for this project and tested against the
130.026.001 bundle. They are published under the repository's GPL-3.0-only
license. The original daemon and patched derivatives are not distributed
here.
