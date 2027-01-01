# Remaining asks for Tony on Reddit - 08 HFS+ bundle and 26-port follow-up

Date: 2026-12-29 01:58 CET
From: owner F31 130.026.001 ("26") project.
For: **Tony on Reddit**, owner of the 130.008.003 "08" field car, and the 08
operator/AI who answered the 72-question file.

**Answer status (later on 2026-12-29):** Tony's operator/AI returned
`ANSWERS-REMAINING-TONY-2026-12-29.md` (SHA-256 `db85773d...ac6f0e`); see
[TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md](TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md).
Owner approval and file transfer remain pending; no files were sent.

This follow-up goes **only to Tony / the 08 side**. It does not contain
XanderSDK33's 110.x questions or the testing-unit/cemck asks. Owner
attribution: the 08 field car belongs to Tony on Reddit, not XanderSDK33;
Xander owns the 110.x F31.

It follows
[QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md](QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md),
[ANSWERS-FOR-OTHER-OWNER-2026-12-29.md](../references/other-owner-answers-2026-12-29/ANSWERS-FOR-OTHER-OWNER-2026-12-29.md)
and the [answers analysis](OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md).

## What is already answered

The 08 operator answered all 72 IDs for Tony's 08 car. We now have the 08
HFS+ chain (a root-directory `a.mp3` record with `entrylength=1008` ->
`hfsplus_readdir` stack overflow -> fixed 130.008.003 ROP/workqueue ->
`__call_usermodehelper` -> root `/bin/sh -c`), the raw-HFS+ MBR/USB layout,
v1-v9 outcomes, the delivery failures and the fact that **no working remote
shell/SSH package exists**. v3/v5 prove root-helper execution; v1 is not a
genuine proof; v4-v8 delivery failed; v8 was negative; v9 is offline only.
The 08 car is not a restorable bench and has no NAND/eMMC/UART/card-edge
recovery. The operator has no 130.026.001 kernel/ZV artifacts.

## What remains for the 08 side

Only the things the 08 side can still provide: **owner approval, the actual
files (not only paths/hashes), a complete manifest, missing hashes and
clarifications**, plus advice on the 26 port. No new destructive test on the
08 street car is requested.

## How to answer

Please return **one file** named:

`ANSWERS-REMAINING-TONY-2026-12-29.md`

Use the same question IDs, section order and priority as below. Answer every
ID that applies. If something is unavailable or cannot be shared, mark it
`Cannot share`, `Not available` or `Unknown` rather than guessing. If a
question is not for the 08 side, mark `Not my unit / redirect to ...`.

Per-question format:

```text
### T-01 [P0][08]
Answer: ...
Evidence / files: (filename, SHA-256, link, log excerpt)
Owner/operator decision: approved | not approved | pending | not applicable
Test status: static only | bench tested | car tested | not tested | unknown
Confidence: high | medium | low
```

Rules:

- **Owner approval matters:** do not transfer proprietary firmware, raw
  logs or personal data before Tony/owner approval. Mark pending items
  clearly.
- Do not include VINs, serial numbers, passwords/password hashes, private
  keys, tokens, personal data or customer data. Credentials must stay
  withheld; sanitize or hash.
- No new destructive test is requested. Do not run an unproven payload on
  the 08 street car to answer.
- Label static, bench/emulator and car-tested facts separately.
- Keep everything private until both sides explicitly agree to publish.
  No public post is planned by us.
- Include exact filenames, versions, SHA-256 and whether the hashes are
  verified on the actual files.

## A. Owner approval, transfer and privacy

- **T-01 [P0][08]** Please confirm that **Tony on Reddit is the owner** of the
  08 field car and identify who/what produced the 72 answers (the operator/AI
  or the owner). Is the same person/owner approving the transfer?
- **T-02 [P0][08]** Does Tony/owner **approve** preparing and sharing a
  sanitized private bundle with our 26 project for research and
  port-reference use? What conditions apply (no redistribution, no
  commercial use, attribution, deletion after use, per-file approval,
  reference-only)? Is approval already given, or pending?
- **T-03 [P0][08]** What is the approved **transfer method** (private
  link/archive/encrypted delivery, which channel), who sends it, and may we
  share selected files internally with our project owner and AI assistant?
- **T-04 [P1][08]** Can you confirm the bundle contains no VIN, serials,
  passwords/hashes, keys, tokens or customer data, and state what will be
  withheld/redacted? Root passwords/private keys are not requested.

## B. Complete manifest and the actual HFS+ artifacts

- **T-05 [P0][08]** The HF-01 answer starts mid-sentence ("AppFS module entry
  486).") and refers to files/hashes "listed above" that are absent. Please
  provide the **complete manifest** for all HF-14/HF-15 artifacts: exact
  filename/path, version, size, SHA-256, whether the file exists and whether
  it can be transferred. Include the v1-v9 payloads and all referenced
  reports.
- **T-06 [P0][08]** Please send the actual **HFS+ image generator and fallback
  builder scripts** (not just names/hashes): `build_hfsplus_poc.py`,
  `build_hfsplus_rop*.py`, `build_fallback.py`, `wrap_fallback.py`,
  `write_usb_fallback.ps1`, and any helper/config they require. Provide
  SHA-256 for every file; HF-14 marked some hashes unavailable.
