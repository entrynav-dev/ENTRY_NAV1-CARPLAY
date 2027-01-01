# Mathis MINI F55 EntryNav1 CarPlay lab - comments 30-32 and repository review (2026-12-29)

Captured: 2026-12-29 20:17 CET (19:17 UTC).
Issue thread: [XanderSDK33 issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1),
32 comments at capture (previously 29).
Full snapshot:
[github-xander-issue-1-2026-12-29-late.md](../references/github-xander-issue-1-2026-12-29-late.md).
Raw thread evidence:
[xander-issue1-2026-12-29-late-evidence](../references/xander-issue1-2026-12-29-late-evidence/README.md).
Linked repository archive:
[mathis-mini-entrynav1-carplay-2026-12-29](../references/mathis-mini-entrynav1-carplay-2026-12-29/QUELLE.md).

No public reply, comment or edit was made by this project. The linked
repository is public third-party research; measurements are reported by its
author and were not independently reproduced here.

## 1. Result in one paragraph

Comments 30-32 announce a second independent, now-paused EntryNav1 CarPlay
lab: Mathis Verleye's 2017 MINI F55 (HWEL `000019F7 004.003.003`) research
repository. Its strongest real-device result is a **Mac + real iPhone**
CarKit/iAP2 experiment: trusted Lockdown, CarKit over SSL, control channel
10 / 4096-byte limit, `1D00 -> 1D01 -> 1D02`, then arrival of the Apple
authentication certificate request `AA00`. The test stopped at `AA00`:
no MFi provider or certificate was present, so there was **no Apple
authentication success and no CarPlay projection**. The repository also
contains USB/NCM descriptor analysis, QEMU ARM/USB lab tests, H.264/RTSP
lab work, a negative stock-album-art refresh experiment, and an explicit
statement that no way to run the receiver on the original head unit has
been found. It adds no root/access route, but it is a significant CarPlay
reference and test-vector source that should feed CP1, CP2, CP2a and CP4.

## 2. New comments 30-32

- **Comment 30** (mathisverleye02-arch, 2026-12-29T18:25:29Z): a 2017 MINI
  Cooper F55 first-generation EntryNav (HWEL `000019F7`) project. Reports a
  real CarKit connection with an iPhone, completed iAP2 link negotiation,
  acceptance of an experimental identification profile, and receipt of the
  Apple authentication certificate request (`AA00`). Also worked on ARM
  emulation, USB networking, H.264 video, audio, rotary-controller
  integration and experimental AirPlay receiver components. Stuck at
  Apple authentication and at running the receiver on the original head
  unit; published the research at
  <https://github.com/mathisverleye02-arch/MINI-EntryNav1-CarPlay>.
- **Comment 31** (GoelBiju, 2026-12-29T18:43:54Z): calls it massive work
  and says he needs to study it further. No technical data.
- **Comment 32** (mathisverleye02-arch, 2026-12-29T19:16:27Z): thanks
  GoelBiju and invites questions/contact.

No root, shell, certificate or working projection claim is made in the
comments.

## 3. Repository scope, target and provenance

