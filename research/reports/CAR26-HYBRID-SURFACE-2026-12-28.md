# 26 car hybrid mode - additional surface, DLT handlers and boot timing (2026-12-28)

> **Update 2026-12-28 20:00 CET - timing interpretation superseded.**
> Follow-up tests documented in
> [CAR26-DLT-BOOTRACE-FINAL-2026-12-28.md](CAR26-DLT-BOOTRACE-FINAL-2026-12-28.md)
> show that the 0x1001 handler acknowledges in **4.665 ms** on the running HMI.
> The earlier 1.3-5 s figures were dominated by the old client's per-frame
> parsing and by dlt-daemon's pre-connect client-ringbuffer flush. The decisive
> blocker is **boot order**: LayerManager starts at ~5.65 s kernel uptime,
> while internal eth0 appears at ~11.78 s, links at ~14.89 s and completes DHCP
> at ~18.5 s. The startup marker and HMI commit seen by the boot-race client
> were already historical ringbuffer entries; the daemon's 0x1001 OK response
> appeared only at stream offset 4,529,026, after a multi-megabyte flush.
> The DLT boot-race via eth0 is therefore structurally impossible on this
> hardware. The prepared FLIC USB route and its status (no SSH 22 / no
> FLIC_CAR26 marker as of 20:03 CET) are recorded in the final report.

## Result in one paragraph

After TRACE/HUTR was set to `0x01` and the HU was rebooted, hybrid mode exposed
**only TCP 3490 (DLT)** on the HU `eth0` (`203.0.113.10`). TCP 3804/3806
returned RST, UDP 3804 was silent, SSH 22 and all other checked services were
closed, and all 13 DSI high ports returned RST. Static analysis mapped every
DLT injection consumer: LayerManager (`0x1000..0x1004`, including the known
`0x1001` OOB), `dlt-system` (`0x1001`, root-owned but compiled as a logging
stub with no shell execution), and `screenapp` (`0x2001`, runs as `logging` and
takes screenshots). No additional root/SSH path was found. The second
controlled boot-race with an 8 s leak timeout failed again at the leak stage.
A passive raw DLT boot capture then showed why the boot-race as implemented
cannot work on this hardware at present: the HMI connects **44 ms** after the
LayerManager startup marker and commits the first surface **54 ms** after it,
while the warmup confirmation in the two live attempts took **3-5 s**. The
post-marker warmup/leak sequence is therefore too late; it must not be repeated
unchanged. A follow-up warmup-only test (single benign `0x1001` warmup, no
leak/overflow) connected late, sent only 0.2 ms before the marker, and still
saw the HMI commit +9.4 ms after the marker while the single warmup ACK
arrived +1.356 s after it - the handler latency alone is far beyond the HMI
window. The car recovered after an OBD reset, TRACE is still `0x01`, DLT 3490
is open, and no root/SSH or shadow change exists. The temporary DHCP helper was
stopped after the last test.

## 1. Hybrid firewall - what is actually allowed

Source: `extract/afs_root/1410191851/app_fs/system/etc/fw/fw-field-hyb-mode-v4`
and `-v6` (same port policy for IPv4/IPv6).

Inbound on `eth0` and `usbDLink0`:

- TCP 3490 (DLT)
- TCP 3804, TCP 3806, UDP 3804 (EQ_tool / HiQNet)
- 13 dynamic MoCCA-DSI-over-TCP high ports allowed via unscoped chains:
  59524, 36682, 47925, 43100, 41984, 39370, 56366, 38707, 40440, 46329,
  52668, 38559, 48925.
- TCP 22 is **not** opened by the hybrid profile. Debug mode (SSH 22) is a
  separate profile selected by `/var/opt/firewall/switch` or
  `debug_mode_manager start`.

Outbound from `eth0`: TCP 80 and TCP 81 are allowed (plus RD/ESTABLISHED).
This is only useful after code execution or for a reverse connection from a
compromised process; it is not an entry vector by itself.

## 2. Live port results in hybrid mode

Observed after the hybrid boot on 2026-12-28 (18:18 and 18:26 CET), HU
`203.0.113.10`:

