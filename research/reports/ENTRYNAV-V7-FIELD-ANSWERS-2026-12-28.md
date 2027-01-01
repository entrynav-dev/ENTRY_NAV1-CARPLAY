# EntryNav 1 v7: analysis of the 2026-12-28 field-answer bundle

Source bundle: 16 text updates and one white-screen photo, supplied by the
project lead on 2026-12-28. The verbatim files and their SHA-256 sums are in
[references/entrynav-v7-2026-12-28-field-answers/](../references/entrynav-v7-2026-12-28-field-answers/).
The files are successive updates; several revise earlier statements. This
report treats the final INFO report and plan as the baseline and marks
conflicts.

White-screen evidence:
[WHITE-SCREEN-2026-12-28.jpg](../references/entrynav-v7-2026-12-28-field-answers/WHITE-SCREEN-2026-12-28.jpg).

## Bottom line

1. **Root execution is still real, but there is still no interactive shell or
   SSH.** v3 remains the strongest hardware proof: the unit rebooted at
   17:24:30 after the 90-second SysRq marker even though ports 65200 and 3490
   never opened. v5 is now documented: the helper executed, the 60-second
   timeout elapsed, it issued SysRq b because no monitor connected on 65200,
   and the still-inserted USB stick caused a reboot loop.
2. **The v1 evidence conflicts.** One field text calls the 16:43:09 reboot a
   genuine SysRq at the 20-second mark, with the helper running as root and
   the HU returning at 203.0.113.177. The final INFO report calls v1 "not
   reliable proof." This needs raw logs and the exact image; it is unresolved.
3. **The field firewall is now concrete.** In field mode port 3806 is allowed
   on `eth0`; the OUTPUT policy is DROP, with only ports 80, 81 and 3804 UDP
   allowed. Port 22 is debug-only, and field mode accepts only TCP 3804/3806.
   This explains why v4 on 65200/3490 could not work there, and it makes a
   reverse connection to port 81 the intended egress path.
4. **The Windows Public profile is a major confounder.** With
   AllowInboundRules=False, Windows silently ignores the allow rules for
   ports 81/8888 and logs no blocks. The profile was corrected to Private at
   18:59:35. Any reverse connection from the helper while the profile was
   Public would be lost without a trace. The v7 echo b could then produce a
   loop. There is no direct proof that the helper tried while Public.
5. **The white screen is an official service-failure display, not exploit
   or root proof.** HBMost.service has OnFailure=msr-fake-action@%n.service;
   the msr-lobby and msr-whitescreen chain shows process, signal, CrashID and
   LC time and triggers a reset through dlt-whitescreen. harmanmost (user
   hbcom) ended with Signal 6 (SIGABRT) in the timerServer thread. Root cause
   is unknown; no dmesg or core dump exists.
6. **New SSH and image context.** The HBS/HBSHARE image for EVFS (SWFL 225D)
   contains `hbshare/bin/harmanmost` and presumably CarPia. `sshd` is enabled
   in the base image but field mode disables it; port 22 opens only in debug
   mode. This is context for the permanent root plan; CarPia is not by itself
   proof of a CarPlay stack.

## What is new, in order

