# EntryNav 1 v7 root/SSH probe and CarPlay verdict (2026-12-27)

Analyzed 2026-12-28. The input is a pair of Spanish field reports from the
external EntryNav root/SSH effort: the workqueue probes v1-v7 and the
CarPlay decision. Verbatim copies, hashes and provenance are in
[references/entrynav-v7-2026-12-27/](../references/entrynav-v7-2026-12-27/).

| Source | SHA-256 |
| --- | --- |
| [PLAN_CARPLAY_ENTRYNAV1_2026-12-27.md](../references/entrynav-v7-2026-12-27/PLAN_CARPLAY_ENTRYNAV1_2026-12-27.md) | `9ebe6b48ab01e8a531740b0f8bdc8a9ae584b76ea6f5a936a2b96e2a88584d73` |
| [INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md](../references/entrynav-v7-2026-12-27/INFORME_LOGROS_Y_SONDA_WORKQUEUE_2026-12-27.md) | `7075c0d8d237c31d62a6500f0d9ebea917d5cd7c5974ffe595ae7faef22d26eb` |
| [FIELD-CLARIFICATION-2026-12-28.md](../references/entrynav-v7-2026-12-27/FIELD-CLARIFICATION-2026-12-28.md) | `c711a7027e55306945bf5a65f5c0e8fabd3d44998ba6bccd48390da87333d280` |
| [FIELD-CLARIFICATION-2026-12-28-MASTER-REPORT.md](../references/entrynav-v7-2026-12-27/FIELD-CLARIFICATION-2026-12-28-MASTER-REPORT.md) | `a532365c1ab8dbec3ddfb64e70677b6e84e0c6f361aaa7551eaa368066d43e21` |
| [FIELD-CLARIFICATION-2026-12-28-USB-ITERATIONS.md](../references/entrynav-v7-2026-12-27/FIELD-CLARIFICATION-2026-12-28-USB-ITERATIONS.md) | `7ef1a4782052d4de4f985921e66211c91007f1197b1fffdd5ba6eb6af0977b72` |
| [FIELD-CLARIFICATION-2026-12-28-TRIGGER-TIMING.md](../references/entrynav-v7-2026-12-27/FIELD-CLARIFICATION-2026-12-28-TRIGGER-TIMING.md) | `0f2264e5d0bec16666677f12abd06fa8f69c191e4e09225dfaf3622623de4cbd` |
| [FIELD-ANSWER-2026-12-28-WHITE-SCREEN-AND-HU-STATUS.md](../references/entrynav-v7-2026-12-27/FIELD-ANSWER-2026-12-28-WHITE-SCREEN-AND-HU-STATUS.md) | `a03a7489591269c13c5057d05ab3d49e82e01f6bb4c8f5b54121ac5ac78a9d7c` |

**Scope and limits.** The unit described in the plan is an EntryNav 1 HU with
EVFS/AppFS 130.008.003, HW 004.002.001, printed SW F020-15-07-501
(2015-09-09, USA), BMW 9 399 433 index 01, PN Marelli 503551171949. The
repository's field-test car also reports 130.008.003. It is not confirmed
whether the v7 probe ran on that car or on the contact/bench unit.

The INFORME update note cites
`INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` for v5-v7, the
field firewall, the Windows Public profile, the HBMost/MSR crash, the final
state and the v8/R2 plan. The project lead does not know a separate master
report and says nothing is missing from the supplied material (field
clarification 2026-12-28); treat the cited name as an internal reference, not
as an outstanding deliverable. Statements that exist only in the update note
of the INFORME are marked **summary only**; v5-v7 detail beyond that note is
not available here. The 130.008.003 EVFS/AppFS image, `vmlinux` and
`hfsplus.ko` are not in this repository, so the image-level claims are
reported from the external work, not re-verified here.

The 2026-12-28 field clarifications add four facts from the project lead:
after the v7 white screen the HU was restarted manually by holding the button
for 30 seconds; no separate master report is known (see above); and the
stick was changed, reverted and reinserted about 20 times overall, often with
a HU restart, without a usable shell; and restart timing varied widely (about
8 s, about 45 s or no restart). The original reports remain verbatim.

A further field answer of 2026-12-28 supplies the white-screen mechanism, the
HU reconnection timeline, the Windows Public-profile behavior and the risk of
a v7 echo b loop; see
[FIELD-ANSWER-2026-12-28-WHITE-SCREEN-AND-HU-STATUS.md](../references/entrynav-v7-2026-12-27/FIELD-ANSWER-2026-12-28-WHITE-SCREEN-AND-HU-STATUS.md).
It replaces the earlier short "HBMost/MSR failure" description with the
details in section 4.