| Port / protocol | Result | Interpretation |
| --- | --- | --- |
| TCP 3490 | **OPEN** | `dlt-daemon` 2.9.0, unauthenticated; accepts raw DLT frames |
| TCP 3804 | RST | firewall accepts, no listener |
| TCP 3806 | RST | firewall accepts, no listener |
| UDP 3804 | timeout (no reply) | no usable EQ_tool UDP service observed |
| TCP 22 | timeout | hybrid does not start debug SSH |
| TCP 1038, 20000, 20002, 65200 | timeout | not opened by hybrid profile |
| 13 DSI high ports | RST | allowed by firewall, no listening DSI service at scan time |
| TCP 3804/3806 on `usbDLink0` | not tested | requires a USB Ethernet adapter at the HU; EQ_tool runs as `audio` |

The 3804/3806 services belong to `EQ_tool` (`eq_tool.service`, User `audio`).
Its unit is enabled, but in the tested no-adapter state it was not listening on
`eth0`. The known 3806 download handler executes a constant `zip` command and
does not take attacker input; no upload/write path was found. Port 3804 uses
HiQNet; no authenticated/service reachable target or memory-corruption proof
exists. The DSI high ports are dynamically allocated by
`CHBDSITCPIPReceiverThread` and no listener was active during the scan. Neither
target currently yields a usable root/SSH path.

## 3. DLT injection consumers (static map)

`dlt_register_injection_callback` was located in the following binaries in the
130.026.001 root filesystem:

| Process / binary | Runs as | Injection IDs | Function and assessment |
| --- | --- | --- | --- |
| `LayerManagerService` + `libTegra2Renderer.so` | root | `0x1000..0x1004` | Registered in `NvOverlayWindowSystem` constructor (0x9d28..0x9db8). `0x1001` reaches `NvOverlayWindowSystem::diagnosticTrap` and the documented OOB/leak chain. This is the only known code-execution candidate. |
| `dlt-system` (`dlt-syslog.service`) | root | `0x1001` | `init_shell` at 0xd990 registers `dlt_shell_injection_callback` at 0xd91c. The callback only calls `dlt_user_log_write_start/string/finish` and logs `dlt-system-shell, injection called but function is disabled. Cmd=`. `objdump -T` shows no `system`, `popen`, `exec*` or `spawn` imports; only `fork` (used elsewhere) plus DLT/file APIs. No command execution path. |
| `screenapp` (`screenshotapp.service`) | `logging` | `0x2001` | `CScreenshotApp::DltInjectionMsgCallback` expects an 11-byte layer selector and triggers a screenshot under `/var/screenshot/`. It is not root and does not provide file write outside that flow. |
| `libLayerManagerCommands.so`, `libLayerManagerGraphicGLESv2.so` | root (in-process) | helper only | They export the same `Log::registerDiagnosticInjectionCallback` helper; no additional live callback was identified beyond the LayerManager set. |

No other binary in the rootfs references the registration API. In particular,
there is no remote DLT callback in `HMI`, `dlt-daemon`, `vmostd`, or a
debug-mode helper that would start `debug_mode_manager` or `sshd`.

## 4. Unauthenticated DLT log stream

A passive 45 s capture on TCP 3490 was made after an OBD reset at 18:23:31;
the DLT connection came up at 18:24:05 and recorded **135,560 frames** with no
injection or control request sent.

- The stream contains logs from root-owned services (`HMI`, `LMSA`,
  `LayerManagerService`, `HMI`, `MSR`, `SYS`, `MOST`, `HAD*`, `HiFi`, etc.).
- It exposes live vehicle/system data (e.g. VIN/KISU records, component state,
  process IDs, DTC/telemetry context). This is a real information-disclosure
  surface of hybrid mode.
- A keyword scan for passwords, hashes, SSH keys, tokens and `/etc/shadow`
  references found **no credential material** in this 45 s window. The root DES
  hash and installer key were not present in the captured frames.
- The stream is operationally useful for timing analysis (section 5) and for
  observing service startup, but it does not by itself grant shell access.
- Raw capture and the boot timeline are stored under
  `references/car26-2026-12-28-evidence/` (contains VIN/vehicle data; private
  repository only).

## 5. Why the boot-race failed on hardware

### 5.1 Two controlled attempts

