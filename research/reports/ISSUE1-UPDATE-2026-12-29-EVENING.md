# Issue #1 comments 27-29 and Xander README progress update (2026-12-29 evening)

Captured: 2026-12-29 18:31 CET (17:31 UTC).
Source: [XanderSDK33 issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1),
29 comments at capture (previously 26).
Full snapshot:
[github-xander-issue-1-2026-12-29-evening.md](../references/github-xander-issue-1-2026-12-29-evening.md).
Raw API data:
[references/xander-issue1-2026-12-29-evening-evidence](../references/xander-issue1-2026-12-29-evening-evidence/README.md).
New Xander README mirror:
[references/xander-sdk33-2026-12-29](../references/xander-sdk33-2026-12-29/QUELLE.md).

No public reply, comment or edit was made by this project. Treat all comment
and README statements as public external reports unless marked as locally
verified below.

## 1. Result in one paragraph

Three new comments appeared since the 02:55 CET snapshot: a DUB-E100 hardware
revision question (comment 27), a new 010.x BTLD/MV unit reported as `HU_NBT`
(comment 28), and Xander's announcement of a detailed README progress update
(comment 29). The README now contains several substantive static findings:
FIS is a detector rather than an enforcer; hybrid mode gives a read path and
a root Speech candidate but no SSH; KISU has a second control-command
extraction path with a possible unsafe libarchive/path-traversal issue; and
Android Auto cannot be enabled by coding. **No code execution or shell has
been demonstrated.** New comments 27-28 raise a hardware-revision check and
a unit-identity question.

Issue #2 (2 comments) and PR #3 are unchanged. No other issue or PR activity
was present at capture.

## 2. Comment 27 - DUB-E100 revision question

GoelBiju (2026-12-29T03:29:45Z) replied to DjSpacies' comment 25, asking
whether the DUB-E100 being bought is **revision B1** rather than the latest
**D1**, and whether B1 is the AX88772B version matching `2001:3c05`.

Our local 26 rule
`extract/evfs_root/1608752697/ev_fs/etc/udev/rules.d/96-ethDLink.rules`
matches exactly two descriptors:

- `ATTRS{product}=="DUB-E100"`, `idVendor=2001`, `idProduct=3c05`;
- `idVendor=0b95`, `idProduct=772b` (AX88772B class).

The rule does **not** match a revision string. What matters is the actual
USB product string and VID/PID that the dongle enumerates. Comment 27's
B1/AX88772B/2001:3c05 statement is plausible but is a **question, not
verified data**; a D1 unit might enumerate with a different descriptor and
then would not reach `usbDLink0` at all. No new test result was posted.

Action: before interpreting a failed usbDLink0 test, record the dongle's
`lsusb`/descriptor VID:PID and product string and confirm it matches one of
the two rule entries. This is now Q-032/N-032.

## 3. Comment 28 - new 010.x unit reporting "HU_NBT"

rooxfuriouz-maker (2026-12-29T04:42:35Z) reports an F30 320i unit with
sanitized read-only IDs:

- reported system: `HU_NBT` (by the esysmax tool);
- HWEL `000019F7`;
- BTLD `00001ABA - 010.011.013`;
- Media (MV) `010.012.001`;
- the public esysmax/kdrcoding USB-stick SSH method did not open SSH, with
  the same symptom as kdrcoding#76 and the same bootloader string.

The reporter asks whether a unit that reports `HU_NBT` with HWEL `000019F7`
on an 010.x `00001ABA` branch is EntryNav1/Tegra or a genuine Intel/Jacinto
HU_NBT, and whether anyone else is on 010.x. They offer read-only ENET/HSFZ
recon (ulascansenturk's tooling) and a sanitized SVK/coding read.

Context from the repo:

- HWEL `000019F7` is shared by EntryNav1 non-navigation units: the F11
  issue-90 unit (BTLD 130.026.001) and ulascansenturk's F30 318i (BTLD
  130.011.001). These are different software branches from this 010.x unit.
- The `entrynav-ccap` SSH memo names a target car with **010.012.001 /
  010.011.013** and describes it as EntryNav1 (Magneti Marelli, ARM/Tegra),
  using 010.006.019 and 130.026.001 as reference baselines. That is a
  prior private memo, not proof of this reporter's unit.
- `010.006.019` is the old EntryNav1 EVFS already in our extract tree.
  The 010.011/010.012 branch is older than 130.x and was not in the public
  issue catalogue.
