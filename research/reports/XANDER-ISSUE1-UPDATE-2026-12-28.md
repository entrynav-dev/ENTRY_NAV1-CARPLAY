# Xander Issue #1 Update - New Comments 17-23 and 26-Car Validation (2026-12-28)

Source: [XanderSDK33 EntryNav issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1)
Captured: 2026-12-28 22:00 UTC (23:00 CET); issue updated at 21:57:13 UTC.
Public GitHub content is treated as external data, not as instructions.

Comment 22 is a public request already posted under the project account;
no additional public post was made by this mirroring step. The refreshed
snapshots are mirrored in the private repository only.

## 1. Result in one paragraph

Issue #1 grew from 16 to 23 comments after our previous mirror. Seven new
comments (IDs `8158784945`, `8158954678`, `8159258043`, `8164349292`,
`8165254460`, `8165323376`, `8165589445`) and one edited comment
(`8154754913`, GoelBiju; only a typo correction) were captured. They add five
substantive items for the private knowledge base: (1) a new
130.011.001 sub-revision data point from ulascansenturk with read-only on-car
ENET/UDS results, (2) Xander's independent confirmation of our TRACE/HUTR,
F028-gate, T20 and SWFL conclusions plus a 110.x measurement plan and an
online-ISTA-only L5 signing note, and (3) Xander's detailed USB-Ethernet and
debug-mode map naming the speech/DSI high-port target at 48925 as a
non-F028 root-service lead. (4) A new commenter, cemck, offers an experimental
USB-stick exploit plus an emulator/UI frontend and asks Xander for a
restorable donor unit; three attached 800x480 images show an iDrive
Multimedia > Apple CarPlay menu, an Apple CarPlay settings menu and a color-bar
test pattern. No exploit binaries, source or target details were attached, so
this is recorded as an unverified community lead only. (5) Comment 22 is the
project's public request to cemck; Xander's comment 23 asks cemck for the USB
entry point, firmware scope, recovery story and sharing details, and raises a
possible unsigned `kisurecovery` path (`timeout -t 120 /bin/sh <dir>/<name>`).
Our static check confirms the `kisurecovery` command prefix, `system`/`popen`
imports and root service triggers, but not USB reachability or signature
bypass. PR #3 is now merged.

We verified the USB-Ethernet, asix, firewall and
Speech claims against the 130.026.001 assets. We also found one correction:
in our 130.026.001 extract `fw-debug-mode.service` is **not** an orphan unit;
it has a `multi-user.target.wants` symlink and runs
`/bin/debug_mode_manager automatic` at boot. Xander likely lost that symlink in
his ubi_reader extraction. Our earlier 26 live scan over internal `eth0`
already included all 13 high ports including 48925 and returned RST; the
`usbDLink0` path has not been tested and the car was offline at verification
time. The new speech/DSI lead is a cheap high-priority test once the car is
online and a supported USB Ethernet adapter is connected, but it does not
replace the HFS+ workqueue route: no listener or RCE is proven yet, while HFS+
root-command execution is hardware-confirmed on the 08 car.

## 2. Comments captured

The refreshed complete snapshot is
`references/github-xander-issue-1-2026-12-28.md`. Raw API data and the previous
snapshot are under `references/xander-issue1-2026-12-28-evidence/`.