| Attempt | OBD reset | LayerManager marker | Warmup confirmed | Leak result |
| --- | --- | --- | --- | --- |
| 1 (`dlt-bootstrap.log`) | 17:59:20 (`51 01`) | 17:59:53 | 17:59:56 (~3 s) | failed by 18:00:11 (3 s/candidate) |
| 2 (`dlt-retry.log`) | 18:15:36 (`51 01`) | 18:16:07 | 18:16:12 (~5 s) | failed at 18:16:52 (8 s/candidate, 0.8 s settle) |

Both attempts stopped at `libc-Leak ueber DLT fehlgeschlagen` before any
`run_system`/overflow command. No root, no SSH, no shadow write. After each
failed leak the HU `eth0` dropped briefly; display stayed normal after attempt
1 (confirmed by the tester); an OBD reset restored the network. Attempt 2 used
the same exploit path with only longer timeouts, so it did not address the
timing cause.

### 5.1a Warmup-only follow-up (18:35)

After the two failed attempts, a single benign `0x1001` warmup was sent with no
leak or overflow (`dlt-early-warmup-20261228-183515.*`). The OBD reset was
accepted at 18:35:16; the DLT connection came up only at 18:35:59, after
LayerManager had already begun loading. Consequently the observed "XServer
initialisation completed" trigger and the startup marker were only **0.2 ms**
apart, and the single 42-byte warmup was sent just before the marker:

- HMI context (pid 302): +1.4 ms after marker
- HMI connects: +7.8 ms
- HMI CommitCommand: +9.4 ms
- Single warmup ACK: **+1.356 s** (twice in the stream)
- No crash; 3490 remained open, 3804/3806 RST, 22 closed.

This run was **not** a true pre-marker test because the connection was too
late; it does show that even a single warmup takes ~1.36 s to complete/ack on
hardware once the race is underway. A ~20 ms head start is very unlikely to
overcome that gap. A genuinely earlier injection would require connecting
before LayerManager starts or delaying the HMI; no such mechanism is known.

### 5.2 Measured hardware boot timeline

Raw capture (`dlt-boot-observe-1818.timeline.md`), deltas relative to the first
LMSA `X11WindowSystem | Initialization complete success` marker:

| Event | Delta (s) |
| --- | ---: |
| First LMSA context registration | -0.035 |
| Renderer plugin `libTegra2Renderer.so` loaded | -0.034 |
| X11 `XServer initialisation completed` | -0.021 |
| **Startup marker `Initialization complete success`** | **0.000** |
| `Enter render loop`, `Startup complete. EnterMainloop` | 0.000 |
| First HMI context registration (pid 264) | +0.028 |
| HMI connects to LayerManager (`Connect from application HmiMain3D(264)`) | +0.044 |
| HMI `SurfaceCreateCommand` | +0.045 |
| HMI `SurfaceSetNativeContentCommand` (800x480) | +0.045 |
| HMI `CommitCommand` | +0.054 |
| X11 `Creating Surface for new window 4194306` | +0.055 |

For comparison, the QEMU reference had the D-Bus bus name acquired 164.5 ms
after the marker and the warmup ACK 4.24 ms after it. On the real HU the HMI
starts within tens of milliseconds of the marker and commits its first surface
after 54 ms. The two live warmup ACKs took 3 s and 5 s.

### 5.3 Consequence

The boot-race sequence requires the installer's `0x1001` warmup to open the
display slot, allocate the adjacent heap chunk and be confirmed before the HMI
commits/opens the display; only then is the leak injection meaningful. The
measured hardware order is the opposite: HMI connects at +44 ms and commits at
+54 ms, while the warmup confirmation arrives seconds later. The leak attempt
then operates on a display that has already been opened and a heap that has
already changed. That is consistent with the observed crash/eth0-drop without
a leak frame.

The verdict is therefore: **the post-marker warmup/leak sequence is not viable
on this hardware as currently implemented.** The timeout increase in attempt
2 confirmed that simply waiting longer does not fix it, and the warmup-only
test showed >1.3 s latency for a single injection. Repeating the same sequence
or a marker-time warmup is not recommended. Only a new way to connect/inject
before LayerManager start or to delay the HMI would change the race; absent
that, the DLT boot-race route should be deprioritized in favor of the HFS+
workqueue port or the hardware RCM route.

