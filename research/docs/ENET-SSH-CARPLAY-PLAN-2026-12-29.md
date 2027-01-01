# ENET SSH patch and CarPlay bring-up plan (F31, 130.026.001)

Date: 2026-12-30 (updated)
Target: the user's own 26 car, F31, HU_ENTRYNAV, EVFS 130.026.001,
`debug_mode_manager-3.9.0`. Not for the 130.008.003 field car.

There are two different 130.026.001 units in this record:

- **Reference unit (2026-12-29):** a bench car, not the user's 26 car. It
  was bootstrapped with the patched EVFS, then converted to the stable
  state: stock binary + `/var/opt/firewall/switch = 04 86`. It is the
  source of the method and hashes.
- **User's 26 car:** a separate 130.026.001 car. EVFS/root are untouched,
  but HUTR/TRACE 01 is set since 2026-12-28; DLT 3490 is open on eth0
  203.0.113.10 and SSH 22 is closed. It has not been EVFS-bootstrapped;
  the bootstrap must be run on it before CarPlay.

The 130.008.003 field car is separate. No 26 image, address or installer
may be used on the 08 car, and no 08 address or image on the 26 car.

## 0. What is already known

Reference unit, 2026-12-29 (pasted chat; screenshots; evidence zip):

- `debug_mode_manager-3.9.0` in the EVFS was patched and the EVFS SWFL was
  rebuilt and flashed over the captured UDS sequence.
- After the reboot, `SSH-2.0-OpenSSH_5.2` answered on `eth0`, root login
  worked (`uid=0(root)`), and SSH returned after a second reboot.
- The check-memory routine returned `71 01 02 02 01` because the stock SWE
  descriptor was preserved. That did not prevent boot.
- The HU had `203.0.113.163` on the ENET segment at that observation; the
  address can change per boot and is read with UDS `22 172A`.

Local verification against the stock EVFS binary:

- File: `extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0`
- SHA-256: `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`
- `check_debug_mode()` starts at VA `0xAC20`, file offset `0x2C20`.
- Expected patched SHA-256:
  `0ed3d47b0b122ec6f271d3d07132130d5f6bb914bc630bcd943b6fc14b33a8c0`
- The 130.016.001 binary is a different build (stock
  `b8a70cd18d61389da1b5873d3425a9d2aa85bd164055a6a472daf141a5be6f43`,
  patched `aeeed917d1a3412e5275ce17c4503c36323f0c674517a39d3167cfe7cbaae966`),
  but the same addresses.
- The 010.006.019 3.5.0 binary is a larger, unstripped build (210,524
  bytes); its `check_debug_mode` is also at VA 0xAC20 / file 0x2C20 and
  has the same entry bytes. Only a few rodata address bytes inside the
  function differ, so the same entry stub is valid. Stock
  `2d0d20b739b6c3ca407f8caa775bac323fd3e92db5d504fc15e7b27994cd798b`,
  patched `908eaad6bcb6fdef904b8aaa5dee84ddf234fa1c1b564e357e7fb12b8bb90b1a`.
  The 0xAE60 sometimes quoted for 3.5.0 is an in-function instruction,
  not the function start.

CarPlay is not installed or proven on this head unit yet. The gates in
section 4 are the first hardware bring-up of the EntryNav1 HAL.

## 0.1 Final stable state (2026-12-29 23:53)

The reference unit reverted the binary and kept only the switch. This is
the preferred end state; the 8-byte stub is the bootstrap used to get root
the first time. The user's 26 car is a different unit and still needs the
bootstrap (see docs/26-FIRST-RUN-2026-12-30.md).