A further 16-text field-answer bundle and the white-screen photo were added
on 2026-12-28. Its analysis, including the new firewall facts, the v1/v5
details and the unresolved contradictions, is in
[ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md](ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md);
the verbatim files are in
[references/entrynav-v7-2026-12-28-field-answers/](../references/entrynav-v7-2026-12-28-field-answers/README.md).

This report contains no root password, key or token.

## Evidence grades used here

| Grade | Meaning |
| --- | --- |
| reported | Detailed claim with evidence in one of the supplied reports. Not re-run in this repository. |
| summary only | Stated only in the INFORME top update note; supporting detail is not in the available reports. |
| repo | Existing finding from the repository's earlier work. |
| inference | Analyst conclusion from the supplied facts; not a direct measurement. |

## Bottom line

1. **No root shell or SSH access was obtained on the 130.008.003 unit.** The
   update note says v3 and v5 confirmed the helper and v7 did not trigger; it
   concludes that there is still no root/SSH. This does not mean the helper
   never ran. In v3 the helper demonstrably executed `/bin/sh` as root; the
   remaining problem is turning that root execution into a usable channel.
   The project lead reports about 20 stick iterations overall without a
   usable shell; a restart alone is not a success signal.
2. **The v7 white screen is a service failure, not root evidence.** The field
   answer of 2026-12-28 gives the chain: HBMost.service -> OnFailure
   msr-fake-action@HBMost.service -> msr-lobby.sh -> msr-whitescreen.sh
   HBMost.service 60 -> dlt-whitescreen. The harmanmost process, running as
   user hbcom, terminated with Signal 6 (SIGABRT) in the timerServer thread.
   HBMost.service has WatchdogSec=180 and
   HB_ENABLE_ABORT_ON_WATCHDOG_ERROR=1, so a watchdog failure and an internal
   abort are both consistent. The root cause is unknown and there is no dmesg
   or core dump. The white screen is neither an exploit indicator nor proof
   of root access. The HU reappeared at 203.0.113.189 at 18:53:35, lost the
   connection at 18:55:56 and returned at 18:57:53; the cause of those cycles
   is open. The manual 30-second button reset was a separate action. The
   Windows Ethernet profile had reverted to Public, where
   AllowInboundRules=False silently ignores the allow rules for ports 81 and
   8888 and logs no drops; it was corrected to Private at 18:59:35. The field
   answer also says v7 contained an echo b command that can create a loop.
   The project lead reports that everything is now unplugged at the car;
   confirm that before any further boot or test.
3. **The exploit chain is real on the installed Linux 3.1.10 kernel.** The
   HFS+ CVE-2012-2319 trigger, the ROP pivot, `msleep` and
   `emergency_restart` work with the installed kernel's addresses. v1-v3 did
   not fail at the ROP: BusyBox ash redirects the stdin of background jobs to
   `/dev/null`, which is missing in the helper's mount namespace, so
   `nc ... &` never started. v4 replaced that with a foreground `nc` and
   passed the chroot tests, but the listed ports were not reachable from the
   field network.
4. **The workqueue helper is the right root bridge.** A user task (`bullet`,
   user `media`) could not call `kernel_execve` because its `kernel_thread`
   child inherited `USER_DS` and the user mm, and
   `prepare_kernel_cred(daemon)` copied the daemon's credentials. Scheduling
   `__call_usermodehelper` from a kworker gives the child `KERNEL_DS` and no
   user mm, so `kernel_execve("/bin/sh", ...)` runs as root. The v3
   foreground SysRq marker at 17:24:30.803 proves the helper executed on
   hardware.
5. **OEM CarPlay on the 130.008.003 unit:** the exact firmware has no
   CarPlay/AirPlay stack, unit, binary, coding or FSC that enables it.
   `HBCarPia` sounds like CarPlay but is PIA over MOST (profiles, calendar,
   navigation/radio); touching it or the debug/coding path does not add OEM
   CarPlay and may break functions. An MMI box and a head-unit swap are
   absolutely excluded from consideration (project decision 2026-12-28); the
   only CarPlay route considered here is the native EntryNav1 research port.
   For the supported 130.026.001 F31 the installer remains the main product
   (`AGENTS.md`), and the v7 work is a root/SSH work package, not a reason to
   change hardware.