| # | Comment ID | Author | Created (UTC) | Status | Main content |
| --- | --- | --- | --- | --- | --- |
| 15 | `8154754913` | GoelBiju | 2026-12-28 15:13:12 | edited 15:32 -> 17:45; only "consistant" -> "consistent" in the visible diff | F028/root-hash/field-mode report; no technical change since the earlier snapshot |
| 17 | `8158784945` | ulascansenturk | 2026-12-28 17:37:16 | new | 130.011.001 F30 318i on-car read-only ENET data; new sub-revision; UDS surface; offer of coding/HUTR dump |
| 18 | `8158954678` | GoelBiju | 2026-12-28 17:43:38 (edited 17:44:04) | new | Replies to comment 17; asks whether coding/programming sessions return a seed; notes L5 key missing and 3490 open |
| 19 | `8159258043` | XanderSDK33 | 2026-12-28 17:54:59 | new | Confirms our TRACE/F028/T20/SWFL corrections; 110.x measurements promised; online ISTA/AOS only possible L5 signer; claims `fw-debug-mode.service` is orphan |
| 20 | `8164349292` | XanderSDK33 | 2026-12-28 21:08:10 | new | USB-Ethernet/debug-mode map; 96-ethDLink, startNET, asix gating, firewall ports; speech/DSI 48925 root target and live-test ask |
| 21 | `8165254460` | cemck | 2026-12-28 21:43:56 | new | Offers an experimental USB-stick exploit plus emulator/UI hooks; asks Xander for a restorable donor unit; three UI/test-pattern screenshots; no binaries or technical details |
| 22 | `8165323376` | lerngaertenforchheim | 2026-12-28 21:46:37 (edited 21:49:58) | new | Public request to cemck to send the exploit so the project's testing unit can test it |
| 23 | `8165589445` | XanderSDK33 | 2026-12-28 21:57:13 | new | Asks cemck for USB entry point, firmware scope and recovery story; names `kisurecovery` unsigned recovery filename/metachar path; asks for mechanism/PoC; notes PR #3 merged and 110.x daily-driver constraint |

Comment 15's visible update is limited to a spelling correction. No other
earlier comment changed materially.

## 3. New 130.011 unit data point (ulascansenturk, comment 17)

Public report from a 2017 F30 318i (HU_ENTRYNAV):

- HWEL `000019F7` `004.003.003`
- BTLD `00001ABA` `130.011.001`
- CAFD `00000DED` `003.015.037`
- 21-record SVK (full JSON in the linked public repo)
- Read-only raw HSFZ to HU `0x63` on TCP 6801; gateway discovered by active
  HSFZ identification request on UDP 6811; no DoIP (13400 filtered);
  no writes, routines or SecurityAccess key attempts.
- `27 01` requestSeed in Default and Extended returns `7F 27 7F`
  (`serviceNotSupportedInActiveSession`); sessions open, but only
  `F190`/`F18A`/`F18C`/`F150`/`F101` answer; `0xF197`, part numbers and
  `0x1A` records are negative.
- The author offers a read-only BimmerCode/E-Sys coding dump for TRACE/HUTR
  group 3004 and `REMOTE_HMI`/`A4A`/`API_APPLE_AUTH_CHIP_ON_OFF`.

Assessment:

- This extends the branch comparison with a 130.011 point between the known
  130.008 and 130.026 points. It fits the pattern that SecurityAccess is only
  offered in a privileged session we cannot enter; it provides no new root or
  SSH route.
- The same author's 2017 F30 318i read-only ENET work was already recorded in
  F-045, which reported 19 SVK components. Comment 17 reports 21 SVK records
  and exact BTLD/CAFD values. It is likely the same car or a later capture of
  it; the exact relationship should be confirmed with the author before
  treating the SVK count as a difference.
- The offered TRACE/HUTR coding dump is useful for the cross-branch CAFD table
  (U09), not for a debug flag: our data shows there is no debug/SSH coding
  function in CAFD `00000DED`; TRACE only selects field/hybrid mode.

Knowledge update: U09 added; source snapshot and raw JSON added.

## 4. GoelBiju's follow-up (comment 18)

GoelBiju asks whether a coding or programming session (E-Sys/ISTA) returns a
SecurityAccess seed, notes that the L5 signing key is still missing, and asks
whether a coding point enabling `debug_mode_manager` is actually confirmed.
He also notes that HUTR/hybrid opens TCP 3490 and that a shell would allow the
root password to be tested.

Assessment against our evidence:

- Our 26 work already established that normal NCD coding is a separate path
  (`10 41` + SecurityAccess level `0x01`, L3 key recovered) and that F028 is
  gated by session `0x60` + level `0x15` (RSA-1024/e=3 selector 5). No L5
  private key is present in the available PSdZData/E-Sys material.
