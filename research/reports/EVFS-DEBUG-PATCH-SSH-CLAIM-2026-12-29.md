# EVFS `debug_mode_manager` patch + UDS flash + SSH root claim (2026-12-29 23:20 CET)

> **Update 2026-12-30:** The flash/SSH part is now evidenced on a different
> 130.026.001 reference unit by the sanitized report
> [references/entrynav-ssh-evidence-2026-12-30/REPORT.md](../references/entrynav-ssh-evidence-2026-12-30/REPORT.md);
> the user's 26 car is still unflashed. See
> [docs/26-CAR-DOSSIER-2026-12-30.md](../docs/26-CAR-DOSSIER-2026-12-30.md).

Received: 2026-12-29 at about 23:21-23:22 CET as three screenshots of a
WhatsApp group video call in which a technical report was screen-shared.
Evidence:
[evfs-debug-patch-ssh-claim-2026-12-29](../references/evfs-debug-patch-ssh-claim-2026-12-29/README.md),
[transcript](../references/evfs-debug-patch-ssh-claim-2026-12-29/TRANSCRIPT.md),
[project-owner toolchain context](../references/evfs-debug-patch-ssh-claim-2026-12-29/USER-CONTEXT.md),
[GitHub repository check](../references/evfs-debug-patch-ssh-claim-2026-12-29/GITHUB-REPO-SEARCH-2026-12-29.md),
raw screenshots
[screenshot 23:20:58](../references/evfs-debug-patch-ssh-claim-2026-12-29/screenshot-2026-12-29-2320-58.webp)
(SHA-256 `2d14dfee...50524c`),
[screenshot 23:21:02](../references/evfs-debug-patch-ssh-claim-2026-12-29/screenshot-2026-12-29-2321-02.webp)
(SHA-256 `a63602fd...d5da`) and
[screenshot 23:22:01](../references/evfs-debug-patch-ssh-claim-2026-12-29/screenshot-2026-12-29-2322-01.webp)
(SHA-256 `3017eec0...e8f6b`).

No public post, contact or external action. Raw screenshots contain
participant names and a phone number in the call UI; the third is a full
desktop capture and additionally contains a non-technical notification.
These are not repeated in this report or the transcript. Use the
`visible-report-*.png` crops or `TRANSCRIPT.md` for technical text. At about
23:32 CET the project owner supplied second-hand operator context
(NBT Evo reverse-engineering GitHub project, E-Sys rejection, direct DeepSeek
connection, PSdZData); it is preserved separately and assessed in section 5.

## 1. Result in one paragraph

A community operator reports a **successful persistent root/SSH outcome via
a modified EVFS firmware image**: they patched EVFS `debug_mode_manager-3.9.0`
at `0xAC20` (old `f0 4f 2d e9 95 de 4d e2` -> new `00 00 a0 e3 1e ff 2f e1`,
`mov r0,#0; bx lr`), rebuilt the EVFS UBIFS node/CRC, UBI image and LZMA
SWFL, flashed it via a "captured EntryNav1 UDS flash sequence" (~1,238 s),
and after reboot reportedly had SSH 22 and DLT 3490 open and confirmed
`uid=0(root)` on `armv7l`, kernel `3.1.10-WR3.0.2ax_standard`
(`SSH-2.0-OpenSSH_5.2`). **The patch mechanics are locally confirmed on our
26 EVFS binary** (exact old bytes at the named function, new bytes force the
debug return, and the boot `automatic` path then enables sshd and the debug
firewall). **The flash/signing/boot/SSH part is still only a reported claim**
from a screen-shared text: no unit identity/branch, SWFL ID, image hashes,
commands, UDS sequence, SWE handling, terminal capture or recovery details
are shown. The report also mentions a transient reset with possible
sshd/kernel crash during the "legacy handshake" or bench sleep, after which
the HU rebooted and SSH returned. The owner's later toolchain context says
E-Sys rejected the attempt, after which the operator had his DeepSeek
assistant connect directly to the unit and used PSdZData; that is
second-hand and does not resolve how validation was satisfied (section 5).
This is a **high-impact lead**, not a verified route; no firmware change or
flash is to be tried on 26 or 08.

