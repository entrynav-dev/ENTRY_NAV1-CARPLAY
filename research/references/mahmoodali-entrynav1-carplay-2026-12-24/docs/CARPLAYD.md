# carplayd

Offline code only. It does not change the [hold on the in-car daemon](CAPABILITY-AUDIT.md). Nothing has run against real hardware or real vendor libraries.

## Builds

| Output | What it is |
|---|---|
| `build/carplayd` | Links libilmClient, EGL, GLESv2, X11, ALSA, libusb, libdl, libc and libgcc_s from the extracted image; loads libnvomx with dlopen. **Never executed.** |
| `build/carplayd.sim` | Same sources, static, with fake libraries (`tests/sim_*.cpp`). Run under QEMU. |

Only the static simulator runs the adapter loop. The linked image refuses hardware mode with status 3. Inspect it as an ELF only. Its loader would still map the vendor libraries before reaching main.
The simulator uses fake LayerManager calls and synthetic IDs only. `--force-baseline-sps` is off by default.
The crash handler attempts to log a backtrace to `/tmp/carplayd.log`. This is best effort and cannot guarantee recovery. A loop stuck for 10 s is ended by SIGALRM.

See the [EntryNav1 compatibility review](BRIDGE-REVIEW.md) for remaining hardware and protocol gaps.

## Unverified

* `src/ilm_test.cpp` is a pixel generator and verifies no DISPLAY or LayerManager call. `DISPLAY=:0.0` comes from [HMI profile](HMI-PROFILE.md).
* LayerManager prototypes follow the public GENIVI successor API and, for the control calls, memory. The car's revision is unknown.
  The code declares opacity as a double. A successful link does not validate the calling signature.
* OMX uses the Khronos 1.1.2 headers in `third_party/openmax`. Planar output, packet splitting and the version check are untested on NVIDIA's decoder.
* Rewriting the SPS cannot convert CABAC, B-slices or 8x8 transforms. Community reports say the phone sends High profile. There is no software decoder.
* There is no GLES software fallback for decoding: if the decoder fails, video stays off and is retried with a back-off.
* The simulator selects a unique vendor bulk pair from the active USB descriptors. ALSA routing, echo and priority are untested.
* The parser uses the outer length and treats the fourth video field as a timestamp. See the [protocol comparison](BRIDGE-REVIEW.md#cpc200-ccpa-protocol-comparison). PCM formats for decodeType 3 and 7 and the volume ramp message are from recollection.
* A keyframe request repeats (2 s, doubling to 16 s) until an Annex B IDR arrives. Seeing the IDR does not show it decoded. An IDR larger than the free decoder buffers is still dropped and asked for again every 2 s.
* After a failed write the dongle is reset with `libusb_reset_device` before reopening. After three refused resets it reopens without one. Whether a real dongle recovers this way is untested.
* Phase 0 is treated as the phone leaving: video, audio and commands are ignored until another Plugged. If a real dongle sends Phase 0 briefly without a new Plugged, the session stays blank until USB is replugged.
* Phase 13 closes the session until another Plugged. What a real dongle sends after it is unknown.
* The Command 12 startup timer arms only if Phase 8 follows Plugged, and an earlier recovery request cancels it. The real message order is unverified.
* `--neutral-weights` (simulator only) rejects some legal streams and then keeps asking for keyframes: trailing CABAC zero words, end-of-sequence NALs, several PPS IDs, or an SPS repeated without its PPS.
* `/tmp/carplayd.conf` and the log are in a shared directory. Loss of the X server can end the whole daemon.

## Build and test

In WSL: `private/arm-lab/sys/usr/bin/make carplayd sim` with `LD_LIBRARY_PATH` set as in the tests.
From Windows: `python -m unittest discover -s tests`. Tests are skipped, not failed, without the ARM lab, MSVC or FFmpeg.

The build runs tools/check_daemon_abi.py against local firmware metadata. It checks the daemon's direct imports and the four dynamic OMX names. See the [installation decision](BRIDGE-REVIEW.md#installation-decision-after-0475cce) for the limits of that check.

## Neutral prediction experiment

`--neutral-weights` applies only to the fake USB video pipeline in `build/carplayd.sim`. It defaults off and conflicts with `--force-baseline-sps`. The file scanner `--mock-stream` does not use the renderer.

The [MIB1 implementation notes](https://github.com/Gadzhovski/mib1-high-carplay-androidauto/blob/34e5422d17c3e3b651d29968e7706c7af450671e/engine/src/h264wp.h) describe inconsistent Tegra 2 decoding with weighted prediction disabled. Our working hypothesis is that enabling it may help the BMW component too. Shared hardware and the OMX component name do not establish identical decoder behaviour. The original C++ experiment uses the project's bit reader and writer and the [H.264 specification](https://www.itu.int/rec/T-REC-H.264/en). No upstream GPL source or clips are incorporated.

The experiment assumes complete Annex B NALs, one active SPS/PPS pair, progressive 8-bit 4:2:0 Main or High, CABAC, I/P slices, picture order type 0 or 2 and no existing weights. It sets the PPS prediction flag and inserts default unit weights and zero offsets for every active list 0 reference. It regenerates CABAC alignment and byte escaping. It preserves the profile, picture order and coded samples. Separate MIB1 picture-order and duplicate-frame latency techniques are outside this experiment.

On detected unsupported syntax, missing state or insufficient space, the simulator discards the packet, clears the context and signals loss through the regular recovery path. Recovery needs fresh parameter sets. This is a restricted header editor, not a complete H.264 validator. An actual Baseline-only decoder would still be incompatible.
