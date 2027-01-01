# Candidate ECU 0x63 — ASAM/ODX identifier read

## Reason for this DID

The previous `22 F197` system-name read proved that `0x63` is active but returned NRC `0x31`. The next single identification DID is `0xF19E`, standardized as `ASAMODXFileIdentifier`. When supported, it may provide a technical ECU/diagnostic-data identifier even if `systemName` is unavailable.

Support remains ECU-specific. A negative response is acceptable evidence and will not trigger another request automatically.

Sources preserved in `references/klartext` commit `04c9ee520c3c33cbc933377ae57321c82e191319`:

- `crates/client/src/client.rs`;
- `crates/semantic/src/did.rs` mapping `0xF19E → ASAMODXFileIdentifier`;
- `docs/protocol-reference.md`;
- `docs/superpowers/specs/2026-07-04-m11-svt-identification-design.md`.

## Fixed request

```text
00 00 00 05 00 01 F4 63 22 F1 9E
```

Expected positive payload:

```text
62 F1 9E [identifier bytes]
```

Expected negative payload:

```text
7F 22 [NRC]
```

## Safety controls

`scripts/hsfz_read_0x63_odx_identifier.ps1` fixes target `0x63`, service `0x22` and DID `F19E`; accepts no caller-defined diagnostic bytes; restricts the gateway IP to link-local; defaults to dry-run; and stops after the first final positive or negative response.

## Validation on the project unit

Executed once on 2026-09-20 while recording `captures/ethernet/ECU63_HSFZ_read_odx_identifier_01.pcapng`.

Observed exchange:

```text
F4 → 63: 22 F1 9E
63 → F4: 7F 22 31
```

The HSFZ ACK arrived after 1.1378 ms and the diagnostic response after 4.6674 ms. NRC `0x31` (`requestOutOfRange`) establishes only that `F19E` was unavailable in the observed default session. It does not identify or exclude the ECU. No fallback DID was sent.

See `captures/ethernet/ECU63_HSFZ_read_odx_identifier_01_analysis.md` for the packet-level record.
