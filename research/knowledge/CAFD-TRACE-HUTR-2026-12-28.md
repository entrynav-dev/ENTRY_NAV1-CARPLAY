# CAFD 00000DED: TRACE is HUTR, not a debug/SSH switch

Date: 2026-12-28
Status: offline data + static binary check complete; no car write/test.
Scope: 130.026.001 / 130.016.001 / 010.006.019 reference, CAFD 00000DED.
Related: [FINDINGS-DB-2026-12-28.md](FINDINGS-DB-2026-12-28.md) F-026/F-046,
[Xander GitHub audit](../reports/XANDER-GITHUB-ABGLEICH-2026-12-28.md).

> **Update 2026-12-29 (issue #1 comment 25, external live report):**
> DjSpacies reports a 130.026.001 F25 X3 HU_ENTRYNAV with CAFD
> `00000DED-003.015.041` (the same CAFD version as our 26 F31). On arrival
> TRACE/HUTR at `0x30040B` read `0x00` (`nicht_aktiv`), not the `0x01`
> reference default. He coded it `00 -> 01` through BimmerCode expert-mode
> normal NCD (`10 41`, level `0x01`) with clean readback and reboot, no
> security access. This confirms TRACE is user-codable on a live 130.026
> car and does not change the conclusion that `01` selects hybrid/DLT, not
> debug/SSH. It is one third-party F25 report, not a measurement of our
> F31; see [F-078](FINDINGS-DB-2026-12-28.md) and
> [ISSUE1-COMMENTS-24-26-2026-12-29.md](../reports/ISSUE1-COMMENTS-24-26-2026-12-29.md).

## 0. Context: the two newest issue comments (re-read 16:35 CET)

- Comment 14 (Xander, 11:48 UTC): corrects the HU CAFD to `00000DED`
  (`003_015_007` on his 110.x F31); an initial E-SYS CAF-Viewer read shows
  A4A / REMOTE_HMI / SWUP / TERMINAL_UI_PORT and one `DEBUG_` parameter,
  `DEBUG_HCI_TRACE_EIN_AUS`. He plans to enumerate the CAFD for the
  fw-debug-mode flag.
- Comment 15 (GoelBiju, 15:13 UTC, edited 15:32 UTC): reports a successful
  DES crack (~60 USD), asks how Xander reached field mode, and links
  `ulascansenturk/entrynav1-recon`. The comment itself does not mention CAFD;
  the CAFD/debug-mode aim came in Goel's private message at XX:XX:XX:XX:XX:XX
  quoted below.

This is consistent with Xander's comment 14: the only `DEBUG_` FDL name is
the BT HCI trace. The hybrid/HUTR flag is named `TRACE`; current PSdZData
trims FDL names to dots, so a plain E-SYS tree can hide it. That is why a
decoded/untrimmed CAFD name table is useful, as Goel says.

## 1. Question and short answer

Goel's message (quoted by the project lead, 2026-12-28 XX:XX:XX:XX:XX:XX):

> Basically aim is to find how to flip the coding flag on the debug mode -
> debug_mode_manager
> You need the CAFD file
> Decrypted though
> It will be inside the psdzdata package

Short answer: yes, the coding byte can be found and tested offline, and the
CAFD file is indeed the right place to look for its name and allowed values.
But the flag is **not a debug-mode selector**. In CAFD `00000DED` it is:

- group `3004` (`SYSTEM_EINSTELLUNGEN`), called `/coding/System_Adjustment`
  in the running rootfs;
- byte `0x0B` (offset 11), mask `0xFF`;
- function **`TRACE`**;
- values: `00 = nicht_aktiv`, `01 = ext_tracing`, `02 = int_tracing`.

Our project already identifies this byte as HUTR. `debug_mode_manager`
3.9.0 / 3.5.0 reads it through `get_coding_flags()` and treats only value
`01` as hybrid field mode (ASIX/Edimax plus DLT firewall 3490/3804/3806,
sshd off). Value `00` and value `02` fall into plain field mode. Debug mode
(sshd, full debug firewall) is selected by `/var/opt/firewall/switch` or
`debug_mode_manager start`, not by this CAFD byte.

Goel is right that one needs the CAFD definition (or an untrimmed name map)
to see the name `TRACE` and the value labels; current PSdZData ships CAFD
names trimmed to dots, so E-SYS alone shows `.` for them. The flag is inside
PSdZData, as stated. The label "debug mode" is the mistake: the CAFD calls it
`ext_tracing`/`int_tracing`, and the binary maps only `ext_tracing` (1) to
the hybrid field profile, not to SSH/debug.

## 2. CAFD evidence

Artifact pack: [`references/cafd-00000ded-2026-12-28/`](../references/cafd-00000ded-2026-12-28/README.md).

Source: BMW untrimmed name table for CAFD ID `00000DED` from
`shamair28/OpenCAFDMap` (MIT), commit `00661bd77844a789da4b8b6f68fd9fbb83bd8db5`,
file `definitions/untrimmed/00000DED.tsv.gz`, SHA-256
`471aa582880a8def9a6a2cd32ce16e69bb683798ba83139d8ecd0c31dbfda281`.
It contains three group-3004 layouts; all three have the same function and
values at byte 11:

```text
G 3004 ... SYSTEM_EINSTELLUNGEN
F 3004 <layout> 11 11 11111111b TRACE
V 3004 <layout> 11 11 11111111b 00 nicht_aktiv
V 3004 <layout> 11 11 11111111b 01 ext_tracing
V 3004 <layout> 11 11 11111111b 02 int_tracing
```

The group is 150 bytes long (bytes 16..149 are `UNBELEGT`). This matches the
150-byte `/coding/System_Adjustment` file and DID `0x3004` (NCD base
`0x300400`) from our own 130.026.001 analysis.

Other CAFD names with debug/trace/remote in `00000DED`:

- `DEBUG_HCI_TRACE_EIN_AUS`: group `3003`, byte 2, bit `0x80`, values
  `nicht_aktiv`/`aktiv`; BT HCI tracing, not SSH/debug.
- `REMOTE_HMI`: group `3000`, byte 107; remote HMI, not a shell.
- `EXTERNE_MOST_DIAG`, `EXTERNER_MOST`: group `3004`, byte 10; MOST
  diagnostics, not Linux debug.
- No CAFD function named HUTR, debug mode, SSH, Linux, firewall, ASIX or
  similar exists in the 00000DED name table.

## 3. NCD and reference-coding evidence

Public NCD sample: `CAFD_00000DED_003_012_025.ncd` (NBT coding, CAFD 3.12.25,
generic VIN) from `DAviS0d/BMW-NBT-Emulator` commit
`6a7efd89a4a05039751bef3be9e7bba4a3cc3bef`, SHA-256
`6c4aa26128d47a6886dbf49c4648b21eb82adccae149791d76ace8fc3c6d3989`.
It is not an EntryNav or 26-car dump; it is used only because it carries the
same CAFD layout in S-record form.

Parsed result:

- S0 header: CAFD `00000DED`, version `3.12.25`.
- Full group `0x3004`: 150 bytes at `0x300400..0x300495`.
- `0x30040B = 0x00` -> `TRACE = nicht_aktiv`.
- Group `0x3000` 152 bytes, `0x3001` 151 bytes, `0x3002`/`0x3003`/`0x3004`/
  `0x3005` 150 bytes, `0x3006` 8 bytes (matching the six `/coding` groups).

Our EntryNav reference coding files (from EVFS):

| File | SHA-256 | Byte 0x0B | TRACE label |
| --- | --- | --- | --- |
| 130.026.001 active `/coding/System_Adjustment` | `b66d6376...2512` | `0x01` | ext_tracing |
| 130.026.001 `coding/default/System_Adjustment` | `b66d6376...2512` | `0x01` | ext_tracing |
| 130.026.001 `coding/MMFactory/System_Adjustment` | `b66d6376...2512` | `0x01` | ext_tracing |
| 130.016.001 active | `b66d6376...2512` | `0x01` | ext_tracing |
| 010.006.019 active | `f6d8c794...383a` | `0x01` | ext_tracing |

So the reference EntryNav images are already coded `ext_tracing` (our HUTR=1
hybrid baseline); the public NBT sample is `nicht_aktiv`. The 26 car's own NCD
is still unread. The 130.008.003 field car's original value is not in this
repo; the 0.10.0 run wrote HUTR=01.

Reproduce:

```sh
cd /path/to/carplay-f31-entrynav
python3 scripts/verify_cafd_trace.py
```

Expected: `RESULT: PASS ...`.

## 4. Binary behavior: why TRACE is not debug mode

Reference: 130.026.001 `debug_mode_manager-3.9.0` (SHA-256
`85d94a165fa624a454a3de3e322c904ba3724e4cfca3a977825c4035ba609fc4`);
010.006.019 `debug_mode_manager-3.5.0` has symbols and the same call shape.

Disassembly of 3.5.0 (reproducible with `objdump`, see evidence README):

```text
ab20: mov r1, #4                 ; group 4
ab28: mov r2, #11                ; offset 0x0B
ab2c: mov r3, #255               ; mask 0xFF
ab30: bl  GetValue_HKPCOD
...
ab48: cmp r6, #1                 ; only 1 is accepted
ab50: movne r5, r7               ; else 0
ab54: moveq r5, r6               ; 1 stays 1
```

`do_field_mode` then calls `check_and_set_sshd(false)` and passes the result
to `check_and_set_kmodule_asix`, `check_and_set_kmodule_edimax` and
`check_and_set_rules`. `check_debug_mode()` (reads
`/var/opt/firewall/switch`) decides whether `do_debug_mode` runs; the CAFD
flag is not in that decision.

Consequences for TRACE values:

| TRACE | CAFD label | get_coding_flags() | automatic mode result |
| --- | --- | --- | --- |
| 0x00 | nicht_aktiv | 0 | plain field; sshd off, no DLT |
| 0x01 | ext_tracing | 1 | hybrid field; ASIX/Edimax + DLT 3490/3804/3806, sshd off |
| 0x02 | int_tracing | 0 | plain field in 3.9.0/3.5.0; not debug, not hybrid |

The 3.9.0 binary is stripped in our extract; the 3.5.0 symbols plus the
matching 3.9.0 analysis in `docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md` and
`research/nw-stock-2026-12-25/local-evidence.md` give the same result.
Xander's 110.x binary is not available here; Q-010/Q-016 stay open for its
exact version and call graph.

Debug mode requires one of:

1. `/var/opt/firewall/switch` with a debug value (`617*k + 541`, k >= 1,
   e.g. `0x0486`); file is 0600 and writing it needs root.
2. `debug_mode_manager start` (setuid root, gid 2002/udsdiag), reachable via
   F028 (session 0x60 + SA level 0x15, closed) or after root/DLT.
3. Root on the HU, then the switch/start path.

## 5. Can we test it? Yes, in three steps

### Step A - offline (done here)

- CAFD name/value table: TRACE at group 3004/0x0B, values 0/1/2.
- NCD sample and EntryNav reference byte check: PASS (script above).
- Binary mapping: only 1 -> hybrid; debug is the switch/start path.

### Step B - read-only on the 26 car (next safe action)

During 26 Stage 1:

1. E-SYS Read Coding Data, save the original NCD, note CAFD version
   (expected `00000DED_003_015_041`).
2. Inspect byte `0x30040B` (group 3004) with the installer helper or
   `scripts/ncd_hutr.py`; record value and CAFD label.
3. Expected outcomes:
   - `0x01` (ext_tracing): car is already in the hybrid baseline; Stage 4 can
     be skipped. DLT 3490 still needs the armrest USB-Ethernet adapter.
   - `0x00` (nicht_aktiv): HUTR=0; with the gated build/E-SYS, set only this
     byte to 01 and verify readback. Expect DLT 3490, not SSH.
   - `0x02` (int_tracing): do not assume hybrid or debug; 3.9.0 maps it to
     field. Stop and report; restore/set 01 only with a documented plan.
4. Do not edit any other CAFD byte. Do not look for a separate "debug"
   parameter; only `TRACE` and `DEBUG_HCI_TRACE_EIN_AUS` exist.

### Step C - functional test (only after gates)

- If HUTR was 00 and becomes 01, test with adapter: DLT 3490/3804/3806 open,
  SSH 22 closed. That confirms TRACE=1 == hybrid.
- Do not expect or claim debug/SSH from TRACE=01.
- Testing TRACE=02 or debug switch requires a separate bench/recovery plan;
  not part of 26 Stage 1 and not a zero-foothold route.

## 6. What to tell Goel (draft, not posted)

"Thanks - you are right that the coding flag is defined in CAFD and that the
CAFD is in PSdZData. We decoded the 00000DED name table and checked a real NCD:
the flag is `TRACE` in group 3004 (SYSTEM_EINSTELLUNGEN), byte 0x0B, with
00=nicht_aktiv, 01=ext_tracing, 02=int_tracing; it is the byte we call HUTR.
But `debug_mode_manager` only treats 01 as hybrid field mode (ASIX/DLT, sshd
off); 00 and 02 fall back to field. Debug mode is selected by
`/var/opt/firewall/switch` or `debug_mode_manager start`, not by a CAFD debug
flag. The only `DEBUG_` CAFD item in 00000DED is DEBUG_HCI_TRACE_EIN_AUS (BT
HCI trace). So the CAFD route gives hybrid/DLT, not debug/SSH. Do you have an
NCD from a 110.x unit or the exact CAFD version, so we can compare TRACE
values?"

No password, exploit detail, VIN or installer key belongs in that message.

## 7. Sources and artifacts

- `references/cafd-00000ded-2026-12-28/untrimmed_00000DED.tsv.gz` - CAFD
  00000DED untrimmed names (OpenCAFDMap, MIT).
- `references/cafd-00000ded-2026-12-28/CAFD_00000DED_003_012_025.ncd` - public
  NBT sample; layout evidence only.
- `scripts/verify_cafd_trace.py` - reproducible check.
- `extract/evfs_root/1608752697/ev_fs/coding/System_Adjustment` - 130.026.001
  active; `default` and `MMFactory` copies; 130.016/010 equivalents.
- `extract/evfs_010_006_019_root/1917132668/ev_fs/bin/debug_mode_manager-3.5.0`
  - symbols and disassembly.
- `docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md`, `research/nw-stock-2026-12-25/local-evidence.md`
  - 3.9.0 call order and switch-file rule.
- `docs/NEW-FINDINGS-2026-12-27.md` - HUTR at group 4 offset 0x0B, normal NCD
  coding path.
- `docs/26-LOW-RISK-TESTPLAN-2026-12-28.md` - 26-car gates.
- Xander issue #1 comments 14 (11:48 UTC, CAFD 00000DED correction) and 15
  (15:13 UTC, edited 15:32 UTC, GoelBiju) - captured in
  `references/github-xander-issue-1-2026-12-28.md`.
- Xander issue #1 comment 25 (DjSpacies, 2026-12-29T00:12:02Z, live
  130.026.001 F25 CAFD `003.015.041`, HUTR `0x00 -> 0x01`) - captured in
  `references/github-xander-issue-1-2026-12-29.md`; analysis in
  `reports/ISSUE1-COMMENTS-24-26-2026-12-29.md`.
