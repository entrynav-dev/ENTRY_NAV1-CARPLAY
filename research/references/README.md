# Referenzen – unveränderte Snapshots

Stand **30.12.2026**. Diese Kopien dienen der Offline-Recherche. Die Originale liegen auf GitHub; Lizenzen stehen in den jeweiligen `LICENSE`-Dateien. Nichts hier ist zum Installieren auf einer Headunit freigegeben.

## Vollständige Quell-/Doku-Snapshots (Codeload-ZIP, `main`)

| Verzeichnis | Upstream | Commit (GitHub API am 20.12.2026) | Lizenz |
|---|---|---|---|
| `SimonRenggli1-entrynav1-carplay/` | <https://github.com/SimonRenggli1/entrynav1-carplay> | `65d494a736a34c15d68a7163cd90b93fb477a883` (18.12.2026 23:30 UTC) | GPL-3.0-only (LICENSE im Snapshot). Submodul `upstream/entry-carplay` ist im ZIP nicht enthalten. |
| `Tsherkin-bmw-entrynav-android-auto/` | <https://github.com/Tsherkin/bmw-entrynav-android-auto> | `64bf0cf25234ee77a965b7f7810b86a3f4ac2832` (09.12.2026 05:36 UTC) | siehe `LICENSE`/NOTICE im Snapshot (Projekt nennt GPL-3.0) |
| `upstream-entry-carplay/` | <https://github.com/deathwalker80/entry-carplay> | `637722835c5cda204836dbd355da1f1bbc888946` (20.12.2026, HEAD) | Kern GPL-3.0-only; `hmiapp/` eigenständig **PolyForm Noncommercial 1.0.0** (nicht als GPL vermarkten/weiterlizenzieren). Vollständiger Tarball inkl. upstream `cp_usb.c`/`hmiapp`; 18.138 Zeilen in `src/*.c/*.h`. |
| `xander-sdk33-2026-12-24/` | <https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering> | `2434a803685abef135acd8574db41e6eea55e67f` (22.12.2026 08:58 +0100) | **keine Lizenzangabe** (GitHub-API license null). Nur README.md (427 Zeilen, SHA-256 `a589fdb2...`) + 7 Teardown-Bilder; die Bilder lagen upstream im Repo-Root und wurden hier aus `images/` in den Ordner-Root verschoben. `QUELLE.md` dort. |
| `mahmoodali-entrynav1-carplay-2026-12-24/` | <https://github.com/mahmoodali-01/entrynav1-carplay> | `b635db68c363c46df31a41ae3d3b93de97d468c0` (23.12.2026) | **MIT** (LICENSE im Snapshot). README, LICENSE und 17 Dateien unter `docs/` (`CAPABILITY-AUDIT.md`, `STATIC-ANALYSIS.md`, `HARDWARE.md`, ...); `QUELLE.md` dort. Kein Code, kein Installer. |

## Web-Snapshots (nur relevante READMEs/Issues, per GitHub API/raw)

| Datei | Quelle |
|---|---|
| `web-snapshots/issue-68-entrynav1-porting.md` | <https://github.com/JayJay3071/nbt-android-auto/issues/68> (Body + alle Kommentare per API) |
| `web-snapshots/issue-90-entrynav1-terminal-access.md` | <https://github.com/JayJay3071/nbt-android-auto/issues/90> |
| `web-snapshots/issue-15-entrynav1-out-of-scope.md` | <https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/15> |
| `web-snapshots/issue-1-hardware-identification.md` | <https://github.com/SimonRenggli1/entrynav1-carplay/issues/1> |
| `web-snapshots/deathwalker80-entry-carplay-README.md` | <https://github.com/deathwalker80/entry-carplay> (Commit `637722835c5cda204836dbd355da1f1bbc888946` am 20.12.2026) |
| `web-snapshots/oguzkarcan-EntryNav2-CarPlay-README.md` | <https://github.com/oguzkarcan/EntryNav2-CarPlay> (Commit `c6c75ae3fad2505fec74f674e8d9ea390193227c`) |
| `web-snapshots/entry-plus-README.md` | <https://github.com/deathwalker80/entry-plus> (Commit `2610cc688ea38e4f99079a4d54b7f41b352f09ca`) |
| `web-snapshots/bw0711-nbt-evo-wired-carplay-README.md` | <https://github.com/bw0711/nbt-evo-wired-carplay> (Commit `308694767d6785623a451f6bc34e4097ce4941f0`) |