## 2. What the report says

Verbatim key lines (full text in the transcript):

- "The HU has rebooted and is back with a renewed IP 203.0.113.163, SSH 22
  and DLT 3490 open. ... I'll now pin the host key and try the actual root
  login again."
- "Root login is confirmed: `uid=0(root)` on `armv7l`, kernel
  `3.1.10-WR3.0.2ax_standard`. The HU also rebooted once after the patch and
  SSH came back, confirming the debug selection persisted. I'll replace the
  placeholder hash in the notes with the actual value."
- "Success  -  SSH is open on the ENET interface and root login works."
- "Patched EVFS `debug_mode_manager-3.9.0` at `0xAC20`: old: `f0 4f 2d e9 95
  de 4d e2`; new: `00 00 a0 e3 1e ff 2f e1`  -  `mov r0,#0; bx lr`."
- "This forces `check_debug_mode()` to return debug, so the boot `automatic`
  path enables sshd and installs the debug firewall."
- "Rebuilt the EVFS UBIFS node/CRC, UBI image, and LZMA SWFL; flashed it via
  the captured EntryNav1 UDS flash sequence."
- "The flash completed after ~1,238 seconds and the HU rebooted successfully."
- "`CheckMemory` returned `71 01 02 02 01` as expected because the stock SWE
  descriptor was preserved  -  it did not prevent boot."
- "Verified live:" followed by `SSH-2.0-OpenSSH_5.2` and
  `uid=0(root) gid=0(root) groups=0(root),1(sys),6(disk),10(wheel),2026(src)`.
  The next line is cut off by the call UI.
- Earlier in the same report: "The HU's IP is back to 0.0.0.0 with session
  still 81 82  -  it appears to have reset (possibly from an sshd crash/kernel
  issue during the legacy handshake or normal bench sleep). I'll wait for
  its boot cycle and see whether SSH returns."

There is no visible unit ID, VIN, HWEL, BTLD, CAFD or SWFL ID. The report
does not identify the branch as 110.x, 130.x or other. The IP
`203.0.113.163` is a link-local address and is not our 26 car's previously
observed `203.0.113.10`; it does not identify the unit. The third
screenshot (23:22:01) shows the same report from the kernel/persistence
paragraph through "Verified live:"; it makes the "HU also rebooted once
after the patch and SSH came back..." and "Success - SSH is open on the ENET
interface and root login works." lines visible but adds no new hardware or
log data. The code block below "Verified live:" is cut off there (the
`SSH-2.0-OpenSSH_5.2` and `uid=0(root)` lines come from the earlier
screenshots).

## 3. Local verification on our 26 EVFS binary

Binary:
`extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0`
(29,052 bytes, SHA-256
`85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`).
The 130.016.001 copy has the same code/addresses with a different SHA
(`b8a70cd1...be6f43`, four debuglink bytes differ per our earlier analysis).

1. **Patch site exists exactly.** `check_debug_mode` is at virtual address
   `0xAC20`; file offset `0x2C20` contains
   `f0 4f 2d e9 95 de 4d e2`  -  the exact "old" bytes in the report.
2. **The proposed "new" bytes are the claimed stub.**
   `00 00 a0 e3 1e ff 2f e1` at `0xAC20` disassembles in ARM mode to
   `mov r0, #0; bx lr` (the original prologue is
   `push {r4, r5, r6, r7, r8, sb, sl, fp, lr}; sub sp, sp, #0x950`).
3. **Return 0 means debug.** Our earlier static analysis and the binary's
   strings show: 0 = "debug" (`0xD97C`), 1 = "field" (`0xD984`),
   2 = "undefined" (`0xD98C`). `main` tests those values at `0xD098`.
   Normally `check_debug_mode` reads the two-byte `/var/opt/firewall/switch`;
   the stub bypasses that read and always returns debug.