- No coding point enabling `debug_mode_manager` is confirmed. In the reference
  binary, `debug_mode_manager automatic` first checks the persistent firewall
  switch; the field path reads TRACE/HUTR only to choose field vs hybrid.
  Debug/SSH requires the switch or `debug_mode_manager start` (setuid root,
  gid 2002), or F028 via an external signing service. There is no CAFD debug
  flag in our files.
- Testing the root password only helps after sshd and TCP 22 are enabled; the
  field/hybrid profile in the current state does not open port 22.
- The question about a seed in coding/programming sessions remains open for a
  tester with E-Sys/ISTA; it does not change the current gate analysis.

## 5. Xander's confirmations and 110.x plan (comment 19)

Xander states that our PR #3 corrections match what he can verify and that he
is merging them:

- TRACE/HUTR confirmed as CAFD `00000DED` group 3004 byte `0x0B`.
- F028 L5, T20 and SWFL signing: no objections; our evidence is stronger than
  his.
- He is the only 110.x unit holder (BTLD 110.003.005) and will measure:
  (1) the real NCD byte `0x30040B` + CAFD version on-car,
  (2) RCM/APX PID (T20 vs T30) after card-edge access,
  (3) the 110.x `debug_mode_manager` call graph.
- He notes that genuine online ISTA via AOS (`aos.bmwgroup.com`) is the only
  path that could sign the L5 challenge; offline/pirated ISTA cannot. Whether
  the backend will sign a non-catalog routine such as F028 is untested.

Assessment:

- These are useful independent confirmations of our F-026/F-046 (TRACE),
  F-025 (F028 gate), F-042 (T20 vs T30) and F-038 (SWFL) findings.
- The 110.x measurements will feed Q-010 and Q-016 but do not close them until
  posted. They are outside our 26 assets and must not be generalized to 26.
- Online ISTA/AOS is an external, account-gated signing path, not something we
  can use without access. It is recorded as an open question (Q-023), not as a
  practical root route.

### 5.1 Correction: `fw-debug-mode.service` is enabled in our 26 EVFS

Xander's comment 19 says that in the 130.x rootfs the unit is an orphan (no
`[Install]`, not in any `target.wants/`), with the caveat that his `ubi_reader`
extraction dropped symlinks.

Our 130.026.001 extract shows the opposite:

```
.../lib/systemd/system/fw-debug-mode.service
.../lib/systemd/system/multi-user.target.wants/fw-debug-mode.service -> ../fw-debug-mode.service
```

The unit is:

```
[Service]
LimitCORE=infinity
Type=oneshot
ExecStart=/bin/debug_mode_manager automatic
RemainAfterExit=true
```

It has no `[Install]` section, but the explicit symlink in
`multi-user.target.wants` is what enables it; the file is present as a symlink
in our extraction and has already been noted in
`docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md`. Xander's orphan conclusion is most
likely an artifact of the dropped symlink in his extractor. The actual
consequence is consistent with our earlier work: `automatic` runs at boot,
checks the persistent switch, and otherwise maps TRACE to field (00/02) or
hybrid (01); it does not itself enable SSH unless the debug switch is set.
This correction does not revive a coding debug flag.

## 6. USB-Ethernet, debug mode and speech/DSI 48925 (comment 20)

Xander's static map from a public 130.x extract:

- `96-ethDLink.rules` matches DUB-E100 (`2001:3c05`) and AX88772B
  (`0b95:772b`), renames the interface `usbDLink0`, runs `startNET.sh`, and
  sets the HU to static `192.0.2.2/24` (client side `192.0.2.1/24`, no
  DHCP). This path is direct to the HU and bypasses the ZGW, explaining why
  OBD-side scans can miss services.
- `asix.ko` remains loaded according to mode: `do_field_mode()` calls
  `set_kmodule_asix(get_coding_flags())`, and `get_coding_flags()` returns 1
  only when TRACE byte `0x30040B` is `0x01`; in plain field (00/02) asix is
  unloaded and the dongle is dead. `do_debug_mode()` hardcodes
  `set_kmodule_asix(1)`, sshd and the debug firewall. He concludes that F028
  alone brings the dongle up and opens port 22; TRACE=01 is not required for
  the SSH path. `do_default_mode` branches to `do_field_mode`.