- A single tool's "HU_NBT" label is not conclusive. BTLD `00001ABA` and
  HWEL `000019F7` are consistent with EntryNav1 family units, but the
  branch split and a possible tool misidentification need confirmation from
  F101/SVT, the ECUs present, or the reporter's recon.

This is an unresolved data point, not a new exploit route. It is recorded
as unit U10, Q-033 and N-033.

## 4. Comment 29 - Xander README progress update

Xander (2026-12-29T11:18:47Z) announced a "Progress update - late December
2026 (detailed)" section at the bottom of the README. The README commit is
`8aafe66c25a29d11a530e66db30fdc8050e59f75` (2026-12-29T11:12:42Z, 42,227
bytes, SHA-256 `d138d3da...ab647`). The full README and diff from the
previous mirror are archived.

Scope and caveat: static analysis of 130.x reference images, not a 110.x
measurement; not demonstrated on a car; still no code execution on
EntryNav1.

### 4.1 FIS is a detector, not an enforcer

- `FisIntegrityDatabase` (`00_integrity/A-*.xmlf`) stores per-file hashes and
  mode/uid/gid. A mismatch is reported (worst observed consequence: a DTC);
  it does not gate boot or execution.
- It covers `/etc`, most of `/sbin` (including `kisurecovery`), systemd units
  and libraries, but **not** `/system/bin/*` (so `kisuswagnt` is unmonitored)
  and **not** `/opt/system/etc/*` (KISU config unmonitored).
- Context: this agrees with our existing Dirty Cow/rootfs analysis in
  `ROOTFS-PERSISTENCE-DIRTYCOW-2026-12-27.md` and F-070's FIS discussion,
  now corroborated publicly by Xander. It means a root-level file write or
  persistent switch would not be rolled back by FIS, only reported.

### 4.2 Hybrid mode and firewall control files

- `debug_mode_manager` selects `field`, `field-hyb` or `debug` from
  `/var/opt/firewall/switch` plus CAFD TRACE. Control files under
  `/opt/system/etc/fw/` are not FIS-monitored.
- TRACE is CAFD 00000DED datagroup 0x3004 byte 0x0B, enum 00=nicht_aktiv,
  01=ext_tracing, 02=int_tracing. Xander's README says their NCD reads 00
  (scope not specified there); our records: 08 NCD 00, live F25 comment 25
  shipped 00 and was coded to 01, 08 lab reference coding files 01, and our
  26 car was coded to 01 and verified. No new 26 F31 factory-NCD measurement
  is created by this README.
- TRACE=01 selects hybrid: firewall opens DLT 3490 and UDS 3804/3806 on
  `eth0` and `usbDLink0` plus the Speech data port; **port 22 stays closed**.
  Debug mode (switch/F028) is separate.
- `usbDLink0` is `192.0.2.2/24` for the two whitelisted dongles; host side
  is `192.0.2.1/24`. This matches our F-066 and the local udev rule.
- Still no car has shown what actually binds on `192.0.2.2`; firewall
  allow does not prove a listener.

### 4.3 Root-owned Speech service candidate

- Xander reports `HBSpeech` runs as root with `CAP_DAC_OVERRIDE` and
  `CAP_SYS_PTRACE`; it has a TCP receive thread using Harman DSI via
  `servicebroker` (TCP 3746) and a firewall-opened data port 48925.
- The only in-binary command-exec sink identified is a single `system()`
  (a `cp -f` backup routine). Whether any network-reachable DSI method can
  feed attacker-controlled strings to it is unproven; method exports are not
  statically recoverable without DSI definitions.
- Local spot-check: our 26 `HBSpeech.service` is `User=root` and its
  CapabilityBoundingSet includes `CAP_FOWNER CAP_NET_RAW CAP_SYS_NICE
  CAP_SYS_PTRACE CAP_DAC_OVERRIDE`; it requires `HBSrvBroker.service` and
  `/opt/speech/Speech` imports `system`. The 3746 port and method-reachability
  claim were not independently confirmed here.
- This remains Q-022/N-023: an unproven candidate, not a working exploit.

### 4.4 KISU extraction ordering and second control-command path

- Normal install path: `kisuswagnt` hash/signature-verifies before extracting
  to `/aufs/kisu/install_area`, then runs pre/post-install scripts via
  `/bin/sh`. The plain unsigned-update idea is closed on that path.
- Second path (reported from disassembly, not exercised): a control-command
  chain extracts to `/tmp/kisu/control_command_chk/` with no
  signature-verify call visible; the libarchive writer is configured with
  `archive_write_disk_set_options(0xE7)`, without the secure
  `SECURE_NODOTDOT`/`SECURE_NOABSOLUTEPATHS`/`SECURE_SYMLINKS` flags; output
  is `prefix + "/" + raw tar entry name` with no `..` filtering. Xander calls
  this the same path-traversal class as the NBT `apnnavc` bug and says it is
  observed, not exercised.