## v1-v7: what was tried and what it shows

The table covers the phases documented in the reports. The project lead
additionally reports about 20 stick iterations overall, with changes/reverts
and frequent HU restarts, without a usable shell; those iterations are not
itemized (field clarification 2026-12-28).

| Phase | Probe | Result | Grade |
| --- | --- | --- | --- |
| v1 | Background listener 3806 in `exec`; background SysRq marker 20 s | Reboot observed at 16:43:09; HU returned at 203.0.113.177. Final INFO calls this not reliable proof (background marker, missing `/dev/null` then unknown). Field text says it was a genuine SysRq and root proof. Conflict unresolved. Raw `63b10ca5...`, USB `8a316777...`. | conflicting |
| v2 | Background listeners 3806/3807; `iptables`; no marker | HU stayed on "reading"; no listener. Raw `9c8ad635...`, USB `2fb9e494...`. | reported |
| v3 | Background listeners 65200/3490 plus a foreground SysRq marker after 90 s | Marker fired at 17:24:30.803; reboot; IP changed from 203.0.113.188 to 203.0.113.15. Helper as root confirmed. No listener because of the missing `/dev/null` in background jobs. Raw `bf0ed535...`, USB `c2213817...`. | reported |
| v4 | Foreground `nc` on 65200, sequential fallback 3490; no marker, no automatic reboot | USB written and verified (raw `afd71054e2709f11be64b91e821272231efb7016b3573c132b23d709d7ca88f6`, USB `87f1a6f17ea732161aa6de66204f419980fbf94384b2987a1b6338b1f24a29be`). Monitors on 203.0.113.15 saw neither port; about 5 min "reading"; manual reboot. The report attributes this to field firewall rules on 65200/3490. | reported |
| v5 | Helper executed; monitor never connected on port 65200; 60-second timeout; SysRq b; USB stick still inserted | The timeout issued SysRq b and the still-inserted stick caused a reboot loop. Root execution is proven, but there was no port, shell or SSH. | reported by field messages |
| v6 | Not mentioned | Unknown. | none |
| v7 | Not described | Update note: v7 did not trigger. Field answer says the white screen is an HBMost service failure (harmanmost SIGABRT); v7 contained `echo b`, which can loop. HU restarted manually with 30 s button hold and ended at `.150.189`; final state no root/SSH. | summary and field answers |

Full v4 hashes are in the INFORME; v1-v3 hashes are truncated in the source
table and are reproduced here only as prefixes. The v4 image integration and
the v3 marker are the strongest positive evidence. The v7 result is a negative
access result, not proof that the payload never ran; it is one attempt among
about 20, not a final reliability statement.

**Ambiguity in v4.** The command binds 65200 and only tries 3490 if the first
`nc` exits. A firewall that drops traffic does not make the local bind fail,
so 65200 can bind and stay in the foreground while 3490 is never started.
Therefore "3490 was not open" in v4 does not by itself prove the firewall
blocks 3490; it may simply never have been tried. Test each port explicitly
in the next run. The exact v4 command was:

```sh
/bin/busybox nc -ll -p65200 -e/bin/sh||/bin/busybox nc -ll -p3490 -e/bin/sh
```

## 1. Why the exploit works and where it stopped

The chain documented in v1-v4:

```text
HFS+ image (CVE-2012-2319) -> kernel memory corruption -> ROP pivot
  -> memcpy(blob, M) -> schedule_work(M)
  -> kworker: __call_usermodehelper -> kernel_thread
  -> kernel_execve("/bin/sh", ["-c", script]) as root
```

- The installed kernel is Linux 3.1.10 (`hfsplus.ko` `file_00486.bin` whose
  `.text` matches the reference; `vmlinux.elf` byte-consistent; kernel config
  `SMP=y`, `NR_CPUS=2`, `PREEMPT=y`, no `DEBUG_OBJECTS_WORK` or `LOCKDEP`,
  `root=ubi0:ev_fs rootfstype=ubifs rw`). These are reported from the exact
  130.008.003 image; the image is not in this repo.
- The work buffer is `M = 0x8056e574` in the RWX `.kernel` area. The 256-byte
  blob is a valid `work_struct` + `subprocess_info` + fake completion; the
  source lists the exact layout, the symbols (`__call_usermodehelper`
  `0x8005a86c`, `schedule_work` `0x8005c470`, `msleep` `0x80052c34`, `SPIN`
  `0x8000eb5c`) and the 22-word ROP stage 2. Do not reuse these addresses on
  another firmware; most other addresses in this repo come from 130.026.001.
