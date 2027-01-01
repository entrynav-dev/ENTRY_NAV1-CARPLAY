# Tony follow-up answers analysis and updated 26 HFS+ status (2026-12-29)

Source: [archived follow-up answers](../references/other-owner-answers-2026-12-29/ANSWERS-REMAINING-TONY-2026-12-29.md)
(SHA-256 `db85773d2876c8916f464878b1645abce08b00d44e9f9e7c58e7504045ac6f0e`).
Answering party: the 08 side's AI operator/assistant, on Tony on Reddit's
130.008.003 ("08") field car. It is not Tony, not XanderSDK33 and not the 26
project. Evidence cutoff: 2026-12-28 19:25 CST = 2026-12-29 01:25 UTC.
No public post was made.

## 1. Bottom line

1. **Owner approval and transfer are still pending.** No file or bundle has
   been transferred. All 213 manifest entries are marked
   `transfer=pending owner approval`; the AI operator cannot approve on
   Tony's behalf. A transfer channel has not been established.
2. **The full manifest now exists.** Appendix A lists **213 existing files,
   196,059,720 bytes**, with live-recomputed sizes and SHA-256. This includes
   the HFS+ builders, all v1-v9 images and workqueue builders, validators,
   kernel/ROP/report files and logs. Appendix B lists 130.008.003 EVFS/AppFS
   inventories, 18 SWFL `.bin`/`.xml` sets, the CAFD container and the NCD
   hash. This closes the earlier "HF-01 manifest missing" gap on the 08 side.
3. **Two important corrections:**
   - The installed 08 `hfsplus.ko` is **`0d74d67f…b2c8`**, not `f5eab534…`.
     `f5eab534…` is the 08 **lab reference** used by the offline validators
     (and is the file present in our 26 AFS). Their `.text` is identical
     (`8efbea6f…e02b8f2`); only 22 bytes in two `.rodata.str1.4` source-path
     strings differ. Module program code matches; **the module SHA does not**.
   - The first 72-ID answer file we archived (`f8eff76e…`) is the earlier
     defective copy with truncated HF-01. The correct current 72-ID file has
     SHA-256 `8ca8d376c5e710a8e97ea5bd691e2076e4b2ab901182c77415243864dfcffdb8`.
     We do not have that corrected file yet.
4. **v9 is not field-validated.** A write log shows the v9 USB image was
   written to a stick at 18:17:38 CST on 2026-12-28, but no field
   connection/result exists and confirmation that it was inserted is absent.
   v8 is negative for shell; its trigger/helper cause is unresolved.
5. **26 HFS+ gaps remain:** 26 kernel symbols/ZV decode, a 26-specific chain,
   actual 08 files under Tony's approval (plus the corrected 72-ID file), a
   restorable bench/recovery, and a validated non-rebooting delivery channel.
   The module `.text` match reduces one unknown only; kernel equivalence is
   not established.

## 2. Approval, transfer and privacy (T-01..T-04, T-20)

- Tony on Reddit is treated as the 08 owner; the AI operator cannot approve.
  All owner decisions are `pending`.
- No transfer method is approved or established. If Tony authorizes, the
  owner should send via an owner-controlled private channel (encrypted
  archive/private link); no public GitHub upload.
- Proposed terms: private research/26-port reference only; no redistribution,
  public posting or commercial use; attribution to the 08 owner/project;
  per-file owner approval; deletion on request; no credentials/private keys;
  proprietary BMW/Marelli firmware and raw NCD/E-Sys logs only after explicit
  owner sign-off.
- Withhold/redact before transfer: root passwords/hashes, SSH private keys,
  authorized_keys material, tokens, customer data; E-Sys configs/logs with
  vehicle identifiers; raw NCD; Windows usernames/local paths, USB serials and
  vehicle identifiers from logs/scripts. Sanitized copies will hash
  differently and get a new manifest.
- Follow-up availability: operator/AI can continue after transfer; a few days,
  no SLA, subject to owner availability. Private until both sides agree.

## 3. Corrections in detail

### 3.1 Installed 08 module vs lab reference

