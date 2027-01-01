# EntryNav v7 field answers (2026-12-28)

Bundle of 16 text updates and one photo supplied by the project lead on
2026-12-28, plus a checksum file. The files are kept verbatim. Text 5 was not
part of the supplied set. The text files record successive observations and
some conclusions that the later reports revised; see
[ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md](../../reports/ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md)
for the analysis, conflicts and open points.

## Index

| File | Topic | Key content |
| --- | --- | --- |
| `Text.txt` | First post-reboot observation | HU came back at 203.0.113.177 and answered pings. Calls the reboot at 16:43:09 a genuine SysRq: the workqueue ran the helper as root, `kernel_execve` worked, and `/bin/sh` wrote b to `/proc/sysrq-trigger` after 20 seconds. Only the nc listener failed. This conflicts with the final INFO report calling v1 not reliable proof. |
| `Text 2.txt` | EVFS 130.008.003 inventory | `/bin/sleep` is the 14,824-byte ELF `file_03730`; `/bin/busybox` is `file_03754`; `/usr/bin/nc` and `/bin/sh` are BusyBox symlinks. Exact script tested in chroot with a dummy SysRq trigger. |
| `Text 3.txt` | Chroot success | Actual BusyBox 008 and `/bin/sleep`; port 3806 opened, connections CONN1_OK and CONN2_OK, marker at 20.25 seconds. Script works in chroot; failure on HU attributed to environment; next idea is a reverse shell from HU to laptop. |
| `Text 4.txt` | AppFS 130.008.003 firewall | Field mode allows port 3806 on `eth0`; OUTPUT policy is DROP with only ports 80, 81 and 3804 UDP allowed. A generic reverse shell works only over an allowed port or with a firewall change. Also lists closed file descriptors and `usermodehelper_bset` as factors to test. |
| `Text 6.txt` | Closed-FD chroot test | `nc` listens on port 3806 in 0.17 seconds, accepts connections, marker at 8.24 seconds. Hypothesises that the kworker helper may see an old initramfs root after switch_root, where `/usr/bin/nc` may be missing. |
| `Text 7.txt` | Kernel command line and sleep hypothesis | Actual command line is `root=ubi0:ev_fs rootfstype=ubifs rw`, no initramfs; helper sees EVFS root and `/usr/bin/nc` exists. Hypothesises a `/sbin/sleep` BusyBox symlink without sleep applet, causing an immediate marker instead of a 20-second delay. |
| `Text 8.txt` | v2 build | More robust version: two `/bin/busybox nc` listeners on ports 3806 and 3807, iptables rule for 3807, removes sleep/exec and automatic reboot; validates in chroot and Unicorn. |
| `Text 9.txt` | v3 proof | HU rebooted at 17:24:30 even though ports 65200 and 3490 never opened. Corresponds to the 90-second SysRq marker; workqueue helper executed and `/bin/sh` plus `/bin/sleep` ran as root. Asks for USB removal. |
| `Text 10.txt` | `/dev/null` conclusion | Shell background jobs fail if `/dev/null` is missing in the helper namespace, explaining the v1-v3 listeners; v3 foreground marker did run. v4 uses only a foreground `nc` with 3490 fallback and no background job. Chroot without `/dev/null` is being tested. |
| `Text 11.txt` | v5 details | HU rebooting on the USB drive because it was not removed; reader sees it again and reboots. v5 helper executed, 60-second timeout elapsed and issued SysRq b because the monitor never connected on port 65200. Port unreachable even with foreground `nc`. |
| `Text 12.txt` | v5 and next idea | Repeats the v5 60-second timeout and SysRq b, with the USB stick still inserted causing a reboot loop. Helper runs but port 65200 listener is unreachable (network namespace or ingress filter suspected). Next test: outbound reverse shell from HU to laptop on port 81, permitted by egress firewall. |
| `Text 13.txt` | White-screen first diagnosis | Crash looks like a watchdog-triggered abort; HBMost.service has WatchdogSec=180 and HB_ENABLE_ABORT_ON_WATCHDOG_ERROR=1. Service runs as hbcom and depends on vmostd/HBSrvBroker. Not the expected probe result; cause being verified. |
| `Text 14.txt` | MSR and Apple auth | White screen comes from the MSR subsystem (`msr-whitescreen.sh`, `OnFailure=msr-fake-action@%n.service`). Investigates scripts and HasAppleAuth to separate actual CarPlay from Apple authentication for iPods. |
| `Text 15.txt` | Official critical failure path | HBMost.service has OnFailure=msr-fake-action@%n.service; `msr-whitescreen.sh` invokes `dlt-whitescreen` to show process, signal, CrashID and to trigger reboot. The white screen is a harmanmost SIGABRT failure, not the probe's SysRq marker; cause being investigated. |
| `Text 16.txt` | HBS/HBSHARE and SSH | HBS/HBSHARE (SWFL 225D) image for EVFS includes `hbshare/bin/harmanmost` and presumably CarPia. sshd is enabled in the base image but field mode disables it; port 22 opens only in debug mode, field mode accepts only TCP 3804/3806. Context for the permanent root access plan. |
| `Text 17.txt` | White-screen answer | The full answer already incorporated in the report: MSR chain, harmanmost SIGABRT in timerServer, WatchdogSec=180 and abort-on-watchdog, LC time 661.22 s (inference), missing dmesg/core, HU IP timeline, Windows Public profile and v7 echo b loop risk. |

## White-screen photo

`WHITE-SCREEN-2026-12-28.jpg` shows the display text:

```text
WHITE SCREEN
VEH - Vehicle Status:
Process name: harmanmost ([timerServer])
Service: HBMost.service
Error: Signal 6
CrashID: calculating...
LC time: 661.22 seconds
Just a moment. Just a moment. Resetting in ... seconds.
```

The photo confirms the service name, process, thread, signal, and LC time
reported in the field answer. It is a service-failure display, not an exploit
or root-access indicator.

## Missing and conflicting items

- `Text 5` was not supplied.
- `Text.txt` treats the 16:43:09 reboot as genuine SysRq/root proof; the
  final INFO report treats v1 as not reliable proof. The conflict is unresolved.
- Text 4 and Text 16 give useful firewall detail: field mode accepts TCP 3806
  (and 3804/3806 inbound in the other wording) while egress OUTPUT is DROP
  except ports 80, 81 and 3804 UDP; port 22 is debug-only. The earlier
  v4 ports 65200/3490 were not permitted in field mode.
- Text 11 and Text 12 describe a v5 reboot loop because the USB stick was
  left inserted.
- Text.txt, Text 2 and Text 6 contain timings (16:43:09, 20.25 s, 8.24 s,
  17:24:30) whose exact clock, timezone and image version need confirmation.

Checksums for every file are in `SHA256SUMS`.