## Offizielle BMW-Update-Readmes (20.12.2026)

- `bmw-official-updates/README.md` + `Readme_UPD07041_en.txt`, `Readme_UPD07044_en.txt`, `Readme_UPD07052_en.txt` – Textauszüge der PDFs über r.jina.ai; Quellen-URLs und Einordnung dort. Laut BMW „Software Update for External Devices – Multimedia and Telephone“, kein Headunit-OS-Image.

- **NW-Agency-SSH-Produktseite (22.12.2026):** `nw-agency/` – Markdown- und Shopify-JSON-Spiegel der Seite nw-agency.de/products/aktivierung-ssh-port-fur-headunit-bmw-nbt-evo (40 EUR, NBT/NBT Evo/EntryNav/EntryEvo; via r.jina.ai, direkter curl 429); Einordnung in `README.md` dort.

- **Original-Binaries + Analyse:** `bmw-official-updates/upd07041-analysis/` – `UPD07041.bin`, `UPD07044.bin`, `UPD07052.bin`, `SHA256SUMS.txt`, `download-metadata.txt`, Manifeste/Configs, `analyze_updates.py`, Reports (`README.md` dort; 66 ELF, ECU=EntryNav; keine OS-/Rootfs-/CarPlay-Bestandteile).

- **FCC-/Marelli-Spezifikation:** `fcc/RX2EN2_Technical_Specifications_EN2.txt` + `fcc/README.md` – Textauszug der 145-seitigen Rev-1.00-RFQ-Spec von 22.05.2015 (via r.jina.ai; 196.695 Bytes). Belegt u. a. nVIDIA ESoC3, 1 GB DDRII, 512 MB SLC NAND + optional 16 GB MTFC16GEK, Apple-Authentication-Chip (Basis-Tabelle), optionalen MPC5668-Debug-UART (MAX3221E/RS-232, Fakra-Pin 11 RX / 14 TX) und SAF7741HV/Dirana II.

- **EdiabasX-SGBD-Doku `entrynav.prg`:** `ediabasx/entrynav-sgbd-doc.html` + `ediabasx/README.md` (Quelle: emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/, Abruf 20.12.2026; 948.664 Bytes, SHA-256 im README).

## Reddit-Snapshots (Arctic Shift/PullPush, 20.12.2026)

- `reddit/1x0q2k1-hacking-2016-f56-mini-head-unit.md` (+ `-post.json`, `-comments.json`) – r/CarHacking, MINI F56 Visual Boost, UART/Shell-Behauptung
- `reddit/1ycdyte-entrynav1-embedded-linux.md` (+ JSON) – r/CarHacking, EntryNav-1-Recherche von `its-tonyy`
- `reddit/1yj6161-entrynav2-wired-carplay-reddit.md` (+ JSON) – r/CarHacking, EntryNav2-Thread mit EntryNav-1-Frage in den Kommentaren
- `reddit/1x094vg-modifying-mini-visual-boost-software.md` (+ `-post.json`, `-comments.json`) – r/MINI, 7.10.2026, 2016 F56 Visual Boost, kein Navi; Referenzbild-Link (nicht eigenes Foto), Touchstatus nicht genannt
- `reddit/1ycdz28-post.json` – Kreuzpostierung in r/hardwarehacking (keine Kommentare im Archiv)
- `reddit/1ypowoe-bmw-entrynav1-carplay-reddit.md` (+ `1ypowoe-post-comments.json`) – r/hardwarehacking, 20.12.2026, eigener Post von u/MastodonParty9065; Stand 22.12.2026: 13 Kommentare (3 versteckt nachgeladen), neue NW-Agency-/SSH-Lead-Diskussion siehe `nw-agency/`

Die Roh-JSONs enthalten öffentliche Reddit-Metadaten (Autoren-Handles, Zeitstempel, Score). Reddit blockte direkte Abrufe; Quelle ist die Arctic-Shift-API, ergänzt durch PullPush für Textabgleich.