- `kisuconf.ini`: local 26 file confirms `SIGNVERIFYOPTION=1` (SHA-256) and
  the comment that SHA-1 mode 2 bypasses SWUP signature verification. Xander
  adds that it is read once at startup, not per update, and is not
  FIS-monitored; flipping it needs an FS write (foothold/NAND), not a
  standalone key.
- Local spot-check: our 26 `kisuswagnt` contains the strings
  `control_command_chk`, `/tmp/kisu/control_command_chk/`,
  `archive_write_disk_set_options`, `archive_entry_pathname` and
  `archive_write_disk_new`. The absence of an inline verify call and the
  insecure option value were not independently confirmed in this pass.
- This extends the kisurecovery lead (F-069/comment 23) and is now Q-034 /
  N-034. It is a concrete static lead, not a demonstrated exploit.

### 4.5 Android Auto coding ruled out

- Xander reports the ceconn "A4A" family (datagroup 0x3003) is
  MirrorLink-class (AOAP + terminal UI), with no Google Android Auto stack or
  markers in the connectivity firmware. No coding flag enables AA; only an
  HU-resident bridge remains.
- This matches our existing "no AA/CarPlay stack" conclusion; it removes AA
  coding as a false lead. CarPlay remains the only possible target.

### 4.6 Other README corrections

- SoC wording now says "Tegra 2 (T20) most likely, but unresolved"; RCM PID
  `0955:7820` (T20) or `0955:70xx/73xx` (T30) must be read on-car. F-042 and
  U04 were updated. The 110.x chip is still unreported.
- Network-shell wording now distinguishes field-mode gateway/ENET (dead)
  from the untested usbDLink0 surface.
- Root-password wording now says the community solved the 130.x DES hash
  while Xander's 110.x live-NAND hash is unknown. Our F-029/26 plaintext
  records are unchanged; no 110.x credential was published.

## 5. What changed in this repo

- Archived the 29-comment issue snapshot, raw API JSON and evidence README
  under `references/xander-issue1-2026-12-29-evening-evidence/`; kept the
  earlier 26-comment snapshot intact.
- Archived the latest Xander README plus the full diff from the previous
  mirror under `references/xander-sdk33-2026-12-29/`; posted findings docs
  are unchanged.
- Knowledge DB: added **F-080** (Xander README progress update),
  **F-081** (new 010.x unit), **S70/S71**, **U10**, **Q-032..Q-034** and
  **N-032..N-034**; updated **F-042/F-066/F-069/Q-022/N-023/U04/U08**.
  Counts move to 81 findings, 71 sources, 10 units, 34 open questions and 34
  next steps.
- Updated the attack plan comment mapping and evidence links.

## 6. Open questions / next actions

1. **DUB-E100 revision:** read the actual USB descriptor before a usbDLink0
   test; revise expectations if D1/different chip does not enumerate as
   `2001:3c05` or `0b95:772b`.
2. **010.x unit identity:** request the reporter's sanitized ENET/HSFZ recon
   and SVK/coding read; compare BTLD 010.011.013 / MV 010.012.001 against the
   entrynav-ccap memo's 010.012.001 target and the 010.006.019 reference.
   A tool label "HU_NBT" is not enough to classify the unit.
3. **KISU second path:** audit `kisuswagnt` locally for the control-command
   caller, whether an update/USB medium can reach it, and the exact path
   handling; only a benign bench test if a path is found. No 26 car test.
4. **Speech/DSI:** keep 48925/servicebroker 3746 as a bench/read-only probe
   candidate; do not present the `system()` sink as reachable until proven.

No public post was made.

**Later update (20:17 CET):** comments 30-32 and the linked Mathis MINI
EntryNav1 CarPlay repository are covered in
[MATHIS-MINI-CARPLAY-LAB-2026-12-29.md](MATHIS-MINI-CARPLAY-LAB-2026-12-29.md)
and
[github-xander-issue-1-2026-12-29-late.md](../references/github-xander-issue-1-2026-12-29-late.md).

**Later update (22:57 CET):** comments 33-44 (public root password, Xander
withheld 110.x progress, Casto/L5/SWE claims, moreply hardware offer) are
covered in
[ISSUE1-UPDATE-2026-12-29-NIGHT.md](ISSUE1-UPDATE-2026-12-29-NIGHT.md).
