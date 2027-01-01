# EntryNav1 130.026.001 CarPlay 130 build - developer summary (2026-12-30)

Vehicle: own BMW F31 LCI 316d 2018, HU_ENTRYNAV, SW 130.026.001,
BTLD 00001ABA, 800x480, root SSH, HMI active. iPhone: 15 Pro,
iOS 27.2.1. All tests were run from `/tmp`; nothing was installed or
flashed. The HU was left stable (HMI/ceconn active, 21 layers, 6
surfaces, no usb0 firewall rules, no CarPlay service).

Package:
`entrynav-carplay-130_026_001-armv7.tar`
SHA-256 `6e2b507ff016e65a65396fb34aefb515c8194bc75880e1d2d865545902e4ba4b`.

> **Update 2026-12-30 (night):** The AirPlay/HAP handshake, RTSP `/info`,
> `SETUP`, `RECORD`, display stream, screen-data TCP and the 130 HMI plugin
> are working. The remaining blocker is video decoding: CarPlay sends
> H.264 High Profile 3.1 with CABAC and 8x8, while the stock TVMR path
> decodes only Baseline and Main/CAVLC. The CarPlay stream produces black
> frames (Y=0, UV=127). The v3 4 MB output-buffer fix removes the buffer
> error but is not the cause of the black image. See
> [CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md](CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md).

## Result

The 130.026.001 build still failed with
`video: backend unavailable (rc=-4)`. Two OMX ABI incompatibilities
were found and fixed in a copy of the daemon. After the two patches
the daemon reports `video: backend=1 ready (800x480)` and completes
the OMX Loaded -> Idle -> Executing transitions. USB/NCM, lockdown
pairing, iAP2/MFi authentication and CarPlayStartSession work. The
26er's IPv6 firewall blocks the iPhone's inbound AirPlay connection to
port 7000; with a temporary usb0 ACCEPT rule the TCP connection is
established. The subsequent encrypted AirPlay/HAP handshake with
iOS 27.2.1 does not complete: the iPhone sends an 86-byte payload,
the HU answers with 170 bytes, roughly every 2 s. The iPhone stays on
the home screen and the display stays on iDrive. No visible CarPlay
video yet.

## Fix 1: OMX_PARAM_PORTDEFINITIONTYPE is 96 bytes, not 176

The 26er `libnvomx.so` is the old gst-openmax 0.10.1
nvidia-version 0.0004 interface. Its DWARF says:

- `OMX_PARAM_PORTDEFINITIONTYPE` = 96 bytes (0x60)
- `OMX_CommandStateSet` = 0
- `OMX_IndexParamPortDefinition` = 0x02000001
- `OMX_IndexParamStandardComponentRole` = 0x01000017
- `OMX_IndexParamVideoPortFormat` = 0x06000001

`GetParameter(OMX_IndexParamPortDefinition)` with `nSize=176` returns
`0x80001005` (`OMX_ErrorBadParameter`). With `nSize=96` it returns 0:
port 0 (input) `nBufferCountMin=10`, `nBufferSize=1566720`; port 1
(output) `nBufferCountMin=4`, `nBufferSize=38016`. `nVersion=0x20101`
with `nSize=96` is accepted; the size is the critical part.

The daemon sets `nSize=176` at six places. Patch all six
`mov r3, #176` (`b0 30 a0 e3`) to `mov r3, #96` (`60 30 a0 e3`):

| Vaddr | File offset | Function |
|---|---|---|
| 0x1dbdc | 0xdbdc | cp_hw_tegra_submit |
| 0x1fe3c | 0xfe3c | cp_hw_tegra_open |
| 0x1fedc | 0xfedc | cp_hw_tegra_open |
| 0x1ff78 | 0xff78 | cp_hw_tegra_open |
| 0x20014 | 0x10014 | cp_hw_tegra_open |
| 0x20090 | 0x10090 | cp_hw_tegra_open |

The daemon's video-union offsets already match the 96-byte layout
(width/height at 0x30/0x34, eCompressionFormat at 0x4c).

## Fix 2: input buffer clamp 8 -> 10

Port 0 reports `nBufferCountMin=10`. The daemon clamps the input
`nBufferCountActual` to 8, allocates only 8 buffers, the port stays
`bPopulated=0` and the Loaded -> Idle transition times out. With 10
input buffers and 4 output buffers the component transitions to Idle
(event, ~200 ms) and then Executing (~100 ms).

Patch at `0x1fe90` and `0x1fe94`:

- `cmp r10, #8` (`08 00 5a e3`) -> `cmp r10, #10` (`0a 00 5a e3`)
- `movge r10, #8` (`08 a0 a0 a3`) -> `movge r10, #10` (`0a a0 a0 a3`)

The input pointer array starts at offset 36 and the output array at
offset 76 in the OMX app structure; 10 input pointers fit exactly.

Original daemon SHA-256:
`43546736dfa797323bab3082f38487b52a093b50cd77cf75ae879308be561fbe`.

Patched daemon SHA-256 (both fixes):
`0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695`.

Reproducible patch script:
`research/car26-carplay-130-patch-2026-12-30/patch_130_daemon.py`.