| Source | New information | Value |
| --- | --- | --- |
| Text.txt | First post-reboot observation: HU at 203.0.113.177, ping works; 16:43:09 reboot called genuine SysRq at 20 seconds; helper root; only nc listener failed | New IP and time; conflicts with final v1 assessment |
| Text 2 | EVFS 130.008.003 inventory: `/bin/sleep` is the 14,824-byte ELF file_03730; `/bin/busybox` is file_03754; `/usr/bin/nc` and `/bin/sh` are symlinks to BusyBox | Confirms binaries used by the marker and listener |
| Text 3 | Chroot with actual BusyBox 008 and sleep opens port 3806, accepts two connections, writes SysRq b at 20.25 seconds | Proves script correctness in a normal chroot; isolates HU environment |
| Text 4 | AppFS 008 field firewall: port 3806 allowed on `eth0`; OUTPUT DROP except ports 80, 81 and 3804 UDP; helper FDs and `usermodehelper_bset` under investigation | Major network constraint; explains failed 65200/3490 and points to port 81 |
| Text 6 | Closed file descriptors still work: port 3806 opens in 0.17 seconds, marker at 8.24 seconds; initramfs/switch_root hypothesis | Rules out FDs and nc as the listener cause; leaves environment/mount view |
| Text 7 | Actual kernel command line is `root=ubi0:ev_fs rootfstype=ubifs rw`, no initramfs; helper sees EVFS root and `/usr/bin/nc` exists; possible `/sbin/sleep` BusyBox issue | Removes initramfs hypothesis; sleep/PATH hypothesis remains open |
| Text 8 | v2 built with two BusyBox nc listeners on 3806/3807, iptables rule for 3807, no sleep/exec and no automatic reboot | Explains v2 design and why no marker was expected |
| Text 9 | v3 reboot at 17:24:30 despite 65200/3490 never opening; 90-second SysRq marker; helper root confirmed; asks for USB removal | Strongest root proof; USB removal was already requested then |
| Text 10 | Background jobs fail when `/dev/null` is missing in the helper namespace; v4 foreground nc on 65200 with 3490 fallback; no background jobs | Final explanation for v1-v3 listeners; confirms earlier analysis |
| Text 11, Text 12 | v5: helper executed, 60-second timeout, SysRq b because monitor never connected on 65200; USB stick left in produced a reboot loop; next idea is reverse connection to port 81 | Completes v5 details; explains loop; identifies port 81 as allowed egress |
| Text 13, Text 14, Text 15, Text 17 | White-screen chain, harmanmost SIGABRT in timerServer, HBMost WatchdogSec=180 and HB_ENABLE_ABORT_ON_WATCHDOG_ERROR=1, missing dmesg/core, msr-whitescreen/dlt-whitescreen, Windows Public profile, v7 echo b loop risk | Settles white-screen mechanism; leaves root cause and v7 loop open |
| Text 16 | HBS/HBSHARE SWFL 225D image includes `hbshare/bin/harmanmost` and presumably CarPia; sshd base-enabled but field-mode disabled; port 22 debug only; field accepts only TCP 3804/3806 | New context for SSH and image layout; not CarPlay proof |

## Firewall and access consequences

The new field data resolves part of the earlier firewall conflict:

- Field mode accepts TCP 3806 on `eth0` and the other text says field mode
  accepts only TCP 3804/3806. It does not open 3490, 65200, 1038 or 22.
  Therefore v4, which listened only on 65200 and 3490, was using ports that
  the field profile did not admit. That is not a failure of the root helper.
- Egress is DROP by default, with only ports 80, 81 and 3804 UDP allowed. The
  field-side next idea, a reverse connection from the HU to the laptop over
  port 81, follows directly from that rule. A listener on the HU cannot fix
  the field-mode ingress restriction by itself.
- Windows Public profile blocks inbound traffic to the laptop even where the
  laptop firewall has allow rules for ports 81/8888; in Public it ignores
  those rules and logs nothing. A reverse shell would therefore be silently
  lost. This is a highly plausible explanation for the missing connections
  during the 20 runs, but the available texts do not prove the helper tried
  while the profile was Public.
- v5 and v7 show that leaving the USB stick inserted can cause repeated
  triggers and reboot loops, especially when a marker or `echo b` fires. The
  USB-removal rule is therefore not optional.
- `sshd` in the base image does not help in field mode because field mode
  disables it and closes port 22. A permanent root plan must enable debug
  mode, change the firewall, or use a local root action; it cannot rely on
  the stock field profile.

## White screen: what is now known

The photograph confirms the field answer exactly:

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

- This is the official MSR critical-failure display. HBMost.service has
  OnFailure=msr-fake-action@%n.service. The msr-lobby chain waits up to 60
  seconds; msr-whitescreen runs at 45 seconds and calls dlt-whitescreen. The
  screen shows process, signal, CrashID and LC time; the MSR then resets the
  unit.
- harmanmost ran as hbcom and died with Signal 6 (SIGABRT) in the timerServer
  thread. HBMost.service sets WatchdogSec=180 and
  HB_ENABLE_ABORT_ON_WATCHDOG_ERROR=1, so either a watchdog timeout or an
  internal abort fits. The texts name both possibilities; neither is proven.
- There is no dmesg log or core dump. The root cause and any link to the USB
  stick, media state, repeated reboots or another service is unknown. The
  fact that it happened near the probe runs does not prove the probe caused
  it.
- The white screen is not the v3 SysRq marker and is not evidence of root.
  Conversely, it also does not prove that the helper did not run.
- The HU timeline after the white screen: 203.0.113.189 at 18:53:35,
  connection lost at 18:55:56, returns at 18:57:53. The cause of those cycles
  is open (MSR reset, helper restart, power cycle or HBMost failure).
