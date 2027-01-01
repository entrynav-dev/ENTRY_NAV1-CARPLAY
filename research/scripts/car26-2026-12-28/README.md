# 26 car scripts - 2026-12-28 (archival copies)

These are the scripts used in the live 26-car test on 2026-12-28. They were
run from the workspace's `tools/` directory; this folder keeps exact copies for
the private repo. They expect:

- Workspace root `$WORKSPACE`
  (or adapt `WS`/`REPO` paths at the top).
- Private coding keys at
  `re/keys-extract/EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe_extracted/coding_keys.json`
  and `F31_CODING_KEYS` handled by `car26_read_trace.py` /
  `car26_write_hutr.py`. **The key file is not committed**; it is extracted
  from the private installer EXE with `pyinstxtractor-ng` (commands in the
  report).
- `re/carplay-origin` (the working checkout) containing `installer/` and the
  DLT/obd modules.

| Script | Purpose |
| --- | --- |
| `enet-dhcp-lease.py` | Tiny one-shot DHCP helper for the ENET segment; answers only the HU MAC `XX:XX:XX:XX:XX:XX` with `203.0.113.10` (server `203.0.113.93`), no router/default route. |
| `enet-dhcp-lease-persist.py` | Persistent variant: keeps serving OFFER/ACK until `--duration` expires; used across the OBD reset for the passive boot capture. |
| `car26_read_trace.py` | Read-only UDS: session 0x41 + SA level 0x01 (L3), reads DIDs 3000..3007 + CPS, verifies NCD signature, prints TRACE/HUTR (0x30040B) and saves a private read snapshot. |
| `car26_write_hutr.py` | One controlled TRACE=01 write via `coding.code_hutr`: backup, NCD re-sign, CPS, readback, verify, auto-restore on failure. |
| `car26_dlt_bootstrap.py` | Attempt 1 DLT boot-race against HU `203.0.113.10` (OBD reset, LayerManager start, warmup, libc leak). Failed at libc leak. |
| `car26_dlt_retry.py` | Attempt 2 with patched 8 s leak timeout and 0.8 s warmup settle. Failed again at libc leak before overflow. |
| `car26_dlt_observe.py` | OBD reset + **passive** raw DLT boot capture (no injection or control frame); writes JSONL frames and a summary. |
| `car26_dlt_boot_analyze.py` | Parses the JSONL boot capture and emits marker/HMI timing as Markdown/JSON. |
| `car26_dlt_early_warmup.py` | Warmup-only follow-up: sends one benign 0x1001 warmup on "XServer initialisation completed" (no leak/overflow), records JSONL and summary. Run 18:35 connected late and was not a true pre-marker test; ACK +1.356 s vs HMI commit +9.4 ms after marker. |

Full timeline, commands, results and limits:

- [`reports/CAR26-ENET-DLT-2026-12-28.md`](../../reports/CAR26-ENET-DLT-2026-12-28.md)
- [`reports/CAR26-HYBRID-SURFACE-2026-12-28.md`](../../reports/CAR26-HYBRID-SURFACE-2026-12-28.md)

**Do not rerun `car26_write_hutr.py` (HUTR is already 01) or the DLT boot-race
unchanged.** Both attempts failed at the libc leak; the passive boot capture
shows the HMI connects +44 ms and commits +54 ms after the startup marker while
the warmup ACK takes 3-5 s, and the single-warmup test showed 1.356 s ACK
latency. The post-marker warmup/leak sequence is too late on this hardware.
Do not send the leak payload or another marker-time warmup without a new
approach (a way to connect/inject before LayerManager start or to delay the
HMI). Otherwise pursue the HFS+ workqueue port or RCM route. Never use the
08 HFS+ image/addresses on the 26 car.

## Evening update (19:00-20:04 CET): new scripts and final state

New/updated scripts archived here:

