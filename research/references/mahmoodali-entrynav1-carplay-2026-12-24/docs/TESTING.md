# Validation

## ARM focus lab

From the repository root in Windows PowerShell run `wsl.exe -d Ubuntu-24.04 --exec bash tools/run_focus_lab.sh`. The script uses the local tools under private/arm-lab/sys/usr, or equivalent tools on the WSL system path. It rebuilds only private/arm-lab/run/focus.arm and its reports. Keep the script in LF format.

Toolchain tested on Ubuntu 24.04 x86-64 in WSL. Ubuntu archive packages were unpacked into the private lab without system installation. GCC 13.2.0, binutils 2.42, QEMU 8.2.2. To reproduce in a separate Ubuntu environment use gcc-13-arm-linux-gnueabihf, cpp-13-arm-linux-gnueabihf, binutils-arm-linux-gnueabihf, qemu-user and their standard dependencies. The local copy uses libisl23, libmpc3, libmpfr6, libcapstone4 and liburing2. The runner needs bash, readelf, grep and timeout.

The static ELF uses ARMv7-A, EABI5, VFPv3-D16 and VFP register arguments. QEMU models a Cortex-A9 with NEON and D32 disabled. Initial configuration with only NEON disabled was rejected by QEMU. The corrected profile passed all checks, including 16 grant masks crossed with seven nonempty combinations of reversing, parking and warning flags. The trace contained only exit(0). User-mode QEMU is not a security sandbox. Only run the original synthetic program. No BMW images or dynamic system libraries are needed.

## Discovery tests

14 tests pass including three inventory tests for UTF-8 lists, mixed case, incorrect versions, suffixes, empty files, duplicate names and ZIP inspection without extraction. The installed Lite SWFL directory correctly returned twelve missing results.

Run `python -m unittest discover -s tests -v` from the project root. Eleven tests cover byte orders, missing and invalid sizes, unsupported generations, field filtering, multiple SWFL records, unchecked labels, overwrite refusal, quick reports, typed component validation and partial comparisons. Inputs are synthetic or public component references. No physical connection, ECU data or manufacturer tools needed. These tests do not establish export format compatibility.

Future isolated tests must compare against an unmodified baseline. Record version, stimulus, expected result, observed latency, memory, CPU, dropped frames and outcome. Test repeated cold/warm starts, unplug during negotiation and calls, rejected audio focus, hung process, key repeats, steering controls, Siri echo, navigation ducking and microphone release. Verify PDC tones, camera and warnings during foreground use, after crashes and on dismissal via every normal exit. Reject lost or duplicated input, delayed OEM functions, retained microphone, silent factory audio, crash loops or failed removal.

## Synthetic projection replay

On Windows with the existing private WSL ARM lab, Pillow, Segoe UI, FFmpeg with libx264 and FFprobe, run `python tools/projection_lab.py`. This regenerates projection-high.mp4, projection-baseline.mp4 and projection.png in `private/arm-lab/run`. Both 800 × 480 clips passed host decode with 390 frames each at 30 fps, Constrained Baseline and High level 3.1. No hardware acceleration claim.

`python -m unittest discover -s tests` passed 18 tests here, including three guest tests skipped when the private QEMU binary is absent. The original focus lab also passed all 112 interruption cases.

Graphics comparison used local dependency metadata only. Five clients share WAL2D, EGL and GLESv2 across two packages. Regression suite passed 18 tests. No graphics service or vehicle binary was executed.

The four follow-up pairs passed eight member CRC and repeat SHA checks. See [scope and limitations](HMI-PROFILE.md). The HMI compatibility review used file, readelf and filtered nm counts. No vehicle test.

Early Video sample checked independently by SPS header and FFprobe. Both identified Constrained Baseline level 3.0. Temporary clip removed. No target playback.

From the project root run `wsl.exe -d Ubuntu-24.04 --exec private/arm-lab/sys/usr/bin/make check`. Local dependencies include matching Ubuntu GCC/G++ 13.2 ARM cross tools, GNU Make, QEMU and host X11, EGL, GLES2 and Python. The local abi directory holds the four extracted files including libX11.so.6.3.0. Use EGL_PLATFORM=surfaceless for the host without X11. The X11 run passed with 384,000 matching cyan RGBA pixels plus four expected DT_NEEDED names and /lib/ld-linux.so.3. The separate Python suite passed 18 tests.

[Capability audit](CAPABILITY-AUDIT.md) cross-checked the APPKERN CRC, embedded kernel configuration, ALSA aliases and string false positives. No hardware tests.

## carplayd

`python -m unittest discover -s tests` ran 24 tests, all passing: the earlier 18 plus six for carplayd. `make check` also passed. No target BMW code or hardware was run.

