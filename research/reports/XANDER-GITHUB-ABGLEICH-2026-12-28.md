# Xander GitHub audit - public notes vs our 130.026.001 evidence

Date: 2026-12-28 16:30 CET
Audited public sources:
- https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering
  - README at commit `d0e9125`, last README change 2026-12-25 21:20 UTC, 462 lines
  - issue #1, 15 comments at audit time (16 after our public reply at 15:50:36 UTC), last community comment 2026-12-28 15:13:12 UTC, edited 15:32:49 UTC
  - issue #2, 1 comment at audit time (2 after our reply at 15:50:43 UTC), community comment 2026-12-27 13:57:52 UTC
- Our private repo `lerngaertenforchheim/carplay-f31-entrynav` at `77dcf92`
- Local reference images: 130.026.001, 130.016.001, 010.006.019
- Field car: 130.008.003 (installer 0.10.0 run 2026-12-27)
- 26 car: F31 2018, 130.026.001

> **Evening update:** issue #1 was refreshed at 22:00 UTC with 23 comments
> (new comments 17-23; comment 15 edited again at 17:45 UTC). The 130.011 unit
> data point, Xander's confirmations, the USB-Ethernet/Speech-48925 lead,
> the `fw-debug-mode.service` symlink correction and cemck's unverified
> USB-stick/emulator offer and Xander's `kisurecovery` root-execution lead are
> recorded in
> [`reports/XANDER-ISSUE1-UPDATE-2026-12-28.md`](XANDER-ISSUE1-UPDATE-2026-12-28.md)
> and knowledge findings F-064..F-069. PR #3 is now merged. Comment 22 is an
> existing public request from the project account; this update made no new
> public post.

## 1. Bottom line

Xander's repo is a useful teardown and probing log for his own F31 330d
(10/2015, BTLD 110.003.005), not a description of our 26 car (F31 2018,
BTLD 130.026.001). The hardware/photos, header measurements, no-async-UART
result, KeenLab interpretation and the F028 status/response observations are
credible or match our data. The public write-up is nevertheless wrong or
stale in five places that matter before a 26-car test:

1. The SoC is not established as Tegra 3. Our 130.026.001, 130.016.001 and
   010.006.019 images, the production zImage and the EN2 RFQ figures all point
   to a dual-core Tegra 2-class T20, not a quad-core T30. The T30 RCM /
   Fusee-Gelee route and `tegra30_debrick` therefore do not apply as written.
2. F028 is gated by session 0x60 plus SecurityAccess level 0x15, not by a
   generic Programming/Coding session. Normal NCD coding is a separate path
   (10 41 + SA level 0x01) and our installer has already written HUTR=01 with
   readback on the 130.008.003 field car. Only the F028/L5 gate is closed.
3. Xander's new `fw-debug-mode.service` / `get_coding_flags` / CAFD-flag
   hypothesis is wrong about the effect. In the reference
   `debug_mode_manager 3.9.0`, `get_coding_flags()` reads HUTR, which CAFD
   00000DED names `TRACE` (group 3004, byte 0x0B; 00=nicht_aktiv,
   01=ext_tracing, 02=int_tracing). It selects hybrid field mode (DLT 3490),
   not debug/SSH. Debug mode comes from `/var/opt/firewall/switch` or
   `debug_mode_manager start`; there is no CAFD debug/SSH flag. See
   `knowledge/CAFD-TRACE-HUTR-2026-12-28.md`.
4. The root DES hash is solved. Our project verified the root password against
   the 130.016.001/130.026.001 shadow; GoelBiju reported a successful
   independent crack in issue #1 comment 15. Xander's "still uncracked" and
   pooled-GPU request are outdated. The password still does not open SSH 22.
5. "Network shell dead" and "SWFL signed or encrypted?" are overbroad. In
   plain field mode the ports are closed; HUTR=1 hybrid opens DLT 3490/3804/
   3806 and debug mode opens SSH 22. SWE XMLs are RSA-1024/MD5-signed, not
   encrypted; the SWFL containers are readable. The open question is answered
   for 130.026.001, not for the missing 130.008.003 containers.

Our own repo also had stale entries: F-025 repeated the wrong F028 session
wording, F-033 said 14 comments and root hash uncracked, the issue snapshot
stopped at comment 14, and the DB still said 26 HUTR unread and no 26 test
result. Those are corrected in the same commit as this report.

## 2. What the public README gets right

