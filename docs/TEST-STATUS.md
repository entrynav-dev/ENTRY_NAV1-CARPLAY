# Test status: what is verified and what is not

Status date: 2026-12-31 (CET). Test vehicle: BMW F31 LCI 2018, EntryNav1
(`HU_ENTRYNAV`), SW `130.026.001`, 800x480 display, root SSH. Only this one
vehicle was used.

## Verified on hardware or in emulation

### Daemon patches

- The original 130.026.001 bundle daemon hashes to
  `43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe`.
  `daemon-patch/patch_130_daemon.py` reproduces the v2 hash
  `0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695`,
  and `patch_130_daemon_alloc4m.py` reproduces
  `d3a67768538dfbb63db68d506ff0ce322035efe5747710488d9b1dbc90107f26`,
  the daemon used in the 2026-12-31 tests. Both scripts check the input and
  output hashes.
- The two scripts were validated against the bundle daemon. The daemon
  binaries themselves are not distributed here.

### Software-decoder chain

| Item | Evidence level | Result |
|---|---|---|
| `h264sb` on a 60-frame 800x480 High Profile CABAC/8x8 clip | head unit | 60 frames, exactly 34,560,000 bytes, exit 0 |
| Same helper under QEMU ARM | emulation | same output size, exit 0 |
| Shim + helper under QEMU with a static musl direct-link client | emulation | 60/60 frames, clean Idle/Loaded teardown |
| Shim + helper on the head unit with `omx_test` | head unit | 60/60 frames, 576,000 bytes each, hashes identical to QEMU |
| Visual content of decoded frames 0 and 30 | head unit | real test picture, not black |
| 130 daemon loads the shim and starts the helper | head unit, no phone | shim mapped, 10 input + 10 output buffers, `video: backend=1 ready (800x480)` |
| OMX flush test (`omx_flush_test`) | test client | exercised flushes while buffers were held; decoding worked afterwards |
| Real phone session with 130 daemon, 130 HMI plugin and shim | head unit | video became visible |

Decode speed benchmark (FFmpeg CLI, not the full session): 42.4 fps
(1 thread) and 61.2 fps (2 threads) on a low-motion 800x480 clip; 25.7 and
41.0 fps on `testsrc2`. This does not demonstrate acceptable end-to-end
latency.

### Publication-time rebuild and SSH-tool checks (2026-12-31)

- The FFmpeg 7.1.1 ARMv7/musl cross-build script and `build_h264sb.sh`
  rebuilt `h264sb` byte-identically (SHA-256
  `1a9c2d7c22f78a4cb6a83482f48c3354ecdb499191eff308f88d5b6a2a73e398`).
- A fresh `libnvomx.so` rebuild differed from the tested binary only in debug
  information: all allocated, executable and writable ELF sections were
  byte-identical. Use `--allow-unverified-decoder` to accept a local rebuild.
- `ssh-install/carplay130.py` was exercised end-to-end against a simulated
  SSH remote (upload, patching, start, session wait, plugin install, status,
  cleanup) and its remote scripts passed `sh -n`. It has **not** yet been run
  end-to-end against a real head unit as this packaged script; the underlying
  command sequence is the one tested on the car on 2026-12-31.

### Native `carplay-en1` route (not the working chain)

The native `en1_carplay` build replaces the EntryEvo HAL of upstream
`entry-carplay` with EntryNav1 display/touch/knob code. Reported in the
project log on 2026-12-30:

- The shipped payload had been built with NEON and crashed on the test
  unit's Cortex-A9 with `undefined instruction`; a NEON-free build passed
  the Apple authentication coprocessor probe (chip version 0x03, protocol
  2.0, 908-byte certificate).
- The display pipeline reached EOS with a test clip after adding complete
  H.264 caps and a smaller source blocksize. Physical visibility of that
  clip was not established (display backlight was off during the tests), and
  the EntryNav2 HMI plugin is not a drop-in EntryNav1 fix.

It is included for completeness. It is not the chain that produced the
visible CarPlay video reported in the README.

### Installer 0.10.0

- The release was field-tested once on a different, unsupported vehicle
  reporting software `130.008.003`. CarPlay was not installed there; the
  vehicle was left with HUTR `01` written and no restore lock. That run is
  not evidence for a supported `130.026.001` or `130.016.001` car.
- The source tree includes unit and mock tests that cover state-machine,
  coding and error paths, but those tests are not published here and mock
  tests do not prove a vehicle.
- The installer's release binaries, coding keys, exploit assets and the
  current software-decoder chain are not part of this repository.

## Not verified / open

- **Audio:** no working CarPlay audio. Routing experiments with JACK, ALSA
  and vMOST have not produced a verified end-to-end result. Microphone,
  calls and Siri are untested.
- **Stability:** frequent/repeated session resets and crashes. A correlation
  with the Blitzer speed-camera app auto-starting over CarPlay was observed
  but the cause is not isolated.
- **Head-unit reboots:** occasional reboots during audio experiments; cause
  not fully isolated.
- **Latency:** high; no measurement that would predict usability.
- **Persistence:** the working chain is staged in `/tmp` and disappears on
  reboot. No persistent install, service unit, HMI plugin deployment or
  narrow permanent firewall rule has been implemented for it.
- **Display formats:** only 800x480 I420 was tested. Other resolutions,
  colour formats and mid-stream format changes are untested.
- **Other phones and software:** other phone models, iOS versions, other
  EntryNav1 software versions and other screen variants are untested.
- **Long sessions and edge cases:** calls, Siri, reverse camera, app
  switching, long-duration sessions and repeated reconnect are untested.
- **Installer on a supported car:** automatic coding, readback
  verification, restore/rollback, the second service test, the one-port
  cable swap, the OBD2 reset, the DLT boot race and the FLIC path on a
  supported `130.026.001` car remain unproven. The FLIC path was never run on
  real hardware.
- **Native `carplay-en1` on hardware:** not run end-to-end on a head unit.

## Evidence handling

Logs, frame dumps, test clips and device output from the project tests are
kept privately and are not published. They contain device-specific data
(session identifiers, network addresses and phone details). Only sanitized
findings and sources are in this repository.
