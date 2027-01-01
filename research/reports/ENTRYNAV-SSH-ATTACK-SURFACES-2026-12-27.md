# EntryNav 1 - SSH attack surfaces and how to use them (2026-12-27)

> **Status update 2026-12-29:** this file is the 2026-12-27 surface
> inventory and is kept for completeness. Current car-tested outcomes and the
> CarPlay delivery plan are in
> [ATTACK-PLAN-2026-12-29.md](ATTACK-PLAN-2026-12-29.md). In particular, the
> DLT LayerManager boot race and the FLIC USB trigger failed on the 26 car,
> the 08 HFS+ chain proved root helper execution but no usable root shell or
> SSH, and no verified end-to-end CarPlay installation exists yet.

This is the "everything that could work" list. It deliberately includes
unproven, speculative and high-risk routes. Only a few are proven on the
bench; none of the software routes has been demonstrated on the friend's car.

Current car: F31 EntryNav 1, F101 reports 130.008.003 (BTLD 00001ABA v130.8.1,
FLSL 0000246E v130.8.3, HWEL 000019F8 v4.2.1, CAFD 00000DED v3.15.28).
HUTR 01 is written and verified. CarPlay is not installed; no install backup,
service test or rollback exists. No SSH or DLT has been reached. The previous
installer process is gone. Most binary addresses, gadgets and CVE checks in
the project were derived from 130.026.001; 130.008.003 images are missing.
Treat every fixed address as unverified on this car.

**Update 2026-12-28:** an external field report now claims the exact
130.008.003 EVFS/AppFS image, vmlinux and hfsplus.ko, plus a
hardware-validated HFS+ CVE-2012-2319 -> ROP -> workqueue root helper (v3 and
v5 confirm the helper; v7 did not trigger; no root shell yet; the v7 white
screen is attributed to HBMost/MSR; USB removal is unconfirmed). Those image
bytes are still not in this repository. See
[ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md](ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md).

The three SSH gates are independent:

1. `sshd` must be running.
2. TCP 22 must be reachable through the firewall on `usbDLink0` or `eth0`.
3. Authentication must succeed (root password or an authorized key).

A root shell solves all three. A code-execution bug as `media` does not; it
still needs a local root path (PSM, systemd, setuid binary, kernel LPE), then
the root actions below.

## 0. Generic post-exploitation recipe: from root (or media code exec) to SSH

Once you have code execution as `media`/another service user, get root with:

```sh
/bin/dbus-send --system --print-reply --dest=com.windriver.PSM \
  /com/windriver/PSM com.windriver.PSM.CreateNewUser string:";sh /tmp/r;#"
```

Put the commands for the root stage in `/tmp/r` first. PSM runs as root and
executes `system("/bin/adduser -D %s")`; the leading `;` makes adduser fail and
then runs `sh /tmp/r` as root. This writes `/etc/passwd`, `/etc/shadow` and
`/etc/group` (FIS-tracked, but the FIS action does not restore files).

Other local root paths from a user shell: systemd1 D-Bus, setuid BusyBox/su,
`debug_mode_manager` (if in group udsdiag), PwnKit, DirtyCow, and the other
entries below.

Once you are root, enable SSH with one of these methods:

A. Direct method (immediate):

```sh
mkdir -p /home/root/.ssh
mount -o remount,rw /home
cat /path/to/your_key.pub >> /home/root/.ssh/authorized_keys
chmod 700 /home/root/.ssh; chmod 600 /home/root/.ssh/authorized_keys
/usr/sbin/sshd
iptables -I INPUT -i usbDLink0 -p tcp --dport 22 -j ACCEPT
iptables -I INPUT -i eth0 -p tcp --dport 22 -j ACCEPT
```

Then SSH to `root@192.0.2.2` with the matching private key. Use the
installer's key pair in `%USERPROFILE%\.f31-carplay-installer\ssh\` if you
want the installer to use the same key later.

B. Persistent debug switch (survives reboot):

```sh
printf '\x04\x86' > /var/opt/firewall/switch
chmod 600 /var/opt/firewall/switch
sync
```

`0x0486` is 1158 = 617*1 + 541. The debug manager accepts any 2-byte
big-endian value where `v != 541` and `v % 617 == 541`. On the next boot
`fw-debug-mode.service` runs `debug_mode_manager automatic`, starts `sshd`,
loads the ASIX modules and installs the debug firewall (22, 3490, 1038,
20000/20002, 65200 on the permitted interfaces). This is the cleanest way to
make a root compromise persistent. `/var` is mounted noexec but is writable;
the switch is configuration, not executed code.