| Public claim | Local check |
| --- | --- |
| Removable NVIDIA VCM `900-60852-4223-300 S`, Yamaichi `AK 22 15366 FF`; baseboard with SPC5668GVMG, APiX2 INAP375T, EPM570, CDCE937, THGBM4G6D1KBAIR, W25Q32, ADV7180, TEF7000HN, SAF7741HV-class, u-blox, HM11PNL, 2x TLF4277 | Xander's own teardown. Not remeasured by us; no contradiction found. |
| Header C 2x12 signals, B 2x20 power, A 1x5 fan; no async UART reachable; C4b/C5o 307.7 kHz burst every ~8 s; C6o/C7o fast bus | Consistent with our baseboard/UART analysis; the underlying Xander measurements were not repeated by us. The 307 kHz link being Tegra-to-SPC5668 is plausible but still an inference. |
| B20o is 8.2 V and killed a 1.8 V adapter; B20b is GND | Do not repeat the hot-probe; treat as measured by Xander only. |
| KeenLab 2018 rooted HU_NBT, not EntryNav1; X1 F49 with 130.006.007 was only in the test fleet | Matches our source check. |
| CAFD `00000DED` is the HU CAFD (`003.015.007` on 110.x, `003.015.028` on 130.008, `003.015.041` on 130.026.001); `000009C8` was KOMBI | Correct. Comment 14 fixes the earlier typo. |
| HUD is MOST FBlock 0x82 (HUD_Terminal); HUD path Tegra -> SPC5668 -> MOST -> KOMBI -> HUD | FBlock number is Xander's report; our HMI has `CPxyHUD_Terminal`, `CPxyHUDInterface`, `CAdjustHUD`, `CControlHUD2KOMBI`. Not contradicted. |
| KeenLab route was firmware update/code-signing, not an EntryNav parser bug | Correct reading of the paper. |
| En2 RFQ says 3x USB host, no Wi-Fi (v6.00 "Wi-Fi deleted"), Apple auth chip optional over I2C, debug UART on MPC5668 via MAX3221E | Supported by the EN2 RFQ and our UPD07041/44 analysis (Apple plugin, `/dev/i2c-0`, hidraw). The RFQ is evidence of design intent, not of the serial unit; see section 3.7. |
| F028 status read is gate-free: `31 03 F0 28` -> `71 03 F0 28 00`; activation in Default/Extended -> `7F 31 7E`; `27 01` in Default/Extended -> `7F 27 7F`; `10 40/4F/04` -> `7F 10 12`; `10 02/41` -> `7F 10 22` in raw probes | Matches our gateway analysis and community reports. The conclusion about which session gates F028 is corrected below. |
| PSdZData full 4.63.22 extracted (341 GB, 146,813 files, verified) in comment 13 | Not independently verified by us. Our reference set is 4.63.11 (originally 330 GB, pruned to 113 GB). Different version, no contradiction. README still says Lite only. |
| Root hash `[REDACTED-ROOT-HASH]` is DES-crypt, salt `/i` | Same hash as our 130.016.001/130.026.001 shadow. Plaintext now verified; see section 3.4. |

## 3. Hard corrections

### 3.1 SoC: Tegra 3 is unsupported; production evidence points to T20

Public README lines 28, 42-43, 63, 80, 85 and 277-295 call the VCM a Tegra 3
and the RCM route "confirmed applicable to Tegra 3", using `TEGRA_R19064A`
and the NVIDIA OUI as proof.

Our evidence:
- `extract/kernel_extract/zImage` from kernel 130.026.001 contains
  `tegra2_init_sku_limits`, `tegra20_i2s`, `board_p852`, `fuse.tegra_chip_rev`;
  zero `tegra3`/`tegra30` strings.
- EVFS 010.006.019, 130.016.001 and 130.026.001 all ship
  `usr/lib/layermanager/renderer/libTegra2Renderer.so`; `earlystarter` loads
  it; `HmiMain3D` contains `Candera::Tegra2OesFrameBufferObject` and related
  classes. No `libTegra3Renderer` was found.
- Official UPD07041/44/52 ELFs are ARMv7-A Cortex-A9, VFPv3-D16, hard-float,
  no NEON/Advanced-SIMD tag. This fits Tegra 2; it is not proof by itself.
- The EN2 RFQ figures (manual p. 55, Figures 47/48) show a dual-core
  1.0 GHz Cortex-A9, 1 MB L2, 1 GB DDR2/LPDDR2, no 4-PLUS-1 companion core
  and no 12-core GPU: the Tegra 2 block diagram and T20 feature set.
- `TEGRA_R19064A` is a build-tree prefix (`/builds/TEGRA_R19064A-2019-02-07...`,
  76 zImage lines and 2224 matches across the extract), not a chip ID. The
  NVIDIA OUI only identifies the vendor. PMC registers `0x7000E400` and
  `0x7000E450` are shared by T20 and T30.
- The manual is a 2015 EN2-labeled RFQ/proposal, not a production
  specification. It still supports the T20 reading, but the decisive
  production evidence is the zImage/EVFS symbols.

What this breaks in the public README:
- "Confirmed applicable to T30 (Tegra 3)" and the `tegra30_debrick` /
  T30-payload plan. `libre-tegra/fusee-tools` states that Tegra 2 does not
  support the classic Fusee Gelee exploit; the T20 path is the different
  IRAMHax/SBK-dump path. `tofurky/tegra30_debrick` is T30-only.
- Expected RCM PID: `0955:7820` is T20; T30 family is `0955:7030/7130/7330`.
  The README's `0955:70xx/73xx` list is T30-only.
- Issue #2's "Tesla Model S MCU1 VCM (Tegra 3) same family" premise is
  weakened: a T20 BMW VCM is not the T30 Tesla MCU1 part. The pinout lead is
  unverified and should not drive hardware work before a chip mark or RCM PID.

Caveat: we inspected 130.026.001, 130.016.001 and 010.006.019 images; Xander's
110.x unit was not physically measured by us. His 110.x could still differ,
but the public "Tegra 3" conclusion is not supported by his cited evidence.
Verify with the chip marking under the VCM heatspreader or the RCM PID before
using any T30 toolchain. RCM remains invasive and is not needed for the
HUTR/hybrid or HFS+/FLIC routes.

