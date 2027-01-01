# CAFD 00000DED evidence pack (2026-12-28)

Purpose: test the claim that the debug-mode coding flag for
`debug_mode_manager` can be found by decoding the CAFD `00000DED` from
PSdZData. Result: the flag is the CAFD function `TRACE` in group `3004`
(`SYSTEM_EINSTELLUNGEN`) at byte `0x0B`, but it selects hybrid/tracing, not
debug/SSH. See [`knowledge/CAFD-TRACE-HUTR-2026-12-28.md`](../../knowledge/CAFD-TRACE-HUTR-2026-12-28.md).

## Files

| File | SHA-256 | Source / status |
| --- | --- | --- |
| `untrimmed_00000DED.tsv.gz` | `471aa582880a8def9a6a2cd32ce16e69bb683798ba83139d8ecd0c31dbfda281` | BMW untrimmed CAFD name table for ID `00000DED` from `shamair28/OpenCAFDMap`, commit `00661bd77844a789da4b8b6f68fd9fbb83bd8db5` (MIT). Contains names for all three group-3004 layouts in the bundle. |
| `CAFD_00000DED_003_012_025.ncd` | `6c4aa26128d47a6886dbf49c4648b21eb82adccae149791d76ace8fc3c6d3989` | Public NBT coding sample `CAFD_00000DED_003_012_025.ncd` from `DAviS0d/BMW-NBT-Emulator`, commit `6a7efd89a4a05039751bef3be9e7bba4a3cc3bef`; `NOTICE.md` says included with the owner's consent. CAFD 3.12.25, generic VIN. Used only to verify the NCD layout and byte position, not as a 26-car or EntryNav image. |

`scripts/verify_cafd_trace.py` reads both files and checks the name/value
mapping and bytes. It also reads our local 130.026.001, 130.016.001 and
010.006.019 `/coding/System_Adjustment` extracts when present.

## Key facts

- Group `3004` is named `SYSTEM_EINSTELLUNGEN` in the CAFD; our runtime file is
  `/coding/System_Adjustment`. It is 150 bytes (DID `0x3004`, NCD base
  `0x300400`).
- Byte `0x0B` (offset 11) is the function `TRACE`, mask `0xFF`.
- `TRACE` values: `00 = nicht_aktiv`, `01 = ext_tracing`, `02 = int_tracing`.
- All three group-3004 layouts in the bundle agree on this position and on the
  labels.
- The public NBT NCD sample (CAFD 3.12.25) has a full 150-byte group `3004`
  and `0x30040B = 0x00` (`nicht_aktiv`).
- Our EntryNav reference coding files have `0x30040B = 0x01` (`ext_tracing`):
  130.026.001 active/default/MMFactory, 130.016.001 active, and 010.006.019
  active. The 26 car's own NCD has not been read.
- `DEBUG_HCI_TRACE_EIN_AUS` exists separately in group `3003` (byte 2, bit
  `0x80`), values `nicht_aktiv`/`aktiv`; it is BT HCI tracing, not SSH/debug.
- No CAFD function named HUTR, debug mode, SSH, Linux or firewall exists in
  the 00000DED name table. HUTR is our project label for the `TRACE` byte.

## Reproduce

```sh
cd /path/to/carplay-f31-entrynav
python3 scripts/verify_cafd_trace.py
```

Expected last line:

```text
RESULT: PASS - CAFD 00000DED names TRACE at group 3004/0x0B; sample NCD has 00=nicht_aktiv, EntryNav reference has 01=ext_tracing.
```

Binary behavior (from the local debug_mode_manager analysis):

```sh
objdump -d --start-address=0xab10 --stop-address=0xac20 \
  extract/evfs_010_006_019_root/1917132668/ev_fs/bin/debug_mode_manager-3.5.0
```

- `get_coding_flags` calls `GetValue_HKPCOD(4, 11, 0xFF)` and returns 1 only
  when the value is 1 (`cmp r6,#1`; `moveq r5,r6`, else 0).
- `do_field_mode` calls `get_coding_flags`, sets sshd false, and passes the
  flag to ASIX/Edimax and firewall-rule selection. 1 selects the hybrid field
  profile; 0 selects plain field. 2 is treated as 0 by this function.
- 3.9.0 (130.026.001/130.016.001) has the same call graph per
  `docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md`; Xander's 110.x binary is not
  available here.

License notes: `OpenCAFDMap` is MIT. `BMW-NBT-Emulator` code is PolyForm
Strict 1.0; the NCD is a BMW coding file included there with the owner's
consent. This pack is in a private research repository; do not republish the
NCD or the name table without checking the source terms.