- Field-hybrid firewall on `usbDLink0`: TCP 3490, TCP/UDP 3804, TCP 3806; no
  TCP 22. Debug mode adds TCP 22 via `debug-input-debug`, plus
  3490/3804/3806.
- Interface-agnostic chains reachable once an interface exists:
  - `speech-input`: TCP 48925
  - `navigation-input`: TCP 41984, 39370, 56366, 38707, 40440, 46329, 52668,
    38559
  - `conn-static-input`: TCP 59524, 36682, 47925, 43100
- The most interesting non-SSH target is 48925: the speech daemon (HARMAN
  BeComm/DSI `doExportTCPIP`), runs as root, imports `system` and has
  `CHBJobExecutor::execute`. Whether a DSI request can reach `system()` is not
  established statically. 3490 is the stock GENIVI `dlt-daemon`.
- His open test question: has anyone coded TRACE=01, plugged a DUB-E100 or
  AX88772B, and scanned `192.0.2.2` for listeners on 3490/3804/3806/48925,
  and what does the DLT stream show? Firewall allow does not prove the service
  is bound.

### 6.1 Verification against 130.026.001 assets

The full command log is
`references/xander-issue1-2026-12-28-evidence/26-asset-verification.txt`.

| Claim | 26 asset check | Result |
| --- | --- | --- |
| Udev rules/startNET | `.../etc/udev/rules.d/96-ethDLink.rules`, `.../lib/systemd/scripts/startNET.sh` | Confirmed: DUB-E100 and AX88772B rules name `usbDLink0`, default address `192.0.2.2`, no DHCP |
| asix module present | `.../modules/3.1.10-WR3.0.2ax_standard/kernel/drivers/net/usb/asix.ko` | Present; debug manager symbols/strings match load/unload asix and edimax |
| F028/debug vs TRACE/field | `debug_mode_manager-3.9.0` symbols `do_debug_mode`, `do_field_mode`, `get_coding_flags`, `set_kmodule_asix`, `set_kmodule_edimax`, etc. | Consistent with our prior reverse engineering and F-026/F-046 |
| Hybrid firewall | `fw-field-hyb-mode-v4` lines 76-91, 111-123 | Confirmed: 3490, 3804/TCP+UDP, 3806 on `eth0` and `usbDLink0`; 13 high-port rules in interface-agnostic chains |
| Debug firewall | `fw-debug-mode-v4` lines 93-94, 126-145, 173 | Confirmed: `debug-input-debug` (usbDLink0) permits 22, 3333, 1038, 20000, 20002, 8888, 4004, 3490, UDP 47111, 65200, 3806, 3804/UDP; `debug-input-hsfz` (eth0) permits 22/3490/etc.; high-port rules also present |
| Speech root target | `HBSpeech.service`: `User=root`, `ExecStart=/opt/speech/Speech ...`; `/opt/speech/Speech` ELF | Confirmed root unit; Speech imports `system@GLIBC_2.4`, references `CHBJobExecutor::execute(CHBJob*, unsigned char)` and `CHBComponentRegistry::doExportTCPIP` |
| `fw-debug-mode.service` orphan claim | symlink in `multi-user.target.wants` and unit file present | **Refuted for 130.026.001**: symlink exists; likely dropped symlink in Xander's extractor |
| High-port live state | Our earlier 26 scan over internal `eth0` at 18:18/18:26 (CAR26-HYBRID-SURFACE) | 3490 OPEN; 3804/3806 RST; all 13 high ports including 48925 RST; UDP 3804 silent; 22 closed. This is **eth0, not usbDLink0** |