- The first direct attempt failed because `prepare_kernel_cred(daemon)` copies
  the daemon's credentials, not root, and because the child inherited
  `USER_DS` and the user mm. `kernel_execve` then failed to read the
  kernel-resident argv/envp with `EFAULT`. The workqueue path fixes both: a
  kworker runs with `KERNEL_DS` and no user mm, so the child can read the blob
  and exec.
- v3 proves the full helper path on hardware: the foreground SysRq marker
  (which needs root and `/bin/sleep`) fired and the HU rebooted. The v3 image
  was generated with the exact kernel's addresses. v5 is said to confirm the
  helper again; the evidence is not in the available reports.

The gap is delivery, not the existence of root execution. A root helper that
can run `/bin/sh -c` can perform local actions without a network listener.
That is the strongest lead for v8/R2 and does not depend on the firewall that
blocked v4.

## 2. Why the listeners failed: `/dev/null` and the helper's mount namespace

- v1-v3 used background `nc ... &` commands. BusyBox ash, with job control
  disabled, redirects the stdin of asynchronous lists from `/dev/null`. In
  the helper's mount namespace that node is missing, so background `nc` jobs
  failed with `can't open '/dev/null'` and never opened a port. The v3
  foreground marker was not a background job and did run.
- The report reproduced the exact behaviour in a chroot without `/dev/null`:
  v3 background listeners stayed closed; the foreground marker ran; v4's
  foreground `nc` opened 65200 in 0.14 s and returned `uid=0(root)`,
  `gid=0(root)` and the expected environment; with 65200 occupied the
  fallback opened 3490 the same way. A second connection also worked.
- The source calls the `/dev/null` explanation a hypothesis for the HU and
  supports it with the chroot tests. It is not measured with
  `/proc/self/mountinfo` on the HU. The proposal is to inspect
  `/proc/self/mountinfo`, `/proc/1/ns/*` and `/dev` once root exists.
- Handling implication: a local-action payload must not assume the helper
  sees the same `/dev`, `/tmp`, `/var`, `/home` or USB mounts as PID 1. The
  `/bin/sh`, `/bin/sleep` and SysRq path are visible; anything else needs a
  check first. This is an inference from the missing `/dev/null` and should
  be part of the next probe.

## 3. Firewall and network: what is still unresolved

The repository's static model and the field observation do not line up yet:

- Repository (static, 130.026.001 reference): field mode allows 3804/3806 on
  the internal path and not SSH; the hybrid profile (`HUTR=1`) opens DLT
  3490, 3804 and 3806 on the USB network interface while SSH stays closed;
  debug mode adds 22, 1038, 3490, 20000/20002 and 65200 on permitted
  interfaces.
- Field report (the 130.008.003 unit): v4's 65200 and 3490 were not reachable;
  earlier text says in debug mode 3806/3804 are allowed on `eth0`, while
  65200/3490/8888/6801/22 answer RST when closed. The update note calls the
  blocker the field firewall.
- The field car of the 0.10.0 test had HUTR 01 written and verified, yet DLT
  3490 did not open and no host answered at 192.0.2.2. The v4-v7 work uses
  link-local addresses (169.254.x.x), not 192.0.2.2. The network setup,
  interface name, coding/HUTR state and firewall service may differ.
- The field answer of 2026-12-28 supplies the Windows detail. On reconnection
  Windows reclassified the Ethernet connection as Public. With
  AllowInboundRules=False, Windows ignores even the rules permitting ports 81
  and 8888 and logs no blocks. The profile was corrected to Private at
  18:59:35. A later reversion to Public would silently drop a reverse helper
  connection; the observed cycles fit this, but there is no direct proof the
  helper tried while the profile was Public. Ports 81 and 8888 are not the
  3490/65200 ports of the earlier probes; the owning process and the exact
  helper connection command are still unknown.

Do not conclude "the firewall blocks 3490" without a per-port test. Confirm
which unit was used, whether HUTR=1 was active during v4-v7, which interface
carried the probes, which firewall profile was loaded, and whether the
helper's network namespace is `init_net`. A helper that runs as root can also
inspect and change the local firewall state directly instead of relying on a
remote listener.

## 4. White screen, HBMost/MSR and v7

