# Issue #1 comment 45 - US-spec 2016 F30 LCI owner offers data/tests; reports MV-130.008.020 (2026-12-30 early)

Captured: 2026-12-30 03:00 CET (02:00 UTC).
Source: [XanderSDK33 issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1),
45 comments at capture (previously 44).
Full snapshot:
[github-xander-issue-1-2026-12-30-early.md](../references/github-xander-issue-1-2026-12-30-early.md).
Raw data:
[xander-issue1-2026-12-30-early-evidence](../references/xander-issue1-2026-12-30-early-evidence/README.md).
Related local archive:
[BMW official updates and UPD07044 analysis](../references/bmw-official-updates/README.md).

No public reply, comment or edit was made by this project. Treat all
comments as public third-party reports; local checks are marked.

## 1. Result in one paragraph

One new comment (45) by `jackreddehase-collab`, posted 2026-12-30T00:30:30Z
and not edited, introduces a self-reported US-spec BMW 320i F30 LCI owner
(manufactured February 2016, no navigation, original 6.5-inch screen,
`MV-130.008.020` software). He offers hardware information, configuration
comparisons and testing, and lists a Windows laptop, ENET cable and USB-C
iPhone; he asks for Discord or another contact channel. The comment contains
**no logs, screenshots, links, code, access claim or technical artifact**.
Locally, `MV-130.008.020` is already documented as a target version of the
official BMW UPD07044 update ("Software Update for External Devices -
Multimedia and Telephone"), an EntryNav application/middleware package, not
an OS/kernel/rootfs image and not a CarPlay stack. The comment is therefore a
**potential read-only field-contact lead at the 130.008.x multimedia level**,
not a new exploit, access result or CarPlay milestone. Comments 1-44 were
unchanged, Xander's repository HEAD was still `8aafe66...`, and no public or
private reply was made.

## 2. New comment #45

| Field | Value |
| --- | --- |
| Author | `jackreddehase-collab` (public GitHub account; author_association `NONE`) |
| Created | 2026-12-30T00:30:30Z |
| Updated | 2026-12-30T00:30:30Z (not edited) |
| Comment ID | `8204808351` |
| URL | https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8204808351 |

Reported content (paraphrased except quoted phrases):

- He came across the EntryNav 1 CarPlay research and says he has "almost
  your exact car": a **US-spec BMW 320i F30 LCI manufactured in February
  2016**, with **no navigation**, the original **6.5-inch screen** and
  **MV-130.008.020 software**.
- He has followed recent CarPlay developments and offers to help: supply
  hardware information, compare configurations, or help test when ready.
- Available equipment: **Windows laptop, ENET cable and USB-C iPhone**.
- He asks whether there is Discord or another way to keep in touch, says
  he drives long distances for college and would like CarPlay, and asks how
  far the project has got.

There is no link, attachment, photo, VIN, HWEL/BTLD/CAFD/I-Step, SWFL list,
log, screenshot, coding dump or software claim beyond the reported version
string. The comment is addressed to the issue participants (in context, the
research repo author), not to this project.

## 3. Local checks (verified against the archive)

- **API/archive:** the archived 44-comment JSON became 45 comments. IDs,
  bodies, creation times and update times of comments 1-44 are identical to
  the previous archive; comment 45 is the only addition. Issue metadata:
  45 comments, updated `2026-12-30T00:30:30Z`.
- **No linked repo/README change:** the comment contains no URL. Xander's
  repository HEAD was still `8aafe66c25a29d11a530e66db30fdc8050e59f75` at the
  03:00 CET check (`git ls-remote`), matching the previously archived state.
- **`MV-130.008.020` is a known official target version:** the archived BMW
  UPD07044 readme lists target versions including
  `TV 130.025.041 & MV 130.008.020 & HV 130.025.041` and says the installed
  version can be read via `My Vehicle -> iDrive settings -> Software update
  -> Show current version`. It is described by BMW as a software update for
  external devices, multimedia and telephone. The archived
  `UPD07044.bin` is 11,100,160 bytes, SHA-256
  `15e2d46690b498992d7d0b2cbdec63a5ef6744345459f2dc0a44254e2175468a`.
- **The package is not full head-unit firmware:** our earlier analysis of the
  official UPD07041/44/52 archives finds EntryNav application/middleware
  payloads (ARMv7, hard-float; `vmost*`, `ceconn`, connectivity, Apple plugin
  and BMWiAP libraries) but no kernel, bootloader, libc or rootfs and no
  CarPlay/iAP2/AirPlay stack. `UPD07044` is a multimedia/telephone update, not
  an OS image, root/SSH route or CarPlay activation.
- **What this does and does not establish:** the reported `MV-130.008.020`
  string is plausible and matches a documented official target. It is a
  multimedia-version value, not the complete unit identity or I-Step; the
  comment gives no HWEL, BTLD, CAFD, SWFL set or I-Step. Whether the car
  reached this version via UPD07044, what other software it has, and whether
  its head unit is hardware-identical to our 08/26 cars remain unverified.
- **Comparison with an existing non-nav F30 320i:** the issue body by
  TedWu716 reports a 2017 BMW F30 320i (built August 2016), non-navigation
  HU_ENTRYNAV, HWEL `000019F8_004_003_003`, BTLD `00001ABA_130_008_001`,
  CAFD `00000DED_003_015_028`, I-Step `F020-16-07-504`, Media/Phone
  `130.008.003`. The new commenter is another reported 2016 F30 320i
  non-navigation car one MV patch level higher, but provides far less
  identity data. This is a possible second 130.008.x non-nav data point, not
  proof of same hardware, same firmware set or transferable addresses.
- **"Almost exact car":** this is the commenter's comparison. Xander's car
  is the 110.x F31 330d (10/2015) reference, and our targets are the 08 and
  26 130.x cars. The new car is not established as identical to any of them.
- **No new technical evidence from this comment:** no root/SSH/CarPlay outcome, no MFi result,
  no HMI work, no USB/NCM trace, no bench, no recovery. The access and
  CarPlay gates do not move because of comment 45.
- **Concurrent remote state (not from comment 45):** while this snapshot was
  being processed, `origin/main` advanced from `2ad0807` to `85cc08a` through
  nine commits dated 2026-12-30 01:04-03:04 CET. They document work on a
  130.026.001 reference unit (EVFS bootstrap/flash, root SSH, coding restore,
  CarPlay probes/handoff); the EVFS report update says the user's 26 car
  remains unflashed and the flash/SSH evidence concerns a different
  130.026.001 reference unit. These remote changes are outside this
  issue-comment watch and are not analyzed here; they do not change any
  assessment of comment 45. See
  [CAR26-FLASH-RUN-2026-12-30.md](CAR26-FLASH-RUN-2026-12-30.md) and
  [CAR26-CODING-RESTORE-2026-12-30.md](CAR26-CODING-RESTORE-2026-12-30.md).

## 4. Assessment and possible use

- **Useful as a read-only baseline candidate:** a US-spec, no-navigation F30
  LCI built 02/2016 at MV 130.008.020 could add a comparison point for the
  130.008.x branch, especially against TedWu716's 130.008.003 and the 08
  field car. First asks would be sanitized read-only identity: HWEL, BTLD,
  CAFD, I-Step, SWFL/EVFS/AppFS inventory, FA/SVT and the TV/MV/HV version
  screen. No VIN or account data should be requested in public.
- **Equipment is only a starting point:** Windows + ENET can run E-Sys/ENET
  read-only identification; a USB-C iPhone is relevant for later USB/CarPlay
  checks. None of that is a bench, full dump or recovery path. The commenter
  gives no evidence of prior reverse-engineering or bench experience.
- **Daily-driver caution:** he describes driving long distances for college;
  this is likely his only/primary car. No exploit, debug switch, HFS+ payload,
  firmware flash, credential attempt or remote-access request should be
  proposed for this unit. If there is ever a technical test, it must be
  read-only first, separately approved by the owner, and any write belongs on
  a restorable bench with rehearsed recovery - none is demonstrated here.
- **Privacy/contact:** he asks for Discord or another channel. We made no
  reply, no contact and shared no Discord/contact details. The comment is
  addressed to the research participants; any response belongs to the issue
  owner/participants. Our private repo, credentials, unpushed findings and
  exploit plans must not be shared with a new public commenter without the
  project owner's explicit approval.
- **UPD07044 is already offline:** there is no need to ask him to install or
  flash anything to study MV 130.008.020; the official package and analysis
  are already archived locally. Do not turn this into a car write test.

## 5. Impact on plan and DB

- **No change from this issue watch:** comment 45 adds no exploit, credential,
  shell or CarPlay artifact and alters none of the active workstreams. The
  concurrent remote 26 reference-unit work noted in section 3 is separate
  and is not evaluated in this report.
- **New volunteer lead:** record a possible read-only data source and future
  owner-approved comparison for the 130.008.x no-nav branch. No contact, no
  public reply, no write test.
- **DB changes:** added **F-089** (comment 45 volunteer/130.008.020 data
  point), **S79** (45-comment early snapshot), **S80** (official UPD07044
  archive), **U13** (reported commenter unit), **Q-042** and **N-042**.
  Counts: **89 findings, 80 sources, 13 units, 42 open questions and
  42 next steps**.
- No existing finding needed a substantive change; the new information is
  unrelated to the EVFS/SWFL leads or the root-credential exposure.

## 6. Sources and artifacts

- [45-comment snapshot](../references/github-xander-issue-1-2026-12-30-early.md)
- [Early raw evidence and checksums](../references/xander-issue1-2026-12-30-early-evidence/README.md)
- [Official BMW updates archive; UPD07044 target MV 130.008.020](../references/bmw-official-updates/README.md)
- [Software and access context (UPD07041/44/52)](../docs/software-und-zugang.md)
- [Previous 44-comment analysis](ISSUE1-UPDATE-2026-12-29-NIGHT.md)
- [Attack plan](ATTACK-PLAN-2026-12-29.md)
- [Knowledge DB](../knowledge/FINDINGS-DB-2026-12-28.md)

No public post was made; no private contact or write test was initiated.