## Kontakt- und Tool-Archiv (23.12.2026)

- `contact-2026-12-23/` - 37 Dateien eines externen EntryNav-Kontakts (spanisch): F101 der Kontakt-HU (130_008_003), F028/Gateway-Gate, Maintenance-Telnet, UPD07032-Analyse. Keine eigenen Bytes; Folgedokumente 28/28a-c/38 fehlen. Einordnung: `../docs/kontakt-2026-12-23-einordnung.md`.
- `bavarian-ssh-client-2026-12-23/` - Website `page.html`, NBTApps-Seite, Linux-ELF (Rust, ENET/HSFZ-Client, `nbtagent`), Android-APK, Windows-/macOS-ZIP, `SHA256SUMS`; Einordnung in `README.md` dort. Seite: oeffnet SSH bis Neustart, nichts persistiert; keine EntryNav-1-Zusage.

## CarPlay-Freundesquellcode (27.12.2026)

- `entrynav-ccap-2026-12-27/` - vom Nutzer geliefertes Quell-ZIP `entrynav-ccap(1).zip`, SHA-256 `c278c5c5e697148517ab238372aead57e934ef206fbcb68e0fbd6e026d31b8ec`; 71 Textdateien, 34.745 Zeilen, keine Binaerdateien, Firmware, Schluessel oder Zertifikate. Enthaelt Python-CarPlay-Empfaenger/Simulator, Windows-/WSL-USB-Schicht, C99-Kern und EntryNav1-HMI-Plugin sowie ein SSH-Memo. ZIP-Kommentar nennt Commit `132481008254bbff7c4331876202d5c78150a05d`; kein oeffentliches Repository gefunden. Ablage, Tests, Lizenzvorbehalte: `entrynav-ccap-2026-12-27/QUELLE.md`; Review: `../reports/ENTRYNAV-CCAP-REVIEW-2026-12-27.md`.

## EntryNav v7 field reports (28.12.2026)

- `entrynav-v7-2026-12-27/` - two Spanish reports supplied on 28.12.2026:
  `PLAN_CARPLAY_ENTRYNAV1_2026-12-27.md` (SHA-256 `9ebe6b48...`) and
  `INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md` (SHA-256 `7075c0d8...`).
  Added 2026-12-28: field clarifications for the manual 30 s button restart
  after the v7 white screen, the fact that the project lead knows no separate
  master report, and about 20 stick iterations with frequent restarts and no
  usable shell; restart timing varied (about 8 s, 45 s or no restart). The
  INFORME update note cites
  `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` for v5-v7, the
  HBMost/MSR crash and the v8 plan; the supplied material is treated as
  complete. Neither source contains the root password. Analysis:
  `../reports/ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md`.

## EntryNav v7 field answers (28.12.2026)

- `entrynav-v7-2026-12-28-field-answers/` - 16 English text updates and the
  white-screen photo supplied on 28.12.2026, with `README.md` index and
  `SHA256SUMS`. Text 5 is missing. They add the v5 60-second timeout and
  reboot loop, field-mode firewall details (3806 on `eth0`, OUTPUT DROP
  except 80, 81 and 3804 UDP, port 22 debug-only), the unresolved v1 proof
  conflict, the HBMost SIGABRT mechanism and HBS/HBSHARE plus sshd notes.
  Analysis: `../reports/ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md`.

## GitHub issue snapshot (28.12.2026)

- `github-xander-issue-1-2026-12-28.md` - public snapshot of XanderSDK33's
  EntryNav1 issue #1 (16 comments, created 21.12.2026, updated 28.12.2026
  15:50 UTC) with the F028 field confirmation, the HUTR/get_coding_flags
  discussion, the TedWu716 130.008.003 unit, PSdZData notes, root-hash
  search status, GoelBiju's comment 15 (successful DES crack, field-mode
  question, edited 15:32 UTC for the ulascansenturk/entrynav1-recon link) and
  our reply in comment 16. SHA-256
  `b30d8a422fd2f68e99cab57f60ab60f291e6032d3f8ef6f561ff1e0f65829dd5`.
  Treat as public external data. Analysis and structured status:
  `../knowledge/FINDINGS-DB-2026-12-28.md`.