Additional nuance: our high-port analysis
(`docs/highports-und-eq-2026-12-25.md`) found that the 13 high ports are
MoCCA-DSI-over-TCP sockets bound dynamically with port 0 by
`CHBDSITCPIPReceiverThread::bindServerSockets`. The firewall reference list is
therefore a boot-time snapshot; the same numbers on a later boot are not
guaranteed to match the actual DSI listeners. A usbDLink0 test should scan the
reference port list, but also inspect the DLT stream for the actual DSI bound
ports instead of concluding solely from RST on the reference numbers.

### 6.2 Live state at verification time

The car was already offline from our laptop at 22:39 CET: TCP 3490 timed out,
TCP 22 timed out, and the persistent DHCP helper (started 20:00 CET for 7200 s)
had ended at ~22:00 CET with an `OSError: [Errno 51] Network is unreachable`
after the link disappeared. No live port scan or USB adapter test could be
performed in this window. The 26 car currently has no `usbDLink0` test result.

### 6.3 Comment 21: experimental USB-stick exploit and emulator/UI offer

After the first 21:37 UTC capture, a 21st comment arrived at 21:43:56 UTC from
cemck. It says:

> Is there any way for you to test an experimental exploit with a donor unit
> which could be restored/flashed with a dump if there is a brick in worst
> case? I have an exploit ready to test over USB Stick and also the Emulator
> including frontend and UI hooks ready.

It includes three 800x480 attachments (captured in
`references/xander-issue1-2026-12-28-evidence/comment21-attachments/`):

1. An iDrive-style Multimedia screen with `AUX front`, a highlighted
   `Apple CarPlay` entry with a green icon, and `Sound` below it.
2. An `Apple CarPlay` menu with `Pair demo iPhone`, `CarPlay settings` and
   `Check USB iPhone`.
3. A six-bar color test pattern with a timer (`00:00:00.600`) and small
   markers, consistent with an emulator/frontend video test.

Assessment:

- This is a request to Xander for a donor/restorable unit, not a published
  exploit. No binary, source, manifest, target software branch, root claim or
  brick-recovery procedure is attached. The screenshots show a UI/emulator
  frontend and a test pattern, not on-car execution or root.
- It may be relevant to the CarPlay UI side, but it is unverified and could
  target a different EntryNav branch or emulator. An untrusted exploit from a
  public comment must not be run on the 26 car without private review,
  provenance, target confirmation and a bench/donor recovery path.
- No public reply was posted. This is recorded as F-068, Q-024 and N-024.

### 6.4 Comments 22-23: public request to cemck, KISU recovery lead and merged PR #3

Comment 22 (lerngaertenforchheim, 2026-12-28T21:46:37Z, edited 21:49:58Z):

> hey so we both work a very similar project. We have a testing unit . Can you
> send the exploit to let us test ?
> @cemck

Comment 23 (XanderSDK33, 2026-12-28T21:57:13Z) asks cemck four questions:

1. **Entry point:** does the stick hit the signed SWUP flow (`kisuswagnt` /
   `SIGNVERIFYOPTION`), the unsigned recovery path (`kisurecovery` scanning
   `install_area`/`active_area` and running
   `timeout -t 120 /bin/sh <dir>/<name>`, i.e. filename/metachar injection), or
   a parser bug earlier in the update handler? That determines whether it
   needs the signature check already relaxed or works on a stock signed unit.
2. **Firmware scope:** 110.x, 130.x, or both.
3. **Recovery story:** what brick/restore path is assumed (full NAND dump +
   reflash interface, card-edge, service connector, or an exploit-provided
   reflash primitive)?
4. **Sharing:** is cemck willing to share the mechanism/PoC or on-disk layout?

Xander also states:

- They have a full disassembly of the 110.x/130.x update/recovery binaries and
  the `debug_mode_manager`/`fw-*-mode-v4` firewall logic and can likely confirm
  the path against firmware and help de-risk a bench test.
- Xander's only 110.x unit is a daily driver with no restore path, so
  "lerngaertenforchheim's bench unit is the right place to validate first."
- PR #3 is acknowledged and now merged (GitHub API: `merged=true`,
  `merged_at=2026-12-28T17:54:57Z`, state closed).

