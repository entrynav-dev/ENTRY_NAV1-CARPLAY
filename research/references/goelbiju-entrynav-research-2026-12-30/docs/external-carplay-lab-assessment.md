# Assessment: MINI-EntryNav1-CarPlay repository

**Reviewed:** 2026-12-29  
**Repository:** <https://github.com/mathisverleye02-arch/MINI-EntryNav1-CarPlay>  
**Commit reviewed:** `bf2d173f567355c625e9858d88c35710d637e9ee` (single public commit)

## Verdict

This is an EntryNav1 CarPlay feasibility lab, not an installation or
code-execution result. Its own opening line says:

> **Paused prototype • No working CarPlay projection • No installation package**

The claim that it “achieves a real CarKit connection” needs qualification. A
Mac-side lab profile got a real iPhone to accept the CarKit/iAP2 link and
request a certificate. The experiment stopped at that certificate request.
No MFi certificate was supplied, authentication did not succeed, and no screen
projection occurred. The physical MINI was not running the receiver.

## What was actually demonstrated

### Stock MINI + iPhone over USB

- Audio playback, metadata, cover art and rotary-controller operation worked
  through the existing USB media/iPod path.
- The artwork experiment showed the radio holding an old artwork frame while
  the phone advanced through later frames (for example 004 while the phone
  moved 024→040; another held 012 while the phone moved 123→200).
- This is ordinary USB media/artwork behaviour, not CarPlay, and produced no
  usable moving map content.

### Mac + real iPhone CarKit lab

- A trusted Lockdown session opened CarKit with SSL.
- iAP2 negotiated control channel 10 with a 4096-byte maximum.
- The phone sent `1D00`; the lab replied `1D01`; the phone accepted with
  `1D02` and requested a certificate with `AA00` roughly 1 ms later.
- No physical MFi provider was connected and no certificate was sent. There
  was no authentication success and no projection.

This is useful evidence that the host-side identification/plumbing can reach the
Apple authentication gate. It is not a complete CarPlay connection.

### Offline/lab-only work

- Synthetic 800×480 video runs exercised buffering/display code; one short run
  showed 900/900 synthetic frames, while a 30-minute recovery run averaged
  28.89 fps with 1,994 skipped frames and a 60.9-second gap. Neither measured
  real CarPlay or proven vehicle display output.
- The ARM harness used synthetic authentication replies and a simulated wired
  start; the RTSP lab answered OPTIONS and declined protected setup.
- There is no complete AirPlay receiver and no real MFi authentication.

## What was not demonstrated

- No working wired CarPlay projection on an EntryNav1 screen.
- No successful Apple authentication or use of a physical MFi provider.
- No way to launch or install the receiver on a physical head unit.
- No code execution, shell, root, SSH, persistence or firmware modification on
  the MINI. The repository explicitly says an authorised way to run software on
  EntryNav1 has not been demonstrated.
- No applicability to other units: the target reference is HWEL
  `000019F7` `004.003.003` on a 2017 MINI F55, whereas our car is HWEL
  `00001703` `004.002.001` with all inspected software at `130.026.001`.

The public repository omits firmware, vendor libraries, raw captures and the
full emulator images. The original factory-interface experiments cannot be
reproduced from this checkout alone, and the project is paused.

## Relevance to our work

- **Shell/root goal:** none directly. This is userspace protocol research and
  explicitly depends on an unsolved way to execute software on the HU. It gives
  no root primitive or injection path.
- **Android goal:** none directly. The code is Apple iOS/iAP2/CarKit-specific.
  An Android phone will not speak this protocol, and it does not make native
  Google Android Auto available on EN1. The public 130.x analysis that the
  connectivity stack is MirrorLink-class and lacks an AA receiver is unchanged.
- **Media/cover-art attack surface:** modest corroboration. It shows that
  normal Apple USB media reaches the factory audio/HMI artwork path and that
  artwork updates behave as data frames. That supports the existing cover-art
  and image-decoder attack-surface lead but is not an exploit or a new bug.
- **Future CarPlay/HUD work:** the repository may be useful reference code for
  iAP2 framing, authentication handling and failure-state tests if a supported
  execution route is ever obtained. GPL-3.0 terms and upstream notices apply.

## Conclusion

Treat this as a welcome but preliminary EntryNav1 CarPlay lab release: real
iPhone CarKit handshake up to the authentication certificate request, normal
USB artwork observations on a stock MINI, and offline simulated receiver tests.
It is not a real CarPlay projection, not a head-unit install, and not a shell
vector. No change to our root-route priorities is warranted: the EVFS bench
reproduction remains primary, with HFS+/KISU/network as secondary tracks.