C. Once `sshd` and TCP 22 are open, log in with the root password. For
130.026.001 the verified root password is documented in
`docs/ROOT-CREDENTIAL-2026-12-26.md`; the hash on 130.008.003 has not been
confirmed to be the same. If the password fails, use the key method above.

## 1. Highest-value routes

| # | Route | How to use it | How it gets SSH | State / precondition |
|---|---|---|---|---|
| 1 | **DLT 3490 -> LayerManagerService injection** | Get DLT 3490 open after one full ignition cycle; run the installer `access` action via `POST /api/action {"action":"access"}`. On the "restart radio" message cycle ignition once for the DLT boot race. The installer waits for LayerManager start and injects the 0x1001 overflow. | The DLT boot-race run sets a temporary root hash, starts debug mode and SSH, installs the installer public key, restores the hash and restarts LayerManager. `state.access.root=true` and `method=ssh-key`; `ssh -i <installer key> root@192.0.2.2`. | qemu-proven with 130.026.001; hardware untested. Current blocker: DLT 3490 is not open until a full boot; addresses are 130.026.001-only and may crash on 130.008.003. This is the intended primary route. |
| 2 | **Debug switch arbitrary write** | Obtain any root file-write primitive; write `0x04 0x86` to `/var/opt/firewall/switch`; reboot. | Evidence first: debug mode starts `sshd` and opens TCP 22 (and DLT 3490) on the next boot. Then log in with root password or use the now-open DLT 3490 for route 1. | Needs arbitrary file write. If the write is as root but the root password is unknown, the open DLT 3490 can be used for route 1. |
| 3 | **FLIC OOB -> GOT overwrite -> code exec** | Put a crafted FLIC file (e.g. `p.mp4`) on a FAT32 USB stick, open iDrive media browser and play it. The bug is in GStreamer 0.10.31 `flxdec` (CVE-2016-9634/9635/9636/9807): OOB write into the GOT; `memcpy@got -> system` executes the command in the delta buffer. | If the USB media path (`vmostAuxInUSB`, User=media) runs it, run the PSM LPE from the command to become root. If the CD/DVD path (`vmostMMP`, User=root) runs it, it is root directly. Then use the post-root recipe. | qemu-proven, no hardware. Needs hex layout/ASLR calibration; all addresses are 130.026.001; 130.008.003 binaries missing. File must be played by the tester. |
| 4 | **PSM D-Bus CreateNewUser command injection** | From any local shell as `media`, `udsdiag`, `nav`, `navi`, `hmi`, `hbcom`, `hifituner`, `msr`, `pia`, `coding`, `speech`, `lifecycl` or `shredder`, run the `dbus-send` command from section 0. | PSM runs as root and executes `system("/bin/adduser -D <userName>")`; the D-Bus string can contain `; command`. Root in one step. Then post-root recipe. | Static, no runtime test. Needs a local shell as an allowed user. The policy and user names are from 130.026.001. |
| 5 | **systemd1 D-Bus StartUnit / transient unit** | From a shell as `media`, `msr`, `lifecycl` or `udsdiag`, call systemd1 Manager.StartUnit (or StartTransientUnit with ExecStart if available) on `/org/freedesktop/systemd1`. | systemd 44 is built without polkit; allowed users can start root-owned units. Start a unit that runs a command, or use it to start sshd/root services and then open the firewall. Then SSH. | Static, unproven. Needs local shell as one of those users. Starting sshd alone does not open the field firewall; combine with the switch or another root unit. |
| 6 | **Setuid BusyBox / su** | From a local shell run `ls -ln /bin/busybox /bin/su`; if setuid, run `busybox sh` or `su`. | Direct root shell; then start sshd and add a key via the post-root recipe. FIS metadata says `/bin/busybox` and `/bin/su` are mode 104755. | FIS mode is not a runtime guarantee; extracted files show ordinary modes. Any local shell can test it. |
| 7 | **debug_mode_manager setuid root** | Need code execution as `udsdiag` (gid 2002) or root; run `debug_mode_manager start` (it is setuid root, mode 104750). | Starts sshd, ASIX modules and the debug firewall; writes the persistent debug switch. Then login/SSH with the DLT route if needed. | Setuid binary may only permit root/udsdiag. No direct vector to become `udsdiag` yet. |
| 8 | **F028 debug via UDS** | Send `31 01 F0 28 01` in session 0x60 with security level 0x15 on the OBD2/ENET gateway; status is `31 03 F0 28`. | F028 start runs debug_mode_manager start -> sshd + debug firewall; then root password or DLT route to install a key. | Blocked: the L5 private key for `27 15` is missing; seed/key is RSA-1024 and not forgeable. The DID 3003 bypass is refuted. |
| 9 | **Root hash / password reuse** | If SSH 22 is open, try the verified reference root password from `docs/ROOT-CREDENTIAL-2026-12-26.md` once for `root`; or crack the actual `/etc/shadow` hash with hashcat mode 1500 (DES) after obtaining it. | A valid root password gives an SSH login; no local code exec required. | 130.026/016 hash is known; 130.008.003 hash is not confirmed. Only useful after sshd and port 22 are open. |
| 10 | **KISU/SWUP updater + libarchive 2.8.4 symlink** | Deliver a crafted SWUP/tar to `kisuswagnt`/KISU via the iDrive/USB update path. Check the `SWUP Signature verifcation is bypassed` branch (file offset `0xF0188` in the old memo, `0xF39FC` in 130.026.001) and the `archive_read_extract` flags `0xE7` (no SECURE_SYMLINKS / SECURE_NODOTDOT) at `0x93768/0x938E0/0x93ACC` in 130.026.001. | If extraction happens before verification or the bypass branch is reachable, use symlink/`..` traversal to overwrite `/var/opt/firewall/switch` (debug switch -> SSH on boot) or `/etc/shadow`/authorized_keys. | Unproven, open lead. The bypass flag is internal-field controlled in our 130.026 review; no writer found. Needs a valid update trigger and a way to satisfy/avoid the signature check. |
| 11 | **earlystarter::Startusbrecovery** | Trigger the recovery function at `0x9DB0` (010_006_019) / `0xA0D4` (130_026); it is exported from `earlystarter` and has no direct BL caller found. Inspect the file/device path it waits for and create that USB/recovery condition. | It loads EHCI and executes `/usr/bin/sshd`; then combine with debug switch or use DLT 3490 (if started) for route 1. | Unproven; no public trigger. It may start sshd without opening the firewall; check/iptables or switch needed. |
| 12 | **Setuid PwnKit** | Get any local shell; copy/compile an ARM32 CVE-2021-4034 exploit for pkexec 0.97 and run it. | Root via setuid pkexec; then post-root recipe. | `pkexec` 0.97 setuid is in the reference AFS; live setuid state unverified. Needs local shell and ARM exploit binary. |
| 13 | **DirtyCow** | Get any local shell; compile/play the Linux 3.1.10 CVE-2016-5195 exploit. | Writes the read-only page cache / credentials to become root; then post-root recipe. | Kernel 3.1.10 is in the name range; Wind River may have backported the fix. Needs local code execution. |
| 14 | **Generic media/CVE parser bugs** | Deliver a malformed file by FAT32 USB/CD and let the indexer, cover-art loader or player parse it. See section 2 for libraries and CVEs. | Any successful code execution in `vmostAuxInUSB` is media user -> PSM -> root; in `vmostMMP` (CD path) is root. Then SSH. | All unproven on hardware; no working exploit except FLIC in qemu. |
| 15 | **Tegra RCM (CVE-2018-6242, Fusee Gelee)** | Open the unit/VCM, find USB0 pins/ID, enter RCM, use a Tegra RCM payload (`tegra30_debrick` / `fusee-launcher`), patch security mode, dump/flash or boot a modified image. | Full boot/root control; add SSH key, write the debug switch, or flash a modified rootfs. | Physical access, board pinout, risk of brick; only if the Tegra boot ROM is vulnerable. Not tested. |
| 16 | **UART / eMMC / NAND offline** | Open the unit, find ttyS0 console pads (kernel cmdline has `console=ttyS0,57600n8`), connect UART or read eMMC/NAND with a programmer; inspect/modify `/var/opt/firewall/switch`, `/home/root/.ssh/authorized_keys` or rootfs. | Root filesystem has no dm-verity/IMA/SELinux and is `rw`; write the debug switch (0x0486) or an SSH key; boot and connect. | Physical, risky, requires hardware skills and backups. |
| 17 | **vmostd / HifiTuner / HBTrace debug services** | If debug mode is active (F028 or switch), connect to TCP 1038 (vmostd, root), 20000/20002 (HifiTuner), 65200 (HBTrace); no auth was found. Fuzz/inspect the protocol and look for command injection or memory corruption. | Code execution in vmostd is root; in the other services inspect or escalate via PSM. Then SSH. | First need F028 bypass or debug switch; the services themselves are untested. |
| 18 | **ceconn / HBEngineeringServer / HBBrowser / mm_tracker** | Fuzz the root service `ceconn` (iAP/USB/phone input), engineering services, browser, and media scanners with crafted USB/phone/network input. | `ceconn` is root + CAP_SYS_ADMIN; a bug gives root directly. Others may give media/browser shell -> PSM. | Unknown attack surface, no failure found yet. |
| 19 | **Physical eMMC/SD/ISP or board swap** | Read the eMMC (mmcblk0) and NAND; write `/var/opt/firewall/switch` = 0x0486 or add an SSH key; or use a second bench HU. | Debug mode starts SSH on boot; key login; no software exploit required. | Physical access, need backup/recovery, high risk. |
| 20 | **Other kernel/LPE candidates** | Enumerate setuid binaries, loaded kernel modules, `/dev/mem`, `/proc/sys/kernel/randomize_va_space`, world-writable files, D-Bus policies, systemd units from a local shell. Test known Linux 3.1/glibc 2.15 LPEs (DirtyCow, other local kernel bugs), and old setuid helpers. | Any root LPE -> post-root recipe. | Requires a local shell. No complete list; test what exists on 130.008.003. |

