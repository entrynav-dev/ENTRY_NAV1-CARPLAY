# VCM configured ECU list — DID 0x3F07

## Purpose

Define the next single read-only request after confirming HSFZ and `0x22 F190` on our Lear gateway.

## External validation

The locally preserved `klartext` source at commit `04c9ee520c3c33cbc933377ae57321c82e191319` identifies:

```text
UDS 22 3F07
STATUS_VCM_GET_ECU_LIST_ALL
```

Its independent real-vehicle capture report confirms a positive response shaped as:

```text
62 3F 07 [count:u16 big-endian] [one u8 diagnostic address per entry]
```

The example capture contained a count of 32 followed by exactly 32 addresses. The implementation and report stress that this is the VCM's configured or “should be present” superset. It is not proof that every address currently represents a physically present and awake ECU.

Relevant preserved files:

- `references/klartext/docs/car-session-1-results.md`;
- `references/klartext/crates/uds/src/identity.rs`;
- `references/klartext/crates/uds/src/service.rs`;
- `references/klartext/crates/client/src/client.rs`.

## Request for our gateway

```text
00 00 00 05 00 01 F4 10 22 3F 07
```

| Field | Meaning |
|---|---|
| `00 00 00 05` | HSFZ body length: 2 address bytes + 3 UDS bytes |
| `00 01` | HSFZ diagnostic request/response |
| `F4` | tester source |
| `10` | Lear/ZGW target |
| `22 3F 07` | read configured VCM ECU list |

## Expected response

1. HSFZ ACK control `0x0002` echoing `22 3F 07`.
2. HSFZ diagnostic response control `0x0001`, source `0x10`, target `0xF4`.
3. UDS positive response `62 3F 07` plus count and addresses, or negative `7F 22 <NRC>`.

## Safety controls

`scripts/hsfz_read_vcm_ecu_list.ps1`:

- contains a fixed request and accepts no caller-controlled payload;
- restricts the destination to IPv4 link-local and fixed TCP 6801;
- validates HSFZ source/target and response type;
- requires the declared address count to equal the bytes actually returned;
- defaults to dry-run and requires explicit `-Execute` for transmission.

## Interpretation limit

This read can provide diagnostic addresses but not ECU names. It must not be described as direct identification of HU_ENTRYNAV. Mapping a returned address to the head unit requires a subsequent, separately authorized read of identification data or another direct correlation method.

## Validation on our unit

Capture `GW01_HSFZ_read_ecu_list_01.pcapng` confirmed:

- request `22 3F07` at frame 11;
- HSFZ ACK at frame 12;
- positive `62 3F07` at frame 13;
- declared count 17 and exactly 17 address bytes;
- no other diagnostic request transmitted.

Returned order:

```text
10 40 30 67 1C 56 12 60 72 78 5E 01 29 17 18 61 63
```