### 3.2 F028: session 0x60 + level 0x15, not Programming/Coding

Public README lines 124-139 and issue comments 12/13 say F028 needs a
Programming (`10 02`) or Coding (`10 41`) session, that SecurityAccess is
behind a programming session, and that "no crackable seed/key exists".

Our gateway analysis of SWFL 245C 130.026.001 (`docs/gateway-gate-und-securityaccess-2026-12-24.md`):
- RID F028 callback `0xDDBC0` (Start, payload length 4, option 1) requires
  `0x14A09C()` to return session byte `0x60` and `0x14A0DC()` to return
  security level `0x15`. Otherwise internal state F5 maps to NRC `0x7E`.
- Session handler `0x14AFE8` allows `0x60` only from sessions 1, 3 or 0x60.
  `10 60` would answer `50 60 00 5F 03 E8`. This is the actual F028 gate.
- `10 02` and `10 41` returned `7F 10 22` in Xander's raw probe; they are not
  the F028 unlock path. `10 40/4F/04` are not implemented (`0x12`).
- Level 0x15 uses SecurityAccess selector 5 and BTLD module 3: RSA-1024,
  e=3, MD5 over request/seed, 132-byte key, full 16-byte digest compare. It
  is a signature check, not a symmetric seed/key check.
- The selector-5 (L5) private key is not in PSdZData 4.63.11 or E-Sys 3.40.0.
  L3 (level 0x01/0x11), L4 (level 0x13) and the NCD signing key were
  recovered from the owner's PSdZData/E-Sys (`docs/NEW-FINDINGS-2026-12-27.md`).
  Only L5 remains missing. The old 010.006.018 gateway contains the same gate;
  no downgrade or gate-free start was found. Five shared-prime, ROCA,
  small-factor, perfect-power and padding checks were negative
  (`research/f028-crypto/README.md`).

Normal NCD coding is a different path and not blocked by level 0x15:
- `10 03` -> retry `10 41` until conditions allow -> `27 01/02` with L3
  (level 0x01) -> write DIDs 0x3000..0x3007 -> `31 01 0F 01` -> `2E 37 FE`
  -> reset (`installer/coding.py`, `_write_sequence`).
- Our installer 0.10.0 used this path on the 130.008.003 field car on
  2026-12-27 13:33:20 and verified HUTR=01, valid NCD signature, CPS and
  full readback. That run was outside the supported profile and is not an
  acceptance test, but it proves the normal coding mechanics work on
  hardware with the recovered L3 key. The 26 car has not yet been written or
  verified by us.

On Xander's residual "does ISTA/E-Sys internal F028 work?" question: offline
E-Sys/PSdZData does not contain selector 5. An online ISTA session with BMW
backend signing could in principle authorize the level, but we have no
evidence of a gate-free or offline route. That is the only remaining
F028 residual; the code path itself is clear.

### 3.3 `debug_mode_manager`: HUTR is CAFD TRACE (hybrid), not debug/SSH

Issue #1 comment 13 says automatic calls `get_coding_flags()` and applies
debug mode (sshd, ASIX, firewall) via a CAFD coding flag. The reference
130.026.001 `debug_mode_manager-3.9.0` (SHA-256
`85d94a165fa624a454a3de3e322c904ba3724e4cfca3a977825c4035ba609fc4`)
shows a different call order:

- `automatic` calls `check_debug_mode()` first. It reads the 2-byte value in
  `/var/opt/firewall/switch` (0600, directory 0700): `0x021D` (541) and
  invalid values mean field; `617*k + 541` (`k >= 1`) means debug. The debug
  branch sets sshd true and selects the debug firewall (TCP 22, 1038, 3490,
  20000/20002, 65200 on permitted interfaces). It does not call
  `get_coding_flags()`.
- The field branch and the check-error fallback call `get_coding_flags()`,
  which reads group 4, offset 0x0B, mask 0xFF via
  `CCodeDataMgrReaderInterface::GetValue_HKPCOD`, and returns 1 only when the
  value is 1. That is HUTR.
- HUTR is the byte at 0x0B of `/coding/System_Adjustment` (150 bytes, DID
  0x3004). It is 0x01 in active, default and MMFactory copies of 130.026.001
  and 130.016.001 (also 010.006.019). HUTR=1 selects hybrid field mode:
  ASIX/Edimax, firewall-field-hyb with TCP 3490/3804/3806, sshd false.
  HUTR=0 selects plain field. There is no debug value.
- HUTR is the CAFD function `TRACE` in group 3004 (`SYSTEM_EINSTELLUNGEN`):
  byte 0x0B, mask 0xFF, values `00=nicht_aktiv`, `01=ext_tracing`,
  `02=int_tracing`. It is in the CAFD definition and NCD, but current PSdZData
  trims names to dots; the untrimmed BMW table shows `TRACE`. The only
  `DEBUG_` function is `DEBUG_HCI_TRACE_EIN_AUS` (group 3003, byte 2, bit
  0x80; BT HCI trace). A CAFD search finds `TRACE`, not a `fw-debug-mode`
  flag; the SSH/debug branch comes from the firewall switch, not CAFD.
