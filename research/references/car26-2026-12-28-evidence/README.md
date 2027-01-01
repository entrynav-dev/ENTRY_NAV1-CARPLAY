# 26 car live evidence - 2026-12-28

Context and full narrative:
[`reports/CAR26-ENET-DLT-2026-12-28.md`](../../reports/CAR26-ENET-DLT-2026-12-28.md)
and [`reports/CAR26-HYBRID-SURFACE-2026-12-28.md`](../../reports/CAR26-HYBRID-SURFACE-2026-12-28.md).

## Test summary

- TRACE/HUTR read `0x00`; one controlled write to `0x01` (backup + readback);
  full power-button reboot; **TCP 3490 open on HU `eth0` (`203.0.113.10`) over
  OBD2/ENET**.
- DLT boot-race attempt 1 (17:59, 3 s leak timeout): LayerManager start and
  warmup, then libc leak failed before any overflow.
- DLT boot-race attempt 2 (18:15, 8 s leak timeout, 0.8 s settle): LayerManager
  start and warmup, libc leak failed again at 18:16:52 before any overflow. No
  root/SSH, no shadow change.
- Passive DLT boot capture (XX:XX:XX:XX:XX:XX, no injection): 135,560 frames /
  45 s. HMI connects **44 ms** and commits its first surface **54 ms** after
  the LayerManager startup marker, while the warmup confirmation took 3-5 s.
  The post-marker warmup/leak sequence cannot win this race as implemented.
- Warmup-only follow-up (18:35): one benign 0x1001 warmup, no leak/overflow.
  The DLT connection came late (trigger and marker 0.2 ms apart); HMI committed
  +9.4 ms after the marker, and the single warmup ACK arrived **+1.356 s** after
  it. This was not a true pre-marker test, but it shows >1.3 s single-warmup
  latency on hardware. 3490 remained open after the test.
- Hybrid scan: only 3490 open; 3804/3806 and all 13 DSI high ports RST; UDP
  3804 silent; SSH 22 closed. `dlt-system` 0x1001 is a logging stub without
  shell execution; `screenapp` 0x2001 is a screenshot callback running as
  `logging`. No further root/SSH path found.

## Files

`SHA256SUMS.txt` lists SHA-256 hashes for all evidence files.

| File | What |
| --- | --- |
| `car26-read-20261228-173918.json` | TRACE 0x00, NCD signature valid (pre-write) |
| `car26-read-20261228-174336.json` | TRACE 0x01 after coding reset |
| `car26-read-20261228-175430.json` | TRACE 0x01 after full power-button reboot |
| `car26-read-20261228-180219.json` | TRACE 0x01 after failed DLT leak attempt 1 |
| `dlt-bootstrap.log` | Attempt 1: OBD reset, LayerManager start, warmup, leak failure |
| `dlt-retry.log` | Attempt 2: OBD reset, marker 18:16:07, warmup 18:16:12, leak failure 18:16:52 |
| `dlt-boot-observe-1818.jsonl.gz` | Raw passive DLT boot capture, 135,560 frames over 45 s (gzip) |
| `dlt-boot-observe-1818.summary.json` | Capture metadata, APID counts, first marker rows |
| `dlt-boot-observe-1818.timeline.md` / `.timeline.json` | Extracted marker/HMI/boot timings |
| `dlt-boot-observe-1818.console.log.gz` | Filtered live console capture of the boot observer |
| `dlt-early-warmup-20261228-183515.jsonl.gz` | Warmup-only follow-up capture (one 0x1001 warmup, no leak/overflow; late connect) |
| `dlt-early-warmup-20261228-183515.summary.json` | Warmup-only metadata and deltas |
| `dlt-early-warmup-20261228-183515.timeline.md` | Warmup-only marker/HMI/ACK timeline |
| `dlt-early-warmup-20261228-183515.console.log.gz` | Warmup-only console log (includes trigger/send/ACK logging) |
| `enet-dhcp.log` .. `enet-dhcp9.log` | DHCP offer/ACK logs from the live session |
| `entrynav_original_20261228-174109.json` | Original coding backup before TRACE=01 |
| `README.md`, `SHA256SUMS.txt` | Evidence notes and hashes |

