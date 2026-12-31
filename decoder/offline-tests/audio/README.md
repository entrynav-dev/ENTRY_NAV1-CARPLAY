# Offline tests: CarPlay A4A allocation bridge

These files test the gated F4.01 audio path in `tools/vmost_bridge.c` without
vmostd, the head unit, the car, or any live vMOST access.

## Build and run

```
cd offline-tests/audio
./build_host.sh          # host bridge + mock libvmostclient.so.1
python3 test_bridge.py   # 26 checks, writes build/test-results.txt
```

The host build compiles `tools/vmost_bridge.c` against `mock_vmostclient.c`.
The mock records every `vmostMostMsgSend` call in a canonical 24-byte target
header plus payload, and can inject reply frames from `BRIDGE_MOCK_RX` through
the real bridge callback path. `f4_server_model.py` mirrors the receiver rules
from the 130.026.001 AudioRoutingManager:

- fkt 0x100 PhysicalAllocate, op 6, 4 payload bytes -> ErrorAck 0x02
  ("METHOD NO MORE SUPPORTED"); the old op0/len1 frame is rejected earlier as
  invalid op type.
- fkt 0x107 PhysicalAllocateEvo, op 6, 5 payload bytes
  `[handle u16 LE][source u16 LE][edsp command u8]` -> accepted for known
  sources 0x1e / 0x1f and commands 0..0x83.
- fkt 0x101 PhysicalDeallocate, op 6, 4 payload bytes -> accepted.

The test checks the exact fixed header bytes and payload for Evo allocation and
deallocation, that no F4 frame is sent without an explicit option, that the old
`audio` argument is ignored with a warning, and that ErrorAck (0x09),
ProcessingAck (0x0a) and ResultAck (0x0d) replies are logged with parsed
handle/error/value fields.

## Bridge CLI

```
vmost_bridge [inject-fifo|-] [exit-request-file|-]
             --audio-alloc <source> <edsp-cmd> <handle>
             --audio-dealloc <source> <handle>
```

All three values are mandatory. There are no defaults and no startup audio
action. `source`/`handle` accept 0..0xffff, `edsp-cmd` 0..0x83; all may be
decimal or 0x-prefixed. Only one audio action is allowed per invocation.

The values used by the real A4A source service (`vmostAuxInUSB`) are:
source 0x1e (`A4A_1_Ent_MultiMedia`) with edsp command 0x1a, and source 0x1f
(`A4A_1_Int_Abs`, the XML's `A4A_1_Int_Mix`) with edsp command 0x1c. The
bridge does not embed them as defaults; pass them explicitly. The handle in
the source service is derived from its own vMOST instance; for the bridge it is
an opaque, caller-chosen in-flight tag and must be unique.

## Limits

This proves the bridge's bytes and reply parsing against a receiver model. It
does not prove vmostd routing, AudioRoutingManager's real I2C/JACK execution,
AudioProcess focus/volume binding, or safe live parameters. Those require the
separate HU validation after offline work is complete.