- The field answer of 2026-12-28 gives the mechanism. The screen is neither
  an exploit indicator nor proof of root access. The chain is HBMost.service
  -> OnFailure=msr-fake-action@HBMost.service -> msr-lobby.sh ->
  msr-whitescreen.sh HBMost.service 60 -> dlt-whitescreen. harmanmost, running
  as user hbcom, terminated with Signal 6 (SIGABRT) in the timerServer thread.
  HBMost.service has WatchdogSec=180 and HB_ENABLE_ABORT_ON_WATCHDOG_ERROR=1;
  a watchdog failure and an internal abort are both consistent. The root cause
  is unknown, and a connection to the USB device or media state is unproven.
  There is no dmesg log or core dump from the HU.
- msr-whitescreen shows the process, signal, CrashID and LC time; the MSR then
  initiates a reset. msr-lobby has WHITESCR_TIMEOUT=60 and runs msr-action.sh
  after 45 seconds. The LC time of 661.22 s suggests about 661 seconds of
  service runtime (about 18:31:18); this is an inference.
- HU connection timeline after the white screen: 203.0.113.189 at 18:53:35,
  lost at 18:55:56, returned at 18:57:53. It is unknown whether this was an
  MSR reset, a helper restart, a power cycle or an HBMost failure. Still open.
- Windows reclassified the Ethernet connection as Public on reconnection.
  With AllowInboundRules=False, Windows ignores the rules allowing ports 81
  and 8888 and logs no blocks. The profile was corrected to Private at
  18:59:35. A later reversion to Public would silently drop a reverse helper
  connection. The observed cycles fit this, but there is no direct proof the
  helper tried to connect while Public.
- The field answer also says v7 contained an echo b command that could create
  a loop if the helper runs. This reopens the interpretation of "v7 did not
  trigger": helper execution and reverse-connection attempts cannot be ruled
  out from the network side while the Windows profile was Public.
- Field clarification (2026-12-28): after the white screen, the HU was
  restarted manually by holding the button for 30 seconds; it then came back
  at `.150.189`. This was a manual reset, not an automatic reboot and not the
  SysRq marker. The exact button was not named in the clarification.
- Because v7 is reported as "did not trigger" and the white screen is
  attributed to another component, the white screen cannot be used as
  evidence of helper execution or of failure of the helper. The manual
  restart and the new IP show that the unit restarted; the note says root/SSH
  was still not obtained.
- v7 evidence is insufficient to decide whether the payload never ran, ran
  but was masked by the HBMost/MSR crash, or destabilized the display stack.
  Obtain the v7 image/log, the crash logs and the marker definition if the
  field team has them; otherwise work from the update note and the field
  clarifications.
- Operational risk: the project lead reports that everything is now
  unplugged at the car (2026-12-28). Confirm that and keep the stick out; do
  not boot with it inserted. The HFS+ exploit image is on that stick. Confirm
  the physical state of the HU, USB and display before any new test.

### 4.1 Trigger timing and USB state (field note, 2026-12-28)

The project lead reports that restart behaviour with the stick was
inconsistent: sometimes the HU restarted directly with the stick inserted,
sometimes the stick had to be pulled out of the center console during the
restart, and sometimes the HU did not restart at all. Restart time ranged
from about 8 seconds to about 45 seconds; in the long case the stick was
briefly recognized before the restart.

- A restart is not a reliable success signal. It can be fast, slow or absent.
- The HFS+ trigger depends on the HU enumerating and mounting the stick at
  the right point in the boot. The spread is consistent with different
  boot/USB states. The available data do not tie the 8 s or 45 s values to a
  specific v-image or marker delay; v1 used a 20 s marker and v3 a 90 s
  marker, so the restart time cannot be read as proof of which payload ran.
- Keeping the stick inserted can retrigger the exploit on the next boot. The
  field practice of pulling it during the restart is consistent with the
  operational rule to remove it. A controlled test must define when to
  insert, when to pull and how to record recognition/mount time.
- Because sometimes no restart occurs at all, a single run (such as v7)
  cannot establish that the trigger is fundamentally broken. Trigger
  reliability is an open variable alongside the payload and access channel.

## 5. CarPlay: no OEM activation; no MMI box or head-unit swap

**Project decision (2026-12-28):** an MMI box and a head-unit swap are
absolutely excluded from consideration. They are not options for this project
and are not analyzed further. The external plan is about the 130.008.003 car;
this project's binding goal is the installer on the owner's 130.026.001 F31
(see `AGENTS.md`). Only the native EntryNav1 research port remains in scope
for CarPlay on 130.008.003; the v7 report does not close that question.