The coding backup and boot capture contain vehicle data (VIN/KISU, telemetry);
the read snapshots contain coding data. This is a **private repository**; mask
VIN in any chat or public output. The standalone `coding_keys.json` used for
reading/writing coding is **not** committed (`.gitignore`).

## Boot capture details

- Capture window: connected 2026-12-28 18:24:05 CET, 45 s, after OBD reset at
  18:23:31 (accepted `51 01`). No injection or control frame was sent.
- Marker (`LMSA`, `X11WindowSystem | Initialization complete success :1`):
  18:24:05; LMSA context registration at -35 ms, renderer plugin load at
  -34 ms, X11 init complete at -21 ms.
- HMI context registration +28 ms; HMI connect +44 ms; SurfaceCreate +45 ms;
  CommitCommand +54 ms; X11 creates new surface +55 ms.
- DLT streams contain logs from root-owned services (HMI, LayerManager, MSR,
  SYS, MOST, HAD*, HiFi, ...). VIN/system telemetry is visible; a keyword scan
  for passwords, hashes, SSH keys and tokens found no credential material in
  this window. Treat the capture as sensitive.

## Warmup-only follow-up (18:35)

- OBD reset 18:35:16 (`51 01`); DLT connected 18:35:59 after 40.45 s, so the
  "XServer initialisation completed" trigger and the startup marker were only
  0.2 ms apart.
- One 42-byte `0x1001` warmup was sent 0.2 ms before the marker; **no leak or
  overflow** was sent.
- HMI pid 302: context +1.4 ms, connect +7.8 ms, CommitCommand +9.4 ms after
  marker. Single warmup ACK: +1.356 s (twice in the stream).
- No crash; 3490 remained open, 3804/3806 RST, 22 closed. The late connection
  means this was not a true pre-marker test; a ~20 ms head start is still very
  unlikely to beat the 10-54 ms HMI window given the >1.3 s ACK latency.
- The summary writer crashed after the capture (incorrectly indexing the send
  record); raw JSONL and the console log are intact. The archived
  `car26_dlt_early_warmup.py` contains the fix, and the `.summary.json` here was
  reconstructed from the raw capture plus the logged send time.

## Current state at archive time

- TRACE/HUTR `0x01` (`ext_tracing`); NCD signature valid; CPS committed.
- HU eth0 `203.0.113.10`, MAC `XX:XX:XX:XX:XX:XX` (DHCP from the persistent
  temporary helper; the helper was stopped after the warmup-only test).
- TCP 3490 open; 3804/3806 RST; UDP 3804 silent; 22/1038/20000/20002/65200
  timeout.
- No root/SSH; no shadow write; no overflow sent. HMI restarted normally in the
  boot captures; tester confirmation of the display after the warmup-only test
  is pending.
- Original backup is the file above; restore is possible but was not run.

## Related scripts

Archived in [`scripts/car26-2026-12-28/`](../../scripts/car26-2026-12-28/README.md).

## Evening update (19:00-20:04 CET): boot-order proof, raw latency and FLIC handoff

Full English report:
[`reports/CAR26-DLT-BOOTRACE-FINAL-2026-12-28.md`](../../reports/CAR26-DLT-BOOTRACE-FINAL-2026-12-28.md).

### New live measurements

- **18:54 SYS/CMD 0x1001 probe:** sent `echo DLT_SHELL_PROBE\0` to `SYS/CMD`;
  live `dlt-system-shell` response at +1.599 s was "function is disabled".
  Evidence: `dlt-shell-probe-20261228-185421.log`,
  `dlt-context-probe-20261228-185421.jsonl.gz`.
