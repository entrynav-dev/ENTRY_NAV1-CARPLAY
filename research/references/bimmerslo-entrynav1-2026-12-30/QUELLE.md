# BimmerSLO EntryNav1 SSH unlock - 2026-12-30 mirror

Source: <https://github.com/BimmerSLO/entrynav1>
Repository: `BimmerSLO/entrynav1`
Commit: `caa2486a11f9ec775bca61a0a8cc1353c7fa0dbc13dc1699736e519076094716`
Commit date: 2026-12-30 12:12:15 +0100
Commit message: `Document that HU must be updated to latest I-Step and PSdZData first`
Fetched: 2026-12-30 about 15:01 CET (14:01 UTC)
License: MIT (LICENSE included)
Size: 25 files, about 332 KiB; unmodified repository tree without `.git`.

This directory is a copy of the repository tree at the commit above. It
contains no BMW firmware, L3/L4 keys, passwords, VINs or private vehicle data
according to its README/SECURITY.md; a local scan found no private-key blocks,
root credential, GitHub token, e-mail address or VIN. The public repo's
`entrynav1.example.ini` is a placeholder; real INIs are ignored upstream.

## What it is

EntryNav1 (`HU_ENTRYNAV`, ARMv7 Linux, 130.026.001) SSH-enable tooling:
an offline EVFS SWFL builder for three `SWFL_00002465` versions, a raw
HSFZ/UDS client, a Tkinter unlock GUI and an `SSH Exploiter` GUI. It derives
L3/L4 RSA keys from selected PSdZData at runtime, verifies BTLD/SWFL match and
the EVFS root crypt hash, then builds/flashes the patched EVFS, opens a
temporary root window, restores the stock `debug_mode_manager-3.9.0`, writes
`/var/opt/firewall/switch` = `04 86` and reboots so stock code selects debug
mode. The EVFS container remains patched; the stock 396-byte SWE descriptor
is preserved; `CheckMemory` reports `71 01 02 02 01` by design.

The README says the **130_026_001** profile and full procedure were executed
manually on their bench unit on 2026-12-29; 010_006_019 and 130_016_001 are
offline-built/hash-verified only. The new CLI/GUI wrapper had not been run
end-to-end on a live HU at this commit. It requires the HU to be on the
latest matching I-Step/PSdZData first. `docs/TECHNICAL.md` says E-Sys was
used for the initial whole-HU update and PDU capture, and later for
recovery/coding; the EVFS write itself is raw UDS using the L3 key, not an
E-Sys operation.

## Release

GitHub release `v1.0.0` ("EntryNav1 SSH tools v1.0.0 - SSH Exploiter") was
published 2026-12-30T11:08:16Z. Assets listed at check time:
`entrynav1-ssh-unlock-windows.zip` (47,180,960 B),
`ssh-exploiter-windows.zip` (36,716,662 B), `SSH_Exploiter.exe` (37,093,508 B),
`Run_SSH_Exploiter.cmd` (185 B) and `SHA256SUMS-windows.txt` (367 B).
The release binaries/ZIPs were not downloaded or run; only this source tree
is archived here.

## Context and caveats

Referenced in Xander issue #1 comments 47 (SirNumb, 2026-12-30T13:40:12Z) and
48 (Eigirdas, 2026-12-30T13:40:34Z); comment 49 (GoelBiju,
2026-12-30T13:55:49Z, edited 13:59:31Z) credits BimmerSLO and says the current
working method is EVFS patching requiring flashing, specific at the moment to
130.026.001. The repository is third-party code and was not executed by this
project. The user's 26 car remains unflashed in our project; do not run this
on a daily driver or without a restorable bench and coding/recovery backup.

Full thread:
[`references/github-xander-issue-1-2026-12-30-afternoon.md`](../github-xander-issue-1-2026-12-30-afternoon.md).
Analysis:
[`reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md`](../../reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md).