## Firewall blocker on the 26er

IPv6 INPUT policy is DROP. There is no ACCEPT rule for `usb0`; the
debug switch `04 86` only covers `eth0` and `usbDLink0` paths. A packet
sniffer on `usb0` shows the iPhone's SYNs:

```
2001:db8::a399 -> 2001:db8::7000
```

No SYN-ACK is sent. With temporary:

```
ip6tables -I INPUT 1 -i usb0 -j ACCEPT
ip6tables -I OUTPUT 1 -o usb0 -j ACCEPT
```

the TCP connection is ESTABLISHED and persists (tested for 90 s). The
rules were removed after each test; the firewall is restored. The
installer needs a permanent, narrow rule, for example
`-i usb0 -p tcp --dport 7000 -j ACCEPT`.

## Remaining blocker: AirPlay/HAP handshake with iOS 27.2.1

With the firewall open:

- The iPhone connects to port 7000 and keeps the TCP connection
  ESTABLISHED.
- The daemon sends `CarPlayStartSession` (0x4301). The packet sniffer
  shows encrypted payloads: iPhone 86 bytes, HU 170 bytes, repeated
  every ~2 s. No plaintext RTSP OPTIONS/ANNOUNCE/SETUP/RECORD is
  visible and the handshake does not progress.
- The daemon log shows `CarPlayStartSession #1` followed by
  `usb: device session ended, retrying`; the AirPlay TCP connection
  remains established.
- The iPhone stays on the home screen; the display stays on iDrive.
- Deleting the CarPlay entry on the iPhone, restarting the iPhone and
  using a fresh pairing store (`state-usb3`) produced the same result.

`CarPlayStartSession` payload from the daemon: parameters 0 (wired
IPv6), 2 (AirPlay port), 3 (DeviceIdentifier), 4 (PublicKey), 5
(SourceVersion `950.7.1`). Parameter 8 (`mutualAuth`) and parameter 6
(`SDKVersion`) are not sent. Open-source references list 6 and 8 as
optional:
[JanRi3D/OpenAuto Iap2Messages.kt](https://github.com/JanRi3D/OpenAuto/blob/main/app/src/carplay/java/com/shilapi/xcertplay/iap2/message/Iap2Messages.kt),
[AltusRossouw/MockMFI CarPlayStart.swift](https://github.com/AltusRossouw/MockMFI/blob/main/macos/Sources/MFiKit/CarPlayStart.swift),
[jjuugk/CarPToCarL CarPlayStartSessionParams.kt](https://github.com/jjuugk/CarPToCarL/blob/main/app/src/main/java/io/github/shaonialife/carptocar/carplay/iap2/CarPlayStartSessionParams.kt).

For iOS 27 there is a documented usbmux receive-side 4-byte trailer
bug and a separate NCM data-path issue:
[DiPlay Issue #100](https://github.com/shihabal3amri/DiPlay/issues/100).
This daemon gets past usbmux and iAP2 (pairing, carkit service, MFi
authentication all succeed), so the usbmux trailer is not the current
blocker; it is listed as an iOS 27 reference.

Questions for the developer:

1. Is the AirPlay/HAP implementation compatible with iOS 27.2.1? The
   iPhone connects to port 7000 but the encrypted 86/170-byte exchange
   never completes.
2. Does `CarPlayStartSession` need parameter 8 (`mutualAuth`) or
   parameter 6 (`SDKVersion`) on iOS 27? Is the public key format /
   source version `950.7.1` accepted?
3. Can you provide a debug build or the source of the AirPlay/HAP
   handshake and the `CarPlayStartSession` builder?
4. Please incorporate the two OMX fixes (96-byte port definition and
   input buffer clamp 10) into the source and add the usb0 firewall
   rule to the installer.

## Installation target and other findings

- `/aufs/kisu` is mounted **read-only** on the 26er; the preflight
  reports FAIL. The installer plans `/aufs/kisu/entrynav_carplay`; a
  real installation would fail unless the mount is made rw or another
  persistent, exec-capable target is chosen. The mount was not changed.
- The package's README-INSTALL-EN.md is still the old 010_006_019
  guide.
- A `dlsym` LD_PRELOAD tracer run correlated with HU reboots; the user
  confirmed the ignition was not cycled. The cause is not isolated.
  Do not use the tracer on the car. The patched daemon without the
  tracer ran stably in TCP and USB tests.
- Test binaries must be built without NEON. With Zig cc the correct
  flag is `-mcpu=cortex_a9-neon` ("Cortex-A9 minus NEON");
  `-mcpu=cortex_a9` emits NEON and SIGILLs on this HU.

## Artifacts

- Full German report: `reports/CAR26-CARPLAY-130-PATCH-2026-12-30.md`
- Tools and evidence:
  `research/car26-carplay-130-patch-2026-12-30/`
- Patched test binary (not installed):
  `automotive/jobs/2026-12-30_f31-car26-bootstrap/pkg/carplay130-patched/entrynav_carplayd_entrynav`
- The HU currently has no CarPlay installation; the iPhone is still
  in USB configuration 5 and can be reset by unplugging/replugging it.
