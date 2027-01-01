# Platform comparison

C = confirmed in a design document or source tree, R = community-reported runtime, I = inferred, U = unknown. Examples describe selected implementations. [Matching application firmware](STATIC-ANALYSIS.md), [source notes](RESEARCH.md) and [pinned trees](UPSTREAM.md).

| Area | EntryNav1 | EntryNav2 | Original NBT | NBT EVO |
|---|---|---|---|---|
| Host | C ARMv7, I Tegra 2, U chip marking | R dual ARMv7, C armhf build | C x86 build, R Intel | R TI OMAP ARM HMI and Jacinto |
| OS | C VFP register ABI and Linux 3.1.10 modules, U running libc and kernel | R Linux 3.12, glibc 2.15 on reference | C QNX 6.5 toolchain | R QNX 6.5 |
| Application | C HmiMain3D and Terminal UI, U authorised extension ABI | C HmiMain3D Media plugin + daemon | C native iDrive plugin and helpers | R HmiMain3D PluginApp |
| Display | C X11, EGL, LayerManager dependency and OMX H.264, U access | C Wayland/LayerManager, libxsvideo and OMAP buffers | C EARLYVIDEO, NVIDIA presentation with FFmpeg path | R iDrive HMI, U portable video interface |
| Audio | C vMOST, JACK and ALSA references, U arbitration | C Bluetooth or experimental direct ALSA and BMW routes | R f3 mix, calls and microphone | U PCM and focus contract |
| Communications | C D-Bus and vMOST dependencies, U app permissions | C vMOST, CCS, D-Bus | C iDrive input integration, R MOST | R DSI/MOST and QNX networking |
| USB | C CDC NCM host module, U port roles | C host usbfs/NCM/TAP implementation | R host NCM, role switch limited | U wired receiver path |
| Apple | C Apple plugin and iPod Out, U chip and eligibility | R coprocessor on one F20 | R chip used on F30 | U component and authorisation by variant |

EVO evidence — [B211 teardown](https://www.hakstuff.net/blog/teardown-the-bmw-harman-nbt-evo-hu-infotainment-unit), [QNX account](https://www.hakstuff.net/blog/dissecting-the-bmw-nbt-hu-evo-infotainment-unit-boot-process), [NBTFoundry Y21432J interface notes](https://github.com/NBTFoundry/manager/blob/main/docs/head-unit-interfaces.md). [BMW CarPlay availability](https://www.bmw.com/en-au/shop/ls/dp/Base_CarPlay_au) is equipment-dependent.

**I** Shared ARM instructions do not guarantee the same floating-point ABI, loader, display buffers or service contracts. Reject all foreign payloads. No EntryNav1 allowlist entries exist.
