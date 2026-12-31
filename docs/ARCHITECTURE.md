# Architecture of the working software-decoder chain

Status: 2026-12-31. Target: BMW F31 LCI 2018, EntryNav1 (`HU_ENTRYNAV`),
SW `130.026.001`, 800x480. This document describes the chain that produced
visible video on the test car. It also records which parts are **not** in
this repository.

## Components

| Component | In repo | Role |
|---|---|---|
| 130 CarPlay daemon (`entrynav_carplayd_entrynav`) | No (patches in [`daemon-patch/`](../daemon-patch/)) | Handles USB/NCM, Apple authentication, iAP2, AirPlay, screen-data, OMX video integration, GLES output and the RHMI Unix stream. The tested daemon is the third-party native daemon after the binary patches in `daemon-patch/`. |
| 130 HMI plugin (`libEntryNavCarPlay.so`) | No | Third-party HMI plugin that gives CarPlay a screen surface and route. Installed below `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay`; HMI must be restarted for it to load/unload. |
| `libnvomx.so` (source: `decoder/src/swomx.c`) | Yes | Minimal OMX IL replacement for `OMX.Nvidia.h264.decode`. The daemon loads it through `LD_LIBRARY_PATH` instead of the stock library. |
| `h264sb` (source: `decoder/src/h264sb.c`) | Yes | Static ARMv7 helper; decodes Annex-B H.264 from stdin to raw I420 on stdout using libavcodec. |
| `vmost_bridge` (source: `decoder/tools/vmost_bridge.c`) | Yes | Reads iDrive-controller messages (vMOST FBlock `0xE5`) through `libvmostclient.so.1` and turns them into RHMI `term_key` lines. Optional `audio` argument toggles A4A sources 30/31 (FBlock `0xF4`, instance 1, function `0x100`); that route is experimental. |
| `rhmi_proxy` (source: `decoder/tools/rhmi_proxy.c`) | Yes | Diagnostic man-in-the-middle between HMI plugin and daemon RHMI socket. Logs both directions and forwards lines from an injection FIFO to the daemon. |
| `jack_meter` (source: `decoder/tools/jack_meter.c`) | Yes | Connects to two JACK source ports for a few seconds and reports peak/RMS. Used while investigating the missing audio. |
| `watchdog.sh` (source: `decoder/tools/watchdog.sh`) | Yes | Bounded auto-restore after a test run: stops only the test daemon/proxy/helper, removes only the test plugin directory, restarts HMI, removes only firewall rules marked by the test runner. |
| `omx_test`, `omx_test_musl`, `omx_flush_test` | Source yes, binaries no | Standalone OMX shim test clients; `omx_flush_test` exercises `OMX_CommandFlush`. |
| Stock NVIDIA OMX/TVMR libraries, kernel, HMI, audio stack | No | Remain on the head unit. |

The daemon and HMI plugin binaries are excluded by project policy (stock
derivatives / third-party binaries). Without them the shim cannot produce a
CarPlay picture, so this repository is not a self-contained reproduction.

## Data flow

```
iPhone (wired USB CarPlay)
   |
   v
130 CarPlay daemon ---- AirPlay / H.264 stream over usb0/IPv6 (TCP 7000)
   |                         ^
   | LD_LIBRARY_PATH         | narrow ip6tables ACCEPT rule for usb0
   v
libnvomx.so (swomx)  --stdin (Annex-B)-->  h264sb
   ^                                          |
   |  OMX FillBufferDone (I420, 800x480)      |
   +------------------------------------------+
   |
   v
daemon GLES renderer -> HMI screen surface
   ^
   | RHMI Unix stream (/tmp/entrynav-rhmi.sock)
   |
130 HMI plugin  <--- rhmi_proxy <--- vmost_bridge <--- vmostd FBlock 0xE5 (iDrive)
```

### OMX shim contract

The tested daemon uses the old 96-byte `OMX_PARAM_PORTDEFINITIONTYPE` of the
26x-generation `libnvomx` and needs 10 input buffers. The shim implements:

- Port 0 (input): 10 buffers, 1,566,720 bytes each, H.264/AVC.
- Port 1 (output): 10 buffers, 4,194,304 bytes each, I420 (`0x13`),
  800x480, stride 800, slice height 480.
- `OMX_GetHandle`, `SendCommand`, `GetParameter`, `SetParameter`,
  `GetExtensionIndex`, `GetState`, `AllocateBuffer`, `FreeBuffer`,
  `EmptyThisBuffer`, `FillThisBuffer`, `SetCallbacks`.
- Vendor index queries for `OMX.Nvidia.index.param.h264disabledpb` and
  `OMX.Nvidia.index.param.vdecfullframedata`.
- `StateSet` transitions Idle/Executing/Loaded; the helper and its two
  threads start on Executing and stop when Executing is left. Callbacks are
  never invoked while the internal shim lock is held.

