# REPORT2: A4A PhysicalAllocateEvo, AudioProcess/A4A source service, focus path, and gated bridge

Offline only. No head unit, car, vmostd, or native binary was modified. Source edits: `tools/vmost_bridge.c`; new tests/simulator under `research/car26-carplay-130-swdecode-2026-12-31/offline-tests/audio/`.

## 1. Exact PhysicalAllocateEvo call (derived, not guessed)

`AudioProcess` does not emit PhysicalAllocateEvo. Its `CAudioRoutingManagerLogDev::sendPhysicalAllocate` at 0x640b8 calls `setVirtualDeviceMap(..., fkt=0x0100)` and its `CAudioRoutingManagerClient::requestPhysicalAllocate` path uses the legacy function (see `evidence/a4a-evo-call.txt`, `ap.r2` project). That is the rejected 0x0100 call.

The only firmware call site found for PhysicalAllocateEvo with the A4A source mapping is the A4A/AuxIn source service `vmostAuxInUSB` (`CSimAuxiliaryInput`), which references `A4A_1_Ent_MultiMedia` and `A4A_1_Int_Abs`. Its generated proxy class `CPxyAudio_Routing_Manager` (in `extract/afs_root/1410191851/app_fs/media/lib/libauxin-generic-proxies.so.0.0.1`) registers the F4.01 methods with fkt IDs: 0x107 PhysicalAllocateEvo, 0x100 PhysicalAllocate, 0x101 PhysicalDeallocate, 0x102 RoutingTable, 0x103 CreateConnection, 0x104 RemoveConnection, 0x105 Bind, 0x106 Unbind (`CPxyAudio_Routing_Manager::init` at 0x4a9f8).

`CPxyAudio_Routing_Manager::CPhysicalAllocateEvo::startResultAck(u16 handle, u16 source, Edsp_play_commands cmd)` at 0x4b2c4 writes op type 6 (`StartResultAck`), then two UWords (handle, source), then one UByte (command, max 0x83), and sends. The exact frame is:

- 24-byte header: addr `0x0000` (from the original daemon builder), fblock `0xF4`, instance `0x01`, fkt `0x0107`, reserved 0, op `0x00000006` (LE), len `5`, reserved2 0, data pointer, channel 0.
- payload (LE): `[handle u16][source u16][edsp_play_command u8]`.

Actual A4A values (`CSimAuxiliaryInput::sourceNumberToVirtualDevice` and `onSourceActivity_startResult`, see `evidence/a4a-evo-call.txt`):

| local source | A4A name | virtual source | edsp command | source evidence |
|---|---|---|---|---|
| 3 | A4A_1_Ent_MultiMedia | `0x001e` (30) | `0x1a` (26) | mapping at 0xdeef8; branch at 0xcf5e8 (else branch, log text "Changing source to mp3") |
| 5 | A4A_1_Int_Abs (XML slot A4A_1_Int_Mix) | `0x001f` (31) | `0x1c` (28) | mapping; branch at 0xcf524 |
| 6 | analog auxin (not mapped to a virtual source in this build) | 0 | `0x17` | branch at 0xcf454 |

The Evo call is made on SourceActivity active (`eActivity == 2`). Handle: allocation uses `(CSvcBase::getInstance() | 0x2400)`; deallocation uses the same value `+ 0x10`; CreateConnection uses `+ 0x30`. `AudioProcess`'s legacy LogDev uses a different strategy: a 16-bit incrementing counter at object offset 0x30, wrapped/skipped at 0xffff (function 0x62c58). Thus handles are not random connection IDs; they are sender-instance tags chosen by the caller.

Deallocation is `fkt 0x0101`, op 6, len 4, payload `[handle u16][source u16]`, with the source service using `(instance|0x2400)+0x10` as handle. The AudioRoutingManager handler does not require the dealloc handle to equal the allocation handle; it only uses it for reply/error correlation.

## 2. Full A4A routing sequence and where AudioProcess fits

