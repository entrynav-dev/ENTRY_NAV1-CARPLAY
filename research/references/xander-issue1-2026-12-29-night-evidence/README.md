# Xander issue #1 comments 33-44 - private evidence (2026-12-29 night)

Source:
<https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1>

Captured 2026-12-29 22:57 CET (21:57 UTC); **44 comments** at capture.
Previous archive:
`references/github-xander-issue-1-2026-12-29-late.md` (32 comments).
Public GitHub content; mirrored privately. No public reply, comment or edit
was made by this project.

Analysis:
[`reports/ISSUE1-UPDATE-2026-12-29-NIGHT.md`](../../reports/ISSUE1-UPDATE-2026-12-29-NIGHT.md).
Full readable snapshot:
[`references/github-xander-issue-1-2026-12-29-night.md`](../github-xander-issue-1-2026-12-29-night.md).

## New comments since the 32-comment snapshot

- **33** XanderSDK33, 2026-12-29T21:01:34Z: asks GoelBiju and
  lerngaertenforchheim to post the cracked root password publicly. Says he
  has moved substantially further on 110.x, may be able to use a root
  password as soon as this week, but holds the newer findings until the
  first two-way exchange; offers a detailed write-up after the password is
  posted.
- **34** lerngaertenforchheim, 21:05:10Z: says a shell would be great.
- **35** moreply, 21:12:42Z: asks Xander whether he still needs the password;
  says he has it.
- **36** GoelBiju, 21:12:55Z: wants a demonstrated shell; says he spent
  about USD 60 cracking the hash and will share once there is concrete
  evidence; reports hearing that a private team obtained the L5 private
  signing key (through Marelli associates) and sells it behind a
  server/paywall at <https://castoflasher.com/>, with evidence on their
  Instagram; invites Xander to contact via X/Twitter or email.
- **37** GoelBiju, 21:15:18Z: assumes the root password is consistent across
  firmware versions.
- **38** moreply, 21:21:49Z (edited 21:26:00Z): disputes that Marelli has
  the passwords; says BMW has them and nobody else obtained them; says the
  approach is mostly signing SWFL files with the correct hash using a tool
  called SWE Creator; says the key is stored in ESYS and kept secret in the
  BMW coding industry; says SWFL, BTLD and SWFK files can be altered, and
  that many BMW ECU flashing tools (BTT, AT, Flex) are based on signing
  SWFL.
- **39** GoelBiju, 21:27:04Z (edited 21:30:33Z): says the ESYS key is a
  L3/L4 coding-specific key and should not open debug/L5 SecurityAccess;
  welcomes a trial and asks moreply to show the method works.
- **40** lerngaertenforchheim, 21:28:16Z: says the CarPlay-activation seller
  speaks German and was told the seller pays for the L5 key.
- **41** moreply, 21:31:49Z (edited 21:33:29Z): says the seller is Austrian;
  posts a plaintext root password and says it works on his F30 and F10
  units with new and old bootloader. (Plaintext is in the raw snapshot;
  not repeated in this README.)
- **42** GoelBiju, 21:33:27Z: says this concurs with the hash he cracked;
  asks Xander to demonstrate a shell.
- **43** moreply, 21:37:18Z (edited 21:40:36Z): disagrees with gatekeeping;
  offers cemck hardware to test: "3 units, dlink, emmc reader and so on."
- **44** GoelBiju, 21:45:04Z (edited 21:46:52Z): says the cracked key is
  still proprietary; agrees a real exploit chain is needed; gives hashcat
  details/statistics for the DES hash; quotes comment 43 as "10 units".

Comment 44's quote says "10 units" while the archived body of comment 43
says "3 units". The discrepancy is recorded, not resolved.

## Files

| File | Purpose |
| --- | --- |
| `issue1.json` | Raw GitHub API issue metadata (44 comments, updated 2026-12-29T21:46:52Z) |
| `issue1-comments.json` | Raw GitHub API array of all 44 comments |
| `README.md` | This provenance note |
| `SHA256SUMS.txt` | SHA-256 checksums for this directory's files |