The plan's central finding for the 130.008.003 unit is a product decision, not
an exploit result: it has no OEM CarPlay stack, unit, binary, coding or FSC.
This is consistent with the earlier repository finding that the official
update payloads contain no CarPlay/iAP2/AirPlay stack and that the Apple
plugin is iAP1/iPod. `HBCarPia` is PIA over MOST, not CarPlay; it is enabled
by default and is not a hidden CarPlay switch.

| Route | What it involves | Root/eMMC | Assessment |
| --- | --- | --- | --- |
| Native EntryNav1 port (R&D) | Root, Apple authentication chip, USB, video/audio/input; no installer today | Root required | R&D only; no installer today |
| OEM activation via 6CP/FSC/coding on this HU | 6CP/FSC/hidden binary | None | Not present in this firmware; do not pursue |

The external plan records that the native R&D route has no installer today.
The public projects named in the plan (SimonRenggli1/entrynav1-carplay,
mahmoodali-01/entrynav1-carplay and brobaini/entrynav1-carplay-lab) are
offline research; the first says nothing works yet on an EntryNav1 HU and its
G1 gate is code execution. The HFS+ exploit opens that gate; it does not make
the port viable by itself. Remaining work: Apple/MFi chip and bus, USB
host/usbfs, H.264 video compatible with the Tegra2 decoder, giving up the
display (X11/LayerManager), audio/microphone arbitration, iDrive input and
fault recovery. The plan's kill criteria are an unresponsive or unsuitable
Apple chip, undecodable/undeliverable video, the iPhone not entering or
staying in CarPlay, unarbitrated audio/microphone, camera/PDC failures or
reboots, or dependence on MFi authentication bypass / Apple secret
extraction. Those are the external plan's product gates; they are not
technical impossibilities and are not adopted as project limits.

Do not pay for "CarPlay activations" or FSC 6CP for EntryNav1, do not modify
`HBCarPia`, coding or debug expecting CarPlay, and do not connect the
research USB to the HU without coordination. The HFS+ exploit stick must be
kept away from the vehicle until the team has confirmed the HU state.

## 6. What this means for the F31 project

- **Project scope.** The project's `AGENTS.md` sets the installer on the
  owner's F31 (130.026.001) as the goal and rules out an MMI box or head-unit
  swap as a substitute. Nothing in the external plan changes that. The
  130.008.003 car is an unsupported field target; its root/SSH findings are
  useful as a path to the installer's access step.
- The supported installer profiles remain 130.026.001 and 130.016.001. The
  130.008.003 car is outside that support boundary. The 0.10.0 field run
  wrote HUTR 01 on it; the software-profile gate prepared in the source tree
  is not in the released 0.10.0 EXE. Do not run 0.10.0 on 130.008.003; release
  the gate in a new build before further supported-car work. See
  [FELDTEST-0.10.0-2026-12-27.md](FELDTEST-0.10.0-2026-12-27.md) and
  [INSTALLER-0.10.0-RELEASE-NOTES-EN.md](../docs/INSTALLER-0.10.0-RELEASE-NOTES-EN.md).
- There is still no SSH or DLT access on the 130.008.003 car. The installer's
  DLT/SSH path and the new workqueue path are independent; the workqueue
  helper can provide root locally even when the network ports are closed,
  but the project has not yet turned that into a shell.
- The external work reports a working root code-execution chain on an
  EntryNav1 130.008.003 kernel. It fills part of the gap noted in
  [ENTRYNAV-SSH-ATTACK-SURFACES-2026-12-27.md](ENTRYNAV-SSH-ATTACK-SURFACES-2026-12-27.md):
  the exact 130.008.003 kernel/hfsplus addresses are reported as verified on
  hardware by the external team. The bytes are not in this repo, so the
  project's addresses remain mostly 130.026.001 until the evidence is
  imported.
- The v7 crash and the unconfirmed USB removal mean the car's current state
  is not clean. The car is not a daily driver test bed until the USB is out,
  the HU is stable, and the coding/HUTR and DTC state are recorded.
- The source's OEM CarPlay verdict applies to the 130.008.003 car. For this
  project, the v7 root work is a concrete lead for the supported kernel: the
  130.026.001 AFS already ships
  [hfsplus.ko](../extract/afs_root/1410191851/app_fs/system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/fs/hfsplus/hfsplus.ko)
  (3.1.10-WR3.0.2ax_standard, 94,904 bytes, SHA-256 `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71`).
  The next work package is to compare it with the external 130.008.003
  module, verify the vulnerable HFS+ path, derive the supported kernel's
  addresses and test the workqueue helper on the bench. That feeds the
  installer's root/SSH step. An MMI box and a head-unit swap are excluded.

