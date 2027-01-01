# HSFZ protocol research for this unit

## Scope

Offline research performed after observing the Lear gateway at `203.0.113.104`, its UDP `6811 → 7811` announcements, and open TCP listeners on `6801` and `6811`.

This document defines only the minimum read-only exchange proposed for the next captured vehicle session. It does not authorize coding, clearing, actuation, session changes, security access or programming.

## Sources preserved locally

Two independent open-source implementations were cloned under `references/`:

- `rawenet`, commit `1422c25c02a245cf532e8a26ed70f619c107b6b1`;
- `klartext`, commit `04c9ee520c3c33cbc933377ae57321c82e191319`.

Relevant files:

- `references/rawenet/pkg/hsfz/protocol.go`;
- `references/rawenet/docs/hsfz-protocol.md`;
- `references/klartext/crates/hsfz/src/frame.rs`;
- `references/klartext/crates/hsfz/src/discover.rs`;
- `references/klartext/crates/uds/src/service.rs`;
- `references/klartext/docs/protocol-reference.md`.

## Findings

### Transport

- HSFZ diagnostic traffic uses `6801/tcp`.
- Discovery/identification uses control word `0x0011` over `6811/udp`.
- HSFZ does not require DoIP-style routing activation before diagnostic messages.
- `6811/tcp` exists on our gateway but is not required for the minimal diagnostic read and remains unexplored.

### Frame layout

```text
[ LENGTH:u32 big-endian ][ CONTROL:u16 big-endian ][ BODY:LENGTH bytes ]
```

For diagnostic control `0x0001`, BODY is:

```text
[ SOURCE:u8 ][ TARGET:u8 ][ UDS bytes... ]
```

The length counts SOURCE + TARGET + UDS, but not the six-byte length/control header.

Observed/conventional logical addresses:

- tester source: `0xF4`;
- Lear/ZGW target: `0x10`, consistent with our observed ASCII `DIAGADR10`.

### Minimum read-only request

UDS `ReadDataByIdentifier` (`0x22`) for VIN DID `0xF190`:

```text
UDS: 22 F1 90
```

HSFZ-wrapped request:

```text
00 00 00 05 00 01 F4 10 22 F1 90
```

Breakdown:

| Bytes | Meaning |
|---|---|
| `00 00 00 05` | body length = 2 address bytes + 3 UDS bytes |
| `00 01` | HSFZ diagnostic request/response |
| `F4` | external tester source |
| `10` | gateway target from `DIAGADR10` |
| `22 F1 90` | read VIN |

Expected traffic:

1. gateway ACK, normally control `0x0002`;
2. positive diagnostic response, control `0x0001`, addresses `10 F4`, UDS `62 F1 90` followed by 17 VIN bytes; or
3. negative UDS response `7F 22 <NRC>`.

## Safety decision

The first active application payload will be only `0x22 F190`. UDS `0x22` is a read operation. The probe deliberately refuses:

- caller-supplied payloads;
- targets outside IPv4 link-local `203.0.113.1/16`;
- ports other than fixed TCP 6801;
- frames larger than 4096 bytes;
- unexpected HSFZ source/target addresses;
- all write, actuation, reset, coding, security and programming services.

The script defaults to dry-run. Network transmission requires the explicit `-Execute` switch during an authorized captured session.

## Validation on our unit

The request was executed once during capture `GW01_HSFZ_read_vin_01.pcapng`:

- request: frame 208;
- HSFZ ACK `0x0002`: frame 209;
- positive UDS `62 F1 90` with a 17-character VIN: frame 210;
- request-to-response time: approximately 3.73 ms;
- no additional application payload was transmitted.

## Uncertainties retained

- The purpose of `6811/tcp` on this Lear gateway is not established.
- An HSFZ `0x0012` alive-check is documented by some implementations, but another real-car capture reports UDS `3E 80` instead. Neither is needed for a single VIN read, so both are excluded from the first test.