4. **The boot `automatic` path matches the report.** At `0xD190` `main`
   calls `check_debug_mode`; when `r0 == 0` it branches to `0xD350`, logs
   "Field flag asserts debug mode" (string `0xE464`), and calls
   `check_and_set_sshd(true)` at `0xBE84` (`0xD3B8`-`0xD3C0`). It then jumps
   to `0xCE08`, which calls `check_and_set_kmodule_asix(true)` (`0xB764`),
   `check_and_set_kmodule_edimax(true)` (`0xB900`),
   `check_and_set_rules(true, 0)` (`0xC8D4`) and
   `check_and_write_debug_mode(true)` (`0xAF68`). `fw-debug-mode.service` is
   enabled at boot and runs `/bin/debug_mode_manager automatic`; SSH 22 and
   the debug firewall should therefore be activated on every boot of the
   patched image.
5. **Persistence is structurally plausible.** EVFS is the writable UBIFS root
   filesystem on NAND (our rootfs analysis); a modified `/bin/debug_mode_manager-3.9.0`
   persists, and the report's statement that SSH returned after a further
   reboot is consistent with it. FIS tracks this file, but our prior and
   Xander's 2026-12-29 findings describe FIS as detection (DTC) rather than
   rollback/enforcement; a modified file may still produce a DTC/FIS alert,
   which the report does not mention. Not verified live.
6. **The patch is not an F028/L5 operation.** It replaces an on-disk file, so
   the F028 USB-gateway session/security gate (session `0x60` + L5 SA
   `0x15`, F-025/F-070) is bypassed at the boot path if the modified image
   is accepted and booted. The password already verified for 130.026.001
   then supports root SSH login; no password cracking is involved.

## 4. What remains unverified - and why it matters

- **Flash and signature/validation acceptance.** The report says the EVFS
  UBIFS node/CRC, UBI image and LZMA SWFL were rebuilt, that a "captured
  EntryNav1 UDS flash sequence" was used, and that the "stock SWE descriptor
  was preserved" with `CheckMemory` returning `71 01 02 02 01`. It does not
  show which SWFL ID, how the modified image passed SWE/update validation,
  whether a key, signature bypass, programming session/seed/key or a
  maintenance/recovery path was used, or which tool sent the sequence. Our
  F-038 records SWE XMLs as RSA-1024/MD5 signed and not encrypted, and that
  signed packages are normally not freely modifiable; this report needs a
  concrete explanation for how a modified EVFS was accepted. The line
  "stock SWE descriptor was preserved" could mean different technical
  things; it is not proof of a signature bypass or of legitimate signing.
  This is the **central question** before any reproduction.
- **Flash details are absent.** "Captured EntryNav1 UDS flash sequence" could
  refer to a service sequence, an E-Sys/ISTA-like protocol, or a maintenance
  flasher path. The earlier reference notes a maintenance Flasher D-Bus with
  methods `CheckMemory`, `EraseMemory`, `RequestDownload`, `TransferData`,
  `RequestTransferExit`; whether the `71 01 02 02 01` response is the same
  `CheckMemory` or a UDS routine is unknown. The response could be a
  positive RoutineControl reply; interpretation is not confirmed.
- **Unit and branch are unknown.** The visible report gives only kernel
  `3.1.10-WR3.0.2ax_standard` and `debug_mode_manager-3.9.0`; these exist on
  130.026.001 and 130.016.001, and the same patch site likely spans family
  members, but 110.x and 130.008.003 were not verified. This may be Xander's
  110.x work, another operator's unit, or a bench unit; attribution is not
  established. Transferability to our 26 F31 is therefore not assumed.
- **Live proof is a text report.** The `Verified live` block is a pasted
  `SSH-2.0-OpenSSH_5.2` banner and one `uid=0(root)` line; no terminal
  screenshot, command transcript, host-key verification, `id`/uname command
  output beyond the quoted line, `dmesg`, or boot log is visible.