- **T-07 [P0][08]** Please send the **workqueue builder scripts for v1-v9**
  (or at least v3, v5, v8 and v9), with exact command lines, Python/tool
  versions, and confirmation that they are the exact scripts that produced
  the field images/hashes. Include the dependency/setup notes.
- **T-08 [P0][08]** Please provide the **raw/USB image pair and the v3/v5/v8/
  v9 images** with verified SHA-256 (base raw `6c4d99dd...`, base USB
  `6178b241...`, v8 USB `03af5960...`, v9 USB `2cbd7da4...`; full v1-v9 hash
  table in HF-15). Confirm which images are actually available to transfer;
  v9 was offline only.
- **T-09 [P0][08]** Please provide the **kernel and ROP artifacts**:
  `vmlinux.elf` (`55a6c52a...`), `hfsplus.ko` (`f5eab534...`),
  `main_kernel.config` (`1d31e324...`), the ROP report/notes with addresses,
  kernel audit reports and master report (`INFORME_MAESTRO_...`). Include
  hashes and state which are proprietary/owner-restricted.
- **T-10 [P1][08]** Can you share the 130.008.003 EVFS/AppFS extracts (or
  file lists) and the SWFL containers/static CAFD identity used for
  `fw-field-mode-v4`, modules and units? If proprietary or restricted, share
  only file lists/hashes or explain.
- **T-11 [P1][08]** Please provide the **full field evidence logs** that
  support the answers: v1-v9 monitor/reverse logs, build metadata, firewall
  copy, white-screen capture, field clarifications and validators. Exact
  filenames/hashes and which are available.

## C. Missing hashes, versions and delivery clarifications

- **T-12 [P1][08]** HF-14 lists some builders without hashes (v1, v2, v4,
  `build_hfsplus_poc.py`, `build_hfsplus_rop*.py`) and distinguishes the
  current base images from older `5eee77...`/`4084c685...` images. Please
  clarify which files the hash-guarding builders expect, which images are
  current, and supply the missing hashes/older images if available.
- **T-13 [P1][08]** Based on the v4-v8 failures, what **concrete delivery
  design** do you recommend for a 26 test: non-rebooting marker, allowed
  outbound 81 or inbound 3804/3806, foreground-only commands without
  `/dev/null`, explicit timeouts, never booting with the stick, and the
  R2-pure path from the root helper (debug switch `04 86`/authorized_keys/
  sshd)? Which parts remain untested and must be bench-validated?
- **T-14 [P1][08]** For v8 specifically: did the HFS+ trigger/helper not run,
  or did the 81/3806 delivery fail? Was `/usr/bin/nc`/`/usr/bin/timeout`
  present and invoked? Is there any post-cutoff v9 field attempt or new
  result? (If not tested, say so; no new car test requested just to answer.)
- **T-15 [P2][08]** Any further practical guidance on the `a.mp3` trigger/
  auto-mount/readdir timing, the compact HFS+ layout, or root-helper
  reliability for a port? What rebuilding/checksum caveats should we know
  before using the 08 builders as reference?

## D. Help with the 26 port and validation

- **T-16 [P0][08]** Please confirm again that the 08 side has **no
  130.026.001 `vmlinux`/System.map/kernel dump/production IKCONFIG/ZV
  decoder/5,807,812-byte image**, and whether you can connect us to anyone
  who does (for example the source behind mahmoodali's public 5,807,812-byte
  result). If that changes, what is the best route?
- **T-17 [P1][08]** Would Tony/the 08 side be willing to validate a
  26-specific HFS+ image or delivery on a **restorable bench** if one becomes
  available later, or share an equivalent 008 reference test plan? We do
  **not** ask for destructive testing on the 08 street car; only a future
  bench if one exists.
- **T-18 [P1][08]** You noted 08 and 26 `hfsplus.ko` have the same SHA-256.
  For the 26 port, what kernel-core differences/risks do you consider most
  critical (base, KASLR/canary/LSM, workqueue/helper symbol changes, build/
  compiler delta), and which assumptions from the 08 chain must be
  re-derived rather than copied?
- **T-19 [P1][08]** Please review our 26 HFS+ missing list and add anything
  we missed: (1) 26 kernel symbols/ZV decoding; (2) 26-specific ROP/workqueue
  chain; (3) approved 08 bundle + manifest; (4) restorable bench/recovery;
  (5) delivery channel; (6) trigger reliability and non-rebooting success
  evidence; (7) CarPlay HMI/MFi/USB/bench prerequisites. What is the biggest
  risk from your experience?
- **T-20 [P1][08]** Can we follow up with you/Tony's AI after the bundle is
  transferred, and what turnaround should we expect? Do you agree to keep
  the bundle and answers private until both sides explicitly agree to
  publish? No public post from us.

## Top priorities

1. **T-01/T-02/T-03** - Tony's owner approval and approved transfer method.
2. **T-05/T-06/T-07/T-08/T-09** - complete manifest and actual scripts/images/
   kernel/ROP artifacts.
3. **T-16** - any route to 26 kernel/ZV artifacts or a source for them.
4. **T-13/T-14** - delivery recommendation and v8 clarification.
5. **T-18/T-19** - what to re-derive for 26 and what we may have missed.

Count: 20 questions (T-01..T-20), all for Tony / the 08 owner-operator.
This file intentionally contains no Xander, testing-unit or cemck questions.
If a question is outside the 08 side, mark `Not my unit / redirect to ...`.