- Repository: `mathisverleye02-arch/MINI-EntryNav1-CarPlay`, GPL-3.0-only,
  single public commit `bf2d173f567355c625e9858d88c35710d637e9ee`
  ("Publish EntryNav 1 research lab, offline tests and measured
  limitations", 2026-12-29T19:20:56+01:00), 78 files / about 1.2 MiB.
- Public description: "Wired CarPlay research for MINI EntryNav 1. Offline
  USB, iAP2 and media tests, macOS probes and an iPhone artwork experiment.
  Paused prototype, no working projection."
- Target: 2017 MINI F55, first-generation EntryNav, 6.5-inch display,
  rotary controller, hardware reference `000019F7 004.003.003`. The
  repository does **not** state the target's BTLD/SW/I-Step branch and
  says its results do not establish support on other units.
- The checkout is a public selection. Firmware, vendor libraries, vehicle
  backups, raw captures, private logs, pairing material and full emulator
  images are omitted, so the original factory-interface experiments cannot
  be reproduced from this checkout alone. The external ARM toolchain,
  sysroot, Debian kernel/modules and QEMU environment are also not included.
- Attribution: portions derive from `valinet/nbt-aacp` and
  `JayJay3071/nbt-android-auto` under GPL-3.0 with the preserved BMW-NBT
  additional permission (NOTICE.md, BRONNEN.md). Any reuse must preserve
  those notices and license terms.

## 4. Real-hardware results reported

### 4.1 Stock MINI + iPhone over USB (not CarPlay)

Audio, metadata, cover art and rotary control worked through the factory USB
media path. In a moving-artwork experiment, the radio remained on frame 004
while the phone advanced from 024 to 040; another observation held at 012
while the phone advanced from 123 to 200. The repository concludes this
route did not deliver usable moving maps. This rules out treating the stock
album-art/media UI as a general moving-video transport; it does not test
CarPlay video on a native HMI integration.

### 4.2 Mac + iPhone CarKit/iAP2

Reported sequence:

1. A trusted Lockdown session with the USB iPhone opened
   `com.apple.carkit.service` with SSL.
2. iAP2 wired link negotiation succeeded: control channel `10`, maximum
   frame size `4096`.
3. The phone sent `1D00` (Identify). The lab replied `1D01` with an
   experimental identification profile using names such as `MINI EntryNav
   Lab`, `EntryNav 1 19F7 test`, `Plan A Lab`, `PLAN-A-LAB-0001`, `0.1`.
4. The phone accepted the profile with `1D02`.
5. About 1 ms after acceptance, the phone requested an Apple authentication
   certificate with `AA00`.
6. **No physical MFi provider was connected and no certificate was sent.**
   There was no authentication success and no projection.

This is a real-phone pre-authentication milestone: the phone accepted the
lab's iAP2 identification profile and reached the certificate request. It
does **not** establish Apple authentication. The repository's auth boundary
explicitly delegates identity, certificate and challenge response to a
provider (`mini_mfi`) or an already-initialized 19F7 `libBMWiAP` instance;
it contains no keys, fallback certificate or synthetic provider in the
real-phone path. The code also documents `AA05`/`4301` only in synthetic
tests, not on a real phone.

### 4.3 USB networking / NCM

- A separate measurement saw network traffic in both directions; the 14 ms
  CarKit measurement window showed no counter change. Simultaneous traffic
  during CarKit remains unconfirmed, and the source could also be Xcode.
- Descriptor replay finds candidate NCM interfaces in configurations **5**
  and **6** of the iPhone. The test fixture expects:
  - config 5: candidate channels `(2, 135, 5, 134)` and `(4, 136, 6, 0)`;
  - config 6: candidate channels `(3, 136, 6, 135)` and `(5, 137, 7, 0)`.
- The Linux matcher (`EntryNav-CarPlay/linux/cp_usb.c`) selects a unique
  NCM control/data pair for a chosen configuration, rejects ambiguity, and
  does not automatically switch configuration, switch USB role or detach
  drivers. Enumeration alone cannot identify which interface carries the
  live session.

### 4.4 Head-unit limits

An enabled Apple authentication setting and successful USB music playback
do not identify the Apple chip version, its capabilities, or an authorized
interface to it. Running the receiver on the physical head unit remains
unverified; ROADMAP.md calls "a documented, authorized way to run software
on EntryNav 1" a goal and says no deployment route has been demonstrated.
No root/installer/exploit is provided.

## 5. Lab-only measurements

- **Video:** a simulated 800x480 run displayed 900 of 900 frames in 30
  seconds. A separate 30-minute recovery run displayed 52,006 of 54,000
  frames, averaging 28.89 fps with 1,994 skipped frames and a 60.9-second
  gap. Sustained 30 fps remains unproven; neither run measured real CarPlay.
- **ARM/QEMU harness:** runs in an isolated ARM guest and exercises
  synthetic ACM/NCM, role-change handling and control recovery. It prints
  `SIM control+NCM OK, iAP2 identification and MFi absent, CarPlay blocked`.
  It used synthetic authentication responses (simulated `AA05` and wired
  start `4301`) and is not an EntryNav kernel or head-unit test.
- **RTSP/AirPlay:** the lab answered RTSP `OPTIONS` and deliberately
  declined protected setup; there is no complete AirPlay receiver.
- **Offline suite:** exercises fragmented input, malformed messages, bounded
  buffering, timeouts, reconnection and late callback handling. Simulated
  authentication never establishes Apple approval. The suite requires
  Linux/Ubuntu, a C11 compiler, Python 3, pkg-config and libusb development
  headers; it was not executed on this Mac during this review.

## 6. Reusable pieces and licensing

- `EntryNav-CarPlay/linux/cp_usb.c`, `cp_usb.h`: libusb NCM discovery,
  configuration fixture, no automatic mode/config switch or driver detach.
- `EntryNav-CarPlay/plan-a/iap2-link.h`, `iap2-auth.h`, `iap2-session.h`,
  `carplay-wired.h`, `carplay-receiver.h`, `carplay-link.h`: iAP2/link and
  receiver state boundaries with explicit MFi-provider delegation.
- `mini-identify.h`, `iphone-trust.c`, `Mac-test.py`, `test-iphone-profile.py`,
  `test-mac-car.py`: CarKit probe and offline replay tests; Mac path uses
  libimobiledevice and `com.apple.carkit.service`.
- `nbt-arm.h`, `usb-arm.c`, `usb-arm.py`, `usb-arm.sh`, `usb-decode.h`,
  `nbt-rtsp.h`, `media-auth-lab.h`, `usb-media.h`, `usb-lab-stream.h`:
  isolated lab harness for NCM, media, RTSP and synthetic auth.
- `MINIProef2/`: Xcode/Swift stock-artwork timing experiment (not CarPlay).
- GPL-3.0-only with preserved upstream notices; no firmware, vendor libs,
  pairing records or MFi secrets in the public repository.

### 6.1 Direct comparison with our current USB/NCM implementation

Our `references/upstream-entry-carplay/src/cp_usb_linux.c` is already more
complete than Mathis's `linux/cp_usb.c`: it can issue the vendor request
`0x52` to expose the CarPlay configuration, write the configuration through
sysfs, detach kernel drivers and configure NCM parameters. Its
`find_carplay()` chooses the **highest** configuration containing the Apple
multiplexor (`ff/fe/02`) and NCM (`02/0d` + `0a/00/01`). Our host test
`src/test_usb_desc.c` builds iPhone-like configurations 1-6 with configs 5
and 6 full and explicitly expects **config 6** to be selected.

Mathis's independent iPhone descriptor (`iphone-usb-20261227.json`) also
finds candidate NCM channels in **both config 5 and config 6**, and his
README/RESULTS state that enumeration alone cannot identify which one
carries a live CarKit session. That does not prove our highest-config choice
wrong, but it is an unvalidated heuristic against a real CarKit session.
CP2a/Q-036 should keep our stronger configuration/NCM setup, add Mathis's
six-config fixture as an independent test vector, and verify on a real
iPhone which configuration/interface carries the live session before
trusting either choice.

## 7. What the repository does not solve

- No MFi provider, Apple certificate or response; authentication stopped at
  the `AA00` request. No Apple authentication success.
- No CarPlay projection, native HMI integration, audio/microphone routing
  or controller session on a real head unit.
- No supported way to execute the receiver on EntryNav 1 and no root,
  exploit, installer or rollback path.
- No complete AirPlay receiver; no sustained 30 fps proof; no confirmed
  simultaneous NCM traffic or live NCM interface choice.
- The target is a MINI F55 with HWEL 000019F7 004.003.003; BTLD/SW branch is
  not stated and support for our 26 F31 (HWEL 000019FA) or the 08 car
  (000019F8) is not established.

## 8. Context and impact on our attack plan

- **CarPlay primary route (CP-R3) remains incomplete.** This lab is an
  external pre-authentication and protocol-test reference, not an
  installation route. It does not change the root/SSH, HMI-plugin or
  real-bench gates.
- **CP1 acceptance:** treat `1D02`/`AA00` as a lab milestone only. Acceptance
  must require a real Apple authentication success (including the provider
  certificate/challenge-response path to peer acceptance, e.g. `AA05`),
  visible projection, audio, microphone, touch/iDrive and rollback. The
  stock album-art refresh experiment is not a video channel and should be
  recorded as ruled out for display.
- **CP2/CP2a:** Mathis's iAP2/CarKit probe, MFi-provider boundary, USB/NCM
  fixture and synthetic ARM/RTSP tests are directly relevant to our lab
  work. Add a cross-check task to compare them with `carplay-en1` and
  `entrynav-ccap` (including our highest-config-6 selection versus Mathis's
  two live candidates in configs 5/6), preserve GPL-3.0/NOTICE attribution,
  and optionally run
  the Mac + iPhone CarKit probe with the owner's device and explicit trust.
  No MFi fallback or synthetic-auth success may be treated as Apple
  authentication.
- **CP4 bench:** a Mac + iPhone CarKit run can validate the protocol chain
  before/without the HU, but it cannot replace a real EntryNav1 head-unit
  test. The Apple chip/I2C, USB/NCM live path, video/audio and input still
  need bench validation after root/runtime exists.
- **Unit comparison:** add U11 (Mathis MINI F55, HWEL 000019F7 004.003.003).
  U09 also reports 000019F7 004.003.003 and U10 an 010.x 000019F7 unit, but
  the software branch of Mathis's MINI is unstated. Request it privately if
  the owner agrees; do not assume cross-unit compatibility.
- **Root/access routes are unaffected.** No new root primitive or exploit is
  introduced; F-031/F-034 remain the relevant CarPlay/no-direct-installer
  findings.

## 9. DB changes

- Added **F-082** (Mathis MINI CarPlay lab findings), **S72** (32-comment
  issue snapshot), **S73** (Mathis repo snapshot), **U11** (MINI F55 unit),
  **Q-035** (MFi provider/chip path), **Q-036** (live NCM interface and
  concurrency), **N-035** (lab comparison), **N-036** (acceptance/plan
  updates).
- Updated **F-031** and **F-034** with the external lab and MFi/HU limits.
- Counts: 82 findings, 73 sources, 11 units, 36 open questions and 36 next
  steps.

## 10. Open questions and next steps

1. Q-035: Which authorized MFi provider or populated Apple authentication
   chip can complete the certificate/challenge-response path for an
   EntryNav1 receiver, and is it accessible on the 19F7/19FA target?
2. Q-036: Which iPhone USB configuration/NCM interface carries the live
   CarKit session, and can simultaneous bidirectional traffic be confirmed
   beyond the 14 ms window? Adapt the six-config descriptor fixture to our
   unit.
3. N-035: Compare/adapt Mathis's iAP2/CarKit, MFi boundary and NCM tests
   with our `carplay-en1`/`entrynav-ccap` labs under GPL-3.0; optional
   Mac+iPhone probe; no car write test.
4. N-036: Update CP1/CP2/CP4 acceptance with the MFi real-auth gate,
   no-synthetic-success rule, and artwork-route rule-out.

No public post was made.

**Later snapshot:** comments 33-44 (2026-12-29 night) are covered in
[ISSUE1-UPDATE-2026-12-29-NIGHT.md](ISSUE1-UPDATE-2026-12-29-NIGHT.md);
neither Xander's repo (`8aafe66`) nor Mathis's repo (`bf2d173`) changed at
that capture.