- **Stability is not established.** The report notes IP `0.0.0.0`, "session
  still 81 82", a possible sshd crash/kernel issue during the "legacy
  handshake" or normal bench sleep, then a reboot. A later boot regained
  SSH 22 and DLT 3490, and the report says the HU rebooted once after the
  patch. That is not a clean soak test and leaves a reliability/rollback
  question.
- **Risk is real.** The related private-chat lead (F-086, ~23:02 CET) says
  another SWFL-mod attempt "bricked his device"; the report itself mentions
  a reset/crash. Modifying and flashing EVFS on the 26 daily driver without a
  full NAND backup, restorable bench and rehearsed recovery is out of the
  question. Our 26 has no NAND/eMMC dump/backup (Q-027/W0).

## 5. Operator toolchain context supplied by the project owner (23:32 CET)

At about 23:32 CET, after the third screenshot, the project owner stated
(verbatim, including typos):

> so he did it with nbt evo reverse engineering github , but esys rejected so
> he told his deepseek to directly connect to his unit. the he used psdza data

"psdza data" is most likely **PSdZData**. This is second-hand operator
context, not an operator artifact, log or screenshot. It is recorded with
full wording and caveats in
[USER-CONTEXT.md](../references/evfs-debug-patch-ssh-claim-2026-12-29/USER-CONTEXT.md)
and in F-088/S78.

### 5.1 Normalized reading (not a quote, not verified)

1. **Basis:** the operator used an "NBT Evo reverse engineering" GitHub
   project. No repository URL, commit, branch, README, script or binary was
   named.
2. **E-Sys rejected:** an E-Sys attempt was rejected. No version, operation,
   error text or stage was supplied. It could be E-Sys client-side
   validation of a modified SWFL, a checksum/signature/SWE issue, a
   container problem, an I-step mismatch, or a connection problem.
3. **Direct connection:** the operator told **his DeepSeek** to connect
   directly to his unit. Adapter, IP/interface, transport, protocol, UDS
   services, diagnostic session, SecurityAccess seed/key, checksum handling
   and whether an E-Sys trace was captured/replayed are unspecified.
4. **PSdZData:** he used "psdza data" (PSdZData). Version, subset and role are
   unspecified; plausible roles are a stock SWFL/EVFS donor, SWE descriptors
   or CAFD reference data.

### 5.2 Why this matters

- It is the first claimed **toolchain** for the reported patch: a GitHub
  reverse-engineering project as knowledge base, a failed E-Sys attempt,
  then an AI-driven direct connection with PSdZData. It fits the report's
  "captured EntryNav1 UDS flash sequence" and the preserved "stock SWE
  descriptor".
- It separates **E-Sys client-side rejection** from **ECU-side validation**.
  If E-Sys refused the modified package locally, a direct UDS flash could
  avoid that check. This does **not** show that the head unit's
  signature/SWE/update validation was bypassed, ignored or satisfied; the
  `CheckMemory` response and the preserved descriptor still need a concrete
  explanation. The reason E-Sys rejected remains central.
- **PSdZData plausibility:** Xander's archived EntryNav1 README states that
  full PSdZData carries `swe/swfl` (a "Lite" set with only CAFD can code but
  not flash), and that SWFL XMLs are signed but not encrypted. PSdZData is
  therefore a plausible donor/reference for the stock EVFS SWFL and
  descriptor. That the modified payload still passed validation is not
  explained by its use.
- **Platform naming is unresolved:** our target is first-gen EntryNav1
  (`HU_ENTRYNAV`, Linux/Tegra); NBT Evo (`HU_NBT2`) is a different platform.
  The operator may have used a project whose name mentions NBT Evo, adapted
  a technique, or worked on another unit. The report says "EntryNav1" and
  `debug_mode_manager-3.9.0`, but its unit/branch are unstated.

### 5.3 Repository check