| Script | Purpose |
| --- | --- |
| `car26_dlt_context_probe.py` | Send one configurable DLT injection to a chosen APID/CTID and print keyword-filtered DLT logs; used for the live SYS/CMD 0x1001 shell-stub probe. |
| `car26_dlt_latency_probe.py` | One-socket raw DLT client: drains the initial stream, sends one benign 0x1001 warmup and measures ACK latency without per-frame parsing. Measured 4.665 ms on running HMI. |
| `car26_dlt_fast_race_probe.py` | Fast OBD-reset boot-race client with monitor-socket close detection, tight connect loop, rolling raw byte scanner and gzip recording. Proved the marker/HMI commit were in the pre-connect ringbuffer. |
| `car26_flic_watch.py` | Background poller for TCP 22 plus raw DLT watcher for `FLIC_CAR26` kernel markers during the FLIC USB attempt. |
| `build_car26_flic.sh` | Rebuild the car26 W1 FLIC `p.mp4` with `exploit/flic_stock/root_stage_car26.sh`; requires the local public key at `~/.f31-carplay-installer/ssh/id_rsa.pub`. |
| `car26_ssh_login.sh` | Legacy-compatible root SSH helper (ssh-rsa, diffie-hellman-group14-sha1) for the old OpenSSH 5.2p1 on the HU; private key stays outside the repo. |
| `car26_dlt_media_capture.py` | Capture raw DLT during USB media playback; writes `.raw`, gzips it and emits a keyword-count summary. |
| `car26_media_capture_events.py` | Offline DLT frame walker for a raw capture; extracts decisive media/HMI frames and counts `normal_media_path_logs` versus `armed_command_literal_logs`. |

Final conclusions and evidence are in
[`reports/CAR26-DLT-BOOTRACE-FINAL-2026-12-28.md`](../../reports/CAR26-DLT-BOOTRACE-FINAL-2026-12-28.md).
Summary:

- **DLT boot-race via eth0 is structurally impossible.** LayerManager starts at
  ~5.65 s kernel uptime; eth0 appears at ~11.78 s, links at ~14.89 s and DHCP
  completes at ~18.5 s. The marker/HMI commit read by the boot-race client were
  already in the client ringbuffer; the daemon's synchronous flush blocked the
  0x1001 control request (service OK at stream offset 4,529,026). Do not rerun
  marker-time warmup/leak.
- **0x1001 is fast when live.** On the running HMI a raw client got the ACK in
  4.665 ms; the old 1.3-5 s measurements were client parser and ringbuffer
  artifacts.
- **Active route: FLIC USB.** `p.mp4` (23,140 bytes, SHA-256
  `2d7c221007e3352bb609f14ab41758de7cf2fe722889305e6dd849de861654b8`) is built
  and statically verified; the custom root stage activates
  `debug_mode_manager start` (sshd + debug firewall with TCP 22 on eth0) and
  installs the embedded RSA key. Hardware execution is not yet confirmed: at
  20:03 CET SSH 22 was closed, no `FLIC_CAR26` marker had appeared, and the
  exact HMI message from the playback attempt still needs to be captured.

## Later hardware result (20:14-21:04 CET)

The FLIC USB route was tested three times and is **structurally blocked** on
this head unit: the audio-only `CMassStorageBackend::onPadAdded` ignores the
FLIC `video/x-raw-rgb` pad, and GStreamer's `flxdec` fails output-buffer
allocation before `flx_decode_chunks` when that pad has no peer
(`GST_FLOW_NOT_LINKED`). A payload-first build (`--pre-frames 0`) failed the
same way. No FLIC marker, no `CreateNewUser` call, and no SSH 22 appeared. Do
not run further FLIC USB payload variants.

The media captures, payload-first rebuild, Ghidra output and event extracts are
archived under `references/car26-2026-12-28-evidence/`. Full report:
[`reports/CAR26-FLIC-BLOCKER-2026-12-28.md`](../../reports/CAR26-FLIC-BLOCKER-2026-12-28.md).

The next root-capable route is the 130.008.003 HFS+ CVE-2012-2319 workqueue
chain. The 26 `hfsplus.ko` is confirmed vulnerable/pre-fix, but the external
exploit generator, kernel audit/ROP reports and 26 `vmlinux` symbols are still
needed before a 26-specific image can be built and bench-tested. No HFS+ image
was written to the 26 car.