- **19:24 running-HMI latency probe:** one raw TCP socket drained 10,369,038
  bytes in 25 s, sent one benign 0x1001 warmup (token 54321) and received the
  ACK in **4.665 ms** (1,268 bytes into the post-send stream). Evidence:
  `dlt-latency-20261228-192429.raw.gz` and `.summary.json`.
- **19:32-19:33 fast boot-race test:** OBD reset at 19:32:34 CET; port closed
  at 19:32:37; new connection at 19:33:06. The raw stream was 5,938,457 bytes
  / 54,553 frames. Trigger/marker offset 214,188; warmup sent at offset 214,883;
  HMI commit at 284,257; daemon 0x1001 OK response at 4,529,026; ACK at
  5,317,272 (+4.06 s after send). Kernel timestamps in the stream place the
  LayerManager marker near 5.649 s boot uptime and `eth0: no IPv6 routers
  present` at 25.216 s. Boot logs show smsc95xx eth0 registration at 11.78 s,
  link up at 14.89 s and DHCP at ~18.5 s. The marker/HMI commit were already in
  the pre-connect client ringbuffer; the synchronous ringbuffer flush blocked
  the 0x1001 control request. Evidence:
  `dlt-fast-race-20261228-193233.raw.gz` and `.summary.json`.
- **19:47-19:48 FLIC preparation:** dedicated RSA key generated under
  `~/.f31-carplay-installer/ssh/`; payload built at 23,140 bytes with SHA-256
  `2d7c221007e3352bb609f14ab41758de7cf2fe722889305e6dd849de861654b8`;
  static verifier PASS for W1 fixed mode. Build/verifier transcript:
  `flic-car26-build-verify.txt`; archived payload: `flic-car26-p.mp4`.
- **20:00-20:03 FLIC playback attempt:** user copied/attempted playback; no
  `FLIC_CAR26` marker was observed and TCP 22 remained closed at 20:03. The
  exact head-unit media message was not yet captured and must be recorded.

### New evidence files in this directory

| File | What |
| --- | --- |
| `dlt-shell-probe-20261228-185421.log` | Live console log of the SYS/CMD 0x1001 stub probe |
| `dlt-context-probe-20261228-185421.jsonl.gz` | Full 94,696-frame context-probe capture (gzip; vehicle data) |
| `dlt-latency-20261228-192429.raw.gz` / `.summary.json` | Raw stream and 4.665 ms latency measurement on running HMI |
| `dlt-fast-race-20261228-193233.raw.gz` / `.summary.json` | Raw 5.94 MB boot-race capture and thin event summary |
| `flic-car26-p.mp4` | Built car26 W1 FLIC payload (public key and root stage embedded; private key not included) |
| `flic-car26-build-verify.txt` | Payload hash, command, builder metadata and verifier PASS output |
| `enet-dhcp12.log`, `enet-dhcp13.log` | DHCP helper logs around the boot-race test and FLIC attempt |

`SHA256SUMS.txt` was regenerated for all top-level evidence files.

### Current state at 20:04 CET

- `eth0` remains `203.0.113.10` with DHCP helper running (7200 s, started
  20:00 CET); TCP 3490 open; TCP 22 closed.
- No root/SSH; no shadow change; no overflow/leak sent in this span.
- FLIC payload is prepared and statically verified, but its hardware runtime
  and the head-unit playback message remain to be confirmed. See Q-019/Q-020
  and N-016..N-019 in the knowledge database.
- The 20:00 display state after the user's playback attempt needs an explicit
  visual check; no crash or reset was sent by the test harness in this span.

## Night update (20:14-21:04 CET): FLIC hardware failure and blocker

Full English report:
[`reports/CAR26-FLIC-BLOCKER-2026-12-28.md`](../../reports/CAR26-FLIC-BLOCKER-2026-12-28.md).