## 2. Long list of media and parser CVEs / candidates

Reachability is not proven for most of these. The general pattern is:
put a crafted file on a FAT32 USB stick (or audio CD), select it in the iDrive
media browser, and let `vmostAuxInUSB` (User=media) or `vmostMMP` (User=root,
CD path) parse it. A crash is a DoS; code execution in `vmostAuxInUSB` goes
through PSM/systemd to root; execution in `vmostMMP` is root directly.

| Component | CVEs / bugs in our images | How to trigger | Path to SSH if exploitable |
|---|---|---|---|
| GStreamer 0.10.31 FLIC (`libgstflxdec.so`) | CVE-2016-9634, 9635, 9636, 9807; OOB write in `flx_decode_delta_fli` | Crafted FLIC content named `p.mp4`; play; use `exploit/flic_poc.py` or `exploit/flic_stock/build_usb_payload.py`; calibrate address/ASLR | Code exec in media -> PSM root; code exec in mm_MMP -> root. Then key/sshd/switch. **Only route with a qemu-proven RCE chain.** |
| GStreamer 0.10.31 qtdemux (`libgstisomp4.so`) | CVE-2024-47537 pattern: integer overflow in `trun` sample count; heap OOB write | Play `poc_frag_QUE_CRASHEO_LA_HU.mp4` or build a fragmented MP4 with `trun` sample_count 0xFFFFFFF8 | OOB write can crash; if a heap layout/GOT chain is built -> root/media; then post-root. No working exploit. |
| GStreamer 0.10.31 matroska (`libgstmatroska.so`) | CVE-2022-1922 (GStreamer-SA-2022-0002) | Crafted MKV/WebM file via USB media | Same media/code-exec path; no PoC. |
| TagLib 1.9.1 (`libtag.so.1.14.0`) | CVE-2018-11439 (Ogg FLAC scanner), same missing check as 1.11.1 | Ogg/FLAC file with malformed metadata; indexer/scanner | Heap OOB; code exec unclear; if media -> PSM. |
| TagLib / tracker / localsearch | CVE-2026-1764/1766/1767 (Tracker 3.x) are not in the production AFS; CVE-2017-12678 is not in 1.9.1 | Not reachable in 130_026 production image per analysis | Not useful unless UPD07041/tracker is installed. |
| Expat 2.0.1 (`libexpat.so.1.5.2`) | CVE-2009-3720, 2015-1283, 2016-0718, 2016-4472, 2019-15903, 2022-40674 | A crafted XAR/XML in the KISU update path (`kisuswagnt` root, uses libarchive/XAR) or another Expat consumer | If triggered in root updater -> root; otherwise media -> PSM. Need reachable XML file. |
| libxml2 2.7.7 | CVE-2011-3919, 2012-5134, 2015-8317, 2016-1834, 2016-1838, 2016-1839 | Crafted XSPF playlist, Bluetooth/UPnP XML (CXMLParser) or other consumer | Trigger via media/Bluetooth; code exec may be user-level. |
| libpng 1.2.50 | CVE-2015-8126 | Crafted PNG as cover art/metadata, HMI image or browser content | Decoder bug; HMI process may be root or hmi user; then local root path. |
| DevIL 1.7.8 with libpng 1.4.3/JPEG | Various old image-decoder bugs | Cover art passed to `ilLoadImage`/`ilLoadL` in `HmiMain3D` | If cover-art path reaches DevIL, potential code exec in HMI process; reachability unverified. |
| OpenSSL 1.0.1c | CVE-2014-0160 Heartbleed, CVE-2014-0224 CCS injection | TLS client/server use (syslog-ng, fisd, curl, WebKit) | Memory disclosure/MitM, not direct root; could leak keys or data. No exposed TLS service identified. |
| zlib 1.2.3 | CVE-2016-9840..9843 mention zlib 1.2.8; applicability to 1.2.3 unclear | gzip/PNG/GStreamer inputs | Parser bug if applicable; likely media. |
| libexif 0.6.15/16 | CVE-2016-6328, 2018-20030, 2020-13112 | No ELF links libexif as DT_NEEDED in the image | Currently not reachable; low value. |
| libarchive 2.8.4 (`kisuswagnt`) | CVE-2016-1541/4300/4302/8687 not applicable (missing readers); symlink flags 0xE7 lack SECURE_SYMLINKS/NODOTDOT | Crafted SWUP/tar through the update agent; see KISU route | If extraction is before verification or signature bypass applies, symlink traversal -> write switch or shadow -> root/SSH. |
| GStreamer / libid3tag / totem-pl-parser / other parsers | Generic fuzzing; many 2011-era libraries | Malformed media files and playlists through USB | Any code exec -> local root path; no specific PoC yet. |

