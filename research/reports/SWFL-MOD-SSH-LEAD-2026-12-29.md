# Private chat lead: alleged SWFL-mod SSH open, device bricked (2026-12-29)

Received: 2026-12-29 at about 23:02 CET (screenshot filename
`Bildschirmfoto 2026-12-29 um 22.57.50.png`; chat times shown 22:53-22:57).
Evidence:
[chat screenshot](../references/swfl-mod-lead-2026-12-29/chat-screenshot-2026-12-29-2257.webp)
(1388 x 550 WebP, SHA-256
`0e240eb75eed7d6a79e5cf96c8477294563dd5444096753e3927eec6877f4d69`) and
[verbatim transcript](../references/swfl-mod-lead-2026-12-29/TRANSCRIPT.md).
Provenance: [references/swfl-mod-lead-2026-12-29](../references/swfl-mod-lead-2026-12-29/README.md).

Private chat screenshot; no contact name or third-person identity is visible.
This is an unverified, secondhand report supplied by the project owner's
chat; no public post was made.

## 1. Verbatim content

| Time | Side | Message |
| --- | --- | --- |
| 22:53 | unnamed contact | "Apparently the classic law reader guy mentions he managed to get ssh open a swfl mod trick" |
| 22:54 | user | "How" |
| 22:54 | user | "Shoot me at this point" |
| 22:57 | unnamed contact | "Not entirely sure but im guessing he modified the swfl files as he mentioned about the hash but he half bricked the files" |
| 22:57 | unnamed contact | "*bricked his device" |
| 22:57 | user | "haha karma" |

## 2. What the lead says - and what it does not

**Claim:** a third person ("the classic law reader guy") reportedly got
**SSH open** using a **SWFL modification trick**. The contact thinks the
person modified SWFL files and "mentioned about the hash", but immediately
qualifies this with "Not entirely sure" and "im guessing". The contact then
corrects "half bricked the files" to "bricked his device".

**Not provided:**

- no name/identity of the third person (only a chat nickname);
- no unit model, HWEL/BTLD/CAFD/SWFL version or branch (110.x/130.x/010.x,
  F30/F10/MINI etc.);
- no SWFL ID, file path, container type or modified bytes;
- no description of "the hash" - SWE XML RSA-1024/MD5 signature, SWE XML
  hash, SWE Creator/ESYS signing, L5 SecurityAccess or something else is
  unknown;
- no command, script, log, screenshot of SSH/`uid=0`, port/interface or
  service state;
- no flash/read method or recovery attempt; no confirmation whether the
  device is recoverable;
- no independent witness or artifact.

**Reliability:** thirdhand hearsay plus explicit guessing, followed by a
correction to a bricked device. It is **not** a verified exploit, a signing
method or a shell. It does not establish that SSH was actually reachable
from the network or that root was obtained; "ssh open" could also mean only
that sshd was started or port 22 opened, but even that is unknown.

## 3. Technical context

- **Known facts:** SWFL/SWE XML blocks are signed (RSA-1024/MD5) and not
  encrypted; reference EVFS/AFS/kernel extracts exist (F-038). Signed does
  not mean modifiable: a modified SWFL/BTLD/SWFK normally has to satisfy
  the update signature/hash check. Simply editing a container is not enough
  and can brick the unit if flashed without a valid signature.
- **Night discussion (comments 38-39, F-085):** moreply said the tool
  "SWE Creator" uses an ESYS key to sign SWFL/BTLD/SWFK and that many BMW
  flashing tools rely on this; GoelBiju replied the ESYS key is L3/L4
  coding-specific, not L5 SecurityAccess. No key or proven signing method
  was supplied. The Casto/L5 claim remains unverified and the public Casto
  site showed no EntryNav1/L5/SWE Creator claim.
- **If the new lead were true:** an accepted modified SWFL could in principle
  patch firmware/files (for example to enable sshd/debug mode or alter a
  startup/firewall configuration), which would make it a significant route.
  But that would require either a valid signing capability or a verification
  bypass, plus a working flash/recovery path; **none of that is shown**.
  This is a hypothesis, not a conclusion. The "hash" mention alone does not
  identify L5, L3/L4 or a bypass.
