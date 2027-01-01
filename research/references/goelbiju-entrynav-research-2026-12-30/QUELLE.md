# GoelBiju EntryNav research - 2026-12-30 mirror

Source: <https://github.com/GoelBiju/entrynav-research>
Repository: `GoelBiju/entrynav-research`
Commit: `a098347164462dda05c4380d202d465feee60126`
Commit date: 2026-12-30 06:16:52 +0000
Commit message: `Update README.md`
Fetched: 2026-12-30 about 15:01 CET (14:01 UTC)
License: no license file and GitHub API license `null`; public repository
archived here as reference only, not as a licensed redistribution.
Size: 34 files, about 1.4 MiB; unmodified repository tree without `.git`.

The repo says it is owner-authorised, evidence-led research on a 2015 BMW
318d `HU_ENTRYNAV` unit, with the goal of a reliable, reversible root shell
starting from a spare bench unit. It reports that its own car has not been
flashed and that it performed no vehicle writes. Private live reports and
keys are excluded upstream (`reports/private/` contains only `.gitkeep`);
a local scan found no private-key block, root credential, GitHub token,
e-mail address or real VIN. Public `192.168.0.x` test addresses and hashes
appear in the documentation.

## What it is

Research synthesis and offline tooling, not a flasher: EVFS patch builder,
restore-kit checker, read-only direct-HU probe and documentation. The README
(2026-12-30) reports:

- The leading EVFS debug-manager patch has been reported successful on two
  developer units: a bench unit and a second 2018 F31 316d test car. The
  original bench report's 12 manifest hashes matched; the second handoff
  archive/package manifests matched 77/77 and 69/69; raw second-car flash/live
  logs were referenced but not included.
- The raw EVFS flash overwrites vehicle-specific `/coding` and the SVK, and
  leaves residual flash/CommunicationControl state that can keep the display
  dark until cleanup. The second car restored NCD/CPS and six `/coding` files
  from its own pre-flash backup; full menu returned, but F101 still shows
  `SWFL_00002465` as a `TYPE_46` placeholder. Stock-EVFS restore, cold-power
  persistence and the final CheckMemory value remain unproven.
- E-Sys was used for a whole-HU update/PDU capture and later CAFD/SVK repair,
  not for version alignment or programming authorisation. The patched EVFS
  was written with a raw HSFZ/UDS client (Programming session 02 + L3
  SecurityAccess from the BTLD 00001ABA key). The stock SWE descriptor is
  preserved; CheckMemory reports `71 01 02 02 01`.
- BimmerSLO/entrynav1 is the public MIT first-developer implementation; the
  second developer's tooling repo is private. Two hardware-tested 130.026.001
  images exist: `a44b39...` (BimmerSLO) and `2e575f98...` (second car). The
  research repo's builder reproduces the second image offline; its own car
  remains untested.
- Other routes (HFS+ workqueue, KISU extraction, DLT/hybrid, media parsers,
  UART/boot ROM, F028/L5) are assessed as parked or unproven; no working
  no-flash route is claimed.

## Context and caveats

Referenced in Xander issue #1 comment 49 (GoelBiju, 2026-12-30T13:55:49Z,
edited 13:59:31Z), which asks Xander whether his proposed chain differs.
This is third-party research and was not executed by this project. The repo
has no license; do not redistribute its contents beyond this private
reference mirror. Its own car is untested, stock recovery is unproven and
CarPlay is not installed.

Full thread:
[`references/github-xander-issue-1-2026-12-30-afternoon.md`](../github-xander-issue-1-2026-12-30-afternoon.md).
Analysis:
[`reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md`](../../reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md).