## 7. Open conflicts and missing evidence

| Item | What the supplied files say | Status here | Needed |
| --- | --- | --- | --- |
| Master report | Cited in the INFORME update note for v5-v7 | project lead knows no separate report (2026-12-28); not a missing deliverable | Treat as an internal reference; do not wait for it |
| v5-v7 details | Update note cites the master report; v5 confirms helper; v7 did not trigger | summary only; no separate report known | Use the available reports; add v5/v7 logs only if they exist |
| v6 | Not mentioned | none | Identify what v6 was, if it exists |
| v7 failure point | Update note says "did not trigger"; white screen is an HBMost service failure; no root/SSH | detailed field answer for the white screen; v7 trigger still unclear | Trigger definition, marker result, dmesg, HBMost logs and core, v7 echo b details |
| HBMost SIGABRT | harmanmost (hbcom) ended with SIGABRT in timerServer; HBMost WatchdogSec=180, abort-on-watchdog enabled | field answer 2026-12-28; root cause unknown | dmesg, core dump, watchdog/journal evidence, link to USB or media state |
| v7 echo b and reverse connection | v7 contained echo b; Windows Public profile silently ignored allow rules for ports 81/8888 | field answer 2026-12-28; no direct proof helper tried while Public | Exact v7 script and execution count; owner of ports 81/8888; firewall logs; pin profile to Private |
| Field firewall vs hybrid profile | Source: 3490 blocked; repo static: HUTR=1 opens 3490/3804/3806 on USB network | conflicting | Check HUTR/coding, interface, `iptables -S`, firewall service on the unit |
| v4 fallback | 65200 first; 3490 only if 65200 exits | design gap | Test each port explicitly; do not rely on the conditional fallback |
| USB state | Project lead reports everything is now unplugged at the car (2026-12-28); earlier removal was unconfirmed | updated field note | Physically confirm; keep the car parked and the stick out |
| USB iterations | Project lead reports about 20 stick iterations with changes/reverts, frequent HU restarts and no usable shell; only v1-v7 are itemized | field note; details missing | Add logs/images if available; never count a restart as success |
| Trigger/reboot timing | Field report: about 8 s, about 45 s, or no restart; sometimes the stick had to be pulled during the restart | field note; not tied to a specific image | Record insertion, USB recognition, restart and removal time per run; measure on the bench |
| v7 restart | Update note only said the HU rebooted; project lead clarified a manual 30 s button hold | clarified 2026-12-28 | Record the exact button; treat it as manual recovery, not a marker reboot |
| 130.008.003 image | Exact image/hfsplus/kernel reported externally | bytes absent here | Import image hashes and evidence into the repo |
| Root password scope | INFORME says verified on 130.008.003 shadow | repo verified on 130.016.001/130.026.001 only | Re-verify on the exact shadow; do not record the value |
| Windows Public profile | Field answer: Public profile with AllowInboundRules=False silently ignored allow rules for ports 81/8888 and logged no blocks; corrected to Private at 18:59:35 | detailed; role in missed connections plausible, not directly proven | Pin Ethernet to Private; verify firewall rules and logging; identify ports 81/8888 owner; test reverse connection |
| HBCarPia | Plan: PIA over MOST, not CarPlay | new | Add to the knowledge base; do not touch it for CarPlay |
| Fixed addresses | Source says exact 130.008.003 addresses validated on hardware | not independently checked | Do not reuse on 130.026.001 or other firmware |
| Unit identity | Report says 130.008.003, HW 004.002.001, SW F020-15-07-501; repo field car also 130.008.003 | unclear whether same unit | Confirm VIN (masked in chat) and whether HUTR 01 is set |
| Project scope | External plan mentions aftermarket and head-unit swap options; project decision 2026-12-28 excludes an MMI box and a head-unit swap | excluded; not an open option | Keep the installer as main product; native port only for 130.008.003; use the v7 root work for the supported kernel |
| Supported kernel HFS+ | The 130.026.001 AFS ships `hfsplus.ko` (3.1.10-WR3.0.2ax_standard, 94,904 bytes, SHA-256 `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71`) | repo | Verify the vulnerable path and port the workqueue helper |

## 8. Next steps

