# Owner unit baseline — 2026-12-29

Read-only measurement on the owner's 2015 BMW 318d over OBD ENET, using the
public MIT-licensed ENET recon tool and head-unit UDS address `0x63`.

**Transport measured:** HSFZ over ENET, gateway TCP 6801; gateway discovered by
active HSFZ identification. No coding, routine execution, SecurityAccess key,
flash or reset was performed. The read used the tool's Default → Extended
session read sequence, TesterPresent, and read-only Routine/Identifier
requests. `27 01` returned negative serviceNotSupportedInActiveSession.

**Privacy:** the raw report contains VIN, ECU serial and other vehicle
identifiers and is kept outside Git. Only component identifiers are recorded
here.

## Confirmed identifiers

| Role | Identifier | Version |
|---|---|---|
| HWEL | `00001703` | `004.002.001` |
| BTLD | `00001ABA` | `130.026.001` |
| CAFD | `00000DED` | `003.015.041` |
| FLSL | `0000246E` | `130.026.001` |
| IBAD | `0000246A` | `130.026.001` |
| APPKERN | `0000246D` | `130.026.001` |
| EVFS | `00002465` | `130.026.001` |
| AFS/AppFS | `00002466` | `130.026.001` |
| Navigation/build record | `00001DDF` | `255.003.002` |

The navigation screen reported `RL_EntryNav_Nav_I16293A` and Road Map EUROPE
Route 2015-2A. The ENET read now supersedes screen-only guesses: this is a
**130.026.001** branch, CAFD `003.015.041`.

## Full F101 SVK records

24 records as decoded by `entrynav1-recon` (SGBMID, version, reported class):

```text
00001703  004.002.001  07
0000246E  130.026.001  06
00001ABA  130.026.001  08
0000245C  130.026.001  08
0000245D  130.026.001  08
0000245E  130.026.001  08
0000245B  130.026.001  08
0000245F  130.026.001  08
00002460  130.026.001  08
00002461  130.026.001  08
00002462  130.026.001  08
00002250  130.026.001  08
00002251  130.026.001  08
0000246D  130.026.001  08
00002465  130.026.001  08
00002466  130.026.001  08
0000225E  130.026.001  08
0000225F  130.026.001  08
000022C4  130.026.001  08
0000268D  130.026.001  08
00002468  130.026.001  A1
00001DDF  255.003.002  0C
0000246A  130.026.001  05
00000DED  003.015.041  -
```

The class bytes are the recon decoder's raw F101 classification; use the
role table above for known components. `00002468` is the one non-class-08
record still commonly catalogued as a radio SWFL. The other records include
BTLD, HWEL, CAFD, FLSL, IBAD and navigation metadata.

## Other responses

Supported positive DIDs were `F190` (VIN, private), `F18A` (supplier),
`F18C` (serial, private), `F150` (coding fingerprint) and `F101` (SVK).
`F197`, `F187`, `F191`–`F195`, `F1A0`, `F100`, `F15B` and `F1A2` returned
negative `0x31` (requestOutOfRange). This sparse pattern is consistent with
published EntryNav1 results. SecurityAccess `27 01` returned NRC `0x7F`.

## What this means for the active research

1. **The software branch is now known: 130.026.001.** This is the same software
   branch used in the public 130.026.001 static analysis of FIS, KISU
   verification/extraction, `debug_mode_manager`, firewall profiles and the new
   KISU control-command extraction path. Those results are far more applicable
   than 110.x or 130.008.x assumptions, subject to static-vs-dynamic proof.
   A developer report and manifest-verified logs document a matching
   130.026.001 bench unit. A second developer now reports the same EVFS flash
   and finalize succeeding on another 130.026.001 car. The second run showed
   that the raw flash overwrites the car's `/coding` and SVK and leaves
   residual flash/CommunicationControl state that can keep the display dark
   until cleanup; both were handled using the car's own backup and a cleanup
   sequence. E-Sys was not required for the patch. Our relevant
   HWEL/BTLD/CAFD/EVFS/AFS/APPKERN and 18 SWFL versions match the reference
   unit; our `00001DDF` navigation metadata version differs and our car has no
   extra old TYPE_C0 entries. Our own car remains untested. PSdZData v4.63.11
   matches the stock EVFS/manager hashes, our builder reproduces the
   second-car hardware-tested image, and the supplied L3 key passed the
   captured-response self-test. See the
   [second-car assessment](evfs-second-car-handoff-2026-12-30.md) and
   [psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md).
2. **The private HFS+ exploit report's addresses/images are not applicable.**
   That report was for 130.008.003. A kernel chain for this car must be built
   from its own `0000246D` 130.026.001 kernel and `hfsplus.ko`; never reuse
   130.008.003 offsets. Those 130.026.001 artifacts are now extracted offline:
   the CVE-2012-2319 bounds checks are absent from `hfsplus.ko`, and the exact
   kernel configuration and symbols are recovered. See the
   [HFS+ USB feasibility assessment](hfsplus-usb-feasibility-2026-12-30.md).
3. **HWEL:** HWEL `00001703` differs from the 110.x F31 `000019FA` and
   from some 130.008 records (`000019F8`/`000019F7`). Do not infer hardware
   protection from another unit.
4. **PSdZData now available:** the F30 EntryNav1 v4.63.11 subset has been
   verified; EVFS `00002465`, the stock debug manager and the patch bytes match
   the developer's hashes. The BTLD L3 key was supplied privately and
   validated; all cryptographic inputs for the raw-UDS path are now available.
   Other rootfs files can be extracted from the available SWFLs as needed.
5. **Coding backup and values still outstanding.** F101 gives software/hardware
   inventory, not the active NCD. Original TRACE `0x30040B` still needs a
   read-only BimmerCode/E-Sys or NCD dump. Before any EVFS flash, take an
   NCD/CPS and `/coding` backup of this exact car: the raw flash is now known
   to overwrite both, and the F15A value is read from this car's own F101.

The raw JSON and execution log are kept in ignored `reports/private/`. The
sanitized copy with VIN/serial/gateway addresses removed is also private until
review.