## 3. Long list of services, D-Bus and local privilege candidates

| Surface | How to use / reach it | Why it could lead to SSH | Status |
|---|---|---|---|
| psmd `CreateNewUser`/`DeleteUser` (D-Bus) | Local shell as allowed user; `dbus-send` command in section 0 | Root command injection; root -> sshd/key/switch | Static, no hardware test. |
| systemd1 Manager D-Bus | Local shell as media/msr/lifecycl/udsdiag; StartUnit/StartTransientUnit | Root-owned unit execution; can start sshd or a command | Static, no hardware test. |
| `/var/opt/firewall/switch` | Any root file write; 0x0486 + reboot | Boot-time debug mode starts sshd and opens TCP 22 | Mechanism understood; needs write primitive. |
| `/bin/busybox`, `/bin/su` | Local shell; `busybox sh`/`su` if setuid | Direct root | FIS mode only; live test needed. |
| `debug_mode_manager` | Local shell as `udsdiag` or root; `debug_mode_manager start` | Starts sshd, ASIX, debug firewall | Setuid root, gid 2002; no direct vector to udsdiag yet. |
| `SetMMFactoryCoding` | Local shell as root/udsdiag; copy MMFactory coding | Changes coding; not an SSH path by itself; DID 3003/F028 route refuted | Low priority; useful only if a coding combination enables another path. |
| `msr` (setuid uid 2023) | Local shell; inspect capabilities/inputs | Not root; possibly reaches root units via OnFailure | Weak; not a primary route. |
| `/dev/mem` group `kmem` | Local shell as `browser` if group membership applies | Kernel memory access could patch credentials | Unverified permissions/usefulness. |
| `pkexec` 0.97 | Local shell; CVE-2021-4034 ARM exploit | Root LPE | Static fingerprint; untested. |
| Linux 3.1.10 kernel | Local shell; DirtyCow / other kernel PoCs | Root LPE | Kernel version in range; backport unknown. |
| `ceconn` (root, CAP_SYS_ADMIN) | USB/iAP/iPhone/phone input; fuzz parsers | Root code exec if input parser bug | No known bug; high-value root service. |
| `HBEngineeringServerApp` / `HBEngineeringWrapper` | Inspect running sockets/D-Bus; engineering mode trigger | Engineering interfaces may expose root functions | Unknown; test for services/files. |
| `HBBrowser` / WebKit / libcurl | Load attacker-controlled URL/content (phone/Bluetooth/network) | Old WebKit + OpenSSL/libpng bugs -> code exec in browser user | Browser reachability from attacker not demonstrated. |
| `mm_tracker` / `mm_MMP` / `mm_MSC` | Crafted media metadata/files | Media parser bugs; mm_MMP root on CD path | Same as media parser rows. |
| `vmostd` TCP 1038 | After debug mode; no auth; custom IPC | Root service; protocol bug may give root | Needs debug mode or switch; unproven. |
| HifiTuner 20000/20002 | After debug mode; no auth; lab server | Command injection/parser bug -> hifituner; PSM to root | Needs debug mode; unproven. |
| HBTraceServer 65200 | After debug mode; no auth | hbcom; possible file/log injection | Needs debug mode; unproven. |
| `dlt-daemon` 2.9.0 | Open 3490; DLT injection into LayerManager (route 1) or control/log injection | DLT boot-race -> root; direct daemon CVEs are not remote over TCP (see below) | Main mechanism. |
| `dlt-daemon` CVEs | CVE-2020-36244 (prior 2.18.6), 2020-29394, 2021-29507, 2022-31291, 2022-39836/39837 | If a file/config parser is reachable, maybe code exec as logging; most need files or newer code | Our 2.9.0 review says TCP does not reach the ringbuffer overflow; file parsers need local file/config. |
| `fisd` / FIS | Crafted signed FIS DB? Root service; hashes tracked files | Signature verification logic maybe; not a known bug | No known route. FIS only DTC-detects file changes; it does not restore. |
| `dlt-system` UDP 47111 | If enabled; syslog input | Logging parser; no known bug; default disabled | Low. |
| OBD2/ENET UDS / HSFZ | Fuzz 31/27/2E requests; gateway 6801; read F101/F028 | F028/security bypass now blocked; parser bug in gateway/HU could be new | No known remote code exec; speculative. |
| Direct UDS coding | Session 0x41/security 0x01; write DIDs 3000..37FE, 37FE; HUTR | Can set HUTR=01 (done); no known debug/SSH byte | No SSH path; DID 3003/F028 route refuted. |
| SSH 5.2p1 | Port 22 only after sshd/firewall | No pre-auth RCE; user enumeration/DoS only; known root hash | Not a way in; only login after gate 1/2. |
| Bluetooth / UPnP / media indexer | Pair phone / serve files / playlists | Old parser stacks (CXMLParser/libxml2, TagLib, GStreamer) | Hypotheses; test if hardware present. |
| `kisuswagnt` SWUP signature branch | USB software update; internal field `SWUP Signature verifcation is bypassed` | If bypass or extraction-before-verify, root file write -> switch/shadow/ssh | Open lead; no working PoC. |
| `earlystarter::Startusbrecovery` | Unknown trigger; exported function | Starts sshd/EHCI; then debug firewall or DLT route | No trigger found; unproven. |

