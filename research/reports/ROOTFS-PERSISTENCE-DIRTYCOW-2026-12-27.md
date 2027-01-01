# EntryNav 1 rootfs topology, persistence and DirtyCow (2026-12-27)

Scope: static analysis of the 130_026_001 reference images and the current
field-test findings. No live shell on the head unit is available; the mount
state, FIS action and DirtyCow vulnerability are not measured on the car.

## Short answer

The root filesystem is not immutable. The kernel command line mounts
`ubi0:ev_fs` as UBIFS with `rw`; the root filesystem is on persistent NAND.
`/var` is persistent and read-write (but mounted `noexec`). Only `/opt` (the
application/AUFS area) and `/home` are read-only. There is no dm-verity, IMA,
SELinux/AppArmor or rootfs signature check in the boot path; FIS tracks file
hashes but its action sets DTC/signals and does not restore files.

Consequence: once a root context exists, root can be made permanent without
tethering: write a persistent artifact to `/` (UBIFS) or write a persistent
configuration to `/var` (for example the debug switch) and reboot. DirtyCow
is only a local privilege-escalation candidate; it is not a remote way in.
The current field test has not reached any shell or root context.

## Evidence: kernel command line and mounts

- `extract/kernel_130_026_001.img` (Android boot image) command line:
  `mtdparts=tegra_nand:... ... ubi.mtd=2 root=ubi0:ev_fs rootfstype=ubifs rw
  rootwait quiet console=ttyS0,57600n8 systemd.unit=start.target ...`.
  The root is explicitly `rw`; there is no `ro`, `dm-verity` or verity
  command-line option.
- `extract/evfs_root/1608752697/ev_fs/etc/fstab` contains
  `rootfs / rootfs rw 0 0`; `/tmp` is a 32 MB tmpfs.
- `lib/systemd/system/var.mount`: `/dev/mmcblk0p1` -> `/var`, ext4,
  `rw,noexec,nosuid,nodev,noatime,nodiratime,commit=21600`.
- `lib/systemd/system/home.mount`: `/dev/mmcblk0p2` -> `/home`, ext4,
  `ro,noexec,nosuid,nodev,...`; `/root` is on this home partition
  (`/root -> /home/root`).
- `lib/systemd/system/aufs-mounting.service` mounts `/opt` with
  `br:/aufs/kisu/active_area=ro:/aufs/opt=ro`; without the KISU overlay,
  `aufs-binding.service` binds `/aufs/opt` to `/opt`. The application area is
  read-only.
- The fsck helper `lib/systemd/scripts/fsck_run.sh` remounts the root
  read-only only in the shutdown path called by `ESOCStop.service` (before
  `poweroff`) while checking `/var` or `/home`. No normal-boot unit remounts
  the root read-only. This is a shutdown/fsck workaround, not an immutable
  rootfs design.
- The 130_026_001 partition map in the kernel command line: `ev_fs` 76,800 KiB
  on NAND, `app` (AFS) 395,648 KiB. Root is the `ev_fs` UBI volume; the AFS
  is the read-only application layer.

Static caveat: the mount table and UBI layout are from the extracted reference
image, not from `/proc/mounts` on the tester's car. The tester's car is
currently on HUTR 01 and has not been accessed by SSH; no live mount output
exists yet.

## Integrity and update controls

- The EVFS has no dm-verity/IMA/SELinux/AppArmor and no enforced module
  signature per the reference analysis (kernel 3.1.10, Wind River). The
  signed-over-the-air update path is separate; it does not verify the running
  rootfs on every boot.
- `/00_integrity/A-3.xmlf` and `/etc/fis/db/00003A.xml` form a signed FIS
  integrity database. It tracks many files, including `/bin/busybox`
  (mode 104755 in the FIS record), `/bin/su` (104755),
  `/bin/debug_mode_manager-3.9.0` (104750), `/etc/passwd` (100644) and
  `/etc/shadow` (100400).
- `FisAction` is `/usr/sbin/default_action`. The project analysis of
  `default_action` and the FIS path records that it sets DTC/signals and does
  not automatically restore files. It is a detection/telemetry mechanism,
  not an immutable-root or rollback mechanism. A modified tracked file can
  therefore persist across a reboot with a DTC (and possibly signals) as the
  visible consequence.
- FIS modes are metadata in the reference image; the extracted files in this
  workspace show ordinary 0644 modes for `/bin/busybox` and `/bin/su`. Whether
  the live unit applies the FIS setuid modes is not runtime-verified. If
  `/bin/busybox` or `/bin/su` is setuid on the live unit, local root is
  trivial and DirtyCow is not needed.

## DirtyCow (CVE-2016-5195) assessment

