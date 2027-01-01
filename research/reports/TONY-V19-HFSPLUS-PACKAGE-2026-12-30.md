# Tony v19 HFS+ USB package - review and gaps (2026-12-30)

Source: three attachments supplied by the project lead on 2026-12-30:
`usb_hfsplus_cve2012_2319_probe_workqueue_v19_directfw_nc65200_newuuid_2026-12-29.usb.img`
(9,437,184 bytes, SHA-256 `b6410350...d95e3a`),
`README.md` (3,835 bytes, SHA-256 `84836917...fef79`) and
`build_workqueue_v19_probe.py` (8,871 bytes, SHA-256 `3cfdfce2...bd879`).
The files are archived under
[`references/tony-hfsplus-v19-2026-12-29/`](../references/tony-hfsplus-v19-2026-12-29/README.md)
with an `ANALYSIS.md` and `SHA256SUMS.txt`. No car or USB stick was touched.
Private research material; not for public redistribution. Treated as build
snapshot only.

## 1. Bottom line

The package is a self-consistent **offline build-only v19** snapshot from
Tony's 08 (130.008.003) side. Its USB image carries the raw HFS+ image hash
printed in its README, the new volume label/UUID, a 256-byte fake
`subprocess_info` and a 22-word ROP chain whose values match the builder's
constants. The helper script embedded in the image is the builder's script:
load the debug IPv4 firewall directly with `iptables-restore`, open a root
`nc` listener on TCP/65200 via BusyBox `timeout`/`nc`, and use a 120 s SysRq
b marker only if `/tmp/x` is absent. The target is therefore debug firewall
+ raw nc shell on 65200, replacing the failed systemd/sshd path of v17/v18.

It is **not** a working shell and **not** a field result: the README and the
builder status line both say offline build only, not written to USB yet; no
v19 monitor log, `root_proof_v19` or car test exists. v8/v9 and v17/v18
production attempts produced no shell. It also is **not** part of the
213-file v1-v9 bundle. For the 26 car (130.026.001) it is not usable as-is:
all addresses are fixed 130.008.003 addresses; the 26 kernel symbols and
26 chain do not exist; the 26 field firewall/port behavior for 65200 has not
been measured.

## 2. Verified from the attachments (static, no execution)

- SHA-256 of all three files matches the values supplied with the
  attachments.
- USB image: 9,437,184 bytes; MBR signature `55 AA`; partition 1 type
  `0xAF`, LBA 2048, 16,384 sectors; raw image at USB offset `0x100000`.
- Raw image: 8,388,608 bytes, SHA-256
  `67d8c0e7402a011639bb79cdb88f1fc18d9bffdf6043f94b95bb3c4482243fde`
  (the output hash in the v19 README); HFS+ volume header signature at
  0x400 is `H+`; UTF-16BE label `EN1X0009` (2x), finder info
  `e73a9c5b12f04d86`.
- Workqueue payload at raw offset `E=0xC30B2`, chain at `T=E+0x20`:
  `work.data=0x300`, `work.func=0x8005A86C` (`__call_usermodehelper`),
  completion at `M+240`, M=`0x8056E574`, `path=/bin/sh`,
  `argv=["/bin/sh","-c",<script>]`, empty envp, `wait=0` (`UMH_WAIT_EXEC`).
  The 22-word chain is `POP_R4, blob_len, POP_R0, M, COPY_GADGET, ...,
  POP_R0, MSLEEP_MS, POP_R3, MSLEEP, CALL_R3_POP, ..., SPIN`, matching
  `stage2()`.
- The embedded script equals the builder's `SCRIPT` (160 characters),
  `/sbin/iptables-restore < /opt/system/etc/fw/fw-debug-mode-v4;/usr/bin/timeout -t 120 /usr/bin/nc -ll -p65200 -e/bin/sh;[ -e /tmp/x ]||echo b>/proc/sysrq-trigger`.
- Cross-check against our 26 AFS's `fw-debug-mode-v4`: debug chains accept
  TCP 22 and 65200 on `eth0`/`usbDLink0`, plus RELATED/ESTABLISHED. That
  supports the builder's firewall claim for our 130.026.001 reference file;
  the 08 field file and the real interface binding were not remeasured.