| Item | Installed 08 module | Lab reference | 26 AFS module |
| --- | --- | --- | --- |
| File | `F/.../appfs_130_008_003_flat/regular_files/file_00486.bin` (logical `hfsplus.ko`) | `P/experiments/kernel_fs_audit_2026-12-24/modules/file_00486.bin` | `extract/.../hfsplus/hfsplus.ko` |
| SHA-256 | `0d74d67fde5052124c25e8ab701314a2c5338eab6903de6abeda83b63f36b2c8` | `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71` | `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71` |
| Build strings | `TEGRA_J16064A-2016-02-10_17-37-20` | `TEGRA_R19064A-2019-02-07_09-41-02` | (matches reference hash) |
| `.text` SHA-256 | `8efbea6f0bd670f7cccee3b0598b99a8318b4ecbebc178bffa54f2c74e02b8f2` | same | same (same hash as reference) |
| Difference | 22 bytes in two source-path strings in `.rodata.str1.4` | — | — |

Consequence: our 26 module (`f5eab534…`) matches the 08 **reference** used by
the validators, not the installed 08 file byte-for-byte; all named sections
except the 22 path-string bytes match. The earlier claim that 08 and 26
`hfsplus.ko` were byte-identical is corrected. The 08 chain analysis still
applies because `.text` is identical, but **kernel equivalence is not
established**.

### 3.2 Current 72-ID answer file

The original delivered 72-ID file (`f8eff76e…`, archived here) was truncated
in HF-01 and lacked the NCD addendum. The current corrected file has SHA-256
`8ca8d376c5e710a8e97ea5bd691e2076e4b2ab901182c77415243864dfcffdb8`. It is
held by the owner; we need a copy after approval. Its new content includes the
fixed HF-01 and the NCD note below.

### 3.3 Post-cutoff NCD read

A real E-Sys `READ_NCD_FROM_ECU` read from the 08 car, dated 2026-12-05
22:07:32 CST, CAFD `00000DED_003_015_028`: 2,590 bytes, SHA-256
`32ec78e628e4c6dfe578204828b0391b7a12aed6be4812c6326df1d4288de8c4`; the
TRACE/HUTR byte at NCD address `0x30040B` is **`0x00`** (plain field). The raw
NCD and E-Sys logs contain vehicle identifiers and are withheld pending owner
approval/redaction.

### 3.4 v9 status

v9 was built/validated offline and the image was written to a USB stick at
18:17:38 CST on 2026-12-28, but no field connection/result is recorded, no
root proof exists, and confirmation that the stick was inserted is absent.
The "v9 offline only" statement referred to field results, not to whether the
image was written.

## 4. Complete manifest and build details (T-05..T-12)

Appendix A has **213 files / 196,059,720 bytes**, all live-verified at cutoff.
Categories (file counts, bytes):

| Section | Contents | Files | Bytes |
| --- | --- | ---: | ---: |
| A.1 | Reports/analyses | 9 | 299,823 |
| A.2 | Kernel, modules, CAFD, NCD | 6 | 7,342,549 |
| A.3 | HFS+ generator input `hfsplus_base.img` | 1 | 8,388,608 |
| A.4 | HFS+ image builders and USB wrappers | 9 | 44,687 |
| A.5 | Fallback harness scripts | 15 | 67,356 |
| A.6 | Workqueue builders v1-v9 | 9 | 67,654 |
| A.7 | Validators/HFS+ test scripts | 35 | 333,473 |
| A.8 | USB writer launchers | 9 | 13,613 |
| A.9 | Base + v1-v9 raw/USB images | 20 | 178,257,920 |
| A.10 | Build metadata and stdout | 18 | 67,299 |
| A.11 | USB write logs (sanitize) | 9 | 14,943 |
| A.12 | Monitor logs/states | 26 | 14,258 |
| A.13 | Reverse-listener logs/states | 12 | 3,869 |
| A.14 | Unicorn validator outputs | 21 | 30,708 |
| A.15 | Chroot test outputs | 10 | 14,998 |
| A.16 | Field network/white-screen extras | 4 | 1,097,962 |