- `github-xander-issue-2-2026-12-28.md` - public snapshot of issue #2 (Tesla
  Model S MCU1 VCM pinout lead and the HasAppleAuth question; 2 comments
  incl. our reply), SHA-256
  `6ba280dc91869d995b7ce8962383fe8159babd9fdfd1336a10b4ad1ee0007f50`.
  The current Xander repo README was accessed on 28.12.2026 and is cited in
  the findings database as a URL source (`S17`).
- `xander-sdk33-2026-12-28/README.md` - full current public README at commit
  `d0e9125` (462 lines), SHA-256
  `6c5f2a7cfe770c907e6e78c8837f4653f313db16b73d0f96b15b0a86a417b596`.
  Older teardown snapshot with images: `xander-sdk33-2026-12-24/`.
- `xander-public-pr-3-2026-12-28/` - mirror of the public-safe `findings/`
  docs from PR #3 (fork commit `432a131`), with `QUELLE.md` and hashes.
- `xander-public-actions-2026-12-28.md` - index of the public PR and issue
  replies (URLs, timestamps, what was said).

## GitHub issue #1 comments 24-26 (29.12.2026)

- `github-xander-issue-1-2026-12-29.md` - full readable 26-comment public
  snapshot (SHA-256 `0491632a...ad6f4f`). Comments 24-26 add TedWu716's
  130.008.003 variant/HMI mapping question, DjSpacies' live 130.026.001 F25
  read (CAFD 003.015.041, HUTR 0x00 -> 0x01 by normal NCD) and GoelBiju's
  conditional root-hash offer. Raw API data:
  `xander-issue1-2026-12-29-evidence/`. Analysis:
  `../reports/ISSUE1-COMMENTS-24-26-2026-12-29.md`. Public external data;
  no public post from this project.

## GitHub issue #1 comments 27-29 and Xander README (29.12.2026 evening)

- `github-xander-issue-1-2026-12-29-evening.md` - full 29-comment public
  snapshot (captured 18:31 CET). New: comment 27 asks whether the DUB-E100
  is B1 vs D1; comment 28 reports an 010.x F30 320i unit as HU_NBT with
  HWEL 000019F7/BTLD 00001ABA 010.011.013/MV 010.012.001; comment 29
  announces Xander's README progress update. Raw API data:
  `xander-issue1-2026-12-29-evening-evidence/`. Analysis:
  `../reports/ISSUE1-UPDATE-2026-12-29-EVENING.md`.
- `xander-sdk33-2026-12-29/` - latest Xander README at commit `8aafe66`
  (SHA-256 `d138d3da...ab647`), its diff from the 2026-12-28 mirror and
  `QUELLE.md`. The new bottom section covers FIS as a detector, hybrid
  mode/root Speech candidate, KISU's second control-command extraction
  path, and AA coding being ruled out. The posted findings files are
  unchanged. Public external data; no public post from this project.

## GitHub issue #1 comments 30-32 and Mathis MINI CarPlay lab (29.12.2026 late)

- `github-xander-issue-1-2026-12-29-late.md` - full 32-comment public snapshot
  (captured 20:17 CET). Comments 30-32 announce Mathis Verleye's MINI F55
  EntryNav1 CarPlay research repository, praise it, and invite contact. Raw
  API data: `xander-issue1-2026-12-29-late-evidence/`. Analysis:
  `../reports/MATHIS-MINI-CARPLAY-LAB-2026-12-29.md`.
- `mathis-mini-entrynav1-carplay-2026-12-29/` - complete public repo tree
  (without `.git`) at commit `bf2d173` (GPL-3.0, single commit, 78 files),
  with `QUELLE.md` and per-file `SHA256SUMS.txt`. Paused prototype: real
  Mac+iPhone CarKit/iAP2 to `AA00`; MFi auth/projection/HU runtime blocked;
  USB/NCM fixtures, QEMU ARM lab, H.264/RTSP lab, negative artwork timing
  experiment. No firmware, vendor libraries, keys or raw captures included.
  Public external data; no public post from this project.

## GitHub issue #1 comments 33-44 and Casto Flasher (29.12.2026 night)

