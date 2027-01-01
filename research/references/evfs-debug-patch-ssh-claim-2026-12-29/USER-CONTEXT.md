# Project-owner context: operator toolchain for the EVFS patch (2026-12-29)

Received: 2026-12-29 at about 23:32 CET in this session, directly after the
third screenshot (`screenshot-2026-12-29-2322-01.webp`, 23:22:01 CET).
Speaker: the project owner. This is **second-hand operator context** supplied
in conversation, not an artifact, log or statement from the operator.

## Verbatim statement

> so he did it with nbt evo reverse engineering github , but esys rejected so
> he told his deepseek to directly connect to his unit. the he used psdza data

The trailing clause is written "the he used psdza data" in the original.
"psdza" is most likely a typo for **PSdZData**. "NBT Evo reverse engineering
github" is a description, not a repository URL.

## Normalized reading (not a quote, not verified)

1. **Basis:** the operator used an "NBT Evo reverse engineering" GitHub
   project. Exact repository, commit, branch, README, scripts or binaries
   were not named.
2. **E-Sys rejected:** E-Sys rejected the attempt. No error text, version,
   operation or stage was supplied. It is unknown whether E-Sys rejected a
   modified SWFL, a checksum/signature/SWE XML, a container, an I-step
   mismatch, or the connection itself.
3. **Direct connection:** the operator then told **his DeepSeek** to connect
   directly to his head unit. Transport, adapter, IP/interface, protocol,
   UDS services, diagnostic session, SecurityAccess seed/key handling,
   checksum correction and whether an E-Sys trace was captured/replayed are
   all unspecified.
4. **PSdZData:** he used "psdza data" (PSdZData). Which PSdZData version or
   subset, and whether it supplied a stock SWFL/EVFS donor, SWE descriptors,
   CAFD, or only reference data, is unspecified.

## Why this matters

- It gives the first claimed **toolchain** for the reported patch: an
  NBT-Evo-oriented GitHub reverse-engineering project as the knowledge base,
  a failed E-Sys attempt, then an AI-driven direct connection to the unit
  with PSdZData. This is consistent with the report's "captured EntryNav1 UDS
  flash sequence" and the preserved "stock SWE descriptor".
- It separates **E-Sys client-side rejection** from **ECU-side validation**.
  A direct UDS flash may avoid E-Sys's own checks, but that does not show
  that the head unit's SWE/signature/update validation was bypassed, ignored
  or satisfied. The exact reason E-Sys rejected remains central.
- Xander's archived README says a full PSdZData set (`swe/swfl`, not the
  "Lite" CAFD-only set) is needed for flashing, and that SWFL XMLs are
  signed but not encrypted. That makes PSdZData a plausible donor/reference
  source for a modified EVFS SWFL, but no file or version is evidenced.
- Platform naming is unresolved: our target is first-gen EntryNav1
  (`HU_ENTRYNAV`, Linux/Tegra), while NBT Evo (`HU_NBT2`) is a different
  platform. The operator may have used a project whose name mentions NBT Evo,
  adapted a technique, or worked on a different unit. The report itself says
  "EntryNav1" and `debug_mode_manager-3.9.0`, but unit/branch are unstated.

## GitHub repository check (2026-12-29 ~23:35-23:40 CET)

A quick public GitHub repository search did not identify an exact "NBT Evo
reverse engineering" project matching this EVFS patch + flash method. Details
and candidate repositories are in
[GITHUB-REPO-SEARCH-2026-12-29.md](GITHUB-REPO-SEARCH-2026-12-29.md). In
short:

- Closest technical content: `XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering`
  (EntryNav1, not NBT Evo). It discusses `debug_mode_manager`, SWFL signing
  and PSdZData but explicitly reports **no code execution** and does not
  claim this flash/SSH method. Checked HEAD `8aafe66...`.
- Other NBT Evo repositories found are an HMI emulator, an HDD-password
  calculator and native QNX app tooling; none describes an EVFS patch or
  direct UDS flashing.
- Repository search only; no authenticated GitHub code search, so an
  unlisted/renamed repository cannot be excluded.

## Caveats

- Second-hand and supplied without a link, E-Sys error, script, log, screenshot
  or artifact; not independently verified.
- Does not prove which repository, whether E-Sys rejection was due to
  signature/checksum, how "direct connect" worked, or what PSdZData supplied.
- Does not prove that the same unit or person is behind F-086, F-087 and this
  context, nor that the claimed flash/SSH occurred.
- The project owner's contextual statement is not permission to contact the
  operator or publish any raw screenshot; raw images contain personal UI
  identifiers and remain private.

## Questions this context adds

1. Exact GitHub repository URL, commit, README and any operator scripts/tools.
2. E-Sys version, operation, exact error message, and at which step it rejected
   (file validation, SWE/signature, container, connection, other).
3. How the direct connection worked: adapter, interface/IP, protocol, UDS
   services, session, security access, seed/key, checksum/CRC handling, block
   transfer and whether it replayed an E-Sys/captured trace.
4. PSdZData version/source; which SWFL/EVFS/SWE files were used; what exactly
   was preserved from stock (descriptor, signature, hashes) and how the EVFS
   UBIFS/UBI/LZMA checksums were rebuilt.
5. Whether this concerns the same unit as the screen-shared report, and which
   branch/HW-SW IDs it was.
6. Permission to share sanitized artifacts for offline bench verification.
