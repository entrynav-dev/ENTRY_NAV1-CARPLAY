# EntryNav virtual HMI bench - external evidence and plan (2026-12-27)

## Summary

External, self-reported evidence (F18 HU_ENTRYNAV, firmware 010_006_019) shows
the original EntryNav HMI running in QEMU with GLES/EGL capture, a vMOST IMC
mock, ZBE key input and a video overlay above the OEM HMI. Three runs presented
11,236 CarPlay video frames at 1280x480 with zero presentation errors, zero
key leaks and OEM focus restored in 4-11 ms. The evidence is a useful reference
for a virtual HMI bench on our own firmware.

It is not CarPlay on a head unit. The user reports that the author runs
everything on his laptop: the iPhone is plugged directly into the laptop over
USB (no dongle) and the CarPlay receiver runs there; the QEMU guest only
supplies the HMI. The user reports that the laptop path uses a certificate,
not an Apple chip; the real HU has its own Apple authentication chip. The
report names WSL2 Ubuntu 22.04 on Windows 11. Head unit USB host, audio,
microphone, calls, real display/OMX, access and our 130.026.001 target are
untested.

## Evidence status and source

- Source: external session-log ZIP, self-reported and sanitized. CarPlay
  transport and authentication fields are redacted. Raw run artifacts were
  not supplied. The source snapshot was supplied separately and is covered by
  the follow-up review below. The session-log ZIP is not committed to this
  repository.
- ZIP SHA-256: `852cf4085e47100ab6aefd30a3aa7e16a10c4bc0b8a9cce5e6d8a6f95dfc2730`.
- Report target: F18 `HU_ENTRYNAV`, firmware `010_006_019`; QEMU ARMv7 guest
  on WSL2 Ubuntu 22.04.
- User-reported setup: iPhone plugged directly into the author's laptop USB
  (no dongle; Windows with emulated Linux); the CarPlay receiver runs on the
  laptop and uses a certificate for authentication. The QEMU guest supplies
  the HMI only.
- The report lists SHA-256 values for `timeline.jsonl`, `presents.jsonl`,
  `keys.jsonl`, `mem.csv` and `replay-result.json`, but not the files
  themselves. The hashes cannot be checked here.
- This is not a project test and not a real-car result.

## Follow-up source review (27.12.2026)

After this session-log review, the contact supplied the source archive
`entrynav-ccap` (71 text files, 34,745 lines). It is archived under
`references/entrynav-ccap-2026-12-27/` and reviewed in
[ENTRYNAV-CCAP-REVIEW-2026-12-27.md](../reports/ENTRYNAV-CCAP-REVIEW-2026-12-27.md).
The review confirms:

- The tested receiver runs on the laptop and uses a user-supplied software
  MFi identity (`certificate.p7b` + `identity.pk8`) or a mock; it does not use
  the head unit Apple chip. No real-iPhone log or capture was included.
- The source contains an untested C99 ACP driver and an EntryNav1 HMI plugin.
  The plugin targets 010_006_019, depends on the missing `entrynav-vdev`
  repository and has ABI errors for our 130.026.001 HMI. Do not load it.
- Our existing `installer/payload/en1_carplay` already contains the real ACP
  functions (`acp_open`, `acp_probe`, `acp_cert`, `acp_sign`); the source adds
  no usable chip capability.

This does not change the limits or the virtual HMI bench plan below.

## What the log shows

- The original Wind River Linux 3.1.10 kernel (`3.1.10-WR3.0.2ax_standard`) and
  the original HMI binary of the 010_006_019 root filesystem run in a QEMU
  ARMv7 guest; the OEM HMI is described as unmodified.
- Rendering: a guest-side GLES2/EGL capture shim streams over `virtio-serial`
  to a host EGL-X11 compositor, which replays the HMI at 1280x480 on the host
  GPU. This avoids a real display/OMX path in the guest.
- Input: a mock vMOST IMC (`VMOSTOk`, `PowerMode=3`) lets the guest HMI boot.
  Host keys become iDrive ZBE `0xE5.01` rotary and push commands over
  `virtio-serial`.
- Overlay: the compositor puts CarPlay video on a layer above the OEM HMI and
  below the rear-view camera (`0x800A0000` between `0x80000000` and
  `0x80010000` in the report). While the overlay is active it owns all key
  input; when it closes, OEM focus returns in milliseconds.
- Three runs: 6,443 + 1,156 + 3,637 = 11,236 CarPlay frames, all
  `present_ok=true`, compositor `errors=0`. OEM restores: 3, 6 and 3;
  `restore_ms` 4.05 to 10.73 ms. Keys handled in CarPlay mode: 126, 55 and
  212; `leaked_to_zbe=0`.
- Host decode-to-present p50/p95/p99: 5.5/7.5/9.0 ms, 5.4/7.3/8.9 ms and
  4.3/5.7/6.8 ms. Guest boot to stream header: 13.9 s, 14.3 s and 13.4 s;
  QEMU RSS near 1.80 GB. Two earlier runs failed in host-side setup and are
  not counted.

## Limits

- The CarPlay receiver and the iPhone are on the author's laptop; the QEMU
  guest only supplies the HMI. The head unit USB host, head unit Apple auth
  chip, iAP2 and the NCM/AirPlay path are not exercised. The review shows the
  laptop path uses a user-supplied software MFi identity or a mock; how that
  identity is provisioned, bound, or whether a real iPhone accepts it is not
  proven.
- The user reports no dongle and a direct iPhone-to-laptop USB connection.
  The laptop therefore performs the CarPlay session and Apple authentication
  itself. Whether the software identity path is portable to the head unit is
  open.
