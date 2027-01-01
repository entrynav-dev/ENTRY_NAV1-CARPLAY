# HFS+ USB path: offline feasibility assessment (130.026.001)

**Date:** 2026-12-30  
**Status:** offline static analysis only. No crafted HFS+ image, exploit payload,
functional trigger or vehicle test has been performed. The extracted firmware
and configuration files stay in ignored private storage and are not committed.

## Bottom line

The exact `130.026.001` firmware is vulnerable to **CVE-2012-2319**. Its
`hfsplus.ko` has no upper-bound checks before the three catalog-record copies
changed by the upstream fix, and the kernel was built without stack protector
or KASLR. The stock media connector also recognises HFS+ and mounts it
read-only, while the stock media software contains mount-watching and
recursive-indexing machinery that should enumerate the mounted tree.

That is a materially stronger position than "the kernel version looks old":
the vulnerable code, its lack of hardening and a plausible pre-root USB route
are all present in this branch. It is **not yet an exploit**. No public
EntryNav-specific HFS+ exploit was found, no PoC was built here, and the
cleanup path in `hfsplus_readdir()` creates a real obstacle between a stack
overflow and controlled execution. A malformed image is presently a
crash/denial-of-service test, not a root path.

## Extracted 130.026.001 kernel and module

All inputs came from the F30 EntryNav1 PSdZData v4.63.11 subset matching the
owner's unit.

| Item | Result |
|---|---|
| APPKERN SWFL | `swe/swfl/swfl_0000246d.bin.130_026_001`, SHA-256 `5e6a9d5265728aec00740b0ef51d6fb8612ebd6b61551869988d05d599ed14a2` |
| Boot-image header | `ANDROID!`, kernel address `0x8000`, page size `2048`, kernel size `0x42a4ee` (4,367,598 bytes), no ramdisk or second stage |
| Kernel payload | **ZV/LZF-compressed Linux Image**, 2,825 compressed and 13 stored chunks; 5,807,812 bytes after decompression |
| Decoded kernel SHA-256 | `299c42040af4eb4c1990c2cdaf7f82c52809e57286cb522f9e54c4b22073fba1` |
| Kernel identification | `Linux version 3.1.10-WR3.0.2ax_standard ... (gcc version 4.5.3 ...) #1 SMP PREEMPT Thu Feb 7 11:01:05 EET 2019` |
| Embedded config | 76,343 bytes, SHA-256 `1d31e32440f8bab7c592cd64a48d85e7605a07370512f13eadf20d442cf59de1` |
| AppFS | `swe/swfl/swfl_00002466.bin.130_026_001`, decompressed to a 169,738,240-byte UBI image |
| HFS+ driver | `system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/fs/hfsplus/hfsplus.ko`, SHA-256 `f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71` |
| Driver build | ELF32 ARM EABI5, not stripped, BuildID `c67bbc5ae500e8c1b9779267293a8453918438c7`, vermagic `3.1.10-WR3.0.2ax_standard SMP preempt mod_unload ARMv7` |

The `ZV` payload is a sequence of LZF chunks, not a standard gzip/LZO/LZMA
kernel stream. Each chunk starts with `5a 56`; type `1` carries big-endian
compressed and uncompressed lengths in a seven-byte header, while type `0`
carries a big-endian length in a five-byte header and raw data. Decoding the
whole chain gives exactly 5,807,812 bytes, whose CRC32 is `e78c2bb0`, matching
the four-byte trailer `b0 2b 8c e7`. This independently confirms the public
EntryNav1 static-analysis result that reported the same ZV format and output
size. The extracted kernel was then assigned symbols from its embedded
kallsyms table; its text starts at virtual address `0x80008000`.

## The vulnerable code is present