- `github-xander-issue-1-2026-12-29-night.md` - full 44-comment public
  snapshot (captured 22:57 CET). New: public root-password posting
  (comments 41-42), Xander withholding newer 110.x work (33), L5/SWE
  signing claims and the Casto Flasher link (36, 38-40), moreply's hardware
  offer to cemck (43-44). Raw API data and provenance:
  `xander-issue1-2026-12-29-night-evidence/`. Analysis:
  `../reports/ISSUE1-UPDATE-2026-12-29-NIGHT.md`. Public comments now contain
  the root password; this repo remains private.
- `castoflasher-2026-12-29/` - public pages of castoflasher.com (homepage,
  compatibility, sitemap, robots) fetched 22:58 CET, with a notes README and
  SHA256SUMS. Public site shows a consumer feature store (Remote Start, Top
  Speed Limiter, CarLink for NBT/CIC); no EntryNav1, CarPlay, L5 or SWE
  Creator claim found. No purchase or contact; claim remains unverified.

## GitHub issue #1 comment 45 (30.12.2026 early)

- `github-xander-issue-1-2026-12-30-early.md` - full 45-comment public
  snapshot (captured 03:00 CET / 02:00 UTC). New comment 45 by
  `jackreddehase-collab` (00:30:30Z): self-reported US-spec BMW 320i F30 LCI
  (built February 2016), no navigation, original 6.5-inch screen,
  `MV-130.008.020`; offers hardware info/configuration comparison/testing
  with Windows laptop, ENET cable and USB-C iPhone; asks for contact.
  Comments 1-44 unchanged; no external artifact linked. Raw API data and
  provenance: `xander-issue1-2026-12-30-early-evidence/`. Analysis:
  `../reports/ISSUE1-UPDATE-2026-12-30-EARLY.md`. `MV-130.008.020` is
  locally documented as an official UPD07044 target (EntryNav
  multimedia/telephone application update, not OS/rootfs or CarPlay); the
  comment is a possible read-only 130.008.x data point, not an access or
  CarPlay result. F-089, S79/S80, U13, Q-042/N-042. No reply/contact; no
  write test on a daily driver.

## GitHub issue #1 comments 46-49 and public EVFS repos (30.12.2026 afternoon)

- `github-xander-issue-1-2026-12-30-afternoon.md` - full 49-comment public
  snapshot (captured 15:00 CET / 14:00 UTC). New comments 46-49: SirNumb's
  ESP32 USB-gadget probe (ASIX/D-Link do not bind in field/hybrid; only
  SMSC LAN9512, PL2303, CDC-ACM; 0 RX); SirNumb and Eigirdas link
  `BimmerSLO/entrynav1`; GoelBiju credits BimmerSLO and says the working
  method is EVFS patching requiring flashing for 130.026.001, links
  `GoelBiju/entrynav-research`. Raw API data/provenance:
  `xander-issue1-2026-12-30-afternoon-evidence/`. Analysis:
  `../reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md`. F-092/F-093,
  S83-S85, U14-U16, Q-044/Q-045, N-045/N-046. No reply/contact; no flash or
  third-party tool run.
- `github-xander-issue-1-2026-12-30-evening.md` - follow-up 18:00 CET
  capture of the same 49 comments; only comment 49 (GoelBiju) was edited at
  14:24:47Z to add that other-firmware builds are untested and that PSdZData
  + root password are currently required. Raw data/provenance:
  `xander-issue1-2026-12-30-evening-evidence/`. S86.
- `bimmerslo-entrynav1-2026-12-30/` - MIT mirror of
  `BimmerSLO/entrynav1` at `caa2486a...`, 25 files: EVFS builder/UDS/GUI for
  three `SWFL_00002465` versions; only 130_026_001 bench-verified. No
  firmware/keys/passwords; release v1.0.0 binaries not downloaded. QUELLE.md
  and SHA256SUMS inside.
- `goelbiju-entrynav-research-2026-12-30/` - mirror of
  `GoelBiju/entrynav-research` at `a0983471...`, 34 files, no license: two
  developer units, coding/SVK side effects, residual flash-mode display
  cleanup, open stock-restore/F101 TYPE_46, NBT Evo repo assessment.
  QUELLE.md and SHA256SUMS inside.