Steps that were verified on the reference 130.026.001 car (not the user's 26):

1. Write `/var/opt/firewall/switch` = `04 86` (2 bytes, big-endian):
   `0x0486` is 617 * 1 + 541, a valid debug value for the stock
   `check_debug_mode()`.

   ```
   umask 077
   printf '\004\206' > /var/opt/firewall/switch
   sync
   od -An -tx1 /var/opt/firewall/switch
   ```

   The `od` output must be `04 86` before the reboot. To return the unit to
   the field profile later, write the field value `02 1D` the same way
   (`printf '\002\035'`), or delete the switch file; both make the stock
   manager take the field/default branch. Record the original file first.
2. Restore the original `/bin/debug_mode_manager-3.9.0`: 29,052 bytes,
   SHA-256 `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`,
   `cmp -s` against the original returned 0, setuid root mode preserved.
3. Reboot the HU.

Result: the HU came up at `203.0.113.124`; `SSH-2.0-OpenSSH_5.2` answered;
root login worked (`uid=0(root)`); uptime advanced from 64.59 s to 110.85 s
on the same boot with no reboot loop.

Why this is cleaner: the stock binary reads the switch at boot and enters
the debug branch (sshd plus the debug firewall), so FIS is untouched and
valid because the debug manager is the original file. The only persistent
change is `/var` state, not the signed rootfs. There is no need to
re-sign the FIS database after restoring the original binary.

The 8-byte `check_debug_mode` stub remains useful only when there is no
root yet and no USB-Ethernet adapter, because it makes the boot enter the
debug branch without the switch. Once root exists, write the switch and
restore the original binary. If the EVFS was flashed with the patched
binary, replace the file with the original (preserve owner root, group
`udsdiag`, mode 4750 / setuid) and verify the hash before rebooting. Do
not reflash the whole EVFS merely to undo this one file; the rest of the
flashed image is the stock content.

The `debug_mode_manager status` command prints `debug` in both the
bootstrap and the final state, so it does not distinguish them. Check the
binary hash and the switch bytes instead.

## 1. The SSH patch

### 1.1 Bootstrap patch (only when there is no root yet)

Once the switch-based state in 0.1 exists, do not leave this binary patch
in place. Patch exactly one function only to bootstrap root: `DebugModeManager::check_debug_mode()`.

| | |
|---|---|
| File | `/bin/debug_mode_manager-3.9.0` (EVFS, inside SWFL 00002465) |
| VA | `0xAC20` |
| ELF file offset | `0x2C20` |
| Old bytes | `f0 4f 2d e9 95 de 4d e2` |
| New bytes | `00 00 a0 e3 1e ff 2f e1` |
| Old instruction | `push {r4,r5,r6,r7,r8,sb,sl,fp,lr}` then `sub sp,sp,#0x950` |
| New instruction | `mov r0,#0` then `bx lr` |

This makes `check_debug_mode()` return 0 (debug) unconditionally. The
bytes are verified in the stock binary and produce the expected patched
hash. It is a bootstrap, not the final state. The helper `scripts/evfs_ssh_patch.py` checks and applies only this
8-byte change to a validated stock ELF.

### 1.2 Why this is the right gate

`check_debug_mode()` returns one of three values on 3.9.0:

| Return | Meaning | Switch file `/var/opt/firewall/switch` |
|---:|---|---|
| 0 | debug | 2-byte big-endian value v with v != 0x021D and v % 617 == 541 |
| 1 | field | v == 0x021D, or any other value whose remainder is not 541 |
| 2 | undefined | file missing or unreadable, or size not 2 bytes |

`main` at `0xCCA4` handles the `automatic` command at `0xD134`. It calls
`check_debug_mode()` at `0xD190`, then:

- `0xD194`: compares the return with 0.
- `0xD198`: branches to `0xD350` for the debug case.
- `0xD350`: logs "Field flag asserts debug mode" and calls
  `check_and_set_sshd(true)` at `0xD3C0` (function `0xBE84`).
- It then continues at `0xCE08`: `check_and_set_kmodule_asix(true)`,
  `check_and_set_kmodule_edimax(true)`,
  `check_and_set_rules(true, 0)` (`0xC8D4`), and
  `check_and_write_debug_mode(true)` (`0xAF68`).
- `check_and_set_rules(true, 0)` selects the debug firewall profile through
  `set_rules_service(0)` (`0xC048`): it creates
  `/lib/systemd/system/multi-user.target.wants/firewall-debug.service`,
  removes the field link, and applies `fw-debug-mode-v4/v6`.
- The debug rules contain `INPUT -i eth0 -> debug-input-hsfz` and
  `ACCEPT tcp dport 22` in that chain; the same is done for
  `usbDLink0`. `eth0` is therefore reachable on TCP 22.

No other file needs to be patched for SSH: sshd, the service link, the
config, and both debug firewall tables are already in the image. The only
missing part is the boot-time decision that selects the debug branch.

### 1.3 Why not patch other things

- **HUTR/CAFD or `get_coding_flags()`**: HUTR is the CAFD function TRACE
  at group 3004 byte 0x0B. It selects hybrid/field behavior and DLT 3490,
  not debug/SSH. `get_coding_flags()` is used in the field branches to
  choose field versus hybrid rules; it is not the SSH switch.
- **`sshd.service` or `sshd_config`**: both are already correct in the
  image (OpenSSH 5.2, PasswordAuthentication yes, root login allowed by
  default, link exists in the pristine image). The field branch removes
  the link and stops sshd; editing the unit does not change that.
- **Only the firewall**: the field branch calls
  `check_and_set_sshd(false)` and removes the link; an open port 22 with no
  sshd is not useful. Both gates are controlled by the same debug branch.
- **`debug_mode_manager start`**: it unconditionally performs the debug
  actions, but it is a runtime command and needs root or group `udsdiag`
  to execute. It is a good fallback once root exists, not a bootstrap path.
- **The `UPD07044.bin` update path**: the official USB packages are signed
  SWIP/SWUP application updates. They do not contain the EVFS and cannot
  change the debug manager or the switch credentials. The other session's
  finding that the update program lacks the credentials for debugger
  settings is consistent with the static analysis. This is not the route.

### 1.4 Side effects to expect

- With the bootstrap stub, `check_and_write_debug_mode(true)` calls
  `check_debug_mode()` itself, logs "Field flag writing not necessary" and
  returns success without rewriting `/var/opt/firewall/switch`. In the
  final state (stock binary + switch `04 86`), the stock function reads the
  debug value, so the debug branch is selected on every boot and the
  write is also skipped. The switch remains `04 86`.
- In the final state the debug state is carried by `/var` (eMMC ext4),
  not by the rootfs. Record the original switch bytes first; the field
  value is `02 1D` (`0x021D`), and a missing file also falls back to the
  field/default branch. To return to field, write `02 1D` or delete the
  switch file, in addition to restoring the stock binary if it was patched.
- ASIX/EDIMAX are still requested. On this unit `/opt` AUFS renaming can
  fail, so `check_and_set_kmodule_*` may return a failure and the manager
  may finish with exit status 1 ("Cannot switch to debug mode"). The sshd
  and firewall calls happen before that final check. Do not judge the
  patch by `systemctl status fw-debug-mode`; judge it by TCP 22 and `sshd`.
  ASIX/EDIMAX are USB-Ethernet drivers and are not needed for `eth0`.
- `debug_mode_manager status` prints "debug" after the patch regardless of
  the switch file. `status` is not a reliable view of the stock state.
- The switch file persists across EVFS updates because it lives on
  `/var` (eMMC). A dealer or OTA EVFS update with the switch `04 86` still
  enters debug mode. That is deliberate for the development car; reset it
  to `02 1D` when the car goes back to normal use.
- The binary patch is specific to the EVFS file. If the EVFS is reflashed,
  the patch is gone; the switch still selects debug if it is set.
- A valid debug switch value example is `0x0486` (1158 = 617*1 + 541).
  `0x021D` (541) is a field value. `debug_mode_manager start` writes
  617*(rand()%105)+541; the rand()%105 == 0 edge writes 541 and would read
  as field on the next boot, which is another reason the EVFS stub is the
  more robust route.

### 1.5 Version gate

- The script accepts the known `debug_mode_manager-3.9.0` builds from
  130.026.001 and 130.016.001 and the 3.5.0 build from 010.006.019. All
  three have `check_debug_mode` at VA 0xAC20 / file 0x2C20 and the same
  entry bytes. Verify the stock SHA-256 first, then the patched SHA-256.
- 130.008.003 firmware is not in PSdZData 4.63.11. Do not flash the
  130.026.001 EVFS to the 08 car. A 130.008.003 EVFS would need its own
  extraction and hash; if its debug manager is 3.5.0 or 3.9.0, the same
  function address/entry applies, but the stock/patched hashes must be
  computed from that actual file before flashing.
- If the target is the 08 car and root already works through the HFS+
  workqueue path, the safer route is to run `/bin/debug_mode_manager start`
  as root and then persist a debug switch value (0x0486) in
  `/var/opt/firewall/switch` (2 bytes, big-endian, chmod 0600), sync and
  reboot. That uses the OEM mechanism and needs no EVFS flash. The reference
  car already has the switch; the user's 26 car still needs the bootstrap.

### 1.6 Verify after boot

From the ENET laptop, with the current HU IP from UDS `22 172A`:

```
HU=169.254.x.x
ssh -o KexAlgorithms=+diffie-hellman-group14-sha1 \
    -o HostKeyAlgorithms=+ssh-rsa \
    -o PubkeyAcceptedAlgorithms=+ssh-rsa \
    -o Ciphers=+aes128-cbc,aes256-cbc,3des-cbc \
    -o MACs=+hmac-sha1 \
    root@$HU 'id; uname -a; ip addr show eth0 2>/dev/null || ifconfig eth0'
```

Pass: `uid=0(root)`, `SSH-2.0-OpenSSH_5.2` in the banner, `eth0` has the
169.254.x.x address. On the unit:

```
/bin/debug_mode_manager status
ls -l /lib/systemd/system/multi-user.target.wants/sshd.service
/bin/systemctl is-active sshd
/sbin/iptables -S 2>/dev/null | grep -E 'debug-input|dport 22'
od -An -tx1 /var/opt/firewall/switch
```

Pass: `status` prints `debug`; the sshd link exists and is active; the
debug chains exist and contain the port 22 rule; the port answers from the
laptop. In the final state, `od -An -tx1 /var/opt/firewall/switch` shows
`04 86` and the binary hash is the stock
`85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`
(29,052 bytes). In the bootstrap state the switch may still be old and the
binary hash is the patched `0ed3d4...`; that is not the final state.
Expected ownership/mode for the original file: root, group `udsdiag`, mode
4750 with setuid. If the port is closed, check `dmesg`, the firewall links,
and whether the EVFS binary or the switch value is the expected one.

### 1.7 Recovery

- Keep the stock `swfl_00002465.bin.130_026_001`, its SHA-256
  `6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7`,
  and the stock SWE descriptor from the other session's flash artifacts.
- Reflash the stock EVFS with the same captured UDS sequence if the unit
  fails to boot or SSH cannot be recovered. The bootloader survived the
  patched image and answered the check-memory call; keep the stock image
  available before any further flash.
- Do not modify the signed SWE descriptor. Check-memory mismatch was
  tolerated on this unit, but the descriptor is the only stock signature
  evidence you have.

## 2. PSdZData and the firmware context

PSdZData 4.63.11 holds the relevant EVFS versions:

| File | Size | SHA-256 |
|---|---:|---|
| `swe/swfl/swfl_00002465.bin.130_026_001` | 30,223,722 | `6ed24c48...233eb7` |
| `swe/swfl/swfl_00002465.bin.130_016_001` | 30,241,524 | not listed here |
| `swe/swfl/swfl_00002465.bin.010_006_019` | old 3.5.0 | not listed here |

The 130.026.001 file is the reference for this car. It starts with the
8-byte ASCII length `48758784`, followed by the LZMA stream and the SWE
descriptor. The other session's rebuilt SWFL has the same total length and
the stock descriptor preserved; verify the embedded
`debug_mode_manager-3.9.0` has the patched SHA-256 (`0ed3d4...`) after
extracting it from the UBI.

PSdZData is for the stock image, recovery, and optional read-only identity
or screen-coding data. It is not needed to code HUTR or the CAFD for this
route: the debug branch is selected by the patched manager, not by coding.
Leave HUTR and CAFD untouched.

The raw UDS EVFS flash sequence is the one captured from E-Sys by the
external session (erase 0x07FFFE00, write the 8-byte header and LZMA stream
at 0x3500000/0x3500020, write the stock 396-byte descriptor at
0x7FFFE00, reset). The F15A fingerprint must answer `6E F1 5A`; a car whose
SVK differs (the documented 26 car had 23 entries, the reference 24) may
need its own F15A trace from E-Sys. The flash script aborts before the erase
if F15A does not match. Do not invent the UDS frames. E-Sys may reject the
modified image because of its signature; use the captured sequence and
preserve the descriptor. The ~30 MB transfer took about 20 minutes at
about 24 KB/s, so connect the charger and leave the bus alone.

### 2.1 Version matching, E-Sys and the ways around it

The 2026-12-29 group note is correct for the bootstrap: the EVFS flash
needs the SWFL version that matches the car's installed I-step. E-Sys/SVT
expects SWFL 00002465 at that version, and the AppFS, kernel and HMI are
built for the same I-step. Do not cross-flash the 130.026.001 EVFS onto the
130.008.003 car.

Two separate things are often mixed up:

1. E-Sys, or a replayed UDS sequence, writes a complete EVFS SWFL. That is
   the bootstrap used when there is no root. Replaying the UDS frames over
   OBD/ENET removes the E-Sys application dependency (the external session
   did exactly this), but it does not remove the version constraint.
2. Normal coding sessions (UDS 0x2E/0x31, HUTR, CAFD) write coding data,
   not `/var` or the rootfs. They cannot set the debug switch. HUTR=01
   selects the hybrid field firewall and DLT 3490, not SSH. The F028 gate
   is session 0x60 plus level 0x15 and is still closed. A coding session
   is not an SSH or switch write.

Ways around the E-Sys dependency:

- **Best when a root primitive exists.** Write the switch directly. On
  the 130.008.003 car the recorded root route is the HFS+ workqueue
  path; if it is stable on that unit, obtain root, write `04 86` to
  `/var/opt/firewall/switch`, sync, reboot. No E-Sys flash and no SWFL
  patch are needed. This is the same final state as the 130.026.001 car.
  The EVFS patch was only the bootstrap for the reference car because
  there was no root yet. The user's 26 car must be bootstrapped the same way.
- **Bootstrap with no root.** Get the matching SWFL for the target I-step.
  130.026.001 is in PSdZData 4.63.11. The reference car is already
  converted; the user's 26 still needs this bootstrap. 130.008.003 is not
  in 4.63.11; use a PSdZData release that contains that I-step or a full dump
  of the target unit. Extract its `debug_mode_manager`, identify the
  version, and patch its `check_debug_mode`: both 3.9.0 and 3.5.0 use VA
  0xAC20 / file 0x2C20 with the same entry bytes; the 0xAE60 sometimes
  quoted for 3.5.0 is an in-function instruction, not the function start.
  Compute the target's stock and patched hashes before flashing. Then
  flash that patched SWFL, get root, write the switch, restore the
  original binary and reboot.
- **Do not cross-flash a mismatched SWFL.** The tolerated CheckMemory
  mismatch was the stock SWE descriptor of the same version being kept;
  it is not evidence that another I-step's EVFS can boot safely in this
  car. The rootfs and AppFS are version-coupled.
- **Pure OBD without root is still blocked.** No normal UDS/coding
  request writes `/var/opt/firewall/switch` or the EVFS. F028 needs
  session 0x60 and level 0x15. Replicating E-Sys gives you the transport
  and the flash sequence, not a version bypass or a root write.
- **F15A and the SVK.** The reference trace carries a 13-byte F15A
  flash-fingerprint record and expects `6E F1 5A`. The documented 26 car
  F101 has 23 entries; the reference post-E-Sys set has 24. If the 26
  car's SVK or flash state differs, F15A may differ too. The flash script
  aborts before the erase if F15A does not answer `6E F1 5A`. Capture the
  car-specific F15A record from an E-Sys trace on the 26 and pass it with
  `--f15a`, or align the SVK with E-Sys; do not invent the record.

So the practical split is: the reference 130.026.001 car already has the
switch and the stock binary; the user's 26 car needs that same bootstrap;
08 should either use the matching 130.008.003 EVFS for the bootstrap or,
preferably, use its HFS+ root route and write the switch. Coding sessions
do not replace either.

### 2.2 Why the bootstrap SWFL is 30 MB for an 8-byte change

Micha's point is correct: the patch is only a few bytes in the
uncompressed file, but the SWFL that is flashed is about 30 MB
(30,223,722 bytes for 130.026.001). The EVFS is delivered as one
LZMA-compressed UBI image (8-byte ASCII size header, LZMA stream, stock
SWE descriptor). The bootloader writes and loads that image as a whole;
it has no UBIFS awareness and no "change one file" UDS service. The 30 MB
is the transport and image granularity, not the amount of changed data.

Practical consequences:

- You cannot send only the 8 changed bytes through the E-Sys/UDS flash
  path. The bootloader receives the complete LZMA stream and the stock
  396-byte SWE descriptor at 0x7FFFE00. The other session's rebuild also
  adjusted the UBIFS node length/CRC and padded the new LZMA stream to the
  original length, so the raw SWFL differs well beyond the 8 entry bytes
  even though the logical patch is those 8 bytes.
- A raw partial UBI write would require a root/UBIFS write primitive (or
  direct NAND access on a bench), exact LEB-to-PEB mapping, updated node
  CRCs and valid UBI metadata. That is more work and more brick risk than
  the one-time ~20-minute whole-image flash. It is not a shortcut for a
  car with no root.
- The 30 MB flash is a one-time bootstrap. Once root is available, the
  final state changes only 2 bytes in `/var/opt/firewall/switch`
  (`04 86`) and restores the original binary. Those 2 bytes persist on
  eMMC and are read on every boot; no further EVFS flash is needed for
  CarPlay or for SSH. Do not re-flash the EVFS for each experiment.
- If the EVFS is later updated or restored, the switch persists and the
  stock debug manager still enters debug mode. The 30 MB bootstrap is
  only needed again if the unit loses both the switch and a root path.
- On the 130.008.003 car the same 30 MB cost applies only once a matching
  130_008_003 EVFS is available. Without it, the HFS+ root route plus the
  2-byte switch avoids the flash entirely. Coding sessions cannot write
  either the switch or the EVFS, so they do not reduce the 30 MB either.

## 3. CarPlay topology after the patch

The patch gives root SSH on the HU's `eth0` on the ENET segment. That means:

- No DUB-E100/AX88772B in the armrest is needed for the install or for
  running commands. Keep the armrest USB port free for the iPhone.
- The laptop keeps the OBD2/ENET connection for UDS (gateway
  `203.0.113.108:6801`) and reaches the HU directly on its link-local IP
  for SSH (port 22).
- The stock `ceconn` is still the unit's own iPhone/iPod service. It may
  claim the iPhone and the Apple authentication chip. The CarPlay
  supervisor can stop it (config file `stop-ceconn`), but on EntryNav1
  there is no udev guard. Expect a race on the first attempts; inspect the
  session logs before assuming a payload bug.
- The HU's USB port stays a host port for the iPhone. The manual notes only
  USB1 is the base customer port; USB2 is optional and USB3 is NAD-only.
  Check the actual armrest port and use a data cable.

## 4. CarPlay bring-up plan

### 4.1 Preconditions

- SSH root works after at least two reboots. The preferred state is the
  stock `debug_mode_manager-3.9.0` plus switch `04 86`; the binary patch is
  only the bootstrap if this has not been converted yet.
- Car parked, engine off, charger connected. No driving during tests.
- Current HU IP read with UDS `22 172A` (helper:
  `scripts/enet_hu_ip.py`). It may change on every boot.
- Stock EVFS SWFL, the flash log, the root credential reference, and the
  current switch bytes are recorded and backed up. If the binary was
  restored to stock, record that hash and the setuid mode as well.
- iPhone unlocked, with a data cable. A short, known-good cable and the
  armrest USB port.
- No USB Ethernet adapter in the armrest during this work. Keep one
  available only for the old DUB-E100 fallback path.
- The user's 26 car is a 130.026.001 car and is the target of this plan.
  EVFS/root are stock; HUTR 01 and DLT 3490 on eth0 203.0.113.10 are
  present since 2026-12-28; SSH 22 is closed. It needs the bootstrap in
  docs/26-FIRST-RUN-2026-12-30.md. This plan is not for the 130.008.003
  field car.

### 4.2 Phase 0: read-only state capture

Run over SSH and save the output in the private evidence folder:

```
ssh root@$HU 'id; uname -a; cat /proc/version; uptime'
ssh root@$HU 'cat /proc/mounts; df -h; ls -la /var/local/data; ls -la /tmp'
ssh root@$HU '/bin/debug_mode_manager status; /bin/systemctl is-active sshd; /bin/systemctl is-active ceconn'
ssh root@$HU '/sbin/iptables -S 2>/dev/null | head -80'
ssh root@$HU 'od -An -tx1 /var/opt/firewall/switch 2>/dev/null'
ssh root@$HU 'ls -l /ramdisk 2>/dev/null; ls -l /opt/media/bin/gst-launch-0.10 /opt/media/lib/gstreamer-0.10/libgstomx.so 2>/dev/null'
```

Also record the F101 identity, the hardware part number, the current
CAFD/HUTR bytes (read-only if available), and a photo of the screen. Do
not print the root hash or any private key.

### 4.3 Phase 1: read-only preflight

Check the runtime pieces the HAL needs:

```
ssh root@$HU 'ls -l /dev/i2c-* /dev/input/event* /dev/snd 2>&1 | head -40'
ssh root@$HU 'ls -l /run/vmost_sockstream /tmp/.X11-unix/X0 2>&1'
ssh root@$HU 'cat /sys/class/graphics/fb0/virtual_size 2>/dev/null; cat /proc/asound/cards 2>/dev/null'
ssh root@$HU 'ps | grep -E "X|hmi|vmost|ceconn|Layer|sshd" | grep -v grep'
ssh root@$HU 'grep -n -E "dev_a4a|dev_mic" /etc/asound.conf 2>/dev/null; cat /proc/asound/cards 2>/dev/null'
ssh root@$HU 'df -k /var /tmp; cat /proc/uptime'
```

The installer's preflight (`installer/core.py`, `preflight()`) is the same
checklist and can be reused. Expected pass:

- `/tmp` is executable, `/var` is writable and has at least 30 MB free.
- `/opt/media/bin/gst-launch-0.10` exists.
- `/tmp/.X11-unix/X0` exists.
- `/run/vmost_sockstream` exists (optional for display, required for knob
  and car audio tests).
- `/dev/i2c-0` exists (the stock `libApple_plugin` uses it).
- `dev_a4a_multimedia`/`dev_a4a` and `dev_mic` appear in `/etc/asound.conf`.
- `systemctl`, `tar`, `grep`, `cp`, `stat` exist.
- `ceconn` state is known (active or not) before starting.

The payload's dynamic dependencies are only `libc`, `libm`, `libpthread`,
`libdl`, `librt` (GLIBC 2.4/2.7 symbols); it runs on the 3.1.10 userland.
It spawns `gst-launch-0.10` for display; GStreamer is not linked directly.

### 4.4 Phase 2: stage the payload without installing it

Stage only the executable in `/tmp/entry-carplay`; `/var` is noexec, so
the supervisor copies it there too. Keep the production service disabled
until the probes pass.

```
mkdir -p /tmp/entry-carplay
scp -O -o KexAlgorithms=+diffie-hellman-group14-sha1 \
    -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa \
    -o Ciphers=+aes128-cbc,aes256-cbc,3des-cbc -o MACs=+hmac-sha1 \
    installer/payload/en1_carplay root@$HU:/tmp/entry-carplay/en1_carplay
scp -O -o KexAlgorithms=+diffie-hellman-group14-sha1 \
    -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa \
    -o Ciphers=+aes128-cbc,aes256-cbc,3des-cbc -o MACs=+hmac-sha1 \
    references/upstream-entry-carplay/assets/prova-schermo.h264 \
    root@$HU:/tmp/entry-carplay/prova-schermo.h264
ssh root@$HU 'chmod 755 /tmp/entry-carplay/en1_carplay; ls -l /tmp/entry-carplay'
```

`scp -O` needs an `scp` binary on the unit; if it is absent, use `sftp`
batch or feed the file through `ssh ... 'cat > /tmp/entry-carplay/file'`.
The installer's own SFTP upload path is the reference implementation.
Verify the payload hash locally and, if the unit has `sha256sum`, on the
unit: `f182c54dfeff102df655bd65a1ade16e2dad5573d8390d0ff5e7a4c5b34f4e40`.

### 4.5 Phase 3: the gate sequence

Run the binary from `/tmp/entry-carplay`. `en1_carplay` writes its progress
to stderr; capture it to a log. `--seconds N` is the end delay after the
`--stop-after` step (default 15 s), not a whole-run timer. `--stop-after
acp` only reads the chip; `--stop-after usb` and later change the iPhone's
USB configuration until it is unplugged.

| Gate | Command | Pass | If it fails |
|---|---|---|---|
| G0 | `./en1_carplay --scan` | Lists the Apple device/configurations; no missing-library or startup error | Check `ldd`/`LD_LIBRARY_PATH`, `/sys/bus/usb/devices`, cable and power |
| G1 ACP | `./en1_carplay --acp-bus 0 --acp-addr 0x10 --stop-after acp --seconds 10` | Chip version and certificate length; try bus/address 0x11 and other `/dev/i2c-*` | Check `/dev/i2c-*`, i2c drivers, stop `ceconn`; probe `--i2c-probe` |
| G2 USB | `./en1_carplay --stop-after usb --seconds 15` | iPhone configuration switches; NCM/CDC devices appear | Unlock/trust the iPhone; data cable; stop `ceconn`; `--scan` |
| G3 iAP2 | `./en1_carplay --stop-after iap2 --seconds 20 --state /tmp/entry-carplay/state` | Pairing/auth completes; state files written | Check state dir, iPhone pairing prompt, ACP, `ceconn` (stop it) |
| G4 net | `./en1_carplay --stop-after net --seconds 20 --pcap /tmp/entry-carplay/net.pcap` | iPhone network interface, mDNS and RTSP progress | `ifconfig -a`, pcap, iOS version, cable |
| G5 display | `./en1_carplay --no-audio --show /tmp/entry-carplay/prova-schermo.h264 --seconds 10`, then `--no-audio --display --stop-after video --seconds 20` | Test clip appears; then CarPlay video; `gst-launch` child alive | Test gst pipeline by hand; check X, OMX, window stacking |
| G6 audio | `./en1_carplay --alsa-out dev_a4a_multimedia --audio-test 5`; `./en1_carplay --alsa-out dev_a4a_multimedia --audio-route-test 5`; then a full run with `--alsa-out dev_a4a_multimedia --alsa-mic dev_mic` | Tone/sound at the speakers; mic path | Check PCM names, `/etc/asound.conf`, `aplay -l`, `--car-audio` opt-in |
| G7 input | `./en1_carplay --touch-probe 10`; `./en1_carplay --knob-probe 10`; `--input-probe 10` | Events in the log; then touch/knob control CarPlay | Check `/dev/input/event*`, `/run/vmost_sockstream`, `--touch-panel` |
| G8 full run | `./en1_carplay --display --touch --knob --oem bmw --alsa-out dev_a4a_multimedia --alsa-mic dev_mic --state /tmp/entry-carplay/state --ui /tmp/entry-carplay` | CarPlay UI, touch/knob, audio, mic | Isolate with the gates above; capture session log |
| G9 service | Install the four files and the unit; enable/start; plug iPhone | Service active; supervisor logs "started"; session starts on plug-in | Check `/tmp/entry-carplay/supervisor.log`, `ceconn`, config files |
| G10 reboot | Reboot the HU; read the new IP; SSH; service starts on boot | SSH returns; CarPlay starts when the iPhone is plugged | Check service enabled, EVFS patch, switch file, `ceconn` |
| G11 car | Drive test | Reverse camera/PDC win; calls/Siri/mic; audio; source restore; steering wheel; phone reconnects | Roll back and report; do not leave the car in an unknown state |

Notes for the gates:

- **G0/G1:** `--scan` is read-only. `--i2c-probe` tries the Apple chip
  addresses. The Apple chip is expected at `/dev/i2c-0`, address 0x10
  (0x11 is the alternative). If the chip does not answer, check whether
  `ceconn` is holding it: `systemctl stop ceconn`, or create
  `/var/local/data/EntryCarPlay/stop-ceconn` for the supervisor. Remember
  to restart `ceconn` afterwards if you stop it by hand.
- **G2/G3:** The iPhone must be unlocked and the "Trust This Computer"
  prompt accepted. CarPlay may also prompt to allow CarPlay while locked.
  If the iPhone stays in its stock iPod configuration, the stock `ceconn`
  or its rules may be reconfiguring it. This is the first likely conflict;
  capture `/tmp/entry-carplay/session-1.log` and compare with `ceconn`.
- **G4:** The USB network interface may be named differently on EntryNav1.
  The HAL uses raw USB/NCM code, not the kernel cdc_ncm driver; a `pcap`
  is the useful evidence if mDNS/RTSP does not progress.
- **G5:** First prove the display path with the recorded clip and no
  iPhone. The EntryNav1 HAL runs `gst-launch-0.10` with
  `fdsrc fd=0 ... ! nv_omx_h264dec ! nv_gl_eglimagesink` on `DISPLAY=:0.0`.
  The pipeline and the X window stacking are unverified on hardware. If the
  clip shows but CarPlay video does not, the problem is upstream (iPhone
  session); if the clip does not show, debug the pipeline/X window.
- **G6:** Default PCMs are `dev_a4a_multimedia` (out) and `dev_mic` (in).
  The service passes `--alsa-out`/`--alsa-mic` only when configured; the
  supervisor defaults are those names. If the car amplifier does not play,
  inspect how the stock `ceconn` and the vMOST audio source route sound.
  `--car-audio` is the EntryEvo opt-in path; use it only after the direct
  ALSA test, because the EntryNav1 vMOST route is not proven.
- **G7:** The controller events come from `/run/vmost_sockstream`; the
  touchscreen from evdev. If `/dev/input/event*` is missing or the axis is
  wrong, use `--touch-probe`/`--touch-sniff` and set the `touch-panel`
  config file. `--knob` can be disabled with the `no-knob` file.
- **G8/G9:** The supervisor waits until uptime is at least 60 s and for the
  X socket. A manual start right after boot may sit for a minute before it
  logs "started". The service unit is `/etc/systemd/system/entry-carplay.service`;
  the supervisor is `/var/local/data/EntryCarPlay/entry-carplay-supervisor`.
  Config files in the data dir (`oem`, `no-audio`, `alsa-out`, `alsa-mic`,
  `stop-ceconn`, `no-knob`, `car-audio`, `acp-bus`, `acp-addr`,
  `touch-panel`, `screen-coding`, `off`) let you isolate failures without
  editing the unit.
- The service is not enabled until the manual gates pass. Once enabled, a
  reboot tests persistence; the iPhone is detected after boot and the
  supervisor starts the session. There is no iDrive menu entry in this
  payload. Upstream's `EntryCarPlayDW` iDrive plugin is not part of the
  EntryNav1 payload and is not required for automatic start.

### 4.6 Most likely failure points and what to patch next

1. **Display pipeline / OMX / X window.** The EntryNav1 HAL was written
   from static analysis: GStreamer 0.10, `nv_omx_h264dec`,
   `nv_gl_eglimagesink`, X11. Verify the device nodes (`/dev/nvhost-*`),
   run `gst-launch-0.10` manually, and inspect the gst child's stderr in
   the session log. If the window renders behind the HMI, fix the HAL to
   raise/override-redirect the X window or use the unit's native layer
   interface if one exists. This is a HAL change in `carplay-en1/src`,
   not a reason to return to an MMI box or head-unit swap.
2. **Audio routing.** The PCM names may be right and the tone still silent
   if the car's amplifier route is not set. Inspect the stock audio path
   (`ceconn`, `vmost`, `audio` service), test `--audio-route-test`, and
   only then decide whether `--car-audio` (EntryEvo vMOST blocks) applies
   to EntryNav1.
3. **Stock `ceconn`/iPod service.** It can hold the Apple chip or pull the
   iPhone back to the iPod configuration. The supervisor's `stop-ceconn`
   config exists for this; verify what `ceconn` restarts and when.
4. **Touch/knob.** The event node, axis range and vMOST protocol are
   unverified. Use the probes, then set `touch-panel`/`no-knob`.
5. **ACP bus/address.** Default 0/0x10; try 0x11 or another bus only after
   checking `/sys/bus/i2c/devices` and the board. Do not guess more than
   the two known addresses first.
6. **iPhone side.** iOS version, cable, "Trust" prompt and CarPlay
   permission. A second known-good iPhone/cable is a cheap discriminator.

### 4.7 Rollback

If the payload service must be removed, use the installer's rollback
sequence or run:

```
ssh root@$HU 'systemctl stop entry-carplay.service 2>/dev/null; \
  systemctl disable entry-carplay.service 2>/dev/null; \
  rm -f /etc/systemd/system/entry-carplay.service; \
  rm -f /etc/systemd/system/multi-user.target.wants/entry-carplay.service; \
  rm -rf /tmp/entry-carplay /var/local/data/EntryCarPlay; \
  systemctl daemon-reload'
```

Then reboot. `ceconn` and the stock iPhone path come back; the EVFS patch
remains, so SSH stays available. If the unit is booting but SSH is gone,
use the ENET UDS path to reflash the stock EVFS. Do not remove the
`/var/opt/firewall/switch` file blindly; record it first.

## 5. Productization after the first CarPlay success

The long-term product is the installer. The first hardware success should
be turned into an `ENET` access mode in the installer:

- read the HU IP with DID `0x172A` instead of assuming 192.0.2.2;
- use the SSH transport on the ENET link, with the stock host key and the
  legacy algorithms already in `SshClient.base_options()`;
- skip the DUB-E100/AX88772B requirement for the install when ENET SSH is
  verified;
- keep the DUB-E100 path as a fallback, and keep the old adapter checks;
- add a payload "probe" step (`--scan`, `--stop-after acp`, `--show`) before
  the service is enabled;
- keep backup, SHA-256 verification, service test and rollback unchanged;
- add a clear conditional for the 130.008.003 car: this EVFS image is not
  for it, and no 26 addresses or 26 SWFL may be used there;
- prefer the root-plus-switch path on any car where a root primitive
  exists; keep the EVFS flash bootstrap for cars with no root and only
  with the matching I-step SWFL;

Do not ship an installer that writes the EVFS patch automatically without
the stock SWFL, the exact flash sequence, a full backup and a recovery
gate. The patch is proven by one flash on one car; the productization
should treat it as an expert step, not a one-click button.

## 6. Open items

- The reference patched SWFL (SHA-256
  `a44b39fb064cad42d995dd956989d62603fbc15b07bd5fc7f0c1e8aa0d82e7d5`)
  is not in the evidence zip. Use it if the external session can provide
  it. Otherwise `scripts/build_evfs_patched_swfl.py` rebuilds a functionally
  validated image (SHA-256
  `bd7346cf55199c829eac0d487eb853e7722c04823121092babde3506abb6b750`);
  it includes the UBIFS index-branch length fix and was verified at the
  UBIFS/ELF level, but this exact image has not been on hardware.
- The UDS flash sequence is now in
  `scripts/entrynav1_flash_evfs_patch.py` (from the evidence capture). It
  authenticates with the local L3 key and refuses to flash without
  `--yes-really-flash` and a known image hash.
- Record the user's 26 car's switch file, HUTR/CAFD bytes and DTCs before
  the bootstrap. The new path does not require a coding change, but the
  baseline is needed for rollback.
- Test on the car with the charger and a spare iPhone/cable. Keep the
  project's two-car separation: this is the 130.026.001 car only.
- The 130.008.003 path remains separate. If its HFS+ root is available,
  use `debug_mode_manager start` plus a debug switch value for SSH; do not
  flash the 130.026.001 EVFS. Otherwise locate a matching 130.008.003
  EVFS for the bootstrap and re-check its debug manager version/offset.