The upstream fix for CVE-2012-2319 is commit
[`6f24f892871acc47b40dd594c63606a17c714f77`](https://github.com/torvalds/linux/commit/6f24f892871acc47b40dd594c63606a17c714f77).
It adds checks rejecting `entrylength > sizeof(entry) || entrylength < 0` before
the catalog-record copy in `hfsplus_readdir()` (two sites) and
`hfsplus_rename_cat()`. NVD describes the bug as multiple HFS+ buffer overflows
allowing privilege escalation from a crafted filesystem (CVSSv2 7.2).

Linux 3.1.10 predates the fix. The exact delivered module likewise has no
corresponding upper-bound test at any of the three sites:

| Copy site | Module `.text` offset | Check before `hfsplus_bnode_read()` | Relevance |
|---|---:|---|---|
| `hfsplus_readdir()` directory-entry loop | `0x4bf8` | None; the minimum-size tests for folder/file entries occur afterwards | Reachable by ordinary read-only directory enumeration |
| `hfsplus_readdir()` parent-thread case | `0x4d3c` | None; type and minimum thread-size tests occur afterwards | Also reachable during read-only enumeration |
| `hfsplus_rename_cat()` | `0x4840` | None | Needs a writable, rename-capable mount; not the stock USB path |

The destination in `hfsplus_readdir()` is a local 248-byte
`hfsplus_cat_entry` union. The 248-byte size is the packed
`hfsplus_cat_file` member, and the compiler's post-copy file check rejects
lengths below 248 (`cmp r3, #247`). The length itself comes from the catalog
B-tree record's 16-bit on-disk offset/length fields, not from the USB file
contents' declared size; `hfs_find_data.entrylength` is populated from the
record length minus the key length.

That length is passed straight to `hfsplus_bnode_read()`. The helper at module
offset `0x6134` copies the full requested count in page-sized pieces, with no
cap at the caller's object size. The supplied upstream 3.1.10 driver and the
delivered module therefore both permit a catalog record much larger than 248
bytes to be copied past the end of the union.

The module has no `__stack_chk_fail` or stack-guard reference and no canary
check in these functions. The exact kernel configuration confirms this is
kernel-wide, not just a module flag:

- `# CONFIG_CC_STACKPROTECTOR is not set`
- no KASLR/relocatable-kernel option; the image is fixed at `0x80008000`
- `CONFIG_ARM_UNWIND=y`, `CONFIG_THUMB2_KERNEL` unset, `CONFIG_SMP=y`,
  `CONFIG_PREEMPT=y`
- `CONFIG_KALLSYMS=y` (not `KALLSYMS_ALL`)
- `# CONFIG_SECURITY is not set`, `# CONFIG_SECCOMP is not set`
- `CONFIG_HFSPLUS_FS=m`, alongside `CONFIG_HFS_FS=m`, `CONFIG_FAT_FS=m` and
  `CONFIG_VFAT_FS=m`
- `CONFIG_MODULES=y`, `CONFIG_MODULE_UNLOAD=y`; this 3.1 tree has no module
  signature enforcement

## What an exploit would have to do

A crafted HFS+ image would contain a catalog B-tree record whose recorded
length is greater than 248 bytes. When a process enumerates the directory, the
VFS calls `hfsplus_readdir()`. At one of the two read-only copies above, the
kernel copies that record from the filesystem into the 248-byte stack object.
The record contents become a linear write beyond the object.

The buffer begins at stack offset `+0x28` in this build. The saved
`r4`–`r11`/`lr` block begins at `+0x35c`; the saved return address is reached
after **852 bytes** of copy from the start of the buffer. With no stack canary,
nothing in the function checks that those saved values were overwritten. This
is the classic shape of a kernel stack-overflow privilege-escalation primitive;
the historical CVE is rated as a privilege-escalation bug, not merely a panic.

There is an important constraint, and it is why "vulnerable" is not yet
"exploitable" here. Before the saved return address, the overflow crosses the
live `hfs_find_data` object at `+0x330`. Every normal readdir exit calls
`hfs_find_exit(&fd)`, which uses the overwritten `bnode`, `search_key` and
`tree` fields. A careless large overwrite therefore corrupts the cleanup path
and is likely to panic before the corrupted return address is usable. A real
exploit must either keep those fields coherent long enough to survive cleanup,
or find another useful corruption target in the overwritten range. No such
construction is present in this project, and no public one for this driver was
found.

The fixed text base, absence of a canary and embedded symbols make a later ROP
effort technically plausible. They do not remove the cleanup and stack-layout
work, the need for a reliable delivery from a filesystem image, or the need to
turn kernel code execution into the project's root/SSH outcome. This should be
treated as a kernel-exploit-development project, not as a ready USB payload.
The most likely result of a first malformed test is a kernel oops, panic, hang
or watchdog reset.

The later HFS+ `sync_work` use-after-free fixed in 2018 is **not** this bug and
is not assumed applicable: the 3.1.10 HFS+ source does not contain that code.
Other later HFS+ CVEs were not assessed here.

## Why USB reachability is credible

### Kernel module loading

`CONFIG_HFSPLUS_FS=m` means HFS+ is not built into the kernel image. The stock
AppFS supplies `hfsplus.ko`, the module dependency indexes, and a rootfs
module path wired through `/lib/modules` to the AppFS tree. The rootfs has
`/sbin/modprobe`.

On this 3.1 kernel, `get_fs_type()` calls `request_module()` with the plain
filesystem name (`hfsplus`), not `fs-hfsplus`. Consequently a mount-type
request can autoload the module named exactly `hfsplus`; the absence of a
separate filesystem alias is not a blocker.

### Stock USB mount path

The stock media connector (`ceconn`) explicitly supports HFS+:

- its filesystem recogniser matches `hfsplus` and the mount path handles
  `hfs/hfsplus`;
- both `ceconn/etc/platform.conf` and `ceconn/etc/custom.conf` set
  `MOUNT_READONLY=YES`;
- the read-only branch calls `mount()` with flags `0x40b`:
  `MS_RDONLY | MS_NOSUID | MS_NOEXEC | MS_NOATIME`;
- the mass-storage worker creates the mount point under `/media/` and mounts
  the USB partition there.

This means the **read-only** path is the stock one. `hfsplus_readdir()` is
still exercised by reads; `hfsplus_rename_cat()` is not reachable through the
stock mass-storage mount. The latter could become relevant only if the
read-only configuration were changed or another privileged path mounted the
image read-write.

### Directory enumeration

Mounting alone does not call `readdir()`. The stock media software supplies a
credible scanner, however:

- `vmostMMP` contains `CSystemMonitor::watchMountPoints`, `CDROMScanner`'s
  `recursiveScan`, inotify support and “Mount point created” processing;
- `bullet` contains per-mount-point indexing and the
  `CeconnInterface::scanConnectedDevices` path, with completion events tied to
  a mounted partition;
- the EVFS ships `bullet.service`, `mm_MMP.service` and the USB auxiliary-input
  units.

The normal insertion flow is therefore **udev → ceconn mount → media/indexing
notification → directory traversal**. That is a static-code inference, not a
live observation. The exact point at which the stock indexer ceases to scan an
unsupported or damaged filesystem has not been measured. Even without the
automatic indexer, user selection of the USB media source would perform
read-only directory enumeration. No audio/video decoding is required to reach
`hfsplus_readdir()`.

This makes the HFS+ route unusually attractive in principle: it needs no
F028, no L3 key, no ENET and no EVFS flash, and a read-only mount does not
overwrite `/coding`, the SVK or CheckMemory state. If a reliable root primitive
were completed, the existing goal would be to reach the same runtime switch or
debug mechanism without touching EVFS.

## What the earlier white-screen observation does and does not show

A malformed HFS+ test previously produced a white screen. That symptom is
consistent with a kernel fault or hang, but it is not specific to this bug:
display/service watchdog faults, unrelated media failures and power issues can
look the same. No kernel log, UART trace, stack dump or reproducible benign
HFS+ control was retained. It therefore cannot be counted as a successful
CVE-2012-2319 trigger or as evidence of privilege escalation. It also does not
prove that this vulnerability caused the fault.

A useful test needs a benign HFS+ control, a repeatable malformed-trigger run,
and kernel output showing the HFS+ call path. Until then, "HFS+ caused the
white screen" remains an unverified inference.

## Safe next steps

1. **Verify the benign chain on a spare, not the daily car.** Insert a clean
   HFS+ USB volume, confirm module load, read-only mount under `/media/`, and
   that the stock media scanner enumerates it. Capture UART/kernel logs and the
   process/call context. This tests reachability without attempting corruption.
2. **Use a disposable bench/emulated ARM32 kernel for crash development.**
   Confirm the exact three unchecked copies and the 248-byte target with a
   minimal malformed record in a controlled environment. The EntryNav image is
   fixed for Tegra and does not itself give a convenient QEMU target; an
   emulated test kernel should be treated as a model, with conclusions checked
   against the exact module.
3. **Design, do not hand-wave, the cleanup constraint.** Establish whether a
   record can overwrite a return path while leaving `hfs_find_exit()` viable,
   or identify a more suitable field/object. Do not assume "no canary" means a
   straightforward return-address overwrite.
4. **Only after a deterministic benign trigger and a proven crash/restore path**
   consider a controlled exploit test on a spare with a full storage dump,
   UART recovery and usable stock recovery. Keep the daily driver out of the
   loop.
5. **Do not use an untrusted HFS+ stick on the car while this is unresolved.**
   That is the practical exposure until a trigger is disproved, independently
   of whether a weaponized exploit exists.

For the project's primary objective, HFS+ remains a high-value **known-CVE**
lead and the strongest no-flash, pre-root candidate. The EVFS route remains the
only route with reported hardware success. HFS+ is not currently a substitute
for an EVFS bench test.

### Observability constraint: why this track is parked

Physical UART access to the head unit is not available to this project without
opening the unit. TRACE=1 is not a replacement for it:

- TRACE=1 selects the hybrid firewall profile and exposes userspace DLT and
  diagnostic ports on the head unit's network interfaces. The OBD/ENET route
  reaches the vehicle gateway over HSFZ, not the head unit's DLT service.
- DLT is an application logging channel. It does not carry the kernel console
  or a kernel stack trace.
- The exact kernel has `# CONFIG_NETCONSOLE is not set`,
  `# CONFIG_PSTORE is not set`, `# CONFIG_RAMOOPS is not set`,
  `# CONFIG_KEXEC is not set` and `# CONFIG_CRASH_DUMP is not set`. The only
  kernel console is the serial one on `ttyS0`; a panic therefore leaves no
  persistent trace that can be retrieved through DLT or OBD diagnostics.
- `ceconn` has application DLT logging enabled but debug logging disabled, so
  even userspace mount-success messages may not be emitted.

A clean HFS+ volume can still be used to check whether the UI recognises and
enumerates it, but that is not a test of CVE-2012-2319. A malformed volume
without UART would produce at best an unexplained freeze or reboot, not
evidence that the intended call path or overwrite occurred.

The HFS+ track is therefore **parked at static analysis**. Progress requires
either a UART-equipped spare/bench unit with a recovery path or an emulated
ARM32 test kernel built from the same HFS+ source for crash and exploit-design
work. A clean-volume compatibility check on the daily car would not meet that
bar and should not be counted as H-04.

## References

- Upstream fix: [Linux commit 6f24f892871acc47b40dd594c63606a17c714f77](https://github.com/torvalds/linux/commit/6f24f892871acc47b40dd594c63606a17c714f77).
- CVE record: [CVE-2012-2319](https://nvd.nist.gov/vuln/detail/CVE-2012-2319).
- Linux 3.1.10 HFS+ source and configuration data extracted from the provided
  PSdZData.
- Public EntryNav1 teardown and kernel-container cross-check:
  [XanderSDK33 entrynav reverse engineering](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering);
  the public capability audit independently reported the ZV-compressed kernel
  and 5,807,812-byte expansion.