Three raw DLT captures were made while the user replayed the stick. The head
unit did open `/media/284E-634B/p.mp4`; `decodebin2` exposed the FLIC decoder's
`video/x-raw-rgb` pad, but `CMassStorageBackend::onPadAdded` logged it as
ignored. GStreamer's FLIC decoder calls `gst_pad_alloc_buffer_and_set_caps`
before `flx_decode_chunks`; with no peer on the ignored video pad, the alloc
returns `GST_FLOW_NOT_LINKED` and the chunk decoder never runs. A payload-first
rebuild (`--pre-frames 0`, one 16,412-byte frame) failed identically.

### Night capture summary

| Capture | Window | `playTrack` frames | `onPadAdded` frames | GST-error frames | Normal path logs | Armed-command literals | FLIC markers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `dlt-media-capture-20261228-201435` | XX:XX:XX:XX:XX:XX | 2 | 3 | 4 | 1 | 0 | 0 |
| `dlt-media-capture-20261228-202905` | XX:XX:XX:XX:XX:XX | 14 | 21 | 28 | 7 | 0 | 0 |
| `dlt-media-capture-20261228-204022` | XX:XX:XX:XX:XX:XX | 8 | 12 | 16 | 4 | 0 | 0 |

The four normal path logs in the payload-first capture are
`buildCurrentPlayingDirectoryPath from /media/284E-634B/p.mp4`. If the W1
`std::string::c_str` GOT redirection had been armed, those logs would have
shown the embedded command; they did not. No `CreateNewUser` call appeared, TCP
22 stayed closed, and the 20:29 watcher timed out at 20:59 without SSH or a
`FLIC_CAR26` marker. At 21:02 CET: TCP 3490 OPEN, TCP 22 timeout, car stable.

### New evidence files in this directory

| File | What |
| --- | --- |
| `dlt-media-capture-20261228-201435.raw.gz` / `.summary.json` | 300 s capture including the first observed playback at 20:16:36 |
| `dlt-media-capture-20261228-202905.raw.gz` / `.summary.json` | 300 s capture of two replug/Play cycles (20:30-20:31) |
| `dlt-media-capture-20261228-204022.raw.gz` / `.summary.json` | 300 s capture of the payload-first attempt (20:43-20:44) |
| `dlt-media-capture-20261228-201435-events.txt` | Offline key-event extract (stream offset plus text) |
| `dlt-media-capture-20261228-202905-events.txt` | Offline key-event extract |
| `dlt-media-capture-20261228-204022-events.txt` | Offline key-event extract; records `armed_command_literal_logs: 0` |
| `flic-car26-p-first.mp4` | Payload-first W1 build: 16,540 bytes, one frame, SHA-256 `76925232956137b166d9e8ee7269724ddde8ab1b70d7477fd201a7ecb84b2896` |
| `flic-car26-p-first-build-verify.txt` | Build output, offsets, command, payload hash and static verifier PASS |
| `libauxin-player-ghidra-pad-video-decompile.txt` | Ghidra decompilation of the pad/video functions |
| `libauxin-player-ghidra-video-refs.txt` | Ghidra image base, blocks, video functions and string references |
| `gstreamer-0.10-unlinked-pad-code.txt` | Source excerpts for alloc-before-decode and the no-peer `GST_FLOW_NOT_LINKED` path |

Corresponding scripts are archived in
[`scripts/car26-2026-12-28/`](../../scripts/car26-2026-12-28/):
`car26_dlt_media_capture.py` and `car26_media_capture_events.py`.

The 26 `hfsplus.ko` was also checked for the next route (F-063): it is
un-stripped and contains the vulnerable pre-fix `hfsplus_readdir`. No 26 HFS+
image was built or tested. The external 08 workqueue exploit build scripts,
kernel audit/ROP reports and 26 `vmlinux` symbols are still missing.

`SHA256SUMS.txt` now covers all top-level evidence files, including this update.