## 4. Network and diagnostic paths (current car)

| Path | How to use | SSH result |
|---|---|---|
| Full ignition cycle (HUTR 01 + adapter) | One ignition off/on, then ARP + TCP 3490/22 on 192.0.2.2 | If 3490 opens, route 1. If no port, no network service; move to USB/physical paths. This was not yet done on the friend's car. |
| DLT 3490 | If open, access action; no auth | Main root/SSH route. |
| SSH 22 | Only if sshd is running and firewall allows | Then try known root password/key; otherwise use DLT/PSM to add a key. |
| ENET TCP 6801 / UDP 6811 | F101/F028 read, UDS reset/coding; no Linux shell | Not SSH. F028 Start blocked by level 0x15; only status/stop bypass. |
| Direct UDS ECU reset `11 01` | Resets head unit; used after coding | Not a shell; can be part of boot timing. |
| HUTR/network setup | udev requires DUB-E100 2001:3c05 or AX88772B 0b95:772b | If adapter ID is wrong, no usbDLink0/192.0.2.2; verify USB ID. |
| Wi-Fi / internet | No working Wi-Fi path known | Not useful until a network service exists. |

## 5. Hardware and offline paths

| Path | How to use | SSH result |
|---|---|---|
| Tegra RCM CVE-2018-6242 | Open VCM, USB0/RCM, Tegra payload; dump/flash/unlock | Full control; can add key or write debug switch. Risk of brick. |
| UART console | ttyS0 at 57600, board pads; boot log; U-Boot/init shell if accessible | Shell or root if U-Boot allows; can modify rootfs/switch. Not publicly confirmed external. |
| eMMC/NAND/SPI dump | Read/modify `/var/opt/firewall/switch` (0x0486) or rootfs `/home/root/.ssh/authorized_keys`; no dm-verity/IMA/SELinux | SSH on boot; easiest if you have chip access. |
| Bench unit | Second HU for experiments; same flash, safer | Develop FLIC/update/PSM exploit, then deploy to car. |
| USB gadget / malicious descriptors | Use USB device to fuzz host kernel 3.1.10 / media scanner | Possible kernel or parser bug; no known exploit. |
| Battery/charger/ignition manipulation | Brownout/glitch/reset during service boot | Possibly corrupt state or bypass checks; high risk, no known route. |

