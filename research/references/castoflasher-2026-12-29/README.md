# Casto Flasher public site - evidence snapshot (2026-12-29)

Context: in issue #1 comment 36 (GoelBiju, 2026-12-29T21:12:55Z) the site
<https://castoflasher.com/> is cited as evidence that a private team
obtained the L5 private signing key and sells access to it. The site was
fetched on 2026-12-29 at about 22:58 CET (21:58 UTC) to check what it
publicly states. This is external commercial content, archived only as
evidence; no purchase, contact or account was made.

## Files

| File | Source URL | SHA-256 |
| --- | --- | --- |
| `homepage.html` | <https://castoflasher.com/> | `278fe01477b33f44ee2177a118a97b55dd297a77d541f292b790870c1bd5ff16` |
| `compatibility.html` | <https://castoflasher.com/compatibility> | `549d203d84c0bd078659617fab3d4c27f556fc78db09d29cc25b963ae18d25fe` |
| `sitemap.xml` | <https://castoflasher.com/sitemap.xml> | `061d9009130817a8afe3bcb511ee9082e5488843ba500e4267ec6c5027e43360` |
| `robots.txt` | <https://castoflasher.com/robots.txt> | `7308cf9e15375989c89f9d5c6012a8b8d2a1d196be4cc74e04da49f2891b2878` |

## What the public pages show

- `homepage.html` is titled **"Casto Flasher: factory features for your BMW
  or Supra"**. It presents a phone app and store for paid in-car features:
  Remote Engine Start, Top Speed Limiter, CarLink for NBT (EUR 159), CarLink
  for CIC (coming soon), and Casto LiveControl (coming soon). The page says
  each feature has a price for one car and is installed with an MHD Universal
  adapter.
- `compatibility.html` is titled **"BMW remote start compatibility, model by
  model"** and discusses Remote Engine Start for G-series BMWs; it says F30/
  F31/F34/F80 and other F-series cannot take Remote Engine Start. It does
  not mention EntryNav1, L5 or CarPlay.
- The `sitemap.xml` lists pages for remote start, top-speed limiter, track
  modes/lap timer, CarLink/Android Auto menu headings and legal/about pages.
  It has no EntryNav1, iAP2, L5, SWE Creator or signing-key page.
- A customer review on the homepage mentions "Car Play in NBT on my X5 F15".
  That is NBT, not EntryNav1, and is not evidence about L5 or a signing key.

## Checks

Visible text of the homepage and compatibility page was searched for
`EntryNav`, `CarPlay`, `L5`, `SWE Creator` and `CarPlay activation`:

- no `EntryNav` or `CarPlay` claim in either page's visible text;
- no `SWE Creator` mention;
- occurrences of the literal `L5` in raw HTML are Next.js internal chunk
  markers (`$L5`), not an L5 key/security claim.

The site has Instagram/TikTok links (`sameAs` metadata:
`instagram.com/casto.automotive`, `tiktok.com/@casto.flasher`); those social
pages were not inspected here. Nothing on the archived public pages
substantiates the comment-36 claim that an L5 private signing key is sold
through this service, or that EntryNav1 is supported. The comment's claim
remains **reported for verification, not confirmed**.

## Handling

- Third-party commercial site; do not redistribute beyond this private
  research repository and do not treat marketing claims as technical facts.
- No purchase, trial, signup or direct contact was made, and none should be
  made without explicit owner approval.