- DirtyCow affects Linux kernels 2.6.22 through 4.8.3. The EntryNav kernel is
  `3.1.10-WR3.0.2ax_standard`, which is in that version range. The project has
  not found evidence of a Wind River backport of the fix, but a backport
  cannot be excluded from the version string alone. A bench PoC or a binary
  check of the kernel is required before relying on it.
- DirtyCow is a local privilege escalation. It needs code execution as a
  non-root user first. The current field test has no local shell, no DLT
  3490, no SSH 22 and no root; a network scan does not trigger DirtyCow.
  Candidate local footholds already in the project are the media parser/FLIC
  route (qemu-proven, not yet hardware-proven), the PSM D-Bus root path, the
  local systemd1 path and the possible setuid BusyBox/su path. DirtyCow would
  be an escalation from such a foothold, not an entry vector by itself.
- DirtyCow's page-cache overwrite is not persistent by itself. On this unit
  `/` is a writable, persistent UBIFS, so after obtaining root one can write a
  normal persistent file (for example a new systemd unit on `/` or an
  executable helper) and sync. `/var` is persistent but `noexec`; it is still
  sufficient for a persistent configuration, such as the two-byte firewall
  debug switch read by `debug_mode_manager automatic` at the next boot.
  `/home` and `/opt` are read-only; use `/` or `/var` for persistence.
- If the root filesystem were read-only/verified with rollback, DirtyCow
  would only be tethered until reboot. That is not the case here.

## Current field-test findings (included for context)

- The friend's 0.10.0 test reached `STOPPED AT F-07 network-preparation`.
  HUTR 01 was written and verified (first readback timed out, second passed);
  no automatic restore or restore lock occurred. CarPlay was not installed;
  there is no install backup, no service test and no rollback. F-08 through
  F-21 are correctly BLOCKED/NOT TESTED; F-24 evidence completeness is FAIL.
- After the one-port cable swap the head unit did not answer on 192.0.2.2:
  ARP found no host, all 65,535 TCP ports timed out, and no TCP peer appeared.
  The adapter Ethernet link was reported at 100 Mbit/s, but the USB ID,
  the exact insertion time relative to the reset, and the full head-unit
  software profile are still missing. The leading hypotheses are a missing
  full hybrid boot with HUTR 01 and the adapter (H1) or an unsupported/
  malfunctioning USB Ethernet adapter (H2).
- The field-test report also records F-32: the UI still offers Install
  CarPlay after the failed network preparation. That is a separate UI/backend
  bug and must be fixed before the next run. The next authorized test is a
  single full ignition off/on cycle with the adapter connected, then DLT
  3490/SSH 22; no second Start, no Install CarPlay, no recoding.
- The rootfs/DirtyCow analysis above is independent of this network blocker.
  The current test has not reached root or SSH, so no live persistence test
  is possible yet.

## Recommended next checks

1. On a bench or the tester's car after obtaining a shell, run
   `mount`, `findmnt -o TARGET,SOURCE,FSTYPE,OPTIONS`, `cat /proc/cmdline`,
   `ls -l /bin/busybox /bin/su` and `ls -ld /var /home /opt /tmp`.
   Confirm root is `rw` and whether busybox/su are setuid.
2. Read the FIS action and a DTC after a harmless modified file; verify that
   no restore occurs and record the DTC. Do not modify tracked files on a
   daily car without a backup/bench plan.
3. Verify the kernel's DirtyCow status with a bench PoC or a binary/source
   check; test it only after a local foothold exists. Do not confuse DirtyCow
   with the current network/access blocker.
4. If persistence is tested later, use the least damaging write path:
   `/var` configuration first (for example the debug switch, if the project
   lead approves the resulting debug mode), not a rootfs library overwrite.
   Keep a backup and a restore path.

## References

- Current field test: [FELDTEST-0.10.0-2026-12-27.md](FELDTEST-0.10.0-2026-12-27.md)
- Continuation prompt: [CONTINUE-FIELD-TEST-0.10.0-COMBINED-EN.md](../docs/CONTINUE-FIELD-TEST-0.10.0-COMBINED-EN.md)
- FIS analysis: [sicherheitsbefunde-2026-12-24.md](../docs/sicherheitsbefunde-2026-12-24.md)
- Root access/KISU analysis: [entrynav-ssh-unlock.md](../references/entrynav-ccap-2026-12-27/entrynav-ccap/entrynav-ssh-unlock.md) and [root-ssh-exploit-2026-12-23.md](../docs/root-ssh-exploit-2026-12-23.md)
- Kernel command line source: `extract/kernel_130_026_001.img`
- Mount units: `extract/evfs_root/1608752697/ev_fs/lib/systemd/system/{var.mount,home.mount,aufs-mounting.service}`
- FIS database: `extract/evfs_root/1608752697/ev_fs/etc/fis/db/00003A.xml`