## 6. Dead ends (do not spend time on these first)

- OpenSSH 5.2p1: no pre-auth RCE; only user enumeration (CVE-2018-15473) and DoS
  CVEs (2016-6515, 2016-8858, 2010-5107). Root password is not known for 130.008
  yet; no bypass.
- DLT 3490 file/config CVEs (CVE-2020-29394, 2021-29507, 2022-31291,
  2022-39836/39837) do not give remote code execution through the TCP protocol;
  they need config/file access. CVE-2020-36244 is not reachable via TCP 3490 on
  the 2.9.0 ringbuffer path.
- "0pen0wn" for OpenSSH is a trojan, not an exploit.
- BOLO / bavarian-ssh-client: no EntryNav 1 evidence; the client is NBT-EVO
  (`hu-omap`), not this HU. No credentials.
- `remote-login.target` is missing from both reference images; plugging the
  adapter alone does not start sshd.
- HUTR=1 only enables hybrid field mode/DLT 3490; it does not open SSH.
  `debug_mode_manager get_coding_flags` HUTR bit is not the SSH switch.
- WPL -> libxml2 is wrong (totem-pl-parser SMIL, not libxml2).
- libarchive CVE-2016-1541/4300/4302/8687 do not apply to 2.8.4.
- libexif is not linked by any extracted ELF; current media path is not known.
- tracker 3.x CVEs (CVE-2026-1764/1766/1767) are not in production AFS; tracker
  is only in UPD07041/010_006_019.