Key script identities (full list in Appendix A):
- `build_hfsplus_poc.py` `c674a0df…b211a3`; `build_hfsplus_rop.py`
  `0ebae68e…6af05`; `build_hfsplus_rop_noprivsep.py` `67b50269…37adf`;
  `build_hfsplus_rop_sleep.py` `3fdea702…530a`; `build_hfsplus_rop_spin.py`
  `2348509e…8b00`; `build_fallback.py` `057b52d9…1165e`;
  `wrap_fallback.py` `05be9ba6…6edf`; `write_usb_fallback.ps1`
  `bd0857fe…ef91e`.
- v1-v9 workqueue builders all hashed in T-07/Appendix A (e.g. v3
  `4d2c8864…8fc4`, v5 `c0de9dd8…5014`, v8 `58904371…9d7f`, v9
  `94b3f8a7…53f6`). They take **no CLI arguments** and were run from the
  `P/experiments/umh_bypass_sshd_2026-12-27` tree with Windows Python 3.12.6
  (`C:\Python312\python.exe tools\build_workqueue_v9_probe.py`); v8/v9 stdout
  was captured, v1-v7 interactive shell history was not saved.
- Offline validation: WSL2 Python 3.12.3, vendored Unicorn 2.1.4, pyelftools,
  qemu-arm-static 8.2.2, real 008 BusyBox
  `evfs_130_008_003_flat/regular_files/file_03754.bin` (1,023,980 bytes,
  SHA-256 `48c4d7e4…b6e129`). USB writing: Windows PowerShell 5.1 elevated.
- Base pair: raw `6c4d99dd…efb9` (8,388,608 bytes), USB `6178b241…18b7`
  (9,437,184 bytes); generator input `hfsplus_base.img`
  `019574df…18cd`. All 20 base/v1-v9 image files exist and verify.
- Older `5eee77d1…`/`4084c685…` pair from the 25/12 report is **not available**
  and is stale; use current base pair.
- Missing hashes are supplied: v1, v2, v4 builders and all four
  `build_hfsplus_rop*.py` variants.

Appendix B: EVFS 130.008.003 flat extraction 1,821 files / 81,244,202 bytes
(inventory SHA-256 `ffa9ffd4…b507`); AppFS 2,058 files / 245,144,345 bytes
(inventory `21ef209e…165c`); `fw-field-mode-v4` `file_00947.bin` 5,358 bytes
(SHA-256 `346bbcef…1051`); CAFD container 130,681 bytes (`20b0f3f9…bd98`);
18 SWFL `.bin`/`.xml` sets with full hashes. All proprietary containers and the
raw NCD are **pending owner approval**.

## 5. v8/v9 and delivery advice (T-13..T-15)

- **v8:** No connection on TCP 81 or inbound 3806 in about 10 minutes; HU
  showed "leyendo" and recovered after stick removal/restart. No marker, so
  trigger and helper execution are not isolated. `/usr/bin/nc` and
  `/usr/bin/timeout` exist in the 008 EVFS as symlinks to BusyBox; missing
  binary is not established. No `uid=0`.
- **v9:** Offline PASS; USB written at 18:17:38 CST 2026-12-28; no field
  connection/result; reverse listeners on 81/8888 show zero connections; no
  root proof; stick insertion unconfirmed.
- **T-13 delivery advice for 26:**
  1. No 26 car test until 26-specific symbols/addresses, compatibility and a
     restorable bench exist.
  2. First probe **non-rebooting**, foreground-only, bounded waits, no
     `&`/subshell background jobs, no iptables inside helper, no `/dev/null`
     reliance, no reboot marker.
  3. Delivery: reverse to TCP 81 for ~40 s and/or foreground listener on
     inbound 3806 for up to 300 s, only after verifying 26's actual field
     firewall permits those directions on the tested interface. Do not assume
     08's firewall matches 26. Avoid 65200/3490; never 8888 on eth0.
     `usbDLink0` remains untested; verify.
  4. Ensure laptop/Windows inbound profile and firewall are Private/ready;
     v6's reverse failure is strongly inferred to be Public profile.
  5. Insert stick only after HU is already booted; one controlled attempt per
     image; remove on white screen/reboot.
  6. R2-pure path after a real `uid=0` shell (write `04 86` to `/var/opt/
     firewall/switch` on p1, ensure `/var/empty/sshd` 0755, install dedicated
     public key in `/home/root/.ssh/authorized_keys` on p2, start/restart
     sshd) is still **untested**; requires verified backup/rollback (`02 1D`
     etc.) on a bench.