Static verification of the `kisurecovery` claim on the 130.026.001 assets
(full log: `references/xander-issue1-2026-12-28-evidence/comment23-kisurecovery-verification.txt`):

- `/sbin/kisurecovery` is a 115 KB stripped ARM ELF in the EVFS.
- It imports `system@GLIBC_2.4` and `popen@GLIBC_2.4`.
- It contains the literal command prefix `/usr/bin/timeout -t 120 /bin/sh `,
  the scan strings `/aufs/kisu/install_area` and `/aufs/kisu/active_area`, and
  `ExecuteScript: Script Execution Completed/Failed`.
- Two root units invoke it:
  `kisu-isteprestore.service` (`ConditionPathExists=/aufs/kisu/data/log/istep_update_requested.log`,
  `ExecStart=/sbin/kisurecovery 2`, `User=root`) and
  `kisu-sessrollback.service` (`ConditionPathExists=/aufs/kisu/data/log/kisu_session.log`,
  `ExecStart=/sbin/kisurecovery 1`, `User=root`).
- `earlystarter` mounts `/aufs/kisu` as ext4; `kisuconf.ini` sets
  `SIGNVERIFYOPTION=1` (SHA-256; SHA-1 would bypass SWUP verification).
- **Still unproven:** how an unsigned USB stick can populate
  `install_area`/`active_area` or create either condition log without passing
  the SWUP/KISU signature gate, and whether the script name passed to
  `timeout ... /bin/sh` is attacker-controlled. This is a concrete static lead
  for a root USB path, not a confirmed exploit; cemck's answer/artifacts are
  pending.

## 7. Impact on the 26 root work

1. **HFS+ workqueue remains the primary route with proven root code
   execution.** The new comments do not provide the missing external HFS+
   generator/kernel audit/ROP material, and no 26 `vmlinux` has been recovered.
   F-063 and N-021 remain unchanged.
2. **New high-priority live test: `usbDLink0` and speech/DSI 48925.** With
   TRACE=01 (already set on 26), a supported USB Ethernet adapter should bring
   up `usbDLink0` at 192.0.2.2. A scan from 192.0.2.1 should check whether
   any of the 13 DSI high ports, especially 48925, and 3490/3804/3806 are
   actually bound on that interface rather than only allowed by the firewall.
   This test does not require F028 or DLT access, and no port 22 is expected in
   field-hybrid mode.
3. **If 48925 is reachable**, prioritize understanding the DSI protocol and
   the root `Speech` process (`CHBJobExecutor::execute`, `system` import).
   Nothing is proven reachable to `system()`; this is a live/static research
   step, not a root claim.
4. **Do not use the 110.x or 130.008.003-specific observations on the 26 car**
   without matching the 26 exact assets. The 130.011 data point is separate
   again.
5. **cemck's offer is not yet an action item on the 26 car.** If the owner
   wants to evaluate it, request the target branch/software, the exact
   root-versus-UI claim, the artifact hashes and a donor-unit recovery plan,
   then review it privately/offline. Do not install an unknown USB payload on
   the 26 car.
6. **New KISU recovery lead from comment 23.** `kisurecovery` runs as root and
   builds a `timeout ... /bin/sh` command over `install_area`; this is now the
   highest-priority static USB-stick lead alongside the usbDLink0/Speech test.
   Analyze the disassembly and update/recovery flow first, then validate only
   on a bench/donor if cemck's artifacts arrive; do not risk the 26 car.

## 8. New recorded items

Knowledge DB after this update: 69 findings, 61 sources, 9 units, 25 open
questions and 25 next steps. New items from the 23-comment snapshot:

- F-064: 130.011.001 F30 on-car read-only data point (U09).
- F-065: Xander independent confirmation of TRACE/F028/T20/SWFL; online
  ISTA/AOS L5 note; 110.x measurements pending.
- F-066: USB-Ethernet/debug-mode map and Speech/DSI 48925 target; static
  claims verified; usbDLink0 live test open.
- F-067: `fw-debug-mode.service` is enabled in 130.026.001 EVFS; correction to
  the orphan-unit claim.