- DID 3003/F028 bypass is a table-alignment error (A048, not F028); the true
  F028 Start gate is session 0x60 + level 0x15.
- The old `Setusbrecovery` (Startusbrecovery) and KISU bypass are unproven;
  still worth keeping on the bench list, but do not claim they work.

## 7. Order I would try now

1. One full ignition cycle with the adapter attached; check DLT 3490/SSH 22.
   If DLT 3490 opens, run the installer `access` action (route 1). That is the
   only route with a qemu-proven root chain and the existing workflow.
2. If DLT 3490 does not open, there is no network to exploit. Verify adapter
   VID:PID, then use USB media paths:
   - FLIC OOB (route 3) as first choice, because code execution is proven in
     qemu; then PSM root -> key/sshd/switch.
   - MP4 qtdemux and other media parsers as secondary fuzzing candidates.
   - Test BusyBox/su/PwnKit/DirtyCow only after a local shell exists.
3. In parallel, audit the update agent KISU/SWUP and the `earlystarter`
   Startusbrecovery trigger, since either could write the debug switch without
   a media RCE. Write-up of switch target: `0x0486` at
   `/var/opt/firewall/switch`, then reboot.
4. If all software routes fail, RCM/UART/eMMC/NAND on a bench unit.
5. After any root or code exec, use the post-exploitation recipe above; the
   easiest permanent SSH is the debug switch + reboot, then key or root
   password.

Remember the target is 130.008.003, not the 130.026.001 reference. Addresses,
gadgets and function offsets must be re-derived from 130.008.003 images or
calibrated live. Every network/exploit attempt is one-shot until proven
otherwise; the car is currently parked and cannot be reached at 192.0.2.2.