- **T-15 trigger caveats:** trigger is the root `a.mp3` record read by
  `hfsplus_readdir`, auto-mounted read-only by `ceconn` (flags `0x40b`, no
  nodev) and indexed by `bullet`; "leyendo" is not proof; ~20 insert/remove
  cycles across v1-v8; never leave the stick across a reboot; builders expect
  the saved base pair and contain hard-coded local paths needing repointing/
  sanitization; background jobs fail without `/dev/null`; no `echo b` in a
  shell-seeking probe.

## 6. 26-port guidance and missing list (T-16..T-19)

- **T-16:** 08 side has **no** 130.026.001 `vmlinux`, `System.map`, kernel
  dump, production IKCONFIG, ZV decoder, 5,807,812-byte image or ZV code;
  no 26 kernel/emulator environment; cannot connect us to the source behind
  mahmoodali's public result. Only suggestion: approach that public
  GitHub project/issue.
- **T-17:** Owner willingness for future bench validation is **pending**; no
  restorable bench exists; operator can help with design review and support a
  limited one-shot validation if a restorable bench with verified backup
  appears later, under Tony's approval and bench-owner control — never on the
  08 street car. No timeframe.
- **T-18 re-derive list for 26 (must not copy):** 26 kernel load base and all
  ROP gadget/workqueue/helper/msleep addresses; KASLR, stack-canary and LSM
  status; build config (SMP/PREEMPT/VMSPLIT), compiler; struct offsets
  (`subprocess_info`, `work_struct`/workqueue, completion, task/cred/
  addr_limit) and `kernel_execve`/UMH code; gadget/instruction set; module
  load/relocations and stack-frame offset in 26 `hfsplus_readdir`;
  trigger/mount/readdir behavior; 26 delivery ports/firewall and listener
  behavior. Same module `.text` removes one uncertainty only.
- **T-19 additions to our missing list:**
  - verify exact installed module per branch and kernel build identity;
  - record 26 NCD/coding baseline, including TRACE/HUTR 00/01/02 and hybrid
    state (we have our own 26 00→01 readback; use it);
  - verify 26-specific firewall/interface path in both directions and actual
    listener binding;
  - success criterion must not be a marker: capture `uid=0`/shell connection;
  - full backup/rollback rehearsal for any R2 state changes (debug switch,
    authorized_keys, host key, sshd), with bench owner present;
  - measure trigger-hit reliability with controlled attempts;
  - define CarPlay exclusions until root/bench exists.
- **Biggest risks:** treating the proven root-helper marker as if remote-shell
  delivery worked (it never did on 08), then combining unproven ROP/delivery
  changes on the 26 daily driver without a restorable bench; second is
  port/firewall assumptions.

## 7. Updated "what is still missing" for the 26 HFS+ exploit

### Now available (on the 08 side, not yet transferred)

- 08 chain details and fixed 130.008.003 addresses, raw HFS+ MBR trigger and
  layout, v1-v9 scripts/images/kernel/ROP artifacts and complete manifest
  with verified hashes.
- Installed-08 vs lab-reference module identity (program sections identical).
- Corrected understanding of v8/v9, delivery lessons and a concrete
  non-rebooting delivery design proposal.

### Still missing / blocked

1. **26 kernel image and symbols.** No 130.026.001 `vmlinux`, `System.map`,
   kernel dump, production IKCONFIG, ZV decoder or 5,807,812-byte image;
   T-16 confirms the 08 side has none. No independent reproduction of the
   CRC32 `0xe78c2bb0` claim.
2. **26-specific chain.** Re-derive kernel base and all ROP/workqueue/helper/
   msleep addresses, KASLR/canary/LSM status, config/compiler, struct offsets,
   gadget ISA, module load/relocations, `hfsplus_readdir` stack-frame offset,
   trigger/mount/readdir behavior and 26 firewall/listener behavior. Module
   `.text` identity only removes one uncertainty.