## 6. Other hybrid-mode advantages and limits

- **No USB Ethernet adapter needed for DLT:** hybrid mode opens 3490 on `eth0`
  too; this was proven live. The adapter remains only potentially relevant for
  `usbDLink0`, 3804/3806 or older field-mode assumptions.
- **Unauthenticated root-process logs:** DLT 3490 exposes a rich telemetry/log
  stream from root services. Useful for reconnaissance and timing, not root.
- **Outbound TCP 80/81 from `eth0`:** allowed by the hybrid profile. Requires an
  existing code-execution primitive to use; not a standalone vector.
- **DSI high ports / EQ_tool:** accepted by the firewall but no listener was
  present in the tested state. They remain unproven research surface; no root
  path is known.
- **Debug/SSH remains gated:** TRACE `0x02` (`int_tracing`) is treated as field
  by `debug_mode_manager`; there is no CAFD debug flag. Debug mode requires the
  switch file or `debug_mode_manager start` (setuid root / F028), and no
  network route to either was found. F028 start also needs session 0x60 +
  security level 0x15 with the unavailable RSA-1024/L5 key.
- **DLT daemon 2.9.0:** unauthenticated control/log injection, but no remote
  code-execution CVE applicable through TCP 3490 was confirmed in the earlier
  analysis; the direct DLT CVEs require local file/config access.
- **dlt-system 0x1001 callback:** root-owned but not a command runner in this
  build; it logs only. Do not mistake the "Execute Shell commands" context
  description for an enabled shell.

## 7. Next steps

1. Do not rerun the post-marker boot-race or a marker-time warmup unchanged.
   The hardware timing (HMI commit 10-54 ms after marker vs. warmup ACK
   1.36-5 s) explains both failures and the low value of a short head start.
2. Only revisit the DLT root path if a way is found to connect/inject before
   LayerManager start or to delay the HMI; otherwise prioritize porting the
   130.008.003 HFS+ workqueue exploit to 130.026.001 or the hardware RCM route.
3. Keep the car in its current safe state: TRACE `0x01`, backup available, no
   root/SSH change. The temporary DHCP helper was stopped after the warmup-only
   test. Confirm the display after the last test.
4. CarPlay installation remains blocked by the missing root/SSH access.

## 8. Evidence

All paths relative to the private repository root:

- `references/car26-2026-12-28-evidence/dlt-retry.log` - second attempt log
- `references/car26-2026-12-28-evidence/enet-dhcp8.log`, `enet-dhcp9.log` -
  DHCP logs for attempt 2 and the boot-capture reset
- `references/car26-2026-12-28-evidence/dlt-boot-observe-1818.jsonl.gz` - full
  45 s raw DLT boot capture (135,560 frames; compressed)
- `references/car26-2026-12-28-evidence/dlt-boot-observe-1818.summary.json` -
  APID counts and capture metadata
- `references/car26-2026-12-28-evidence/dlt-boot-observe-1818.timeline.md` /
  `.timeline.json` - extracted marker/HMI timings
- `references/car26-2026-12-28-evidence/dlt-boot-observe-1818.console.log.gz` -
  filtered live console capture (marker/HMI/selected lines)
- `scripts/car26-2026-12-28/car26_dlt_retry.py`,
  `car26_dlt_observe.py`, `car26_dlt_boot_analyze.py`,
  `car26_dlt_early_warmup.py`, `enet-dhcp-lease-persist.py` - archived scripts
  for reproduction
- `references/car26-2026-12-28-evidence/dlt-early-warmup-20261228-183515.jsonl.gz`
  with `.summary.json`, `.timeline.md`, `.console.log.gz` - warmup-only
  follow-up capture (single 0x1001 warmup, no leak/overflow; late connect)
- `references/car26-2026-12-28-evidence/SHA256SUMS.txt` - hashes

Related findings: F-049 (first live ENET/DLT result), F-051 (second attempt),
F-052 (hardware boot window), F-053 (hybrid surface map), F-054 (warmup-only
follow-up). The 26-car plan is `docs/26-LOW-RISK-TESTPLAN-2026-12-28.md`.
