# Test status: what is verified and what is not

Status date: 2026-12-31 (CET). Test vehicle: BMW F31 LCI 2018, EntryNav1
(`HU_ENTRYNAV`), SW `130.026.001`, 800x480 display, root SSH. Only this one
vehicle was used for live tests.

## Live status (older decoder build)

The earlier live test used an older software decoder. It produced visible
CarPlay video with the 130 HMI plugin, but with visible H.264 artifacts, no
audio, high latency and frequent session resets/crashes. Resets were often
correlated with the Blitzer speed-camera app auto-starting over CarPlay; the
cause is not isolated. Occasional head-unit reboots were observed during
audio experiments. None of these live symptoms has been re-tested with the
new decoder generation described below.

## Offline verification (new decoder generation, 2026-12-31)

| Check | Result |
|---|---|
| `h264sb` host test groups (protocol, fragmentation, flush/generation, errors, threads, EOF, config staging, protocol errors) | **9/9 PASS** |
| Shim host self-test with deterministic fake helper | **4/4 PASS**: input dedupe, output dedupe, flush keeps helper and discards old generations, flush-race (input submitted during flush stays queued, `kept_in=1`, frame gen=1) |
| Shim + `h264sb`, QEMU (Cortex-A15, 800x480, 60 frames) | **60/60 frames**, all 60 FNV hashes identical to the validated baseline |
| QEMU flush / mid-GOP test | one helper process; 24/24 inputs returned; 10 zero-length outputs; 10 frames before flush; P-frames mid-GOP continue after flush; IDR restart after a second flush with identical hash |
| maxFPS parser, QEMU (ARM Linux) | 15/20/25/30/60 -> exit 0; 10/14/61 -> `invalid --max-fps (expected 15 to 60)`, exit 2 |
| Audio bridge, host | **26/26 PASS**: exact Evo/dealloc bytes, F4 server model, reply parsing, CLI validation, legacy `audio` mode sends nothing |
| Audio bridge, ARM | cross-build succeeds (hash `d89a737011047233e46db431d68b99d38650724e8148ebceb035f9253981b11b`) |

The QEMU runs use an Alpine ARMv7 kernel, `qemu-system-arm -M virt -cpu
cortex-a15` and a static direct link of shim and client. They do not replace
a test of the dynamically loaded glibc `libnvomx.so`, the real iPhone stream
or the HMI/GLES load. Logs and evidence remain private.

## Daemon patches

- Original bundle daemon `43546736...` -> v2 `0d96b2c8...` ->
  alloc4m `d3a67768...` -> maxFPS `0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553`.
- Each script verifies its input and output hashes and never modifies the
  input. The maxFPS step was tested in QEMU for the accepted and rejected
  boundary values.

## Publication-time checks (this repository)

- FFmpeg 7.1.1 ARMv7/musl build script plus `build_h264sb.sh` rebuilds
  `h264sb` byte-identically (`651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7`).
- A fresh `libnvomx.so` rebuild differs from the tested binary
  (`879bcc399d...`) only in debug information; all allocated, executable and
  writable ELF sections were byte-identical. Use
  `--allow-unverified-decoder` for a local rebuild.
- `ssh-install/carplay130.py` was exercised end-to-end against a simulated
  SSH remote (upload, three-stage daemon patch, start with `--maxfps`,
  session wait, plugin install, status, cleanup) and its remote scripts
  passed `sh -n`. **It has not been run end-to-end against a real head unit
  as this packaged script**; the underlying command sequence comes from the
  2026-12-31 project automation and the offline commands above.

## Not verified / open

- **Live test of the new decoder pair** on the F31 HU (including real iPhone
  H.264 stream, glibc dynamic loading, HMI/GLES load, latency and stability).
- **Audio and volume:** no working CarPlay audio. Source rate, channel count,
  resampling behaviour and physical volume binding must be measured live.
  For focus/volume there is no offline-proven, live-capable trigger, no
  focus helper and no head-unit change; the AudioProcess-DSI candidates and
  open items are listed in [AUDIO.md](AUDIO.md).
- **Open shim/helper residual risks (not fixed):** helper auto-restart;
  callbacks on Stop/Idle; 5-second timeout recovery; missing multi-AU
  splitting; 0-byte ENDOFFRAME records; SPS/PPS staging; non-IDR sync after
  flush; missing command mutex.
- **Session stability and latency:** the earlier resets/crashes (Blitzer
  correlation) and high latency remain to be re-evaluated.
- **Head-unit reboot risk** with the daemon's vMOST auto mode remains.
- **Persistence:** the chain lives in `/tmp`; no service unit or permanent
  firewall rule is installed.
- **Display formats:** only 800x480 I420; no runtime format change.
- **Other phones / SW versions / screen sizes / long sessions:** untested.
- **Installer 0.10.0 and FLIC/HUTR=0 routes:** still unproven on a supported
  car and never run on real hardware respectively.
- **Native `carplay-en1` route:** not run end-to-end on a head unit.
