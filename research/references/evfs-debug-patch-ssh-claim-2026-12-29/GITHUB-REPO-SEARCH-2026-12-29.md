# GitHub repository check for the "NBT Evo reverse engineering" context

Date: 2026-12-29, about 23:35-23:40 CET. Purpose: try to identify the public
GitHub project the project owner referred to when describing the operator's
toolchain for the EVFS patch (see [USER-CONTEXT.md](USER-CONTEXT.md)).

This was a **repository search only** using the public GitHub search API and
README/HEAD checks. It did not use authenticated code search and is not an
exhaustive survey. Search rate limits were reached during the broader scan;
results below are what was visible before that.

## Queries and result counts

| Query | Total repositories | Notes |
| --- | --- | --- |
| `NBT Evo reverse engineering` | 2 | `Bareisss/bmw-nbt-evo-hdd-password`, `plujesz/bmw-f48-evo-lelv-linux-headunit-re` |
| `NBT EVO reverse` | 2 | Same two repositories |
| `EntryNav EVFS` | 0 | - |
| `EntryNav1 reverse engineering` | 1 | `XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering` |
| `NBT EVO PSdZData` | 1 | `nbte-online/nbte-emulator` |
| `NBT Evo firmware` | 6 | Includes HMI emulator, ESP32, conversion guides, unrelated aftermarket unit |
| `NBT EVO HU` | 11 | App/HMI projects; `untoco/nbt_evo` appears in the related scan |
| `BMW EntryNav` | 23 | Mostly EntryNav2 or EntryNav1 research/lab repositories |

No repository named exactly "NBT Evo reverse engineering" with an EVFS
patch/flash method was found. Many NBT Evo hits are HMI app, emulator or HUD
projects and are unrelated to EVFS firmware modification.

## Candidate repositories checked

HEAD values were read with `git ls-remote` at 2026-12-29 23:37 CET. READMEs
were fetched from GitHub at the same time.

| Repository | HEAD at check | What it is | Relevance to the EVFS claim |
| --- | --- | --- | --- |
| [XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering) | `8aafe66c25a29d11a530e66db30fdc8050e59f75` | EntryNav1 teardown/static research: `debug_mode_manager`, FIS, SWFL signing, KISU, PSdZData needs | **Closest technical content**, but it is EntryNav1, not NBT Evo; README explicitly says no code execution achieved and contains no EVFS patch/flash/SSH root claim. Already archived locally as [xander-sdk33-2026-12-29](../xander-sdk33-2026-12-29/QUELLE.md). |
| [nbte-online/nbte-emulator](https://github.com/nbte-online/nbte-emulator) | `457f4134e90e6d0f2483f421130c0bb893be462d` | NBT Evo (ID6) HMI in QEMU; takes `psdzdata` SWFL files from E-Sys/ISTA or a unit dump | Uses PSdZData, but for running the HMI, not for patching EVFS or UDS flashing. No EVFS/debug_mode_manager method. |
| [untoco/nbt_evo](https://github.com/untoco/nbt_evo) | `285cf66a35392ed4787166f4afbe696a94c4a294` | NBT Evo native QNX app/tooling ("Pulse Drive") | Requires an already-open SSH connection; does not describe gaining SSH, EVFS patching or E-Sys rejection. |
| [Bareisss/bmw-nbt-evo-hdd-password](https://github.com/Bareisss/bmw-nbt-evo-hdd-password) | `b4e6d45a3fa8b01331cc7de15d22e3714b49f744` | NBT Evo HDD ATA user-password derivation and safe disk imaging | Unrelated to EVFS, SWFL or debug-mode/SSH. |

Other NBT Evo repositories in the scan (`plujesz/...`, HMI/App/HUD projects)
were not closer to the EVFS method. `plujesz/bmw-f48-evo-lelv-linux-headunit-re`
concerns aftermarket Chinese head units, not BMW EntryNav1.

## Conclusion

The phrase "nbt evo reverse engineering github" in the project owner's context
**does not resolve to a verified repository**. Possibilities, none proven:

1. the operator used Xander's EntryNav1 reverse-engineering repository but
   described it as "NBT Evo reverse engineering";
2. the operator used another NBT Evo project not surfaced by these queries,
   or a private/renamed/unlisted repository;
3. the operator worked on a different (NBT Evo) unit rather than our
   EntryNav1 target, despite the EVFS/debug_mode_manager content in the
   report.

The exact repository URL and commit remain a question for the operator.

## Follow-up scan (~23:43 CET)

After the first scan, five more repository searches were run to test technical
terms (sorted by updated, first 8 hits inspected):

| Query | Total repositories | What appeared |
| --- | --- | --- |
| `debug_mode_manager` | 32 | Top hits were unrelated tracking/WordPress/file-manager/repository-config projects; no BMW EntryNav project in the first page |
| `EntryNav UDS flash` | 0 | - |
| `NBT Evo reverse-engineering` | 3 | `plujesz/bmw-f48-evo-lelv-linux-headunit-re`, `bw0711/nbt-evo-wired-carplay`, `Bareisss/bmw-nbt-evo-hdd-password`; none describes an EVFS patch or direct UDS flash |
| `NBT Evo E-Sys PSdZData` | 1 | `nbte-online/nbte-emulator` (HMI emulator, not EVFS flashing) |
| `EVFS SWFL` | 0 | - |

The conclusion is unchanged: no exact repository matching the reported EVFS
patch + E-Sys rejection + direct UDS/PSdZData method was identified. The
operator's exact repository remains unknown.