- `vandelayautollc/nbt-evo-reversing` (commit `e967503`) is the NBT Evo
  reversing repo assessed by GoelBiju; it is NBT-Evo-specific (FSC public-key
  replacement, `starter.cfg`/`OPT_DEBUG`, NBT flash/auth material) and is not
  mirrored here. It is not linked to the working EntryNav1 EVFS method.

## Private SWFL-mod SSH lead (29.12.2026 night)

- `swfl-mod-lead-2026-12-29/` - private-chat screenshot supplied by the
  project owner (1388 x 550 WebP, SHA-256 `0e240eb7...7f4d69`), verbatim
  transcript, provenance and SHA256SUMS. An unnamed contact relays (and
  guesses) that a third person got SSH open via a "swfl mod trick",
  probably modifying SWFL files and "the hash", and then corrected "half
  bricked the files" to "bricked his device". No branch, SWFL ID, command,
  log, SSH proof or recovery. Analysis:
  `../reports/SWFL-MOD-SSH-LEAD-2026-12-29.md`. Unverified lead only.

## EVFS debug patch + UDS flash + SSH root claim (29.12.2026 ~23:21-23:32 CET)

- `evfs-debug-patch-ssh-claim-2026-12-29/` - three raw screenshots of a
  WhatsApp group-call screen share (SHA-256 `2d14dfee...50524c`,
  `a63602fd...d5da` and `3017eec0...e8f6b`; contain personal call/chat UI
  identifiers and in the third a notification, private only),
  technical-text-only crops, verbatim transcript, provenance and
  SHA256SUMS. The report claims an EVFS `debug_mode_manager-3.9.0` patch at
  `0xAC20`, UBIFS/UBI/LZMA SWFL rebuild, a "captured EntryNav1 UDS flash
  sequence" (~1,238 s), then SSH 22 / DLT 3490 open and `uid=0(root)`. The
  third screenshot additionally shows the "rebooted once after the patch and
  SSH came back" persistence line. Exact old patch bytes and debug-branch
  semantics were verified in our 26 binary; flash/SWE acceptance and live
  outcome are unverified. `USER-CONTEXT.md` records the project owner's
  second-hand toolchain statement (~23:32 CET): NBT Evo reverse-engineering
  GitHub project, E-Sys rejection, direct DeepSeek connection, PSdZData;
  `GITHUB-REPO-SEARCH-2026-12-29.md` records the inconclusive repo check.
  Analysis: `../reports/EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md`. No flash
  or public post.

## Answers from Tony's 08 field car (29.12.2026)

- `other-owner-answers-2026-12-29/` - private archive of the two raw answer
  files, `README.md` and `SHA256SUMS.txt`:
  `ANSWERS-FOR-OTHER-OWNER-2026-12-29.md` (first 72 IDs, SHA-256
  `f8eff76e...2635ff7`, defective/truncated HF-01) and
  `ANSWERS-REMAINING-TONY-2026-12-29.md` (T-01..T-20 plus the complete
  213-file manifest, SHA-256 `db85773d...ac6f0e`). Produced by the 08 side's
  AI operator for Tony on Reddit's 130.008.003 car. Owner approval and file
  transfer are pending; the corrected 72-ID file (`8ca8d376...`) is not yet
  received. Analysis:
  `../reports/TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md` and
  `../reports/OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md`. Server handoff:
  `../docs/00_SERVER-UEBERGABE-2026-12-29.md`.

## Tony requested-files delivery ENTREGA_USB_08_2026-12-29 (received 30.12.2026)

- `entrega-usb-08-2026-12-29/` - owner-private working set requested on
  2026-12-29, delivered 2026-12-30: original zip (3,264,195 bytes, SHA-256
  `d2edcc90...b0a9`), extracted files, `MANIFEST.csv`, local
  `VERIFICATION-2026-12-30.txt`, `ZIP-SHA256SUMS.txt`.
  - `base/`: shared raw/USB HFS+ base pair (`6c4d99dd...` / `6178b241...`).
  - `v19/`: v19 raw image, metadata, monitor and USB writer.
  - `v1-v9/builders/`: nine sanitized builders (paths replaced with
    `C:\ENTRYNAV_WORK`; hashes differ from Appendix A).
  - `core-08/`: corrected 72-ID answers (`8ca8d376...`), 08 `vmlinux.elf`,
    `main_kernel.config`, ROP report, raw CAFD NCD (`32ec78e6...`, HUTR=0).
  All 21 MANIFEST rows verified; v19 and all nine v1-v9 builders reproduce
  their documented raw/USB hashes. 198 of the 213 manifest originals still
  missing. Report: `../reports/TONY-ENTREGA-USB-08-2026-12-29-REVIEW.md`.

