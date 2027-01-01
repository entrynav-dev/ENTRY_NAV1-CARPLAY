# BMW EntryNav1 · wired CarPlay feasibility

This project investigates wired Apple CarPlay on the first-generation BMW HU_ENTRYNAV in the F48 X1. It includes an experimental C++ receiver, synthetic tests and firmware compatibility notes. **There is no in-car installer.** The adapter loop runs only in simulation.

**Planned adapter:** a Carlinkit CPC200-CCPA ("carlink") USB dongle. The receiver is written for its protocol. It has only been tested against synthetic data, not a real dongle, and buying one is [on hold](docs/LAUNCH-ASSESSMENT.md) until there is a way to run the app on the head unit.

**Why a dongle:** the head unit has no CarPlay support of its own. Talking to an iPhone directly would need Apple's authentication, and USB features that are disabled in the firmware examined ([capability audit](docs/CAPABILITY-AUDIT.md)). The CPC200-CCPA deals with the iPhone itself (normally wirelessly) and plugs into the car's USB, which the head unit can host. It sends ordinary H.264 video and audio for the receiver to play. It does not solve how to launch the app on the head unit, and the video format may not suit the car's decoder ([review](docs/BRIDGE-REVIEW.md)).

## Licence and contributing

[MIT](LICENSE). You may use, change and share this project, and contributions are welcome under the same licence. The headers in `third_party/openmax` keep their own Khronos licence. Nothing here grants rights to BMW, Apple or NVIDIA software or trademarks. Do not contribute firmware, vehicle data or identifiers.

## Before sharing

Keep vehicle exports, logs, screenshots, firmware, credentials and coding backups private. Even masked reports can contain identifying data. The documented model, hardware and software versions describe compatibility.

Run `python tools/check_public.py` on the Git index and `python tools/check_public.py --history` before sharing a branch. Review the actual files and Git author details too. These checks flag common patterns and cannot prove anonymity. New paths are ignored until explicitly listed in `.gitignore`.

## Project status

[Terminal UI, Remote HMI and GitHub comparison](docs/FRAMEWORK.md) · [ARM simulation](docs/TESTING.md)

[Firmware analysis](docs/STATIC-ANALYSIS.md) found BMW Terminal UI and Apple media support. The [launch assessment](docs/LAUNCH-ASSESSMENT.md) and [receiver review](docs/BRIDGE-REVIEW.md) explain why installation is on hold. Firmware, the private ARM lab and vehicle data are excluded. Some tests require that lab and will skip without it.

**Start with [the read-only guide](docs/HARDWARE.md).** Use an existing BimmerCode identification screen first. Run `python tools/discover.py --quick` locally for the ECU name and optional CAFD. Leave unknowns blank. Review private/quick.json. Keep backups private.

An [F30 owner](https://github.com/SimonRenggli1/entrynav1-carplay/issues/1) reports the same navigation build. The worksheet compares individual component versions. Even four matches cannot establish compatibility. The [new evidence review](docs/RESEARCH.md) explains which questions remain open.

[Evidence review](docs/RESEARCH.md) · [Platform matrix](docs/COMPATIBILITY.md) · [Project review](docs/PROJECTS.md) · [Upstream status](docs/UPSTREAM.md)

[Safety](docs/SAFETY.md) · [Architecture](docs/ARCHITECTURE.md) · [Testing](docs/TESTING.md) · [Recovery](docs/RECOVERY.md)

[Roadmap](ROADMAP.md)

[EntryNav1 plugin feasibility and offline projection replay](docs/RECEIVER-LAB.md)