The renderer uses its planar I420 path when `eColorFormat != 0x15`:
Y at offset 0, U at `stride*sliceHeight`, V after the U plane. `h264sb`
writes exactly that layout.

### Integration test stages

1. **QEMU** with a static musl direct-link client: 60/60 frames of a
   High Profile CABAC/8x8 clip, 576,000 bytes each, clean teardown.
2. **Standalone on the head unit** with the hard-float shim and
   `omx_test`: 60/60 frames, frame hashes identical to QEMU, frames 0/30
   visually inspected.
3. **Daemon-only preload**: the unmodified 130 daemon loaded the shim,
   allocated 10 input and 10 output buffers, started `h264sb` and logged
   `video: backend=1 ready (800x480)`.
4. **Real phone session** with the HMI plugin: video became visible, with
   the issues listed in the top-level README.

## Head-unit paths and state

| Path | Purpose |
|---|---|
| `/tmp/carplay130-sw` | Staging directory used by the tests for `libnvomx.so`, `h264sb`, test clips, logs, PID/state markers and the helper log. `/tmp` is tmpfs and is cleared on reboot. |
| `/tmp/carplay130-sw/h264sb` | Default helper path expected by the shim; override with `CARPLAY_SWDEC_HELPER`. |
| `/tmp/carplay130-sw/helper.log` | Default helper log; override with `CARPLAY_SWDEC_HELPER_LOG`. |
| `/tmp/entrynav-rhmi.sock` | RHMI Unix socket the daemon listens on in the test setup. |
| `/var/opt/hmi/data/rw/Plugins/EntryNavCarPlay` | HMI plugin directory. Removed again after tests; not persistent in the working setup. |
| `/var/local/data/EntryCarPlay` | Install path of the earlier 0.10.0 native-app route. Not used by the decoder chain. |
| `/run/vmost_sockstream` | vmostd socket used by the native `carplay-en1` route. |

Mounts observed on the test unit: `/` is UBIFS (`ubi0:ev_fs`, rw, about
23 MB free), `/var` is ext4 (rw, **noexec**, about 772 MB free), `/tmp` is
tmpfs (32 MB, rw, exec, volatile), `/aufs/kisu` is ext4 and read-only. A
persistent installation therefore needs either a path on `/` for the
binaries or a `/var` copy staged into `/tmp` at start, plus a systemd unit.
The working setup does neither yet.

## Network

IPv6 INPUT is DROP by default. The phone's inbound AirPlay connection to
TCP port 7000 on `usb0` needs an ACCEPT rule. Tests added temporary rules
such as:

```sh
ip6tables -I INPUT 1 -i usb0 -j ACCEPT
ip6tables -I OUTPUT 1 -o usb0 -j ACCEPT
```

and removed them afterwards. A permanent narrow rule (for example
`-i usb0 -p tcp --dport 7000 -j ACCEPT`) is still to be implemented and
installed by a production installer.

## Test-run environment variables

| Variable | Consumed by | Meaning |
|---|---|---|
| `LD_LIBRARY_PATH` | daemon | Must point at the directory containing the shim `libnvomx.so`. |
| `CARPLAY_SWDEC_HELPER` | shim | Helper executable path; default `/tmp/carplay130-sw/h264sb`. |
| `CARPLAY_SWDEC_HELPER_LOG` | shim | Helper stderr log; default `/tmp/carplay130-sw/helper.log`. |
| `SWOMX_TRACE` | shim | If set, enables shim tracing. |
| `EN1_GIVE_BACK` | cleanup script | Set to `uevent` to prefer uevent re-enumeration over the default authorized toggle. |
| `EN1_BIN_DIR`, `EN1_DATA`, `EN1_STAGE`, `EN1_STOP_CECONN` | supervisor | Paths and staging behavior of the earlier native-app service. |

`vmost_bridge` usage: `vmost_bridge [inject-fifo|-] [exit-request-file|-] [audio]`.
`rhmi_proxy` usage: `rhmi_proxy <listen_path> <daemon_path> <inject_fifo>`.
`jack_meter` usage: `jack_meter SECONDS SOURCE_PORT_L SOURCE_PORT_R`.
`watchdog.sh` takes a timeout in seconds; write
`/tmp/carplay130-sw/watchdog.cancel` to disarm it.

## Failure modes seen

- Repeated session resets/crashes, often when the Blitzer speed-camera app
  auto-starts over CarPlay. Root cause not isolated.
- Occasional head-unit reboots during audio experiments; not isolated.
- No audio in CarPlay sessions.
- Visible H.264 artifacts and high latency with the software decoder.
- `vmost_bridge` exists because the daemon's own vMOST mode rebooted the
  EntryNav1 under test when started; the bridge replaces that mode.

## Operational safety

All tests were staged from `/tmp`. HMI, USB mode, firewall and plugin
directory were restored after each run. No firmware, coding or `/opt` content
was changed by the decoder tests. The test-run watchdog is a convenience, not
a substitute for a recovery plan.