## Tony HFS+ USB v19 package (29.12.2026 build, received 30.12.2026)

- `tony-hfsplus-v19-2026-12-29/` - the 08 side's v19 USB package,
  reference material only:
  - `build_workqueue_v19_probe.py` (8,871 bytes, SHA-256
    `3cfdfce2a1b8afa3234c41a2017e7d8a667935c0a8e976272028f411182bd879`);
  - `README.md` (original Spanish, 3,835 bytes, SHA-256
    `84836917f1a784fdafa4817c2c17170aa240c684a0bd641a76da32507c6fef79`);
  - `usb_hfsplus_cve2012_2319_probe_workqueue_v19_directfw_nc65200_newuuid_2026-12-29.usb.img`
    (9,437,184 bytes, SHA-256
    `b6410350ef69c284d840137b8ace857594664aff233aef0a8131580a26d95e3a`);
  - `ANALYSIS.md` (local static review), `SHA256SUMS.txt`.
  Offline build only; no field result. Missing base raw/USB pair,
  metadata JSON, raw image, monitor and USB writer are listed in the
  analysis. Report: `../reports/TONY-V19-HFSPLUS-PACKAGE-2026-12-30.md`.

## CAFD 00000DED evidence pack (28.12.2026)

- `cafd-00000ded-2026-12-28/` - proof for the Goel CAFD/debug-mode claim:
  - `untrimmed_00000DED.tsv.gz`, SHA-256 `471aa582...da281`, from
    `shamair28/OpenCAFDMap` (MIT, commit `00661bd77844a789da4b8b6f68fd9fbb83bd8db5`):
    BMW's untrimmed CAFD names show group 3004 (`SYSTEM_EINSTELLUNGEN`) byte
    0x0B as `TRACE`, values `00=nicht_aktiv`, `01=ext_tracing`,
    `02=int_tracing`; no debug/SSH coding function in 00000DED.
  - `CAFD_00000DED_003_012_025.ncd`, SHA-256 `6c4aa261...c6d3989`, from
    `DAviS0d/BMW-NBT-Emulator` commit `6a7efd89...` (NBT CAFD 3.12.25,
    generic VIN, included there with the owner's consent): layout check only;
    it has a full 150-byte group 3004 and `0x30040B = 0x00`.
  - `README.md` in the pack gives provenance, hashes and the script call.
  - Analysis: `../knowledge/CAFD-TRACE-HUTR-2026-12-28.md`; check:
    `scripts/verify_cafd_trace.py`.


- `car26-2026-12-28-evidence/` - 26-car live test evidence (TRACE read/write,
  ENET DHCP, two DLT boot-race logs, raw 45 s DLT boot capture and timeline,
  warmup-only follow-up capture, original coding backup with VIN). Context:
  `../reports/CAR26-ENET-DLT-2026-12-28.md` and
  `../reports/CAR26-HYBRID-SURFACE-2026-12-28.md`.
- `tool32-2026-12-28/` - screenshots of the workspace Tool32 run in the
  Parallels Windows 11 VM; context: `../reports/TOOL32-WINDOWS-VM-2026-12-28.md`.

## Fremde Foren-/Webinhalte

CarTechnology, FCC, EET China und Drive2 sind **nicht** als Volltext gespeichert, weil die Seiten Cloudflare/403 oder ihre Bildhosts der Sandbox nicht zugänglich waren. Zitate, Suchindex-Snippets, URLs und Abrufstatus stehen in [`docs/quellen.md`](../docs/quellen.md). Die Snapshot-READMEs anderer Projekte dürfen wegen ihrer jeweiligen Lizenzen nur im Rahmen dieser Lizenzen weiterverwendet werden.