## Native layer tests

43 root tests passed, plus `make check`. The linked `build/carplayd` was inspected with readelf and never run.

## Bridge lifecycle review

The committed scaffold d4b7100 passed 24 tests and the first expanded snapshot passed 43. After the changes on top of ac51408, python -m unittest discover -s tests passed all 47 with no skips. Four new lifecycle checks exercise fake ARM peripherals only. All 93 direct undefined symbol names of the final linked ELF matched local ABI library exports after normalising default version markers. No vendor code was executed.

## Transport failure checks

After 63cfbb9, all 49 tests passed with no skips. The fake bridge covers partial microphone headers and payloads and failed capture startup. Protocol checks cover heartbeat timer wrap, failed header invalidation, active microphone requirements and reset.

The WSL carplayd and check targets passed. The workstation X11/EGL sample matched 384,000 ARM pixels. The build checks 93 strong imports against exports from nine direct dependencies and separately checks four OpenMAX names. Negative controls with a missing and mismatched OpenMAX provider both failed as intended. This does not resolve indirect dependencies, validate C prototypes or execute vendor code.

After 6bdebba, 51 tests passed without skips. Synthetic CPC200 timestamped frames reached the fake decoder. Phase zero stopped capture without physical unplug. Navigation completion cleared alternate routing. See [pinned sources](BRIDGE-REVIEW.md#cpc200-ccpa-protocol-comparison).

After 0475cce, 53 tests passed with no skips. Forced decoder startup timeout emitted a heartbeat during the wait. A synthetic corruption callback triggered one outbound keyframe request while preserving the displayed frame and zero drops. Healthy input and inbound type 12 alone produced no request. Protocol tests cover cooldown, heartbeat ordering and cancellation on unplug. The ARM link and 384,000 pixel workstation comparison passed. No actual bridge response was tested.

After 336de6d, all 59 tests passed without skips. Tests include non-default USB endpoints, busy and unsuitable interfaces, replacement phone capture isolation, missing video headers and changing AVC profiles. Static ARM comparison resolved 96 strong imports across nine direct libraries and four OMX names. The workstation matched 384,000 pixels.

At 4721edd, six simulation cases failed across the first three review findings. Both stop signals allowed later PCM playback. Replacing a stream, a short video packet, invalid geometry and lost framing each produced zero keyframe requests. After fixes, 64 root tests passed. Tests also cover deferred first-frame recovery and cancellation by phase zero. The ARM link check resolved 96 strong imports and four OMX names. All 384,000 workstation pixels matched. No actual device was involved.

## Neutral prediction after f5193c2

All 67 root tests and make carplayd check passed. ARM QEMU rewrote two 30-frame 800x480 High streams with one and four slices per picture. FFmpeg framemd5 matched all frames. Splitting at the first P slice gave identical output. B slices, conflicting switches, already weighted syntax and insufficient capacity were rejected. Six synthetic video packets reached fake OMX via simulated USB in a separate check.

Manual comparison used [synthetic fixtures W10 through W13](https://github.com/Gadzhovski/mib1-high-carplay-androidauto/tree/34e5422d17c3e3b651d29968e7706c7af450671e/engine/tests/clips) verified against Git blob IDs and kept private. For each, run build/test_video.arm under the lab QEMU with arguments w INPUT OUTPUT after the video tests. Each inserted 599 prediction tables and retained all 600 FFmpeg frame hashes and timestamps. The two published [CarPlay parameter sets](https://github.com/lvalen91/CPC200-CCPA_resources/blob/e7635b81c5e383a496c2caf6145ac0821e7854f9/documentation/02_Protocol_Reference/video_protocol.md) changed weighted_pred_flag from 0 to 1, keeping profile 100, CABAC and 8x8 enabled. They contain zero slices. No timing or vendor decoder inference follows.

After 737f5e1, 68 tests and make carplayd check passed. Coverage includes duplicate phase 8, timer rollover, no video, P-only video, IDR suppression, cancellation and phase 13 capture and video teardown. No physical adapter tested.

After 7dcb99d, the QEMU startup stub verified the ARM entry call boundary, argument handling, disabled hardware exit, invalid options and a synthetic stream. Negative dependency tests covered missing libraries and conflicting versions. All root tests and make carplayd check passed. See [launch assessment](LAUNCH-ASSESSMENT.md).

## Publication checks

Run python tools/check_public.py against the staged index and add --history for a proposed public repository. The scanner reports categories and indices without printing matched values. Check the exported tree against the reviewed index and inspect author metadata separately. Generic matching cannot detect every short identifier or arbitrary encoding. Never put a real identifier in a test.

The publication review passed 72 root tests. No vehicle connection was used.