- The laptop certificate path is not the head unit Apple-chip path. The real
  HU has its own Apple authentication chip; the laptop run does not exercise
  it.
- Audio, microphone, calls, Siri, touch and steering-wheel input are not part of
  the runs. The log covers video and mapped iDrive keys only.
- The host compositor overlays the video; the real display/OMX/nvhost path is
  not exercised. The vMOST IMC is a mock; real CAN and vMOST are not exercised.
- Access (HUTR, DLT, FLIC), installation, backup and rollback are not part of
  the runs.
- The firmware is 010_006_019 from an F18. Our target is the F31 with
  130.026.001; HMI and display integration are version-specific.
- The overlay returns to the OEM HMI when the phone sends no new frames. A
  product needs a CarPlay layer that stays visible while the session is active;
  this is not demonstrated.

## Our assets and target differences

- Our HMI at 130.026.001 is available at `extract/appdirs/hmi/bin/HmiMain3D`
  (SHA-256 begins `005c406b`; build `EntryNav_3D1611_Release`, 2017-01-10).
  It links `libEGL.so`, `libGLESv2.so`, `libX11.so.6`, `libwal2d.so` and
  `libvmostclient.so.1`; a GLES/EGL capture shim is applicable in principle.
- The real HU has an Apple authentication chip: the 2015 RFQ lists it as
  base; `libBMWiAP` in UPD07041/44 uses `/dev/i2c-0` with 7-bit address
  `0x10`; the upstream CarPlay ACP code uses the same defaults (ACP 2.0B).
  The concrete 2018 unit has not been measured. Verify with the read-only
  `en1_carplay --i2c-probe` before relying on the chip. Details:
  [apple-auth-aus-elf.md](apple-auth-aus-elf.md).
- The `extract/evfs_010_006_019_root` tree is EVFS only; our current extraction
  has no 010_006_019 HMI application binary. The bench must be built on our
  130.026.001 HMI, not by copying the external 010_006_019 binary.
- The 130.026.001 kernel is `extract/kernel_130_026_001.img`, an Android boot
  image with a Tegra NAND/UBI command line. The build container has
  `qemu-arm-static` but not `qemu-system-arm`. A standard QEMU machine is not
  known to boot this Tegra NAND image. The external QEMU command, machine model
  and shims are not in the report.
- The installer's current 0.10.0 payload has no HMI plugin, no iDrive entry and
  no controlled show/hide or focus handling ([CARPLAY-GUIDE-EN.md](CARPLAY-GUIDE-EN.md),
  section 5). The overlay/focus design is the missing software piece; the
  virtual bench is a way to develop it without the car.
- Consequence: the reusable part is the HMI/overlay/focus/input bench. The
  laptop-side CarPlay receiver is not a path to CarPlay on the car; the car
  receiver has to use the head unit USB and Apple auth chip.
- Consequence for authentication: the laptop certificate is a separate
  mechanism. If the real HU chip is populated and answers, our direct-phone
  path can use it; if it does not, a certificate-based receiver is only a
  research lead, not a validated fallback.

## Virtual HMI bench plan (research track, not the installer product)

Goal: reproduce the HMI/overlay/focus/input part on our 130.026.001 test image
so HMI work can be tested without touching the car. Do not include CarPlay
authentication in the bench.

1. Install `qemu-system-arm`; assemble the 130.026.001 kernel, EVFS and HMI app
   partition; attempt a system boot and document the machine and boot
   configuration. If the kernel cannot boot without a Tegra board model, record
   the blocker and fall back to a user-mode HMI harness.
2. Capture GLES/EGL from the guest HMI and replay it on the host at 1280x480.
   A guest shim and a host compositor are required; the report gives the
   joints, not the code.
3. Implement the vMOST IMC mock (`VMOSTOk`, `PowerMode=3`) and ZBE input
   (`0xE5.01`). Verify that the OEM HMI accepts keys and that no events leak
   while an overlay owns input.
4. Add a synthetic NV12 video layer above the OEM HMI. Verify layer order, key
   ownership, focus return and a persistent overlay while frames are not
   changing.
5. Run the installer's service, backup and rollback scripts inside the guest.
   This tests file layout and service lifecycle on the real root filesystem; it
   does not test HUTR, DLT or FLIC.
6. Only then consider the real-unit display path. Apple chip, USB host, audio,
   microphone, real CAN/vMOST and the access chain remain hardware work.

## Acceptance criteria

- Original 130.026.001 HMI boots and is captured at 1280x480.
- 1,000 ZBE events reach the HMI; no key event leaks while the overlay owns
  input.
- A synthetic 1,000-frame overlay presents with zero errors; OEM focus returns
  within 50 ms after close.
- The installer service, backup and rollback run in the guest and return a
  clean state.
- No claim of CarPlay authentication, audio or real-car success is made.

## Risks

- No QEMU board model and no shim source; the master boot path may need a
  custom machine.
- HMI differences between 010_006_019 and 130.026.001; layer IDs, ZBE details
  and focus timings from the report are hypotheses for our unit.
- ARM GLES/EGL interception effort; the host replay is not the real display
  path.
- Time spent away from the installer. The installer remains the main product.

## References

- Payload limits: [CARPLAY-GUIDE-EN.md](CARPLAY-GUIDE-EN.md)
- Real-car acceptance gates: [REAL-HEADUNIT-TEST-0.10.0-EN.md](REAL-HEADUNIT-TEST-0.10.0-EN.md)
- Existing QEMU/user-mode limits: [CARPLAY-TEST-WITHOUT-CAR-2026-12-26.md](../reports/CARPLAY-TEST-WITHOUT-CAR-2026-12-26.md)
