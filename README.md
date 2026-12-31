# EntryNav1 CarPlay (F31, HU_ENTRYNAV, SW 130.026.001)

Source and working notes for wired CarPlay on an EntryNav1 head unit
(`HU_ENTRYNAV`, ROUTE) in a 2018 BMW F31 LCI. This is an experimental,
owner-run retrofit: **video works, audio does not, and sessions are not
stable**. Nothing here is a finished product or a supported BMW procedure.

- Target / test vehicle: BMW F31 LCI 2018, EntryNav1 (`HU_ENTRYNAV`),
  SW `130.026.001`, 800x480 display, root SSH available.
- Status date: 2026-12-31 (CET).
- Repository state: source only. No firmware, stock or patched binaries,
  MFi material, credentials, VINs or raw logs are published here.

## Known Issues / Problems

- **Video works, with artifacts.** On the test car, CarPlay video is visible
  with the 130 HMI plugin and the software-decoder path (`libnvomx.so` OMX
  shim plus the `h264sb` helper, sources in [`decoder/`](decoder/)). The
  picture shows visible H.264 artifacts.
- **No audio.** There is currently no audio in CarPlay sessions. Audio
  routing experiments are ongoing; nothing has been verified end to end and
  no audio claim is made.
- **Frequent session resets/crashes.** Sessions repeatedly reset or crash.
  This is often correlated with the Blitzer speed-camera app auto-starting
  over CarPlay. The root cause has not been isolated.
- **Occasional head-unit reboots.** During audio experiments the head unit
  occasionally rebooted. The trigger/cause has not been fully isolated.
- **High latency.** The software decode path adds noticeable latency; video
  and controls respond slowly compared with the factory system.
- **Not persistent and not installer-integrated.** The working decoder chain
  is staged manually under `/tmp/carplay130-sw` on the head unit and is lost
  on reboot. The 0.10.0 installer in [`installer/`](installer/) belongs to an
  earlier route; it has not been validated on a supported 130.026.001 car and
  does not install the software-decoder chain.
- **Decoder limits.** Fixed 800x480 I420 output; no runtime resolution or
  format change; no dropped-frame accounting. A mid-stream format change
  needs a daemon restart. The shim has no hardware-decoder fallback.
- **Narrow test coverage.** Tested only on this one vehicle; other phones,
  software versions, screen sizes and long sessions are untested.

Tested and untested items are listed separately in
[docs/TEST-STATUS.md](docs/TEST-STATUS.md).

## What is in this repository

| Path | Contents |
|---|---|
| [`decoder/`](decoder/) | Sources for the working software-decode path: `h264sb` H.264 helper, `libnvomx.so` OMX shim, OMX test clients, vMOST controller bridge, RHMI diagnostic proxy, JACK audio meter, safety watchdog, build wrappers. |
| [`ssh-install/`](ssh-install/) | One-command root-SSH installer/stager (`carplay130.py`): validates your bundle and decoder, patches the daemon, stages, starts, waits for the phone, installs the HMI plugin, reports status and cleans up. |
| [`daemon-patch/`](daemon-patch/) | Reproducible binary patches for the third-party 130.026.001 CarPlay daemon (OMX ABI, input buffer count, 4 MB output buffer). No daemon binary included. |
| [`exploit/`](exploit/) | Experimental FLIC / HUTR=0 stock-path exploit sources and the installer's USB payload builder. No stock ELF, evidence or tests included; never validated on real hardware. |
| [`bundle/`](bundle/) | Four Apache-2.0 deployment scripts from the third-party native CarPlay bundle (reference only; the bundle binaries are not included). |
| [`installer/`](installer/) | EntryNav1 CarPlay installer 0.10.0 source (Python, web UI), launchers, service/cleanup/supervisor scripts and the Windows askpass helper source. |
| [`carplay-en1/`](carplay-en1/) | EntryNav1 hardware layer (display, touch, iDrive knob) for the upstream `entry-carplay` core, with its Makefile and host test. Upstream core is not vendored. |
| [`docs/`](docs/) | Architecture, reproduction guide, software-decoder notes, installer notes and test status. |
| [`NOTICE.md`](NOTICE.md) | Third-party provenance and what was deliberately excluded. |
| [`SECURITY.md`](SECURITY.md) | What must never be published and how to report a leak. |

## What is NOT in this repository

The working video chain also needs components that cannot be published here:
the 130 CarPlay daemon binary (the third-party native daemon, patched with
[`daemon-patch/`](daemon-patch/)), the 130 HMI plugin
(`libEntryNavCarPlay.so`), stock head-unit libraries, the stock multimedia
stack and the phone. These are **not** included. This repository is therefore
not a complete reproduction on its own; with your own copy of the bundle,
[`ssh-install/`](ssh-install/) automates the whole route over root SSH.

Deliberately excluded: firmware images and extracted root filesystems, stock
and patched BMW binaries/libraries, MFi libraries and certificates, pairing
records, credentials and password hashes, VINs, phone identifiers, UDIDs,
serial numbers, IP/MAC addresses from real sessions, raw logs/evidence, the
project knowledge base, third-party files with unclear licensing and the
upstream HMI application (PolyForm Noncommercial). See
[NOTICE.md](NOTICE.md) for the full list.

## How the working chain fits together

The short version (details and paths in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)):

1. The 130 CarPlay daemon serves AirPlay and loads `libnvomx.so` through
   `LD_LIBRARY_PATH` instead of the stock NVIDIA OMX library. No stock file is
   replaced permanently.