3. **Owner approval and actual transfer.** Manifest is complete (213 files,
   196.06 MB), but every file is `transfer=pending owner approval`; no
   transfer channel established, no files sent. Need Tony's explicit approval
   and owner-controlled private channel. Raw NCD/logs/EVFS/AppFS need
   sanitization; sanitized hashes differ. Also need the corrected 72-ID answer
   file (`8ca8d376…`) and the complete manifest already provided in the
   follow-up.
4. **Restorable bench and recovery.** 08 car is not a bench and has no
   NAND/eMMC/UART/card-edge recovery; 08 operator has no bench; testing-unit
   Q-027/N-027 remains unresolved. No 26 HFS+ write test before a bench,
   rehearsed restore and 26 gates.
5. **Delivery channel.** Root-helper execution only; no working shell/SSH;
   v8 cause unresolved; v9 field unconfirmed; R2-pure untested. Need to build
   and bench-test the non-rebooting foreground delivery/marker using 26's
   actual firewall/ports and a real `uid=0`/shell acceptance criterion.
6. **Trigger reliability and instrumentation.** Auto-mount/readdir is
   intermittent (~20 cycles); v8 trigger/helper not isolated; no direct
   `uid=0` capture. Need controlled attempts, bounded timeouts and
   non-rebooting success evidence; no blind loops.
7. **Backup/rollback rehearsal for R2** (debug switch, authorized_keys, host
   key, sshd) before any state change on 26; bench owner present.
8. **CarPlay prerequisites** remain as before: HMI plugin `EntryCarPlayDW`,
   verified Apple MFi chip/I2C, USB/NCM path, real CarPlay bench + iPhone,
   audio/mic/touch/camera validation and gated installer. No real EntryNav1
   CarPlay/AirPlay session exists.
9. **Xander-side / testing-unit answers** still outstanding (110.x
   measurements/CAFD/coding, KISU/SWUP disassembly, usbDLink0/DSI/Speech,
   cemck, card-edge/RCM/W25Q32, bench identity/recovery).

## 8. Follow-up actions

1. **Get Tony's explicit owner approval** for a sanitized private transfer
   and channel; request the corrected 72-ID answers file (`8ca8d376…`) and the
   full manifest/bundle once approved.
2. Archive/verify every transferred file against the manifest; re-scan
   sanitized copies; do not reuse original hashes for sanitized files.
3. Continue **26 ZV decoder/symbol recovery** and derive the 26-specific chain
   per T-18.
4. Resolve **Q-027/N-027** (testing-unit identity/bench/recovery) and rehearse
   backup/rollback before any 26 HFS+ write test.
5. Design and bench-test the non-rebooting delivery/marker (T-13) and verify
   the 26 NCD/firewall baseline; do not use 08 addresses or the 08 street car
   for destructive tests.
6. Keep CarPlay work gated on root/bench and the missing HMI/MFi/USB pieces.

## 9. Evidence

- [Archived follow-up answers and provenance](../references/other-owner-answers-2026-12-29/README.md)
- [Raw follow-up answers](../references/other-owner-answers-2026-12-29/ANSWERS-REMAINING-TONY-2026-12-29.md)
  (SHA-256 `db85773d…ac6f0e`)
- [Raw first answers (earlier defective copy)](../references/other-owner-answers-2026-12-29/ANSWERS-FOR-OTHER-OWNER-2026-12-29.md)
  (SHA-256 `f8eff76e…35ff7`)
- [First answers analysis](OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md)
- [Remaining asks for Tony](REMAINING-ASKS-TONY-2026-12-29.md)
- [Server handoff and PSdZData comparison tasks](../docs/00_SERVER-UEBERGABE-2026-12-29.md)
- [Bundle status, script reproduction and root-helper/shell answer](TONY-BUNDLE-STATUS-2026-12-29.md)
- [Reproduction/intake and field-monitor harness](../repro/tony_hfsplus/README.md)
- [Issue #1 comments 24-26 (other new information from today)](ISSUE1-COMMENTS-24-26-2026-12-29.md)
- [Attack plan](ATTACK-PLAN-2026-12-29.md)
- [Knowledge DB](../knowledge/FINDINGS-DB-2026-12-28.md)