A quick public GitHub repository search at 23:35-23:40 CET did **not**
identify an exact "NBT Evo reverse engineering" project matching this EVFS
patch. The closest technical content is Xander's
`XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering` (EntryNav1, HEAD
`8aafe66...`, already archived locally); it discusses `debug_mode_manager`,
SWFL signing and PSdZData but explicitly reports **no code execution** and
does not claim this flash/SSH method. Other NBT Evo hits were an HMI
emulator, an HDD-password calculator and QNX app tooling. The search was
repository-only (no authenticated code search) and is not exhaustive.
A follow-up scan at 23:43 CET with technical queries (`debug_mode_manager`,
`EntryNav UDS flash`, `NBT Evo reverse-engineering`, `NBT Evo E-Sys PSdZData`,
`EVFS SWFL`) also found no matching EVFS/flash project; top hits were
unrelated or NBT Evo HMI/CarPlay projects.
Details and HEAD hashes:
[GITHUB-REPO-SEARCH-2026-12-29.md](../references/evfs-debug-patch-ssh-claim-2026-12-29/GITHUB-REPO-SEARCH-2026-12-29.md).

## 6. Relationship to existing findings and routes

- **F-086** (private SWFL-mod/SSH chat, ~23:02 CET) said someone got SSH
  open via a "swfl mod trick" and "the hash" but bricked the device. This
  report is a successful-looking modified-EVFS flash with SSH/root; same
  general class (modified SWFL/EVFS), possibly related work, but the
  evidence does not show same person, same method, same image or same unit.
- **F-038** (SWE XMLs RSA-1024/MD5 signed, not encrypted): unchanged; a
  modified EVFS accepted by the unit would require explanations not present
  here. The direct-UDS context could explain avoiding E-Sys client checks,
  not ECU acceptance. Do not infer that signing is bypassed or that an L5
  key is held.
- **F-088/S78 (project-owner toolchain context, ~23:32 CET):** the operator
  is said to have used an "NBT Evo reverse engineering" GitHub project,
  E-Sys rejected an attempt, his DeepSeek assistant then connected directly
  to the unit, and PSdZData was used. This is second-hand and names no repo,
  error, transport or PSdZData file. It complements F-087 and may explain
  how E-Sys client-side rejection was avoided, not how ECU-side validation
  was satisfied. NBT Evo vs EntryNav1 naming is unresolved.
- **F-085 / comments 36-40** (Casto/L5 key hearsay; SWE Creator/ESYS
  signing vs L3/L4 coding-only) and **F-025/F-070** (F028 gate): this
  route, if real, bypasses F028/L5 by modifying the on-disk debug manager,
  not by satisfying F028. No key or signing evidence is supplied.
- **F-070/F-080** (debug manager, writable EVFS, FIS detector): the patch
  uses known code and persistence mechanisms; our offline analysis supports
  the mechanism, not the flash.
- **HFS+ route (F-074/R1/R2)**: this would be a different, more direct root
  route if reproducible. It does not make HFS+ or KISU useless, and it does
  not yet replace them; it raises the priority of getting the EVFS-flash
  details and checking whether it works on 26/bench. Root/SSH is an enabler;
  CarPlay still needs HMI plugin, MFi/USB/audio/input and bench.
- **No current car state change:** no test, flash or write was done on 26 or
  08. 26 remains without root/SSH/CarPlay.

## 7. Attack-plan impact

- Add **R21**: "EVFS `debug_mode_manager-3.9.0` patch + UDS EVFS flash ->
  persistent debug/SSH"  -  reported on an unknown community unit; patch
  mechanics locally corroborated on the 26 EVFS binary; full flash/signing/
  boot/login chain unverified; owner context adds NBT Evo GitHub base,
  E-Sys rejection, direct DeepSeek connection and PSdZData (F-088);
  **NOT attempted on 26/08**.
- Add **W6/F5** (or equivalent): obtain sanitized details/artifacts from the
  operator, reproduce offline on a bench only after W0/Q-027 recovery gate,
  compare EVFS binary/hash and SWFL/flash methods to 26, verify whether the
  modified image truly passes validation and whether FIS/DTC appears.