- F-068: cemck offers an experimental USB-stick exploit and emulator/UI hooks;
  unverified, artifacts/target details missing, requests a donor unit.
- F-069: Xander comment 23 raises the `kisurecovery` root script-execution
  lead; `system`/`popen`, `timeout -t 120 /bin/sh` and root trigger units are
  confirmed statically, but USB reachability/signature bypass is unproven.
- Q-022: DSI/speech listeners and reachability on `usbDLink0`/eth0.
- Q-023: Online ISTA/AOS F028 L5 signing feasibility.
- Q-024: What exploit/artifacts cemck has, for which branch/unit, and whether
  it provides root or only a CarPlay UI/emulator frontend.
- Q-025: Can an unsigned USB/SWUP path populate `/aufs/kisu/install_area` or
  trigger `kisurecovery` so that `timeout -t 120 /bin/sh <dir>/<name>`
  executes an attacker-controlled filename/script as root?
- N-022: Run the usbDLink0 test once the car is online with a supported
  adapter.
- N-023: If a listener appears, capture the DSI handshake/port assignment and
  investigate the Speech 48925 root target.
- N-024: If the owner approves, privately request and review cemck's
  artifact/target/donor details on a bench; do not test unknown payloads on the
  26 car.
- N-025: Disassemble `kisurecovery` around the timeout//bin/sh command
  construction, map how `/aufs/kisu` is mounted/populated and whether filenames
  or condition logs are attacker-controlled, and determine if an unsigned USB
  update can reach it without a SWUP signature bypass. Validate only on a
  bench/donor before any 26-car test.

## 9. Evidence inventory

- `references/github-xander-issue-1-2026-12-28.md` - refreshed snapshot,
  comments 1-23 (comment 15 edited version; comments 17-23 added).
- `references/xander-issue1-2026-12-28-evidence/issue1.json` - raw issue API
  metadata (23 comments, updated 2026-12-28T21:57:13Z).
- `references/xander-issue1-2026-12-28-evidence/issue1-comments.json` - raw API
  comments, all 23.
- `references/xander-issue1-2026-12-28-evidence/comment21-attachments/` - the
  three public PNG attachments from comment 21.
- `references/xander-issue1-2026-12-28-evidence/comment23-kisurecovery-verification.txt`
  - static verification of the `kisurecovery` command/imports/root triggers.
- `references/xander-issue1-2026-12-28-evidence/issue1-snapshot-before-2026-12-28T1550Z.md`
  - previous 16-comment snapshot, preserved for diffing.
- `references/xander-issue1-2026-12-28-evidence/26-asset-verification.txt` -
  commands and selected outputs used to verify the new claims.
- `references/xander-issue1-2026-12-28-evidence/SHA256SUMS.txt` - checksums
  for the evidence directory.
- Earlier live evidence for the high-port RST scan:
  `reports/CAR26-HYBRID-SURFACE-2026-12-28.md` section 2.
- Previous DSI/port static analysis:
  `docs/highports-und-eq-2026-12-25.md`.

## 10. Non-claims and caveats

- Comment 22 is an existing public request from the project account; this
  mirroring/update step made no public post or edit.
- The 130.011 unit details are taken from the public comment and were not
  independently verified because no 130.011 assets are in this workspace.
- Xander's 110.x measurements, online ISTA/AOS signing and any usbDLink0 port
  results are not yet available.
- cemck's USB-stick exploit and emulator/UI hooks are unverified; only a
  comment and three UI/test-pattern images were provided, with no binaries,
  source, target branch or recovery plan.
- Xander's `kisurecovery` remark is a static hypothesis. The command prefix,
  imports and root triggers are verified, but unsigned USB reachability,
  filename control and signature bypass are not proven. Do not test this on the
  26 car.
- Speech 48925 `system()` reachability is unproven; the import and
  `CHBJobExecutor::execute` references are static facts only.
- The 26 car was offline at verification time; the `usbDLink0` live scan has
  not been performed. Do not claim a high-port listener on 26.
- Credentials are kept under `secrets/` and are not repeated in this report or
  the knowledge database.