- **Brick risk:** the only concrete outcome alleged is that the person
  **bricked his device** and no recovery is reported. That is a strong
  warning against trying any SWFL modification/flash on the 26 car or the
  08 street car. Our 26 has no NAND/eMMC dump/backup and no rehearsed
  recovery; the 08 car likewise has none. A restorable bench plus full dump
  and recovery must exist first (Q-027/W0.3, Gate G0-G3).
- **Existing recovery gap:** moreply's offer of units with an eMMC reader
  (comments 43-44, F-084) could matter if genuine, but is unverified and
  not addressed to us. A bricked SWFL-mod device cannot be recovered by
  transport (USB-stick) tricks alone without a low-level backup/restore.

## 4. What to ask the contact/intermediary - privately, no public post

If the user can ask through the chat intermediary, request concrete,
sanitized facts:

1. Which unit and software: model, HWEL/BTLD/MV/SWFL IDs, branch and
   evidence that it is EntryNav1; is it the same person's daily car, a
   spare/bench unit or a customer unit?
2. What exactly was modified: SWFL ID and container (EVFS, AFS/AppFS,
   APPKERN, FLSL/BTLD, SWFK, SWUP package), which files/bytes/functions?
3. What did "the hash" mean: SWE XML RSA-1024/MD5 signature, SWE Creator,
   ESYS key, L5 session/security level, a patched hash check or something
   else? Was the file re-signed, and with which tool/key?
4. How was it flashed/written: E-Sys/ISTA, SWE/ENET, UART, card-edge, eMMC
   programmer? Was a backup/dump taken first?
5. What does "ssh open" mean exactly: sshd service started, port 22
   listening and on which interface (eth0/usbDLink0/Ethernet), successful
   login, command output/`uid=0`, shell transcript? Can they provide a
   sanitized log/screenshot with no VIN/serials/keys?
6. What was bricked: which unit, at which step (flash write, boot, SWFL
   verification, wrong hash/signature), any recovery attempted/possible?
   Is the bricked unit available for analysis?
7. Was any key/certificate used from a third party (e.g. Casto or another
   seller), or was it only a public/ESYS L3/L4 coding key? Do not purchase
   or share confidential material without owner approval.

Even with answers, any method must be reproduced offline and on a
**restorable bench** with a rehearsed full-dump restore before any attempt
on 26. Do not flash or modify SWFL on 26 or 08 now.

## 5. Assessment and plan impact

- **Status:** unverified lead (F-086), low confidence. No change to the
  primary access routes or CarPlay plan; potential high-impact route only
  if concrete, reproducible evidence arrives.
- **New items:** F-086, S76, Q-040, N-040; updated F-038 (signed not
  encrypted vs modifiable) and F-085 (SWFL signing context), route R20
  in the attack plan and W6 verification row F4.
- **Route table R20:** "SWFL-mod/re-sign SSH open trick" - **UNVERIFIED
  LEAD; device bricked; not actionable on 26**.
- **Action:** ask intermediary for sanitized details (Q-040/N-040); continue
  the existing independent routes (26 ZV kernel, KISU control-command,
  Tony bundle, CarPlay lab). No benchmark or car write test unless allowed
  and recovery is rehearsed.
- **No public reply, no contact, no purchase.**

## 6. Sources

- [Screenshot](../references/swfl-mod-lead-2026-12-29/chat-screenshot-2026-12-29-2257.webp)
  and [transcript](../references/swfl-mod-lead-2026-12-29/TRANSCRIPT.md)
- [Provenance and checksums](../references/swfl-mod-lead-2026-12-29/README.md)
- [Night report: comments 33-44 and L5/SWE claims](ISSUE1-UPDATE-2026-12-29-NIGHT.md)
- [Attack plan](ATTACK-PLAN-2026-12-29.md)
- [Knowledge DB](../knowledge/FINDINGS-DB-2026-12-28.md)

No public post was made.

**Later same night (~23:21 CET):** a group-call screen share reported a
successful-looking EVFS `debug_mode_manager` patch + UDS flash with SSH/root
login on an unspecified unit. It is a similar class (modified SWFL/EVFS) but
not proven the same person/method as this chat lead. See
[EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md](EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md).

**Nachtrag 23:22/23:32 CET:** a third screenshot confirms the reported
reboot/persistence and SSH-success lines. Owner context adds an "NBT Evo
reverse engineering" GitHub project, E-Sys rejection, a direct DeepSeek
connection and PSdZData (F-088/S78); none of that resolves whether this chat
lead concerns the same person, method or unit.