- Debug mode from userspace needs root or `udsdiag`: `debug_mode_manager` is
  setuid root (mode 104750, gid 2002) and `debug_mode_manager start` writes
  the switch and enables sshd/ASIX/debug rules. Over ENET, reaching it
  through `vmostcdcfb` is gated by F028. Writing the switch directly needs
  root. HUTR=1 does not open SSH.

CAFD test detail: the function name and values are verified in
`knowledge/CAFD-TRACE-HUTR-2026-12-28.md` (group 3004 byte 0x0B, `TRACE`,
00/01/02; only 01 goes hybrid).

Practical 26-car consequence: read HUTR first. If HUTR=0, normal coding can
set it to 1 (only with the gated build or E-SYS and a verified NCD backup);
if HUTR=1, Stage 4 can be skipped, but DLT still requires a recognized
armrest USB-Ethernet adapter. Do not spend time on a CAFD debug flag.

### 3.4 Root hash is solved; the password does not open SSH

- Our `docs/ROOT-CREDENTIAL-2026-12-26.md` verifies the plaintext against
  `/etc/shadow` for 130.016.001 and 130.026.001; the value is stored only in
  the private repo and is not repeated here.
- The external v7 report says the same credential was verified against the
  130.008.003 shadow; our repo had not independently verified 130.008.003.
- 010.006.019 uses a different MD5-crypt hash whose plaintext is `root`.
- Issue #1 comment 15 (GoelBiju, 2026-12-28 15:13 UTC) reports a successful
  DES crack for about 60 USD and offers to share the password. That matches
  our verified result; no pooled RTX 4090 run is needed. The password should
  be exchanged privately, not posted.
- It changes only the post-access login. In field mode sshd is stopped and
  the firewall drops port 22; HUTR=1 opens DLT but not SSH. It is not an
  entry path and not a reason to skip the access work.

### 3.5 SWFL signing/encryption answer

Public README section 7 (lines 330-343) still asks whether SWFL is
signed/encrypted and says the local PSdZData is Lite only. For 130.026.001:
- SWE XML blocks carry `SignatureStatus=SIGNED`, RSA-1024/MD5. The EVFS, AFS
  and kernel containers are readable and were unpacked; they are not
  encrypted. Our extracts cover 130.026.001 and 130.016.001.
- This answers the "readable firmware exists nowhere online" concern; it does
  not make the running update/verification chain unsigned. SWIP/SWUP
  signature checks remain in place; writing modified firmware is a separate
  problem.
