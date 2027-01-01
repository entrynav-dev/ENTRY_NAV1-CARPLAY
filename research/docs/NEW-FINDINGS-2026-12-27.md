# New findings - 2026-12-27

This note records findings that were not yet in the repository at commit
`a071b43`. It does not repeat the background in the existing documents.
All work was static analysis of reference 130_026_001 and the owner's own
PSdZData 4.63.11. No frame was sent to the car. Private keys used for the
checks are not stored in the repository.

## 1. BTLD 00001ABA keys: L3, L4 and NCD recovered; selector 5 still missing

The five BTLD 00001ABA RSA moduli are listed in
[moduli.json](../research/f028-crypto/analysis/moduli.json). Using the
owner's own PSdZData and an E-Sys 3.40.0 `resource.jar`, the per-BTLD keys
in `security/sec_auth_l3.xml`, `security/sec_auth_l4.xml` and
`security/sec_ncdkeys.xml` can be decrypted. The derivation follows the
public key-recovery description in
[nbtcode keys.py](https://github.com/FreZZZeR/nbtcode/blob/main/nbtcode/keys.py):
E-SYS PKCS#12 in `sec_security.lic` -> RSA-unwrapped AES session key from
`sec_keyreference.xml` -> AES-128-CBC/PKCS#8 private key.

| Source | BTLD modulus index | SecurityAccess selector / level | Role |
|---|---:|---|---|
| `sec_auth_l3.xml` | 0 | selector 3; levels 0x01 and 0x11 | L3 key |
| `sec_auth_l4.xml` | 1 | selector 4; level 0x13 | L4 key |
| `sec_ncdkeys.xml` | 4 | not used by selectors 3, 4 or 5 | NCD coding-signature key |
| no source found | **2** | selector 5; level 0x15 | missing L5 key |

The selector-5 private key is not in PSdZData 4.63.11, E-Sys 3.40.0,
`sec_transkeys.xml` (type-5 keys there are 16-byte symmetric transport keys)
or the public tooling checked. It remains the blocker for direct F028
debug start.

Gateway F028 (`31 01 F0 28 01`) still requires session 0x60 and security
level 0x15 ([gateway gate](gateway-gate-und-securityaccess-2026-12-24.md)).
Two additional checks rule out an easy downgrade:

- Gateway SWFL 0000245C 130_016_001 and 130_026_001 are code-identical over
  the whole image; only build/version strings and SWE signature blocks differ.
- The older gateway 010_006_018 already contains the gate. Table entry 32
  (VA `0x4EF94`: `00 0D E0 78 F0 28 00 00`) points to F028 callback
  `0xDE078`, which checks the same two getters (`0x15179C() == 0x60`,
  `0x1517DC() == 0x15`) for Start option 1. The decompiler initially hid
  that branch; it is present. The next entry at `0x4EF9C` (RID A048,
  callback `0xDDD70`, helper `0xDAA48`) is not F028. A table-alignment
  error that uses `0x4EF98` and attributes A048's DID-3003 helper to F028
  was repeated in a later external memo; it is not a gate-free F028 path.

No gate-free start, level-confusion path or alternate writer of
`0x4005A525` was found. The only writer remains `0x14A110`, called after a
successful `0x27` key check.

## 2. Normal NCD coding is gated by level 0x01, not 0x15

This corrects the broad wording in
[OBD2/ENET and stock notes](obd2-enet-und-stock-2026-12-26.md) and the
[CarPlay guide](CARPLAY-GUIDE-EN.md). The level-0x15 gate applies to F028
and to `2E 40 21` (MMFactory coding). Normal NCD coding is a separate path:

- Gateway SID 0x2E handler `0x1412C8` handles DIDs `0x3000..0x37FE`. At
  `0x141300` it reads the level getter `0x14A0DC`; `0x141306` requires
  **exactly 0x01**. Other levels get NRC 0x33.
- The DID table at `0x42AF4` maps the coding groups. DID `0x3004` is the
  150-byte `System_Adjustment` group; HUTR is byte `0x0B`. The six `/coding`
  files match the table lengths (152, 151, 150, 150, 150, 150).
- RID `0x0F01` (CheckCodingSignature) is handled at `0x141594`; it requires
  level 0x01 and state 3, moves state to 4, calls `0x140888` ->
  `0x4A3AC` with the 132-byte signature, and sets state 5 on success.
- DID `0x37FE` (CPS) finishes the sequence and resets the coding state.
- DID `0x3007` is the 132-byte signature block; its data starts at offset
  `0x38F` in the staging area. The signature verifier callback `0x4A3AC`
  and its exact covered bytes were not tied to BTLD modulus index 4 with
  certainty. The `sec_ncdkeys` match and the E-Sys NCD-signing role make
  index 4 probable, not proven.

Recovered sequence to test on a bench:

```text
10 03
10 41
27 01 <4 bytes>                  -> 8-byte seed, signed with L3 key
27 02 <132-byte response>
2E 3000..3007                    -> changed groups and new NCD signature
31 01 0F 01                      -> CheckCodingSignature
2E 37FE <7 bytes>                -> CPS
reboot
```

The prior probe `10 03` + `27 01` returned `7F 27 7F`; session 0x03 does not
offer SecurityAccess. The coding session is expected to be `10 41`, not
`10 02`. This session, the NCD digest/coverage, the `0x4A3AC` callback and
the Linux commit path (gateway RAM -> `CODINGAPP_TASK` -> `codingappstub`
D-Bus -> `/coding`) are still unverified.

HUTR=1 only enables the hybrid field profile and DLT 3490. It does not open
SSH; root and SSH still require the existing DLT boot-race.

## 3. Offline NCD edit route and helper

An E-Sys read produces a Motorola S-record `.ncd` file (S0 header with CAFD
id/version, S2 records of 32 bytes). For CAFD `00000DED`, coding group 4
starts at address `0x300400`; HUTR is byte `0x30040B`.

[ncd_hutr.py](../scripts/ncd_hutr.py) changes only that byte from `00` to
`01` and recalculates the affected S-record checksum. It refuses another
CAFD, a missing target, a bad checksum, or a HUTR value other than `00/01`.
It was tested against synthetic S-records only.

Bench procedure:

1. E-Sys: Read coding data; save the original `.ncd` as backup.
2. Run the helper on a copy. Replace the CAF-folder `.ncd` with the edited
   file under its original name.
3. E-Sys FDL Editor / Edit NCD: open and save. E-Sys signs on save; select
   bootloader `00001ABA` if asked.
4. Write with Code NCD (or Code in older E-Sys); reboot; check DLT 3490.

This E-Sys workflow, especially whether the hidden group survives an FDL
Editor save and re-sign, has not been tested on hardware or with a real NCD.

## 4. FLIC correction: the qemu proof is not the default vmost chain

The qemu end-to-end run used the gst-launch bench variant
(`g_file_test`, gadget `0xa688`, command `0x170a8`), not the default vmost
chain (`g_uri_unescape_string`, `c_str` gadget `0xb4d84`, command
`0x197020`). The default chain is statically verified only.

In `libauxin-player`, `CMassStorageBackend::onPadAdded` links only audio
pads; the video branch logs `video pad ... ignored`. The bench used a
decodebin2/fakesink pipeline that linked the FLIC video stream. On the real
MSD player, the FLIC stream may never decode far enough to reach the final
frame or EOS. This is a hardware gate for the installer 0.7.0/0.8.0 `p.mp4`
fallback. A benign FLIC probe should be tested before any write payload.

## 5. Update path: added negative evidence

The SWIP/SWUP signature checks remain in place. Two specific results:

- `kisuswagnt` function `0x268a8` has a "SWUP Signature verification
  bypassed" branch controlled by `[this+0x118]`. In this binary the field is
  initialized/set only to `1` (`0x228ac`, `0x15e6c`); no file- or
  environment-controlled writer was found.
- `etc/kisu/kisuconf.ini` ships `SIGNVERIFYOPTION=1` (SHA-256). The documented
  SHA-1 verification bypass requires changing that root-owned config to `2`,
  which already requires root.

An update file still cannot set SecurityAccess 0x15 or change HUTR, and no
unsigned SWIP/SWUP path was demonstrated. The A&S verifier itself was not
reversed; the update parser remains a bench research lead, not a solution.

## 6. Public leads checked

- **NBT Tool (mmsa-tech)** implements `FD2E`/`FD2F`/`FDAC` only for original
  NBT BTLD 00001275 and rejects other BTLDs. Those RIDs are absent from the
  EntryNav1 gateway and `vmostcdcfb` RID tables. Its embedded NBT RSA key is
  not one of EntryNav1's moduli; the NBT EVO key is 2048-bit. Not
  transferable.
- **CarTech thread 123954:** the posted NOR DebugMode instructions are for
  EntryNav2/EntryEvo. The poster retracted them for EntryNav1; EntryNav1's
  baseboard NOR is a 4 MB W25Q32.
- **CVE-2018-9322 / NBT file-tunneling:** HU_NBT only. No EntryNav1 analog
  was found in the gateway or `vmostcdcfb`.
- **NW-Agency EntryNav SSH claim:** remains unverified. Ask for explicit
  confirmation of EntryNav1 / BTLD 00001ABA and security level 0x15 before
  relying on it.

## 7. Remaining blockers

- Selector-5 / level-0x15 private key is missing; F028 direct start is
  blocked.
- The normal coding path is cryptographically unlocked at level 0x01, but
  the correct session, NCD signature input, E-Sys hidden-byte handling and
  `/coding` commit are unverified.
- DLT boot-race and FLIC paths remain qemu/static only, not hardware-tested.

## 8. Next bench checks

1. Use E-Sys to read and back up the real NCD. Verify the helper output and
   E-Sys re-sign on a copy.
2. Confirm the coding session 0x41 allows `27 01/02` with the L3 key.
3. Write HUTR=1, reboot, and check DLT 3490 with a genuine DUB-E100.
4. If coding does not persist, do not retry blindly; restore the original NCD
   and return to the DLT/FLIC bench work.

## 9. External EntryNav virtual-HMI evidence (27.12.2026)

An external, self-reported session log (F18 HU_ENTRYNAV, firmware
`010_006_019`) shows the original EntryNav HMI stack in QEMU with GLES/EGL
capture, a vMOST IMC mock, ZBE key input and a host-side CarPlay receiver
feeding a 1280x480 overlay. Three runs presented 11,236 CarPlay video frames
with 0 presentation errors, 0 key leaks and OEM focus restored in 4-11 ms.

It does not test the head unit Apple authentication chip, head unit USB host,
audio, microphone, calls, real OMX/display, real CAN/vMOST, access, or our
130.026.001 target. The user reports that the author runs everything on a
Windows laptop with emulated Linux. The iPhone is plugged directly into the
laptop via USB (no dongle), the CarPlay receiver runs on the laptop, and the
QEMU guest only supplies the HMI. The laptop path uses a certificate; the real
HU has its own Apple authentication chip (I2C 0x10, `/dev/i2c-0`; not measured
on the car). Transport and authentication details are redacted. The external
firmware is
`010_006_019`; our extracted HMI is `130.026.001`, and the 010 extraction here
has no HMI application binary. Our current 0.10.0 payload still has no HMI
plugin, overlay or focus control; the external setup is a reference for that
work, not a CarPlay-on-head-unit result.

Findings, limits and a virtual HMI bench plan:
[ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md](ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md).

## 10. Friend's entrynav-ccap source review (27.12.2026)

The CarPlay contact supplied `entrynav-ccap` as a source archive. It is
preserved with hashes under
[references/entrynav-ccap-2026-12-27](../references/entrynav-ccap-2026-12-27/QUELLE.md).
It contains a Python AirPlay/CarPlay receiver and simulator, a Windows/WSL
wired-USB layer, a C99 core, an EntryNav1 HMI plugin and the included
`entrynav-ssh-unlock.md` memo. Host tests pass (150 Python tests, 4 skipped;
C parser/screen/core/USB tests), but they are self-consistency tests with the
repository's own simulator and do not prove real-iPhone interoperability.
The tested receiver runs on the laptop and uses a software MFi identity or
mock; it does not use the HU's Apple chip. Our existing
`installer/payload/en1_carplay` already exports real ACP functions, so the
source's untested C ACP reimplementation adds no chip capability.

The memo's headline DID 3003 gate for F028 is a four-byte table-alignment
error: it analyzes A048, not F028. The real F028 callback is `0xDDBC0` in
130_026.001 and `0xDE078` in 010_006_018; both require session `0x60` plus
level `0x15` for Start option 1. The old-reference reconstruction and the
Ghidra VLE log are in
[research/f028-crypto/analysis/gateway_010_006_018_f028.log](../research/f028-crypto/analysis/gateway_010_006_018_f028.log).
The old callback attribution in section 1 above was corrected.

New relative to our payload: an EntryNav1 HMI plugin (EntryNav1 4-argument
ABI, where our upstream `hmiapp` is EntryNav2 ABI). It targets 010_006_019,
depends on the missing `entrynav-vdev` repository, and its hard-coded
304-byte/27-slot ABI is wrong for our 130_026.001 HMI (constructor writes
through +324; actual `handleEventWithMap` slot is 25). Do not load it on the
car. The detailed review, including the Windows-side security/deployment
findings and unresolved licensing/attribution defects, is
[reports/ENTRYNAV-CCAP-REVIEW-2026-12-27.md](../reports/ENTRYNAV-CCAP-REVIEW-2026-12-27.md).
