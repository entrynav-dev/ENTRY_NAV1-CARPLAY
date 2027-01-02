# EntryNav1 CarPlay (BMW F31, HU_ENTRYNAV, SW 130.026.001)

[![Status](https://img.shields.io/badge/status-live%20video%20%2B%20audio%20%2B%20input-brightgreen)](#status) [![License](https://img.shields.io/badge/license-GPL--3.0--only-blue)](LICENSE) [![Tests](https://img.shields.io/badge/offline%20checks-5%2F5%20groups-brightgreen)](docs/TEST-STATUS.md)

<img src="docs/images/status.svg" alt="Status: CarPlay on EntryNav1 with audio, volume, video and iDrive input working (2027-01-02)" width="100%">

Wired Apple CarPlay on a 2018 BMW F31 LCI with an **EntryNav1** head unit
(`HU_ENTRYNAV`, ROUTE, 800x480, root SSH). A patched 130 CarPlay daemon, a
software H.264 decoder behind the stock OMX API, and a root-SSH installer.
Owner-run experimental work - not a supported BMW procedure and not a
finished product.

## Status

**2027-01-02 - best live run on the F31.** For the first time audio, the
volume knob, a moving picture and iDrive menu input worked together.

| | What we have | What is still open |
|---|---|---|
| Video | Software H.264 decode, 800x480 I420 | not fluid enough yet (15-20 fps, latency) |
| Audio | Audible CarPlay sound, volume knob responds | Android/other phones, long-run stability |
| Input | iDrive controller and menu work | persistent service, installer integration |
| Scope | one F31, one phone | no other SW versions or screen sizes |

Details: [docs/TEST-STATUS.md](docs/TEST-STATUS.md) and the
[best live run](research/knowledge/LIVE-CARPLAY-2027-01-02-BEST-RUN.md).

## How it works

<img src="docs/images/architecture.svg" alt="Architecture: iPhone, daemon, software decoder shim, helper, HMI, plus the audio and input lanes" width="100%">

- **Video:** the 130 daemon loads `libnvomx.so` (our OMX shim) instead of the
  stock NVIDIA library. The shim sends framed H.264 access units to `h264sb`,
  a small ARMv7 software decoder, and returns I420 frames to the renderer.
- **Audio:** AuxIn `24.0C` replacement plus F4 CreateConnection/Evo and JACK
  routing (CM build `0x0100`). Live-validated, not published here yet.
- **Input:** `vmost_bridge` turns iDrive controller events (vMOST FBlock
  `0xE5`) into RHMI `term_key` lines; `rhmi_proxy` injects them into the
  daemon.
- **Startup:** the patched daemon accepts `--max-fps 15..60`, advertised to
  the iPhone as `maxFPS` in the AirPlay `/info` record. A temporary IPv6
  `usb0` rule lets the phone reach the AirPlay port.

More: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md),
[docs/SOFTWARE-DECODER.md](docs/SOFTWARE-DECODER.md), [docs/AUDIO.md](docs/AUDIO.md).

## Root access (EVFS exploit, working)

The root route used on this car is the EVFS exploit in
[exploit/](exploit/README.md): it patches `debug_mode_manager` in the EVFS SWFL,
flashes the patched image over ENET/UDS using the BTLD `00001ABA` L3 key, then
finalizes the unit over root SSH (debug switch `04 86` plus the restored stock
binary). It needs your own PSdZData SWFL, L3 key and root password; none are
published here.

**USB exploit (sub-exploit) is coming.** A USB-stick route is in preparation and
will be added later. It is not included yet; the old FLIC USB exploit was
removed because it does not work on hardware.

## Quick start (root SSH)

<img src="docs/images/quickstart.svg" alt="Quick start: prepare, check, run, clean up with ssh-install/carplay130.py" width="100%">

You need root SSH on the head unit (see
[Root access](#root-access-evfs-exploit-working)), the third-party 130 native
CarPlay bundle and the decoder built from `decoder/`. Then, from the
repository root:

```sh
read -rsp "Head-unit root password: " ENTRYNAV_ROOT_PASSWORD; echo
export ENTRYNAV_ROOT_PASSWORD

python3 ssh-install/carplay130.py all \
  --host 169.254.x.x \
  --bundle /path/to/entrynav-carplay-130_026_001-armv7 \
  --decoder-dir decoder/build --maxfps 20 --yes

python3 ssh-install/carplay130.py cleanup --host 169.254.x.x --yes --purge
```

`--maxfps` accepts 15..60. The script stages everything in `/tmp` (lost on
reboot), starts the daemon with the shim, waits for the phone, installs the
HMI plugin, and reports status. It runs the **video path only**
(`--audio-backend null`); the audio/input chain above is not automated by
this script yet. Step by step: [ssh-install/README.md](ssh-install/README.md).

## What is in this repo

| Path | What it is |
|---|---|
| [decoder/](decoder/) | Software H.264 decoder: `h264sb`, `libnvomx.so` shim, framed protocol, tools, build scripts |
| [daemon-patch/](daemon-patch/) | Three reproducible binary patches for the 130 daemon (OMX ABI, input buffers, 4 MB output, maxFPS) |
| [ssh-install/](ssh-install/) | One-command root-SSH installer/stager `carplay130.py` |
| [exploit/](exploit/README.md) | Working EVFS root exploit: patch/rebuild the EVFS SWFL, flash it over ENET/UDS, finalize root SSH (switch `04 86` + stock binary). A USB sub-exploit is in preparation. |
| [tools/](tools/README.md) | Build-helper source (`lzma1_noeos`) for the EVFS SWFL builder. |
| [carplay-en1/](carplay-en1/) | EntryNav1 display/touch/knob layer for the upstream `entry-carplay` core |
| [bundle/](bundle/) | Four Apache-2.0 deployment scripts from the third-party bundle (reference) |
| [docs/](docs/) | Architecture, audio, decoder, reproduction, test status, and the [full README](docs/README-FULL.md) |
| [research/](research/) | Curated knowledge archive: 1,067 files, reports, evidence, references |

## Evidence

<img src="docs/images/evidence.svg" alt="Evidence: offline checks (9/9, 4/4, 60/60, 24/24, 26/26) and live best run (858 frames, 4/4 functions)" width="100%">

All offline checks and the live run are summarised in
[docs/TEST-STATUS.md](docs/TEST-STATUS.md). Raw logs, captures and firmware
stay private; see [SECURITY.md](SECURITY.md) and [NOTICE.md](NOTICE.md).

## Limits

- **Experimental.** One car, one phone, one week of live tests. No other
  software versions, screen sizes or phones.
- **Not persistent.** The working chain lives in `/tmp` and is lost on reboot.
- **Not smooth yet.** Fluidity and latency are not where they should be.
- **USB exploit:** in preparation and not included yet; the old FLIC USB route
  was removed because it did not work on hardware.
- **No firmware, stock binaries or credentials** are published here. You need
  your own copy of the third-party 130 native CarPlay bundle.

## Documentation

| Document | Contents |
|---|---|
| [docs/README-FULL.md](docs/README-FULL.md) | Complete documentation: every detail, number, hash, path and open item |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Components, data flow, OMX contract, paths, failure modes |
| [docs/SOFTWARE-DECODER.md](docs/SOFTWARE-DECODER.md) | Protocol, shim behavior, maxFPS patch, build, limits |
| [docs/AUDIO.md](docs/AUDIO.md) | Audio path, F4/Evo, JACK, focus/volume status |
| [docs/REPRODUCE.md](docs/REPRODUCE.md) | Manual reproduction of the video path |
| [exploit/README.md](exploit/README.md) | EVFS root exploit: build, flash and finalize root SSH |
| [docs/TEST-STATUS.md](docs/TEST-STATUS.md) | What is verified and what is not |
| [research/README.md](research/README.md) | Knowledge archive index |

## License

GPL-3.0-only. The upstream `entry-carplay` core is GPL-3.0-only; the combined
work uses the same license. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
Not affiliated with or endorsed by Apple Inc. or BMW AG.
