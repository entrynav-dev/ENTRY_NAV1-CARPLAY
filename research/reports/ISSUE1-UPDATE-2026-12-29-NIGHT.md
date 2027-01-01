# Issue #1 comments 33-44 - public root password, Xander withheld 110.x work, L5/Casto claims (2026-12-29 night)

Captured: 2026-12-29 22:57 CET (21:57 UTC).
Source: [XanderSDK33 issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1),
44 comments at capture (previously 32).
Full snapshot:
[github-xander-issue-1-2026-12-29-night.md](../references/github-xander-issue-1-2026-12-29-night.md).
Raw data:
[xander-issue1-2026-12-29-night-evidence](../references/xander-issue1-2026-12-29-night-evidence/README.md).
Linked site snapshot:
[castoflasher-2026-12-29](../references/castoflasher-2026-12-29/README.md).

No public reply, comment or edit was made by this project. Treat all
comments as public third-party reports; local checks are marked.

## 1. Result in one paragraph

Twelve new comments (33-44) appeared after the 32-comment snapshot. The
plaintext root password for F30/F10 units is now **posted publicly** in
comment 41 and concurred by GoelBiju in 42/44; it matches the credential
already verified internally for our 130.x references, but the password
alone still does not open SSH/debug and no shell is demonstrated. Xander
says he has moved substantially further on 110.x and may be able to use the
password soon, but is withholding the newer findings until reciprocal
sharing or a demonstrated shell. GoelBiju relays an unverified claim that a
private team obtained the L5 private signing key and sells it through
Casto Flasher; moreply disputes the Marelli/password account and describes
SWE Creator/SWFL/BTLD/SWFK signing with an ESYS key, which Goel says is
L3/L4 coding-only, not L5 debug. The public Casto Flasher pages fetched
today show a consumer feature store (Remote Start, Top Speed Limiter,
CarLink for NBT/CIC) with **no EntryNav1, CarPlay, L5 or SWE Creator claim**.
moreply offers cemck hardware (3 units, D-Link, eMMC reader; comment 44's
quote says 10 units) to test. No new exploit, artifact, key or shell was
delivered. Xander's repo is unchanged at `8aafe66`; Mathis's repo remains
`bf2d173`.

## 2. Comment-by-comment

| # | Author | Time (UTC, 2026-12-29) | Content |
| --- | --- | --- | --- |
| 33 | XanderSDK33 | 21:01:34 | Asks GoelBiju and lerngaertenforchheim to post the cracked root password publicly; says he has moved substantially further on 110.x and may be able to use a root password as soon as this week; newer findings are not in the repo and are held for a two-way exchange; offers a detailed write-up once the password is posted; if they prefer waiting for a shell, he will return with one. |
| 34 | lerngaertenforchheim | 21:05:10 | "To be honest shell would be great." |
| 35 | moreply | 21:12:42 (edited 21:12:56) | Asks Xander whether he still needs the password; says he has it. |
| 36 | GoelBiju | 21:12:55 (edited 21:15:53) | Wants a demonstrated shell; spent about USD 60 cracking the hash; will share once there is concrete evidence; reports hearing a private team got the L5 private signing key through Marelli associates and sells it behind a server/paywall at castoflasher.com (Instagram evidence); asks Xander to contact via X/Twitter or email; wants no proprietary info public until successful RE. |
| 37 | GoelBiju | 21:15:18 | Assumes the root password is consistent across firmware versions. |
| 38 | moreply | 21:21:49 (edited 21:26:00) | Says Marelli does not have the passwords, BMW does; says nobody else obtained them; says the approach is mostly signing SWFL files with the correct hash via a tool called SWE Creator; the key is stored in ESYS and kept secret in the BMW coding industry; SWFL/BTLD/SWFK can be altered; many BMW ECU flashing tools (BTT, AT, Flex) are based on signing SWFL. |
| 39 | GoelBiju | 21:27:04 (edited 21:30:33) | Says the ESYS key is L3/L4 coding-specific and will/should not open debug/L5 SecurityAccess; welcomes a trial and asks moreply to demonstrate the method. |
| 40 | lerngaertenforchheim | 21:28:16 | Says the CarPlay-activation seller speaks German; chatted with him; says the seller pays for the L5 key. |
| 41 | moreply | 21:31:49 (edited 21:33:29) | Says the seller is Austrian, mostly sells premade goods, thought he paid someone to sign SWFL, seems it was not cheap, units are outphased; then posts the plaintext root password for F30 and F10 units with new and old bootloader. |
| 42 | GoelBiju | 21:33:27 | Concurs with the hash he cracked; asks Xander to demonstrate a shell. |
| 43 | moreply | 21:37:18 (edited 21:40:36) | Disagrees with gatekeeping and people who paid NDA signers making money from aged devices; eager to see a shell after months of trying; offers cemck hardware: "3 units, dlink, emmc reader and so on." |
| 44 | GoelBiju | 21:45:04 (edited 21:46:52) | Says no issue once software is properly reverse engineered; had the key decrypted a while ago but it is still proprietary (like an L5 SecurityKey/private key); worries about paywalls; is looking at other avenues too; gives hashcat statistics and the command for the head-unit DES hash (8x RTX 5090s, just over 2h15m, about 7% trialing, mask `?a` x8, mode 1500). Quote of comment 43 says "10 units" while the body of 43 says "3 units". |

