# carplay-en1

EntryNav1 hardware layer for the upstream `entry-carplay` core. The upstream
core is **not** vendored here; fetch it from
<https://github.com/deathwalker80/entry-carplay> (GPL-3.0-only). This tree
was built against a December 2026 snapshot of that project.

The EntryEvo HAL files are replaced:

| Upstream EntryEvo | EntryNav1 here |
|---|---|
| `cp_display_evo.c` (libxsvideo, omapdrm, LayerManagerControl) | `src/en1_display.c`: `gst-launch-0.10` child, `fdsrc ! video/x-h264,stream-format=byte-stream,alignment=au ! nv_omx_h264dec ! nv_gl_eglimagesink`, screen size from `/sys/class/graphics/fb0` |
| `cp_touch_evo.c` (UDP 30567) | `src/en1_touch.c`: evdev `/dev/input/event*`, ABS_X/Y + BTN_TOUCH or ABS_MT_*, EVIOCGRAB, same HID report |
| `cp_knob_evo.c` (socket `/var/run` or `/tmp`) | `src/cp_knob_evo.c`: also `/run/vmost_sockstream` (EntryNav1 vmostd.socket). This file is a modified copy of the upstream file (Copyright (C) 2026 DeathWalkeR, GPL-3.0-only). |
| `cp_alsa_evo.c` | unchanged upstream; EntryNav1 PCMs such as `dev_a4a` (out) and `dev_mic` (in) |
| `cp_source_evo.c` | unchanged upstream; needs the vMOST socket and `vmostFblockRegister` |

## Build

The Makefile expects the upstream tree at
`../references/upstream-entry-carplay` (relative to this directory), or pass
another path with `make U=/path/to/entry-carplay`. Upstream's
`make deps`/`make` must work first; it fetches lwIP, Monocypher and Mbed TLS
at pinned versions (not included here).

```sh
git clone https://github.com/deathwalker80/entry-carplay ../references/upstream-entry-carplay
make -C ../references/upstream-entry-carplay deps
make && make check        # ARM hard float, glibc <= 2.15 symbols
make test                 # host test of the display-size parser and touch axis scaling
```

`ZIG` defaults to `python3 -m ziglang`; override it as needed. The
`MCPU` default in the Makefile is `cortex_a9-neon`, which in Zig means
Cortex-A9 **without** NEON. Builds with NEON crashed on the test unit's
Cortex-A9; keep NEON disabled. The project used a NEON-free build.

Environment overrides: `EN1_GST_LAUNCH` (path to gst-launch),
`EN1_DISPLAY_PIPELINE`, `EN1_FB0` (framebuffer sysfs dir), `EN1_TOUCH_GRAB=0`
(do not grab the touch device).

## Status

This is **not** the chain that produced the working video reported in the
top-level README. It is included as the source of the native `en1_carplay`
payload used by the earlier 0.10.0 installer.

- Builds and host tests pass; the replacement display/touch code was
  exercised on the test unit only partially.
- The shipped payload had been built with NEON and crashed with `undefined
  instruction` at `mbedtls_ctr_drbg_seed` (`vmov.i32 q8`). A NEON-free build
  passed the Apple authentication coprocessor probe (chip version 0x03,
  protocol 2.0).
- The display pipeline needed complete H.264 caps (width/height/framerate)
  and a small fdsrc blocksize (4096) before a test clip reached EOS. Physical
  visibility of that clip was **not** established: the backlight was off
  during the test and the clip was not retested afterwards.
- `EntryCarPlayDW` is an EntryNav2 HMI plugin and not a drop-in EntryNav1
  fix. The known EntryNav1 plugin was not verified for this ABI.
- Audio routing and the vMOST controller protocol on this generation are
  unverified in this route; the current project status is no audio.

Do not expect this tree alone to produce a working CarPlay unit. See the
top-level [README](../README.md) and
[../docs/TEST-STATUS.md](../docs/TEST-STATUS.md).