- The two base images the builder hash-checks are not in this package. The
  delivered USB image is the v19 output, not a base input. We did not run
  the builder (it would abort on missing base inputs).

## 3. What is still missing

### To reproduce or rebuild v19

1. Base raw `hfsplus_cve2012_2319_rop_nc_shell_compact.img` and base USB
   `usb_hfsplus_cve2012_2319_rop_nc_shell_compact.img` with the expected
   hashes `6c4d99dd...efb9` / `6178b241...18b7` (and the older `5eee77...` /
   `4084c685...` pair is stale/unavailable). Without them the builder cannot
   run; the delivered USB image supplies only the derived raw at offset
   `0x100000`, which is not a base input.
2. The v19 build metadata JSON (`87c2c314...fa58c`) and raw v19 image
   (`67d8c0e7...`) if a full package is wanted.
3. v19 monitor (`v19_nc_monitor.py`) and USB writer
   (`write_usb_v19_clear_raw.ps1`) named in the README but not included.
4. The v17/v18 monitor/evidence files only if the v17/v18 result needs to be
   re-checked; v19 supersedes them for design, but both failed.

### Before any field use (08 or 26)

5. A **validated field-delivery design**. v19 still uses a background-free
   foreground chain but adds `timeout`/`nc` on 65200 and a 120 s SysRq
   marker. The 26 firewall for the target interface and the monitor/client
   must be confirmed first. The 08 side has no root proof for this version.
6. A **root-shell success criterion** and monitor: connect to TCP 65200,
   run `id -u`, create `/tmp/x`, capture output. A port alone, `leyendo`, or
   a reboot is not success. The marker tells helper execution only, and a
   stick left across a reboot can re-trigger/loop.
7. A restorable bench/recovery for any first try. 08 and 26 have no
   restorable bench; the 26 car is the owner's daily car. Do not use v19
   on 26 or 08 before the 26 kernel/address chain and bench gate exist.

### For the 26 car separately

8. 130.026.001 kernel symbols/base and 26-specific ROP/workqueue addresses;
   the 08 module text matches, but kernel-core equivalence is unproven.
   ZV decode/APPKERN recovery and a reviewed 26 chain are still open.
9. 26-specific chain: struct offsets, gadgets, `hfsplus_readdir` frame
   offset, `schedule_work`/`__call_usermodehelper` addresses, helper
   binding; **never reuse** the 08 addresses `0x80008000` base,
   `0x8056E574` M, `0x8005C470` schedule_work, `0x8005A86C` UMH, etc.
10. 26 field firewall and listener confirmation; the 26 reference AFS
    `fw-field-hyb-mode-v4` opens 3490 on eth0, not 65200. Debug mode is not
    entered by HUTR; it needs the switch or a root path.

### Still open from the broader Tony side

11. The 213-file v1-v9 bundle (196,059,720 bytes) is still not transferred;
    the corrected 72-ID answers file (`8ca8d376...`), 08 `vmlinux.elf`
    (`55a6c52a...`), `main_kernel.config`, ROP/Stage-1 report and all
    builders remain absent. The v11 validators in that manifest still have
    no v10/v11 builder or image; v19 itself is not in that manifest.
12. Physical 08/26 recovery paths, 26 kernel/ZV artifacts and a bench
    remain missing; Tony's side has none for 26.

## 4. Assessment / next steps

- **Archive as reference-only.** Done in `references/tony-hfsplus-v19-2026-12-29/`.
- **Do not field-test v19** on 26 or 08. It is not a validated solution; the
  v19 builder is 08-addressed and v19 is offline-only.
- **Ask Tony for the missing v19 base pair, metadata JSON, raw image,
  monitor and writer**; and repeat the request for the 213-file bundle and
  the 08 kernel/ROP files. Without those, a rebuild is impossible.
- **Next local work (26):** continue ZV/kernel recovery and derive the
  26-specific chain; do not copy the 08 addresses. Once a 26 chain and a
  restorable bench exist, adapt the foreground-only delivery (reverse 81
  and/or inbound 3806, bounded) and test on bench, not the 26 car first.
- **Immediate check on 26 (read-only):** confirm the current 26 firewall
  profile and interface behavior; no write, no exploit image.