- Text 13 says HBMost depends on vmostd and HBSrvBroker. That is a lead for
  the crash investigation, not a finding about the exploit.

## v1, v5 and v7: proof status

- **v1:** Text.txt calls the 16:43:09 reboot a genuine SysRq at the 20-second
  mark and says the workqueue helper ran as root; it also records the new IP
  203.0.113.177. The final INFO report calls v1 not reliable proof because
  the marker was a background job and the missing `/dev/null` was not yet
  understood. The two statements cannot both be the final assessment. The
  likely explanation is that the early field text predates the `/dev/null`
  discovery, but that is an inference. Raw logs, image hash and marker
  placement are needed.
- **v5:** Text 11 and Text 12 supply the proof detail. The helper ran, the
  60-second timeout expired, it issued SysRq b because no monitor connected
  on port 65200, and the still-inserted USB stick caused another boot. This
  is scripted root execution and a reboot marker, not an interactive shell.
- **v7:** The white-screen answer says v7 contained `echo b`, which could
  create a loop, but the exact script, timeout and execution count are not in
  the bundle. The old statement "v7 did not trigger" should be read as "no
  port access and no confirmed helper run in the documented summary," not as
  "the helper never ran." The v1/v5/v7 proof chain needs the exact v7 script
  and a run log.

## Open contradictions and missing evidence

- Text.txt says v1 was genuine SysRq/root proof; the final report says v1 was
  not reliable. Which is correct, and what image and marker placement were
  used?
- Text 5 is missing from the supplied bundle.
- Timezone for the times (16:43:09, 17:24:30, 18:53:35, 18:55:56, 18:57:53,
  18:59:35) is not stated. The LC time 661.22 s and the inferred 18:31:18 are
  an inference, not a measurement.
- The `sleep` hypothesis in Text 7 is unresolved: if `/sbin/sleep` resolves
  to BusyBox without a sleep applet, the marker might fire immediately and
  the 20/90-second timing attribution could be wrong. Text 6's 8.24-second
  marker and Text 3's 20.25-second marker need exact clocks and script
  versions.
- The role of `usermodehelper_bset` and helper capabilities is unresolved.
- Exact v7 script, `echo b` target and count; whether helper ran; whether it
  tried port 81/8888 while Windows was Public.
- HBMost SIGABRT root cause, dmesg/core/journal, and the roles of vmostd,
  HBSrvBroker, repeated reboots, USB state and media state.
- The exact owner of ports 81/8888 and the reverse-connection command.
- CarPia presence in HBS/HBSHARE is not a CarPlay stack proof; HasAppleAuth
  and iPod authentication remain separate from CarPlay.
- v6 is still undefined; only v1, v2, v3, v4, v5 and v7 are described.

## Next steps

1. **Pin the Windows Ethernet profile to Private**, verify inbound rules for
   ports 81 and 8888, enable or collect drop logs, and confirm the profile
   does not revert to Public after a reboot. This must be done before any
   further reverse-connection test.
2. **Get the exact v7 script and loop data.** Determine what `echo b` does,
   how many times it ran, and whether the USB stick was inserted. Do not run
   v7 again with automatic reboot until the loop is removed or controlled.
3. **Use an allowed channel.** Field egress allows ports 80, 81 and 3804 UDP;
   field ingress allows 3804/3806. Choose one controlled path for the next
   test, test it with the laptop listening and Windows Private, and log both
   sides. Do not use 65200/3490 in field mode.
4. **Capture crash evidence.** Retrieve dmesg, journal, HBMost service logs,
   CrashID and any core file for harmanmost; check vmostd/HBSrvBroker and the
   reboot sequence. Without this the white-screen root cause stays unknown.
5. **Resolve v1 and v5 documentation.** Confirm the v1 image, marker placement
   and exact time; archive the v5 image and logs; find Text 5. Mark the v1
   conflict as open until then.
6. **Keep the car parked and the USB stick out.** One test at a time with a
   clear observable (root marker, SSH port or interactive shell); a restart
   or white screen is not success.
7. **Permanent root/SSH plan:** remember that field mode disables sshd and
   accepts only 3804/3806, while port 22 is debug-only. A persistent root
   action must enable debug mode, change firewall state, or use a local
   action that survives the field profile.

## Relationship to the earlier analysis

The earlier report
[ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md](ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md)
remains the base analysis. This report adds the 2026-12-28 field answers and
the photo. Where the two differ, the conflict is listed above; the final
INFO report's conservative v1 assessment and this bundle's v1 claim are not
silently merged.
