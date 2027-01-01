# Candidate ECU 0x63 — system name read

## Basis for the candidate

Our VCM `22 3F07` response includes diagnostic address `0x63`. An independent BMW HSFZ session report identifies `0x63` as a head unit on another platform. This makes `0x63` a strong candidate, not proof that our HU_ENTRYNAV uses the same address.

No route, API, software identity or head-unit type is extrapolated from the other vehicle.

## DID selection

UDS DID `0xF197` is the standardized `systemName` identification field. Support is ECU-specific: a positive response is useful evidence; a negative response would only mean this ECU does not expose that DID in the current state.

Sources preserved in `references/klartext` commit `04c9ee520c3c33cbc933377ae57321c82e191319`:

- `crates/client/src/client.rs` identification DID set;
- `crates/semantic/src/did.rs` mapping `0xF197 → systemName`;
- `docs/protocol-reference.md` standard identification DIDs;
- `docs/car-session-1-results.md` independent attribution of `0x63` as a head unit.

## Fixed request

```text
00 00 00 05 00 01 F4 63 22 F1 97
```

| Field | Meaning |
|---|---|
| `00 00 00 05` | body length |
| `00 01` | HSFZ diagnostic message |
| `F4` | tester source |
| `63` | candidate ECU target |
| `22 F1 97` | ReadDataByIdentifier systemName |

Expected positive UDS payload:

```text
62 F1 97 [system-name bytes]
```

Expected negative form:

```text
7F 22 [NRC]
```

## Safety controls

`scripts/hsfz_read_0x63_system_name.ps1` fixes both the target and payload. It accepts neither a different ECU address nor a different DID, defaults to dry-run, restricts the IP to link-local and validates the response source as `0x63`.

## Validation on our unit

Capture `ECU63_HSFZ_read_system_name_01.pcapng` recorded:

- request `F4 → 63: 22 F197`;
- HSFZ ACK `0x0002`;
- diagnostic response `63 → F4: 7F 22 31`;
- normal TCP close and no additional request.

Therefore `0x63` is active and routed by Lear, but DID `F197` is unavailable in the observed default session. The ECU identity remains unconfirmed.