1. HMI/application asks AudioProcess to make a source audible/focused. AudioProcess exports DSI methods under `mm_audio_prj_am_CDSIAudioManagement`: `requestRequestFocus`, `requestReleaseFocus`, `requestMakeAudible`, `requestRegisterSourceMapping`, `requestGetSourceMapping`, `requestRegisterSinkMapping`, `requestGetSinkMapping`, `prepareActiveSession`, register/unregister callbacks. The related service name `AudioManagement.DMMAudioManagement` is also present. Other apps (NavEntryController, Connectivity, TunerApp) contain `CDMMAudioManagementProxy` and logs such as `calling 'RequestFocus', source:%d;sink:%d` and `calling 'MakeAudible', source:%d;sink:%d`.
2. AudioProcess's router/ConnectionMaster layer (CRouter, CConnection, CAudioRoutingManagerClient, CConnectionMasterLogDev) maintains source/connection tables and asks the source/sink to allocate or become active. AudioProcess's own legacy `sendPhysicalAllocate` still targets fkt 0x0100, so it is not the A4A Evo path on this build.
3. The A4A source service receives Allocate/SourceActivity for its local source. On Allocate it sends `CCreateConnection::startResultAck(handle=(instance|0x2400)+0x30, source=0x001e, localSourceNr=3, 0)` to AudioRoutingManager (Ghidra `onAllocate_startResult`, lines 196-213). On SourceActivity active it sends the Evo frame above; on SourceActivity inactive/off it sends PhysicalDeallocate. On deallocation it also calls RemoveConnection (imported proxy method; not decompiled in full).
4. AudioRoutingManager's PhysicalAllocateEvo handler performs the DSP I2C command round-trip. After the I2C resultAck it calls `C_ARM_SourceManager::physicalAllocate(sourceId)`, which finally creates the JACK connections `J_a4a` -> `system:playback_1/2` (non-top-hifi stereo mapping). Bind/Unbind (0x105/0x106) belong to the same F4.01 service but were not seen in the source-service paths; AudioProcess/ConnectionMaster drives the logical route and sink binding.

Volume binding: only with the AudioProcess path. The physical Evo call can make AudioRoutingManager allocate source 30 and connect it to TDM, but AudioProcess would still have no A4A ConnectionIdTable/foreground-source entry, so RequestFocus/MakeAudible and the amplifier volume binding would not follow. This matches the observed dead volume knob. A direct bridge Evo call is therefore a physical-path diagnostic, not the complete fix.

## 3. Practical focus path

There is a legitimate client interface: AudioProcess's DSI methods and the `CDMMAudioManagementProxy` used by navigation/connectivity/tuner. However no standalone shared library or CLI exporting a reusable client was found; the proxy is compiled into each application. A standalone helper would need the DSI request-event serialization, component/service IDs, and numeric source/sink IDs (`eSRC_A4A_ENT1` and the entertainment/foreground sink). Those numeric IDs and the DSI transport framing were not established in this offline pass; no native HMI/AudioProcess binary was patched. The practical integration is therefore the HMI plugin (or a DSI test client built by extracting the `CDMMAudioManagementProxy` request path from NavEntryController and testing it against a mock AudioProcess first). External helper via DSI is possible in principle but is currently an open, unproven point; it is not implemented because sending an unverified DSI message would be guesswork.

No DSI simulator/test client was built. The implemented simulator covers the validated downstream segment: explicit Evo/Deallocate frames, an F4.01 receiver model, and the bridge's reply parser.

## 4. Bridge implementation

`tools/vmost_bridge.c` now:

