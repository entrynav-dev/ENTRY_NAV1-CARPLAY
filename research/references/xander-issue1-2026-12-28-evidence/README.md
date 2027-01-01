# Xander issue #1 new comments - private evidence (2026-12-28)

Source:
<https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1>

Captured 2026-12-28 21:37 UTC, refreshed at 21:45 UTC and again at 22:00 UTC
(23:00 CET); 23 comments at final capture. Public GitHub content; mirrored privately for
analysis. Comment 22 was already posted under the project account; this
mirroring step made no new public post.

Full analysis:
[`reports/XANDER-ISSUE1-UPDATE-2026-12-28.md`](../../reports/XANDER-ISSUE1-UPDATE-2026-12-28.md).

## New activity since the 16-comment snapshot

- New comments 17-20:
  - `8158784945` ulascansenturk (2026-12-28T17:37:16Z): 130.011.001 F30 318i
    read-only ENET data point; HWEL 000019F7 004.003.003, BTLD 130.011.001,
    CAFD 00000DED 003.015.037; 21-record SVK; UDS surface; offers TRACE/HUTR
    coding dump.
  - `8158954678` GoelBiju (2026-12-28T17:43:38Z, edited 17:44:04Z): follow-up
    questions on coding/programming session seeds and L5/debug mode.
  - `8159258043` XanderSDK33 (2026-12-28T17:54:59Z): confirms TRACE/HUTR,
    F028 gate, T20 and SWFL corrections; promises 110.x measurements; notes
    online ISTA/AOS is the only possible L5 signer; claims `fw-debug-mode.service`
    is an orphan unit.
  - `8164349292` XanderSDK33 (2026-12-28T21:08:10Z): USB-Ethernet/debug-mode
    map; 96-ethDLink, startNET, asix gating, firewall ports; Speech/DSI 48925
    root target and usbDLink0 live-test question.
  - `8165254460` cemck (2026-12-28T21:43:56Z): offers an experimental
    USB-stick exploit plus emulator/frontend/UI hooks and asks Xander for a
    restorable donor unit; three 800x480 PNG attachments show an iDrive
    Apple CarPlay menu, an Apple CarPlay menu and a color-bar test pattern.
    No binaries, source, target branch or recovery plan are included.
  - `8165323376` lerngaertenforchheim (2026-12-28T21:46:37Z, edited
    21:49:58Z): public request to cemck to send the exploit so the project's
    testing unit can test it.
  - `8165589445` XanderSDK33 (2026-12-28T21:57:13Z): asks cemck about entry
    point, firmware scope (110.x/130.x), recovery path and sharing; flags
    `kisurecovery` scanning `install_area`/`active_area` and running
    `timeout -t 120 /bin/sh <dir>/<name>` as a possible unsigned recovery
    path; notes PR #3 is merged and that the 110.x unit is a daily driver.
- Comment 15 (GoelBiju) was edited again at 17:45 UTC. The visible body change
  vs the previous snapshot is the spelling "consistant" -> "consistent"; no
  technical content changed.

## Files

| File | Purpose |
| --- | --- |
| `issue1.json` | Raw GitHub API issue metadata at capture (20 comments, updated 2026-12-28T21:08:10Z) |
| `issue1-comments.json` | Raw GitHub API array of all 20 comments (bodies, authors, IDs, timestamps, URLs) |
| `issue1-snapshot-before-2026-12-28T1550Z.md` | Previous 16-comment mirror from git, kept for diffing |
| `26-asset-verification.txt` | Commands and selected outputs used to verify the new claims against 130.026.001 assets |
| `comment23-kisurecovery-verification.txt` | Static verification of Xander's `kisurecovery` lead: `system`/`popen` imports, command prefix, install/active-area strings and root trigger units; USB reachability/signature bypass remains unproven |
| `comment21-attachments/image1.png` | 800x480 iDrive-style Multimedia > Apple CarPlay screenshot from comment 21 |
| `comment21-attachments/image2.png` | 800x480 Apple CarPlay menu screenshot (Pair demo iPhone / CarPlay settings / Check USB iPhone) |
| `comment21-attachments/image3.png` | 800x480 color-bar test pattern with timer from comment 21 |
| `SHA256SUMS.txt` | SHA-256 checksums for this directory's files |

The refreshed 20-comment snapshot is at
`references/github-xander-issue-1-2026-12-28.md` in the main references tree.

## Verification summary

- `fw-debug-mode.service` is enabled in our 130.026.001 EVFS: a symlink exists
  at `lib/systemd/system/multi-user.target.wants/fw-debug-mode.service ->
  ../fw-debug-mode.service`; it runs `/bin/debug_mode_manager automatic` at
  boot. Xander's orphan-unit claim is likely due to dropped symlinks in his
  extractor. This does not create a debug/SSH coding flag.
- `96-ethDLink.rules` and `startNET.sh` confirm usbDLink0 naming and static
  192.0.2.2/24 for DUB-E100/AX88772B; `asix.ko` is present and the
  debug_mode_manager symbols support the mode-dependent asix logic.
- `fw-field-hyb-mode-v4` allows 3490, 3804 TCP/UDP and 3806 on eth0/usbDLink0
  plus the 13 interface-agnostic DSI high ports (including 48925); no port 22.
  `fw-debug-mode-v4` adds TCP 22 on usbDLink0/eth0 through the debug chains.
- `HBSpeech.service` runs `/opt/speech/Speech` as root; the binary imports
  `system@GLIBC_2.4` and references `CHBJobExecutor::execute` and
  `CHBComponentRegistry::doExportTCPIP`. Reachability from a DSI request to
  `system()` is not established.
- Our earlier live scan over 26 internal `eth0` included all 13 high ports
  including 48925 and returned RST; only 3490 was open. `usbDLink0` has not
  been tested. At 22:39 CET the car was offline (3490 timeout; DHCP helper had
  ended), so no new live scan was possible.
- Comment 23 raises a new static lead: the root `/sbin/kisurecovery` binary
  imports `system`/`popen` and contains `/usr/bin/timeout -t 120 /bin/sh `,
  `/aufs/kisu/install_area` and `/aufs/kisu/active_area`; root services invoke
  it when KISU condition logs exist. The command prefix/imports/triggers are
  confirmed, but unsigned USB reachability, filename control and signature
  bypass are not proven. PR #3 is merged (`merged_at=2026-12-28T17:54:57Z`).

No passwords, private keys or VINs are included. The meta-level root
credential remains in `secrets/CAR26-CREDENTIALS-2026-12-28.md`.