- The exact 130.008.003 containers are still missing from our 4.63.11 set
  (our field car and TedWu716's non-nav F30 both run 130.008.003).
- The README lists 21 SWFL IDs (`~21 SWFL containers`); issue #1 comment 8
  says "23 SWFL containers". Our F101 lists 17 (130.026.001), TedWu716 lists
  18, Xander's README lists 21. The "23" is probably a counting error and
  should be reconciled.

### 3.6 "Network shell dead" needs the HUTR/debug qualification

Xander's full TCP scan (0 open) matches plain field mode: sshd is stopped by
`debug_mode_manager automatic` and the field firewall drops traffic. It is
not a proof that no network access exists in every mode:
- HUTR=1 hybrid: ASIX/Edimax module and `firewall-field-hyb.service`; TCP
  3490, 3804, 3806 on eth0/usbDLink0, SSH still off.
- Debug switch or `debug_mode_manager start`: TCP 22, 1038, 3490, 20000/20002
  and 65200 on permitted interfaces.
- Both need the armrest USB Ethernet adapter recognized by the HU. Xander's
  ENET/NVIDIA-OUI scan does not test that path. Our 08 field run with an
  ASIX adapter after HUTR=01 still got no ARP host on 192.0.2.2; that
  failure is unresolved on 130.008.003 and is not evidence about 130.026.001.

### 3.7 EN2 RFQ evidence grade and branch map

- The 145-page EN2 manual is a 2015 RFQ/proposal reached through fccid.io,
  not an official RX2EN2 exhibit and not a production spec. It supports the
  design intent (T20-class ESoC3, 1 GB DDR2, 512 MB SLC NAND, optional 16 GB
  managed NAND, 3 USB host ports, MAX3221E UART to MPC5668, Apple auth chip
  option, "Wi-Fi deleted" in v6.00). It cannot prove what is fitted in a
  given serial unit. Public claims should keep that distinction.
- Public branch note (README line 69) mentions only 110.x and 130.x. Local
  reports include: 100.011.001 (F20 non-nav), 110.003.005 (F31 2015 nav),
  130.008.001/003 (F30 non-nav, F31 2018 field car), 130.016.001,
  130.020.001 (F30 nav), 130.026.001 (F48, F11, our F31 2018). CAFD
  00000DED appears across all; HWEL 000019FA, 000019F8 and 000019F7 differ
  by variant. The note should say "at least three branches (100/110/130)" and
  add the 26 car (F31 130.026.001) explicitly.

## 4. All issue comments - content and status

### Issue #1 (15 comments)

| # | Author / time (UTC) | Gist | Our verdict |
| --- | --- | --- | --- |
| 1 | TedWu716, 12-21 02:10 | 130.008.003 non-nav F30, MED_US_10DF_12, 18 SWFL; asks whether AFS containers are readable | Readable: SWE signed, not encrypted. Exact 130.008.003 containers still missing here. |
| 2 | mahmoodali-01, 12-23 14:54 | F48 nav 130.026.001; MIT repo; Carlinkit simulation only; no installer | Consistent with our reference; his T20/Capability audit supports our SoC finding. |
| 3 | GoelBiju, 12-23 18:08 | Reddit thread reports root DES hash `[REDACTED-ROOT-HASH]` | Hash is the 130.016/130.026 root hash; now solved (see comment 15). |
| 4 | GoelBiju, 12-24 16:31 | Asks whether root is already possible / passwordless | No; field mode has no SSH. Root password known does not change that. |
| 5 | salihsavuran, 12-25 12:27 | EntryNavLab QEMU synthetic; F20 100.011.001; wants image/file inventory/HMI layout | Rootfs: EVFS on NAND (`ubi0:ev_fs`, 76,800 KiB) rw UBIFS; AFS on NAND (`app`, 395,648 KiB); /var and /home on eMMC. HMI in AFS/225F. Our extract 130.026/130.016; no sanitized dump shared. |
| 6 | Xander, 12-25 20:12 | No shell; ports closed; SA not offered in extended; hash uncracked; plans PSdZData | Access status right at the time; hash outdated since 12-26; F028 session explanation wrong. |
| 7 | salihsavuran, 12-25 20:22 | Invite to EntryNav Research; asks F31 SVK/SWFL inventory | Xander declined collaboration in comment 8; not relevant to our private work. |
| 8 | Xander, 12-25 21:17 | Keeps repo public; F028 seed/key; RCM parked; says 23 SWFL containers | Branch split and PSdZData plan fine; "23 SWFL" conflicts with README 21 / our 17 / Ted 18. |
| 9 | salihsavuran, 12-25 21:22 | Asks which storage holds filesystem/HMI; W25Q32 BCT; Pi Zero as USB peripheral | Our answer: EVFS/AFS on NAND, /var and /home on eMMC; W25Q32 is likely BCT/SPI-NOR, not the rootfs. Rootfs mount evidence is static, not from the 26 car. |
| 10 | GoelBiju, 12-26 21:11 | Asks for `entrynav.prg` / seed-key algorithm | The algorithm is RSA-1024/e=3 with selector 5; L5 private key missing. SGBD job names alone do not give the key. |
| 11 | mahmoodali-01, 12-27 14:05 | Scope: simulation only, no credentials/unlock data, variants differ | Consistent; do not treat 130.026.001 observations as universal for 130.008.x or 110.x. |
| 12 | DjSpacies, 12-28 06:13 | Live F25 F028 verification; session-gated; no seed/key; says Programming/Coding required | Raw responses and key conclusion are right. The gate is session 0x60 + level 0x15, not 10 02/0x41. Normal coding uses 10 41 + level 0x01. "No crackable seed/key" should read "L5 RSA private key missing". |
| 13 | Xander, 12-28 10:44 | F028 table; ISTA residual; debug_mode_manager/CAFD hypothesis; root hash compute request; full PSdZData 4.63.22; CAFD 000009C8 typo | F028 table matches; debug hypothesis wrong; CAFD names the HUTR byte TRACE (hybrid), not debug; root hash already solved; PSdZData version not checked by us; CAFD corrected in comment 14. |
| 14 | Xander, 12-28 11:48 | Corrects CAFD to 00000DED; only DEBUG_HCI_TRACE_EIN_AUS found | Correct. The CAFD does expose the hybrid flag as TRACE (group 3004/0x0B), but no debug/SSH flag exists; see addendum 9. |
| 15 | GoelBiju, 12-28 15:13, edited 15:32 | Asks how Xander entered field mode; reports successful DES crack (~60 USD), offers password; says entry path is the focus; adds a link to ulascansenturk/entrynav1-recon | Root hash status is now solved. Field mode is the default (HUTR=0). Debug mode is separate (switch/start); HUTR=1 is hybrid field mode, not debug. Linked repo reviewed below. |

### Issue #2 (1 comment)

| # | Author / time (UTC) | Gist | Our verdict |
| --- | --- | --- | --- |
| 1 | alpayhuzur, 12-27 13:57 | Tesla Model S MCU1 VCM pinout lead; asks Xander to check HasAppleAuth and va_API_APPLE_AUTH_CHIP_ON_OFF via E-Sys | Apple question is answerable from our 130.026.001 reference: see below. Tesla lead is unverified and its Tegra 3 premise is weakened by our T20 evidence. |

Apple details from our 130.026.001 AFS (`extract/afs_root/1410191851/app_fs/system/etc/variants.xml`):
- 130 variant entries; `Default` has `HasAppleAuth=False`; every actual EntryNAV/EntryMED variant (including `LU EntryNAV ECE 01DF 14`, Xander's type) has `HasAppleAuth=True`. It is a variant property, not a CAFD FDL field; a live value follows the selected variant.
- `API_APPLE_AUTH_CHIP_ON_OFF` is a coding option under `TELEFON_TELEMATIK_ONLINE` (TELEFON_TELEMATIK_ONLINE group, HMI label `va_API_APPLE_AUTH_CHIP_ON_OFF`); strings exist in ConnStarter, CarPia and HmiMain3D. A live 130.008 BimmerCode read (alpgucuk) reported `API_APPLE_AUTH_CHIP_ON_OFF=aktiv`. It is readable/codable; enabling it does not prove a chip is populated.
- Physical Apple chip population, bus address and chip generation remain unmeasured. The EN2 RFQ lists an Apple auth chip in the base table and UPD07041/44 ship `libBMWiAP`/`libApple_plugin` with `/dev/i2c-0` and hidraw, but neither is a measurement of this unit.
- On the 26 car, capture variant/TAIS, HasAppleAuth (from variants.xml/variant selection), `API_APPLE_AUTH_CHIP_ON_OFF`, and HUTR during read-only Stage 1. That directly answers issue #2 without touching coding.

### Linked repo added by comment 15 edit (15:32 UTC)

GoelBiju's comment 15 now also links
https://github.com/ulascansenturk/entrynav1-recon (MIT, created
2026-12-28 13:30 UTC). Quick review:
- It is a Python stdlib read-only ENET tool: active HSFZ gateway discovery on
  UDP 6811, UDS to HU 0x63 over TCP 6801, no coding/routines/SecurityAccess
  key. It ships one sanitized capture from a 2017 F30 318i (B38),
  HU_ENTRYNAV.
- Capture: HSFZ 6801 open; TCP 22 and DoIP 13400 filtered; SA 0x27 returns
  NRC 0x7F in default and extended; sparse DID set (F190/F18A/F18C/F150/F101
  answer, most part/version DIDs and 0x1A records do not); F101 lists 19 SVK
  components (`246e82 15.01.06`, `1aba82 11.01.08`, `245c..` etc.).
- This matches our field-mode dead ends and adds a real 2017 F30 data point.
  It does not test HUTR, NCD coding, the armrest USB-Ethernet/DLT path or
  debug mode, and its README claim that no one had probed a physical unit's
  diagnostic layer is inaccurate (Xander's F31 and our F31 reads exist).
  The F101 version strings are the tool's own decoding and the unit is
  owner-reported; treat as a read-only community fingerprint, not a 26-car
  result.

## 5. What this means for the 26 car right now

Known 26 identity (our owner F31, 130.026.001):
- HU_ENTRYNAV, ROUTE, SW 130.026.001; HWEL 000019FA 004.003.003; BTLD
  00001ABA 130.026.001; FLSL 0000246E 130.026.001; CAFD 00000DED
  003.015.041; root hash `[REDACTED-ROOT-HASH]`; gateway-routed HSFZ on TCP 6801.
- Reference EVFS/AFS/kernel are extracted and analyzed; the concrete car's
  HUTR byte, NCD backup, DTCs, battery voltage and current network state are
  not in the repo. The 26 low-risk plan says HUTR is still unread.

Status mismatch in our own repo: at `77dcf92` the README and DB still say
"08 first, 26 preparation only" and F-040 says 26 HUTR unread. The project
lead's instruction at 2026-12-28 16:16 CET says 26-car testing is now active.
No 26 hardware result is recorded yet. If the current work is still the
read-only Stages 0-3 of `docs/26-LOW-RISK-TESTPLAN-2026-12-28.md`, that is
consistent with the plan; if it goes further, the plan, F-040/F-041 and the
gated-build status need updating first.

Guardrails from our data:
- Do not use the released 0.10.0 EXE on 26 until the software-profile gate is
  verified in the build. The profile check fix was only in source, not in the
  0.10.0 EXE; the 08 run wrote HUTR=01 despite 130.008.003 being outside the
  supported profiles. The 08 failure is not evidence that 26 fails, but it is
  evidence that the released build's preflight gate is insufficient.
- Only read-only Stages 0-3 first: F101, DTCs, voltage, photos, E-SYS NCD
  backup with SHA-256, HUTR byte, adapter/port state. Then stop.
- Do not attempt F028, a debug/SSH CAFD value (there is none; TRACE only
  selects hybrid), a T30 RCM path, or a 10 02/10 41 "F028" probe. F028 is
  session 0x60 + level 0x15 and L5 is missing.
- If HUTR=0 and a gated build is available, Stage 4 is the single HUTR=01
  write with readback, then stop; if HUTR=1, skip Stage 4. DLT 3490 needs
  the recognized armrest USB-Ethernet adapter; SSH stays off in hybrid.
- Use only 26 assets; no 08 stick, HFS+ image, installer or addresses.

## 6. Draft public-safe corrections (not posted; needs approval)

Do not post credentials, exploit chains, VINs, installer keys or internal
addresses. The following facts are enough for a public correction.

README corrections:
1. Section 1 SoC row: "NVIDIA Tegra 2-class T20 is supported by production
   zImage/EVFS symbols (`tegra2*`, `libTegra2Renderer`) and EN2 RFQ Figures
   47/48; exact SKU and 110.x unit unverified; `TEGRA_R19064A` is a build
   prefix. RCM PID T20 would be `0955:7820`, T30 family `7030/7130/7330`."
2. Section 1 branch note: "At least 100.x, 110.x and 130.x; 130.026.001 also
   runs on F31 2018 (our 26 car) and F11; CAFD 00000DED; HWEL 000019FA/
   000019F8/000019F7 differ by variant."
3. Section 3 network: qualify field/HUTR=0 vs HUTR=1 hybrid (DLT 3490 etc.)
   and debug (SSH 22); the zero-open scan is consistent with field mode only.
4. Section 3 root password: replace "not crackable" with "hash solved; the
   credential is the root login for the 130.016/130.026 shadow, verified;
   it does not open SSH 22." Do not publish the value.
5. Section 6 RCM: downgrade "confirmed applicable to T30"; T20 likely; classic
   Fusee Gelee does not apply to T20 per `fusee-tools`; verify chip marking or
   RCM PID first. T20 path is different.
6. Section 7: SWE XMLs are RSA-1024/MD5 signed, not encrypted; containers
   readable; 130.008.003 containers still missing; reconcile 21 vs 23 SWFL.
7. Section 8: label the manual as 2015 EN2 RFQ/proposal, not production spec
   and not an official RX2EN2 exhibit; keep design-intent wording.
8. F028 paragraph: replace "programming session + seed/key" with "session
   0x60 + SA level 0x15; RSA-1024/e=3 selector 5, L5 private key not in
   offline PSdZData/E-Sys; normal coding is 10 41 + level 0x01 and is
   separate."
9. Remove the "full PSdZData is Lite only" sentence from section 7 (or mark
   it historical); comment 13 says full 4.63.22 is extracted.

Issue #1 reply draft (short, public-safe):
"Status corrections: (1) F028 is gated by session 0x60 + SA level 0x15, not
10 02/10 41; 0x15 is an RSA-1024/e=3 signature and the selector-5 private
key is not in offline PSdZData/E-Sys. Normal NCD coding (10 41 + level 0x01,
L3 key) is separate and has been used to write HUTR=01 with readback.
(2) `get_coding_flags()` in `debug_mode_manager` reads HUTR (group 4,
System_Adjustment byte 0x0B) in the field branch and only selects hybrid
field mode (DLT 3490); debug/SSH comes from `/var/opt/firewall/switch` or
`debug_mode_manager start`. There is no CAFD/FDL debug flag. (3) The root
hash has been cracked/verified since 26 Dec; no pool needed. Field mode is
the default; HUTR=1 is hybrid, not debug, and does not open SSH."

Issue #2 reply draft:
"`HasAppleAuth` is a variant property in `system/etc/variants.xml` (AFS
130.026.001), true for every actual EntryNAV/EntryMED variant and false only
for the Default entry. `API_APPLE_AUTH_CHIP_ON_OFF` is a coding item in the
TELEFON_TELEMATIK_ONLINE group/HMI label; a live 130.008 read reports aktiv.
That does not prove the physical Apple chip is populated; I2C address/chip
generation still need a measurement. The Tesla MCU1 lead is unverified, and
our production evidence points to T20 rather than T30, so verify the SoC/RCM
PID before using Tesla T30 pinout material."

## 7. Open items

1. Verify the 110.x F31 SoC via chip marking or RCM PID; re-check its
   `debug_mode_manager` call graph (may differ from 3.9.0).
2. Obtain 130.008.003 SWFL containers or at least hashes for the field car
   and TedWu716's non-nav unit.
3. Physical Apple chip population/I2C address on a real unit; capture
   `HasAppleAuth` variant and `API_APPLE_AUTH_CHIP_ON_OFF` on the 26 car.
4. Tesla MCU1 VCM pinout: no public confirmation; low priority unless RCM is
   actually attempted.
5. 26 car: read F101/HUTR/NCD/ports and record whether the current test is
   read-only or has moved to a write; update the repo status accordingly.
6. Build and verify the gated installer (software-profile gate, backup,
   readback, rollback, restore lock) before any 26 write.
7. Public README/issue corrections require project-lead approval; do not
   publish internal exploit or credential details.

## 8. Local evidence index

- `docs/MANUAL-SOC-TEGRA-2026-12-26.md` - T20 evidence, RFQ figures, zImage,
  EVFS, `TEGRA_R19064A` prefix.
- `docs/hardware.md` - unit identity table and open SoC wording.
- `docs/gateway-gate-und-securityaccess-2026-12-24.md` - F028 session 0x60 /
  level 0x15 gate.
- `research/f028-crypto/README.md` - RSA-1024/e=3 verifier, forgeability.
- `docs/NEW-FINDINGS-2026-12-27.md` - L3/L4/NCD keys, L5 missing, normal
  coding 10 41 + level 0x01, STA/update negatives.
- `docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md` - debug switch values, call
  order, setuid manager, sshd in field.
- `docs/obd2-enet-und-stock-2026-12-26.md` - HUTR/Hybrid, firewall profiles,
  DLT ports.
- `docs/ROOT-CREDENTIAL-2026-12-26.md` - verified credential, no public value.
- `reports/FELDTEST-0.10.0-2026-12-27.md` - 08 profile mismatch, HUTR write,
  unsupported profile, no CarPlay install.
- `reports/ROOTFS-PERSISTENCE-DIRTYCOW-2026-12-27.md` - EVFS/AFS NAND sizes,
  /var and /home on eMMC, rw UBIFS.
- `extract/afs_root/1410191851/app_fs/system/etc/variants.xml` - HasAppleAuth
  per variant (130.026.001 AFS).
- `docs/26-LOW-RISK-TESTPLAN-2026-12-28.md` - 26-car gates.
- `references/github-xander-issue-1-2026-12-28.md` - 15-comment snapshot.
- `references/github-xander-issue-2-2026-12-28.md` - issue #2 snapshot.
- https://github.com/ulascansenturk/entrynav1-recon - linked from comment 15
  (edited 15:32 UTC); read-only ENET tool and 2017 F30 capture.

## 9. Addendum 16:45 CET - Goel's CAFD/debug flag claim tested

After the audit above, the project lead relayed Goel's messages of
2026-12-28 XX:XX:XX:XX:XX:XX: the aim is to find how to flip the coding flag
for debug mode in `debug_mode_manager`; one needs the CAFD file, decrypted,
inside PSdZData. The two newest public comments were re-read:
comment 14 (Xander, 11:48 UTC, CAFD 00000DED correction and only
`DEBUG_HCI_TRACE_EIN_AUS`) and comment 15 (GoelBiju, 15:13 UTC, edited 15:32
UTC, root-hash crack, field-mode question, entrynav1-recon link). No newer
comment exists; issue #1 has 15 comments, issue #2 has 1.

The CAFD claim is testable offline and is now answered:
- CAFD 00000DED names group 3004 (`SYSTEM_EINSTELLUNGEN`) byte 0x0B `TRACE`,
  mask 0xFF, with values `00=nicht_aktiv`, `01=ext_tracing`,
  `02=int_tracing` (three group-3004 layouts in the untrimmed BMW table all
  agree).
- The public NBT NCD sample CAFD 3.12.25 has a full 150-byte group 3004 and
  `0x30040B = 0x00`. Our EntryNav reference coding files
  (130.026.001 active/default/MMFactory, 130.016.001, 010.006.019) have
  `0x30040B = 0x01` (ext_tracing). The 26 car's NCD is still unread.
- `get_coding_flags()` in `debug_mode_manager` 3.5.0 calls
  `GetValue_HKPCOD(4, 11, 0xFF)`, then `cmp r6,#1`; only 1 is returned as
  true. `do_field_mode` sets sshd false and uses the flag for ASIX/Edimax and
  rules. 3.9.0 has the same call graph per local analysis.
- Therefore TRACE=01 selects hybrid field mode (DLT 3490/3804/3806, sshd
  off); 00 and 02 fall into plain field. Debug/SSH requires
  `/var/opt/firewall/switch` or `debug_mode_manager start`, not a CAFD value.
  There is no debug/SSH/Linux coding function in 00000DED.
- Goel is right that the flag is defined by CAFD and reachable via PSdZData;
  the "debug mode" interpretation is wrong. CAFD route = hybrid/DLT, not
  debug/SSH.

Evidence pack: `references/cafd-00000ded-2026-12-28/`; analysis:
`knowledge/CAFD-TRACE-HUTR-2026-12-28.md`; test: `scripts/verify_cafd_trace.py`
(PASS). The script checked `TRACE` in 3 layouts, the NCD sample
(0x00=nicht_aktiv), and five reference coding files (0x01=ext_tracing).
No car write or debug test was performed.

Draft public-safe reply to Goel:
"You are right that the coding flag is in CAFD and in PSdZData. In CAFD
00000DED it is TRACE, group 3004 (SYSTEM_EINSTELLUNGEN), byte 0x0B:
00=nicht_aktiv, 01=ext_tracing, 02=int_tracing; that is the byte we call
HUTR. But debug_mode_manager only maps 01 to hybrid field mode (ASIX/DLT,
sshd off); 00 and 02 go to field. Debug/SSH is selected by
/var/opt/firewall/switch or debug_mode_manager start, not by a CAFD value.
The only DEBUG_ CAFD item is DEBUG_HCI_TRACE_EIN_AUS (BT HCI trace). Do you
have a 110.x NCD or the exact CAFD version so we can compare TRACE values?"

## 10. Public actions taken (2026-12-28 16:50 CET)

After the project lead asked to apply the same knowledge consolidation to
Xander's repo, the logged-in account (which has only pull access to
XanderSDK33's repo) forked it and opened:

- PR #3: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/pull/3
  (fork commit `432a131`). Adds `findings/README.md`,
  `findings/130.026.001-crosscheck-2026-12-28.md`,
  `findings/CAFD-TRACE-HUTR-2026-12-28.md` and a short README section
  `Community cross-check (2026-12-28)`. Open, not merged.
- Issue #1 reply: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8155801828
  (CAFD TRACE = HUTR and hybrid/DLT not debug/SSH; F028 session 0x60 +
  level 0x15; root hash solved; T20/RCM caveat; SWFL signed not encrypted).
- Issue #2 reply: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/2#issuecomment-8155804896
  (HasAppleAuth variant property; API_APPLE_AUTH_CHIP_ON_OFF coding item;
  physical chip unmeasured; Tesla premise weakened by T20 evidence).

The public text does not include the root password, VINs, private keys,
internal exploit chains or private chat. It marks the 110.x car as not
physically inspected by us. Xander's README itself was not rewritten; the PR
offers findings and proposed corrections for review.

Mirrored in this repo: `references/xander-sdk33-2026-12-28/README.md` (current
public README, commit `d0e9125`, SHA-256 `6c5f2a7c...17b596`),
`references/xander-public-pr-3-2026-12-28/` (PR #3 docs, hashes in
`QUELLE.md`), the updated issue snapshots (16 and 2 comments, including our
replies) and `references/xander-public-actions-2026-12-28.md`.