2. The shim starts `h264sb`, feeds Annex-B H.264 from the daemon's OMX input
   buffers to its stdin, and returns raw I420 frames through the existing
   `FillBufferDone` path to the daemon's GLES renderer.
3. The 130 HMI plugin provides the screen surface and input routing and talks
   to the daemon over the RHMI Unix stream.
4. `vmost_bridge` converts iDrive controller events (vMOST FBlock `0xE5`)
   into RHMI `term_key` lines; `rhmi_proxy` forwards and can inject them.
5. Temporary IPv6 `usb0` rules let the phone reach the AirPlay port (a narrow
   port rule is recommended but the tested run used broad ACCEPT rules);
   `watchdog.sh` restores the stock HMI after a test run.
6. Tests run from `/tmp/carplay130-sw`; HMI, USB mode and firewall were
   restored after each run.

The software-decoder contract (96-byte legacy OMX port definition, 10 input
and 10 output buffers of 4 MB, I420, 800x480) is documented in
[docs/SOFTWARE-DECODER.md](docs/SOFTWARE-DECODER.md).

## Reproducing the working chain

[docs/REPRODUCE.md](docs/REPRODUCE.md) reconstructs the tested sequence:
patch the daemon ([daemon-patch/](daemon-patch/)), build the shim and helper
from `decoder/`, stage them with your own copy of the 130 native CarPlay
bundle, open the IPv6 path on `usb0`, start the daemon with `LD_LIBRARY_PATH`
so it loads the shim, pair the phone and install the HMI plugin. The
daemon/plugin hashes and staged layout are in that guide. The third-party
bundle binaries are your responsibility to obtain.

If you already have **root SSH** and the bundle, [`ssh-install/carplay130.py`](ssh-install/)
does all of that in one command:

```sh
export ENTRYNAV_ROOT_PASSWORD='...'
python3 ssh-install/carplay130.py all \
  --host 169.254.x.x \
  --bundle /path/to/entrynav-carplay-130_026_001-armv7 \
  --decoder-dir decoder/build --yes
```

See [ssh-install/README.md](ssh-install/README.md) for validation, separate
steps, status and cleanup.

## Building the software decoder

Requirements: Zig, FFmpeg 7.1.1 built as ARMv7/musl/soft-float static
libraries (libavcodec, libavutil, headers), and a build host able to run the
wrappers. The wrappers intentionally target a Cortex-A9 without NEON: the
test unit has VFPv3-D16 but no NEON.

```sh
export ZIG_BIN=/path/to/zig
./decoder/build-all.sh
```

`build-all.sh` builds FFmpeg 7.1.1 for ARMv7/musl (static, no asm/NEON)
if the prefix is missing, then `h264sb`, `libnvomx.so`, the OMX test
clients and `vmost_bridge` into `decoder/build/`. Pass
`FFMPEG_TARBALL=/path/to/ffmpeg-7.1.1.tar.xz` to avoid the download, or run
the scripts in `decoder/src/` manually with your own
`FFMPEG_MUSL_PREFIX` (see [docs/SOFTWARE-DECODER.md](docs/SOFTWARE-DECODER.md)
and [decoder/README.md](decoder/README.md)).

`h264sb` is built static, soft-float, musl; the shim is hard-float glibc
2.15, matching the head unit's runtime. Build outputs land in `decoder/build/`
and are not tracked. `h264sb` is byte-identical reproducible; a fresh
`libnvomx.so` normally differs from the tested file only in debug sections
(executable and writable sections were verified identical), so pass
`--allow-unverified-decoder` to `ssh-install/carplay130.py` with your own
build.

On the head unit, both files were staged in `/tmp/carplay130-sw`; the shim
looks for `/tmp/carplay130-sw/h264sb` by default. `CARPLAY_SWDEC_HELPER` and
`CARPLAY_SWDEC_HELPER_LOG` override the helper path and log, and
`SWOMX_TRACE=1` enables shim tracing. The daemon itself is started with
`LD_LIBRARY_PATH` pointing at that directory.

Quick standalone test on the head unit (the helper and shim are already
staged; the clip must be Annex-B H.264, 800x480):

```sh
LD_LIBRARY_PATH=/tmp/carplay130-sw:/opt/system/lib:/opt/media/lib:/usr/lib:/lib \
  /tmp/carplay130-sw/omx_test \
  /tmp/carplay130-sw/libnvomx.so \
  /tmp/carplay130-sw/test.h264 60 /tmp/carplay130-sw/test-out
```

## Installer source (earlier route)

```sh
python3 installer/f31_carplay_installer.py
```

`installer/` is the sanitized 0.10.0 source. It needs Python 3.9+ and only
the standard library, but it does **not** include the payload binary,
Windows runtimes, direct-coding keys or credentials. The FLIC builder source
is under [`exploit/`](exploit/) but still needs the stock `vmostAuxInUSB` from
your own unit. Root access must be supplied by the operator. Its status and limitations are
in [docs/INSTALLER.md](docs/INSTALLER.md); the short version is that 0.10.0
was field-tested on an unsupported vehicle, did not install CarPlay there,
and still has no supported-car acceptance run. The current working
software-decoder chain is not part of this installer.

## License

GPL-3.0-only. The entry-carplay core and its EntryNav1 hardware-layer
derivatives are GPL-3.0-only, so the combined work is distributed under the
same license. The full text is in [LICENSE](LICENSE). Third-party notices are
in [NOTICE.md](NOTICE.md).

This project is not affiliated with or endorsed by Apple Inc. or BMW AG.
Apple, CarPlay and iPhone are trademarks of Apple Inc.; BMW and MINI are
trademarks of BMW AG.
