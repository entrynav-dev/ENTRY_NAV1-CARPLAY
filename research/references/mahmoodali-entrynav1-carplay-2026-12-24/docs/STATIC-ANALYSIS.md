# EntryNav1 application firmware 130.026.001

## Decision

No native CarPlay receiver was identified in the two application packages. There is no evidence to justify coding, updating or installing anything on the car. Software integration remains an open research question. The most useful new lead is the existing BMW Terminal UI video lifecycle. The first unanswered question is whether a supported external application can obtain that video channel and yield it to BMW.

## Evidence boundary

Offline inspection on 22 December 2026 used only the four selected files from version 4.55.11. The identifiers and versions match the vehicle SVT. The bytes were not read back from the installed device. All four SHA-256 values match the private extraction record. Both BINARY-HEADER XML files identify their respective SWFL and version. The XML declares signed content. No BMW signature authentication was performed. No archive contents were mounted, installed or executed.

| SWFL | Confirmed format | Files examined | ARM ELF32 |
|---|---|---:|---:|
| 0000225E | LZMA TAR, eMMC application directories, 292,567,040 decoded bytes | 1,552 | 71 |
| 00002466 | LZMA UBI, 169,738,240 decoded bytes, UBIFS application files | 2,095 | 913 |

The XML source ranges cover each binary contiguously. In 2466 a nine-byte ASCII length matches the expanded image. Both LZMA streams reached end of stream before the 396-byte trailer. The UBIFS scan checked CRCs of inode, directory and data nodes and used bounded LZO decoding for compressed data blocks. The 2,095 entries are files with data blocks. This was a static reconstruction, without mounting or replaying an on-device filesystem.

The local pipeline used Python, Ubuntu's liblzo2 and readelf on in-memory objects. It searched file contents for ASCII and UTF-16 markers in both byte orders. Another pass checked 5,977 members of 60 ZIPs, one level deep. There were no matches for CarPlay, Car Play, Car-Play, Car_Play or AirPlay. This is a negative search result within these inputs. Other components, dynamically formed strings and other nested formats remain outside that conclusion.

## What the binaries establish

| Area | Confirmed in this build | Limit or inference |
|---|---|---|
| Application ABI | HmiMain3D and Connectivity are ARMv7 EABI5 with VFPv3-D16, VFP register arguments and interpreter `/lib/ld-linux.so.3`. The Apple libraries target Cortex-A9. | Verify the interpreter explicitly in any offline build. Do not assume the usual hard-float loader filename. GLIBC_2.15 is a symbol requirement in some objects, not a measurement of the installed libc. |
| Silicon and OS | Candera Tegra2 framebuffer classes in HmiMain3D and a Tegra20 SPDIF module. 206 modules reference kernel 3.1.10. The CDC NCM module targets `3.1.10-WR3.0.2ax_standard` ARMv7. | Stronger support for Tegra 2. Neither chip marking nor running kernel was read. |
| BMW display | HmiMain3D directly needs X11, XCB, EGL, GLESv2, wal2d, D-Bus, vMOST and BMW application libraries. HMI.service requires LayerManager.service and vmostd.socket and orders startup after videoserver.service. | No Wayland string match in the initial scan. A LayerManager name alone cannot establish compatibility with EntryNav2. |
| Remote HMI | HmiMain3D has remote application, permissions, image and focus references as well as `va_REMOTE_HMI`. | This contradicts a blanket assertion that the firmware lacks Remote HMI. It does not establish an unrestricted app SDK, active coding value or video transport. |
| Terminal UI | TerminalUIApp assets and XML, `va_TERMINAL_UI`, video channel requests, grant/removal, show/hide, viewport, focus and video lock handling. | Strong evidence of actual UI implementation. The Apple plugin associates terminal state and screen information with iPod Out. No proof of a general-purpose video input. |
| Apple | Both ceconn configuration files name the Apple plugin. It directly needs libBMWiAP.so.0 and libusb-0.1.so.4. Both Apple objects differ in SHA-256 from UPD07041. Media, iPod Out and authentication event references are present. HMI contains `va_API_APPLE_AUTH_CHIP_ON_OFF`. | This is an option name. Physical population, chip generation, access and CarPlay eligibility remain unverified. Apparent iAP2 substrings in the two libraries all continued with another digit, consistent with C++ identifier lengths. No independent iAP2 evidence from these hits. |
| USB | A Linux `cdc_ncm.ko` host driver is present. | No demonstration of factory port role switching, phone negotiation, or coexistence with BMW media. |
| Video | GStreamer 0.10 libgstomx includes an H.264 decoder and `OMX.Nvidia.h264.decode`. A diagnostic describes a Baseline-only limitation on T20. | Check negotiated profile, buffer ownership, resolution and latency on an isolated compatible system. No live decoding result. |
| Audio | AudioRoutingManager links vMOST and JACK. Connectivity links ALSA. | Existing factory routing is relevant. No verified permission to claim audio, microphone or phone focus. |

WLAN and APIX strings also occur. One APIX reference explicitly concerns a head-up display. None of these names resolves the actual CID link, radio population or the car's selected CAFD values. The dots seen in E-Sys only show that readable labels were unavailable there.

## Next evidence and stop conditions

1. Look for documentation that identifies supported producers for the terminal video channel and the permitted application registration model. Keep iPod Out, BMW remote applications and CarPlay separate.
2. Require an authorised receiver path and cooperative BMW resource ownership. Retain the [existing architecture](ARCHITECTURE.md) and [recovery gates](RECOVERY.md). Neither a coding label nor a plugin directory authorises deployment.
3. If a compatible bench is available later, validate camera and parking priority, hardware decode profile, controller focus, microphone release and recovery independently. No live vehicle session needed for these findings.

The ignored local files `private/static-inventory.json` and `private/transfer-45511/verification.json` retain metadata and extraction hashes. The private audit scripts are specific to these inputs. See prior public USB update research for comparisons. No firmware, keys or vehicle identifiers belong in the repository.