- Add **Q-041/N-041**: request unit/branch, SWFL ID, before/after EVFS image
  or patch diff, UBIFS/UBI/LZMA/SWE rebuild steps, UDS flash commands/
  sequence and access prerequisites, `CheckMemory` request/response,
  SSH/DLT logs, stability/recovery history, and whether a bench/restorable
  unit was used. Also ask for exact GitHub repo/commit, E-Sys version and
  exact error/stage, how the direct DeepSeek connection worked, and which
  PSdZData version/files were used.
- Keep **W0** gate: no flash on 26 or 08; full dump/recovery rehearsal before
  any EVFS/SWFL modification. Moreply's hardware offer (F-084/Q-039) could
  become relevant as a restorable bench if genuine.
- **Do not publish** the raw screenshots (they contain personal names, phone
  numbers and, in the third image, a notification), and do not post a public
  reply; no contact made.
- Priority: **high** to gather details, because the mechanism matches our
  binary exactly and the outcome (persistent root SSH via debug mode)
  would be the strongest access result seen so far. Do not treat it as
  confirmed until artifacts and independent verification exist.

## 8. Questions to ask the operator/intermediary (private, sanitized)

1. Unit model/VIN-free identity; HWEL, BTLD, FLSL, SWFL/EVFS version and
   branch (110.x/130.026.001/other); bench or car; exact `debug_mode_manager`
   hash.
2. Exact SWFL ID and EVFS image before/after; full binary diff; UBIFS/UBI/
   LZMA/SWE rebuild steps; where the "stock SWE descriptor" came from and
   how the modified image passed validation; `CheckMemory` request/response
   bytes. Which PSdZData version/source and files were used, and what role
   did PSdZData play (stock SWFL/EVFS donor, SWE descriptors, CAFD, other)?
3. The captured UDS flash sequence in full: diagnostic transport (ENET/
   HSFZ? OBD?), session/security services used, seed/key source, flashing
   tool, transfer size/time, block size, request download/transfer/exit
   formats, whether any signature/access was required. Was the sequence
   captured from E-Sys and replayed by the DeepSeek-driven direct
   connection, or generated another way?
4. Full boot/SSH/DLT logs; commands showing `uid=0`, `id`, `uname -a`,
   `/proc/version`, host key, interface (`eth0`?), `ss -lntp`; how the host
   key was pinned.
5. Whether the unit rebooted/crashed before SSH returned; FIS/DTC entries
   after boot; whether the change survived multiple cold boots.
6. Recovery state: was a NAND/eMMC backup taken? Can the unit be restored?
   What happened in the earlier bricked SWFL attempt (F-086)? Any relation
   to Casto/L5/SWE Creator claims?
7. Permission to share sanitized artifacts privately for offline
   verification; no public disclosure.
8. Exact GitHub project URL, commit and any operator scripts/prompts;
   which E-Sys version and operation rejected the attempt, with the exact
   error text and at which stage.

## 9. Evidence links

- [Screenshots, transcript, checksums](../references/evfs-debug-patch-ssh-claim-2026-12-29/README.md)
- [Transcript](../references/evfs-debug-patch-ssh-claim-2026-12-29/TRANSCRIPT.md)
- [Project-owner toolchain context](../references/evfs-debug-patch-ssh-claim-2026-12-29/USER-CONTEXT.md)
- [GitHub repository check](../references/evfs-debug-patch-ssh-claim-2026-12-29/GITHUB-REPO-SEARCH-2026-12-29.md)
- [Previous private SWFL-mod chat lead (F-086)](SWFL-MOD-SSH-LEAD-2026-12-29.md)
- [Night comments 33-44 and L5/SWE context](ISSUE1-UPDATE-2026-12-29-NIGHT.md)
- [Attack plan](ATTACK-PLAN-2026-12-29.md)
- [Knowledge DB](../knowledge/FINDINGS-DB-2026-12-28.md)
- [SSH/debug manager analysis](../docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md)
- [Debug-mode switching](DEBUG-MODE-SWITCHING-2026-12-28.md)
- [Rootfs persistence](ROOTFS-PERSISTENCE-DIRTYCOW-2026-12-27.md)

No public post was made. No flash or car write was performed.