- Removes the old automatic "audio" activation. A legacy third argument `audio` is ignored with a warning and sends nothing.
- Keeps the E5 controller bridge unchanged (same shadows and Get requests).
- Adds only explicit, one-shot options: `--audio-alloc <source> <edsp-cmd> <handle>` and `--audio-dealloc <source> <handle>`. No defaults, no action at startup. Values are range-checked (source/handle 0..0xffff, edsp 0..0x83); missing, extra, or invalid options exit 64 before vMOST connect. Only one action per invocation is allowed.
- Sends Evo with fkt 0x0107, op 6, len 5 payload `[handle][source][edsp]`; deallocate with fkt 0x0101, op 6, len 4.
- Logs every F4 reply (`ErrorAck` 0x09, `ProcessingAck` 0x0a, `Result` 0x0c, `ResultAck` 0x0d, unknown) with inst/fkt/op/len/hex, and parses `ErrorAck` (handle u16, error u8), `ProcessingAck` (handle u16) and `ResultAck` (two u16 values). No F4 shadow is registered.

Usage:

```
vmost_bridge <inject-fifo|-> <exit-request-file|-> --audio-alloc 30 0x1a <handle>
vmost_bridge <inject-fifo|-> <exit-request-file|-> --audio-dealloc 30 <handle>
```

The two explicit A4A values are `--audio-alloc 30 0x1a <handle>` (media) and `--audio-alloc 31 0x1c <handle>` (internal mix). The handle is deliberately not pre-filled; the caller must choose and record a unique in-flight tag. The source service uses `0x2400|instance` (plus 0x10/0x30 for other actions), while AudioProcess legacy uses a counter; the bridge must not collide with an active transaction.

## 5. Offline tests and results

New files under `offline-tests/audio/`:

- `mock_vmostclient.c`: offline `libvmostclient.so.1` mock; records every `vmostMostMsgSend` frame in canonical 24-byte target layout plus payload, and injects queued F4 reply frames through the real callback.
- `f4_server_model.py`: F4.01 receiver model derived from AudioRoutingManager (legacy fkt 0x100 -> ErrorAck 0x02; op 6 and exact lengths required; Evo accepted for source 0x1e/0x1f and command 0..0x83; deallocate; unknown source 0x09; old op0/len1 rejected).
- `test_bridge.py`, `build_host.sh`, `logs/test-run.log`, `README.md`.

Result: **26 passed, 0 failed**. Exact checks include:

- old op0/len1 frame rejected; fkt 0x0100 op6 len4 -> ErrorAck 0x02;
- Evo(0x1e, 0x1a) and Evo(0x1f, 0x1c) accepted; invalid length/command/source rejected;
- bridge allocation bytes for source 30, edsp 0x1a, handle 0x1234: header `00 00 f4 01 07 01 00 00 06 00 00 00 05 00 00 00` + pointer + channel 0 + payload `34 12 1e 00 1a`;
- bridge deallocation bytes: fkt `01 01`, op 6, len 4, payload `34 12 1e 00`;
- no F4 frame without explicit option; legacy `audio` produces no F4; invalid CLI exits 64;
- ErrorAck, ProcessingAck and ResultAck replies are parsed and printed, e.g. `F4.01.107 reply op=0x0d(ResultAck) len=4 data=[34 12 1e 00] handle=0x1234 value=0x001e`.

ARM bridge cross-build also succeeds; artifact hash is in `offline-tests/audio/logs/arm-build.log`.

## 6. Open points and risks

- `addr=0x0000` is inherited from the original daemon's F4 request builder; the exact address field used by vmostcpp proxies was not independently traced. The mock scheme assumes zero. This is safe to validate offline only; a live test must treat it as an unverified field.
- The bridge handle is an explicit experiment parameter, not a derived source-service value. For a live physical test point the source service's real A4A instance handle is unknown; do not run the bridge alongside the real source service with a colliding handle.
- DSI focus/make-audible numeric IDs and client serialization remain open; direct bridge Evo cannot bind AudioProcess volume.
- Only offline tests were run. Any live test is explicitly deferred. A controlled future sequence would be: daemon with `--vmost-mode none`, no manual `jack_connect`, run the bridge once with the explicit Evo parameters, watch F4 reply lines and AudioRoutingManager DLT/JACK connections, then run the explicit deallocate with the same source/handle. A real Evo acceptance triggers DSP I2C and JACK activity; leaving it active requires explicit deallocation. Never use the daemon's `--vmost-mode auto`.