**Inconsistencies to preserve:** comment 43 says 3 units; its quote in 44
says 10 units; no clarification exists. Comment 41 says the password applies
to F30 and F10 with new and old bootloader; comment 37 assumes it is the
same across firmware versions. No evidence or independent confirmation is
given for the Casto/L5 claim.

## 3. Root password public disclosure

- **Local factual check:** the plaintext posted in comment 41 and confirmed
  by GoelBiju in 42/44 is the same credential already verified internally
  for 130.016.001/130.026.001 (and reported for 130.008.003). Our reports do
  not need to repeat it; raw public comments contain it.
- **What this changes:** secrecy. Our private caveat "do not publish the
  credential in public issues" is overtaken by events: it is public since
  2026-12-29 21:31 UTC. We still keep the repo private and do not reprint it
  in our own prose.
- **What this does not change:** access. A password does not open SSH/debug
  by itself. Our 26 car has HUTR=01, port 22 closed. F028 is gated by
  session 0x60 + L5 SecurityAccess (F-025/F-070). HFS+ root-helper proof
  exists on 08 but no shell; Xander's 110.x shell requires his own gate. No
  commenter demonstrated `uid=0` or an interactive shell.
- **Consistency caveat:** our 26 AFS/EVFS reference uses the new DES hash,
  while the older 010.006.019 EVFS has a different MD5-crypt hash
  (plaintext `[REDACTED-PASSWORD]`) per earlier local analysis. So "same password across
  firmware versions" is not universally true across all branches. moreply's
  "new and old bootloader" claim may refer to different bootloaders on
  newer firmware, not the 010.x branch; unverified.
- **Hashcat detail:** comment 44 gives the cracking time and command for
  the DES hash. That is consistent with our verified plaintext but is a
  self-report; we did not rerun it. It does not add an access route.

## 4. Xander's withheld 110.x progress

- Xander states the newer 110.x findings are **not in the repo yet**, gives
  no details, no shell, no artifact and no date beyond "as soon as this
  week". The only condition offered is a two-way exchange: post the root
  password publicly, or he returns with a demonstrated shell.
- The password has now been posted by moreply in 41. Whether Xander treats
  that as satisfying his condition is unknown at capture; he has not yet
  posted the write-up or a shell.
- **Assessment:** a promise/lead, not evidence. It must not displace our
  own 26 work. If Xander later publishes 110.x findings, evaluate whether
  any part applies to 130.x; do not assume cross-branch addresses or
  vulnerabilities. Our public position remains that we do not post exploit
  details; no reply was made by us.
- **Possible risk:** public pressure and a public password could lead to
  unpublished code/keys being posted without review. Archive any later
  post, but test nothing on a car without bench/rollback.

## 5. Casto Flasher, L5 signing key and SWE Creator claims

These are three separate statements, all currently unverified:

1. GoelBiju (36) relays a **hearsay** claim that a private team got the L5
   private signing key via Marelli associates and sells access on
   castoflasher.com. He does not provide a document, key, proof, price or
   technical detail. He also says the hash crack cost about USD 60.
2. lerngaertenforchheim (40) says the CarPlay-activation seller speaks
   German and pays for the L5 key; this is based on a chat and is not
   documented.
3. moreply (38) counters that Marelli does not hold the passwords, BMW
   does; says the files are signed with SWE Creator using a key in
   ESYS, that this lets SWFL/BTLD/SWFK be modified, and that many BMW
   flashing tools rely on it. GoelBiju (39) replies that the ESYS key is
   L3/L4 coding-only and not an L5/debug key. moreply does not respond to
   that distinction.

**Public site check (fetched 2026-12-29 ~22:58 CET):**

- Homepage is a consumer "factory features" app/store for BMW and Supra:
  Remote Engine Start, Top Speed Limiter, CarLink for NBT (EUR 159),
  CarLink for CIC (coming soon), Casto LiveControl (coming soon), installed
  via an MHD Universal adapter. The customer review mentions CarPlay on an
  NBT X5 F15.
- Sitemap and compatibility pages cover Remote Start, Top Speed Limiter,
  Track Modes, legality, privacy and accounts. They do **not** mention
  EntryNav1, L5, SWE Creator or signing keys. Compatibility page says
  F30/F31/F34/F80 and other F-series cannot take Remote Engine Start.
- Raw `L5` matches in the HTML are Next.js internal chunk identifiers,
  not a product/security claim. Instagram/TikTok links were not inspected.
- Therefore the public pages do **not** substantiate the comment-36 L5/
  EntryNav1 claim. It remains a reported, unverified lead.

**Technical context:**