1. **Stop and secure the car state.** Confirm the research USB is out of the
   HU, keep the car parked, record the current IP (reported as `.150.189`),
   the manual 30 s button restart, display state and any DTCs, and do not boot
   with the exploit stick inserted. Preserve the v7 logs, state JSON and
   screenshots before any cleanup.
2. **Do not wait for a separate master report.** The project lead knows none
   (field clarification 2026-12-28). If the tester still has the v5/v7
   images, monitor logs, crash logs or marker definitions, add them to the
   archive; otherwise work from the two source reports and the field notes.
   Add the exact v7 script and the echo b details to that archive; they are
   now a missing piece of the v7 interpretation.
3. **Use the root helper for a local proof, not another port guess.** On a
   bench, have the helper execute a short root command that writes a
   verifiable root-only side effect and dumps `/proc/self/mountinfo`,
   namespace IDs, `/dev`, `iptables -S` and interface state to a reachable
   location. Confirm which mounts and network namespace the kworker sees
   before relying on persistence paths such as the debug switch or SSH keys.
   Do not repeat stick cycles without a new observable: each test must yield
   a root marker, an SSH port or an interactive shell; a reboot alone does
   not count. Log the image, insertion time, USB recognition/mount time,
   restart time and removal time for each run; vary one variable at a time.
4. **If testing network delivery, test one port at a time.** Do not use the
   conditional fallback as the only 3490 test. Resolve the HUTR/firewall/interface
   contradiction first. Pin the Windows Ethernet connection to Private, verify
   the inbound firewall rules for ports 81 and 8888, enable or capture drop
   logging, and identify the process that owns those ports. Confirm the
   profile does not revert to Public after a HU restart. Keep all addresses
   tied to the exact 130.008.003 kernel.
5. **Capture the HBMost failure evidence before another test.** Retrieve any
   dmesg, journal, core dump, CrashID, LC time and watchdog evidence for the
   harmanmost SIGABRT. A signal 6 in the timerServer thread with
   WatchdogSec=180 is consistent with either a watchdog failure or an internal
   abort; the root cause is not established. Do not run another USB cycle
   until the Windows profile and the v7 echo b loop risk are under control.
6. **Port the root work to the supported 130.026.001 kernel.** Compare the
   130.026.001 `hfsplus.ko` (3.1.10-WR3.0.2ax_standard, SHA-256
   `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71`) with
   the external 130.008.003 module; verify the vulnerable HFS+ path and the
   workqueue symbols; derive the supported kernel's addresses, build a bench
   image for the owner's F31 and test the helper before touching the
   installer. Route the resulting root into the installer's SSH/debug access
   step. This is the project-relevant next step.
7. **No MMI box and no head-unit swap.** These routes are excluded and must not
   be reopened. The project's `AGENTS.md` goal on 130.026.001 stays.
8. **Close the installer gate and the repo gaps.** Release the
   software-profile gate in the next installer build, import the 130.008.003
   evidence if the field team can share it, and update the SSH attack-surface
   report with the measured reachability instead of the static model.

## Related project documents

- [ENTRYNAV-SSH-ATTACK-SURFACES-2026-12-27.md](ENTRYNAV-SSH-ATTACK-SURFACES-2026-12-27.md)
- [FELDTEST-0.10.0-2026-12-27.md](FELDTEST-0.10.0-2026-12-27.md)
- [ROOTFS-PERSISTENCE-DIRTYCOW-2026-12-27.md](ROOTFS-PERSISTENCE-DIRTYCOW-2026-12-27.md)
- [NEW-FINDINGS-2026-12-27.md](../docs/NEW-FINDINGS-2026-12-27.md)
- [ROOT-CREDENTIAL-2026-12-26.md](../docs/ROOT-CREDENTIAL-2026-12-26.md)
- [SSH-FREIGABE-ABGLEICH-2026-12-27.md](../docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md)
- [highports-und-eq-2026-12-25.md](../docs/highports-und-eq-2026-12-25.md)
- [CARPLAY-GUIDE-EN.md](../docs/CARPLAY-GUIDE-EN.md)
- [ENTRYNAV-CCAP-REVIEW-2026-12-27.md](ENTRYNAV-CCAP-REVIEW-2026-12-27.md)
- [EntryNav2-CarPlay README snapshot](../references/web-snapshots/oguzkarcan-EntryNav2-CarPlay-README.md)
- [SimonRenggli1 entrynav1-carplay snapshot](../references/SimonRenggli1-entrynav1-carplay/)
- [mahmoodali entrynav1-carplay snapshot](../references/mahmoodali-entrynav1-carplay-2026-12-24/)