- Our evidence: normal SGBD coding is level 01 and F028 activation requires
  session 0x60 plus SecurityAccess level 0x15 with an RSA-1024/e=3
  selector-5 signature (F-025/F-070). That is consistent with GoelBiju's
  distinction between L3/L4 coding keys and an L5 debug key, but neither
  side's key claims are proven here.
- A real, usable L5 signing capability or complete SWFL signing capability
  could matter for F028/debug or for flashing modified firmware. It would
  **not** by itself produce a local shell or code execution; the F028
  gateway/session gate and debug-manager path still have to be satisfied.
- No key, signature, service or firmware was received. No purchase, trial,
  signup or contact was made. Treat the Casto/L5 claim as a lead to
  verify, not as an access route or a reason to change the plan.

## 6. moreply hardware offer and bench/recovery

- Comment 43 offers cemck "everything" to test: **3 units** in the comment
  body, **D-Link**, **eMMC reader**; comment 44's quote says **10 units**.
  Earlier (41) moreply says he has F30 and F10 units with new and old
  bootloader. Comment 44 says he has 10 units and eMMC reader.
- This is potentially relevant to our biggest bench gap (Q-027): a donor
  set with eMMC reader and D-Link adapter could enable a restorable bench
  and a recovery rehearsal. But it is an offer to cemck, not to this
  project; identity, condition, whether any unit is EntryNav1, whether the
  eMMC reader works on the VCM/baseboard eMMC, and recovery procedures are
  unknown. The count and unit list are inconsistent.
- No public reply from us; no direct contact was made. If the owner wants
  to pursue it, do so through a private channel and verify the unit,
  recovery path and ownership before accepting any hardware.

## 7. Impact on attack plan and priorities

- **No change to primary technical priorities:** 26 ZV kernel decode/symbol
  recovery; KISU control-command path audit; Tony HFS+ bundle intake when
  it arrives; CarPlay MFi/HMI/bench gates (Mathis lab). The public password
  does not remove any gate.
- **Attack plan updates:** record public password disclosure and its
  non-impact on access; add Xander's conditional 110.x progress as a watch
  item; add Casto/L5/SWE claims as unverified, with explicit L3/L4 vs L5
  distinction; add moreply bench offer as potential Q-027 input; add comment
  mapping 33-44 and evidence links.
- **No public post:** we will not reply on issue #1, and will not post the
  password ourselves. The issue is now public with the password anyway;
  our repo stays private.

## 8. DB changes

- Added **F-083** (root password public; cracking detail; no access change),
  **F-084** (Xander withheld 110.x progress/conditional exchange and
  moreply hardware offer), **F-085** (Casto/L5/SWE claims vs public site
  check), **S74** (44-comment snapshot), **S75** (Casto pages), **U12**
  (moreply multi-unit collection), **Q-037..Q-039**, **N-037..N-039**.
- Updated **F-029** (public disclosure; no longer secret; consistency and
  hashcat details), **F-070** (ESYS L3/L4 vs L5 claim context), and
- Counts: **85 findings, 75 sources, 12 units, 39 open questions, 39 next
  steps**.

## 9. Sources and artifacts

- [44-comment snapshot](../references/github-xander-issue-1-2026-12-29-night.md)
- [Night raw evidence](../references/xander-issue1-2026-12-29-night-evidence/README.md)
- [Casto Flasher snapshot and checks](../references/castoflasher-2026-12-29/README.md)
- [Earlier evening analysis](ISSUE1-UPDATE-2026-12-29-EVENING.md)
- [Mathis MINI lab analysis](MATHIS-MINI-CARPLAY-LAB-2026-12-29.md)
- [Attack plan](ATTACK-PLAN-2026-12-29.md)
- [Knowledge DB](../knowledge/FINDINGS-DB-2026-12-28.md)

No public post was made. The root credential is deliberately not repeated
in this report; it appears in the raw public comment archive as posted.

**Later same night (~23:02 CET):** a private-chat screenshot added an
unverified SWFL-mod/SSH lead (alleged SSH via a "swfl mod trick", device
bricked). It is outside issue #1 and covered separately in
[SWFL-MOD-SSH-LEAD-2026-12-29.md](SWFL-MOD-SSH-LEAD-2026-12-29.md).

**Further same night (~23:21 CET):** a group-call screen share reported an
EVFS `debug_mode_manager` patch + UDS flash + SSH root claim on an
unspecified unit. Patch site/semantics match our 26 binary; flash and live
outcome are unverified. Separately covered in
[EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md](EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md).

**Nachtrag 23:22/23:32 CET:** a third screenshot confirms the "rebooted
once after the patch and SSH came back" persistence and success text.
Second-hand owner context says the operator used an "NBT Evo reverse
engineering" GitHub project, E-Sys rejected an attempt, his DeepSeek then
connected directly to the unit, and PSdZData was used. Exact repo/commit,
E-Sys error, direct-connection details and PSdZData role are unverified
(F-088/S78). Still no public post and no flash on 26/08.
