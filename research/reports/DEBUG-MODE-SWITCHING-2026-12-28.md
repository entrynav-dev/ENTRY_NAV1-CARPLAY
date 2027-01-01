# Switching on debug mode - EntryNav 1 130.026.001 (2026-12-28)

Target: owner F31 EntryNav 1, HU_ENTRYNAV, SW 130.026.001, EVFS build
`extract/evfs_root/1608752697/ev_fs`, appfs build
`extract/afs_root/1410191851/app_fs`.
Date: 2026-12-28 23:45 CET.
Scope: static verification plus consolidation of existing gateway/F028
research. No car test, no debug-mode activation and no public post.

## 1. Bottom line

Debug mode is not a coding option, not a menu item and not something the
head unit exposes to an unauthenticated network client. It is a
privilege-gated state with exactly three software/storage entry points:

1. **A root shell or root write access.** Root writes the 2-byte switch file
   `/var/opt/firewall/switch` or executes `/bin/debug_mode_manager start`.
2. **Code execution as user `udsdiag`, or as user `hbcom`.** The debug manager
   is setuid root but executable only by group `udsdiag` (gid 2002), and
   `hbcom` is a supplementary member of that group. The `media`, `nav`,
   `hmi`, `speech` and `logging` users are not.
3. **A valid UDS F028 start** (`31 01 F0 28 01`) through the gateway, which
   requires diagnostic session `0x60` and SecurityAccess level `0x15`.
   Level `0x15` is RSA-1024/e=3 with selector 5; the private key is missing
   and no forge or gate-free start is known. Status and stop bypasses do not
   start debug mode.

The remaining non-exploit route is physical: UART console `ttyS0`,
`57600n8`, with the verified root credential for 130.026.001. Pinout and
actual console login are unverified.

At the latest live check (23:47 CET) the 26 car was offline, TCP 22 was closed
and no root, `udsdiag`/`hbcom` shell or L5 signer was available. We cannot
switch debug mode on the 26 car in its current state. Once any root-capable
route (HFS+ workqueue, a validated USB/SWUP route, or a future `hbcom`
exploit) succeeds, debug mode is a one-command or one-write post-exploitation
step. The HFS+ route gives root directly; debug mode is not a prerequisite
for it.

## 2. What debug mode changes

`fw-debug-mode.service` is enabled in
`lib/systemd/system/multi-user.target.wants/` and runs
`/bin/debug_mode_manager automatic` at boot. It first reads the persistent
switch. Only when the switch selects debug does it apply
`fw-debug-mode-v4`, start sshd, load asix/edimax for `usbDLink0`, and expose
the debug firewall.

In the 130.026.001 image, `sshd.service` is linked in
`multi-user.target.wants/` but the field path removes that link and stops
sshd (`Removing sshd service link`, `Stopping sshd daemon`). The image link
therefore does not mean SSH is reachable in field mode.

Debug firewall `fw-debug-mode-v4`:

| Interface | TCP allowed by debug chains | UDP allowed by debug chains |
| --- | --- | --- |
| `eth0` (`debug-input-hsfz`) | 22, 3490, 6801, 65200 | 47111, 6811 (plus DHCP) |
| `usbDLink0` (`debug-input-debug`) | 22, 3333, 1038, 20000, 20002, 8888, 4004, 3490, 3804, 3806, 65200 | 47111, 3804 |
| `lo` (`debug-input-local`) | 1508, 1608, 1708, 1808 | - |

The interface-agnostic DSI high-port chains (`speech-input` 48925,
`navigation-input`, `conn-static-input`) are also present in the debug
firewall. Opening a port is not proof that a listener exists; the debug
ports 1038, 20000/20002 and 65200 were identified in prior analyses as
vmostd, HifiTuner and HBTraceServer.

For contrast, the hybrid field firewall `fw-field-hyb-mode-v4` allows TCP
3490, 3804/TCP+UDP and 3806 on `eth0` and `usbDLink0`, plus the 13 DSI high
ports (including 48925). It does not allow TCP 22. On the already-tested
internal `eth0` only 3490 returned open; all high ports returned RST. The
`usbDLink0` interface has not been tested because no supported adapter was
attached.

`HBTraceServer.service` is enabled at boot and runs
`/opt/hbshare/bin/dev-mv2trace` as user `hbcom`. Its TCP 65200 is opened by
the debug firewall, not by the field/hybrid firewalls, so it is a target
after debug mode, not a way to bootstrap debug mode.

## 3. Mechanism 1: the switch file

- Path: `/var/opt/firewall/switch` on `/var` (`/dev/mmcblk0p1`, ext4), so it
  persists across reboots.
- Format: 2 bytes big-endian unsigned integer.
- Protection: directory `0700`, file `0600`, root-owned.
- Debug condition: `value != 541` and `value % 617 == 541`.
  - `541` (`0x021D`) is field.
  - `1158` (`0x0486`, bytes `04 86`) is the smallest debug value:
    `1158 = 617*1 + 541`.
  - Any other value, including a short/missing file, falls back to field.
- `debug_mode_manager start` writes `617*(rand()%105)+541`. One rand edge
  case (`rand()%105 == 0`, probability about 1/105) writes `541`, which is
  field on the next read. For persistent debug by hand, use `04 86`.
- A direct write requires root and takes effect at the next boot through
  `fw-debug-mode.service automatic`. `debug_mode_manager start` applies debug
  immediately and also updates the switch.

This is the cleanest mechanism once root exists: write `04 86` and reboot,
or skip the reboot by running `debug_mode_manager start` as root.

## 4. Mechanism 2: `debug_mode_manager start`

- `/bin/debug_mode_manager` is a symlink to `/bin/debug_mode_manager-3.9.0`
  (29,052 bytes, SHA-256
  `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`).
- FIS `etc/fis/db/00003A.xml` records mode `104750`, uid `0`, gid `2002`:
  octal `04750` (setuid, owner rwx, group r-x, others none), owner root,
  group `udsdiag`.
- Therefore execution is allowed for root, user `udsdiag` (primary gid
  2002), and user `hbcom`. The extracted host filesystem shows the raw
  archive mode `-rw-r--r--`; the setuid mode is applied from FIS on the
  target image.

Group evidence from EVFS `/etc/passwd` and `/etc/group`:

```text
udsdiag:x:2002:2002:UDS Diagnosis domain user:/:/sbin/nologin
hbcom:x:2013:2013:Connectivity (HB) and HBSHARE domain user:/home/hbcom:/sbin/nologin
media:x:2017:2017:Multimedia domain user:/home/media:/sbin/nologin
udsdiag:x:2002:hbcom
hbcom:x:2013:nav,browser,udsdiag
media:x:2017:speech,pia,nav
```

`hbcom` is in the supplementary `udsdiag` group. `media`, `nav`, `hmi`,
`speech` and `logging` are not in gid 2002; their group entries list other
memberships, not a route into `udsdiag`.

The 18 `hbcom`/`udsdiag` unit files set only `User=` and contain no
`NoNewPrivileges=`, `SupplementaryGroups=` or `RestrictSUIDSGID=` override,
so a process started as `hbcom` keeps supplementary group `udsdiag` and the
setuid bit on the manager is not suppressed by unit hardening.

Consequences:

- A plain shell as `media` (for example from a future USB media parser
  exploit) cannot execute `debug_mode_manager`. It needs a separate root
  escalation or a route into `udsdiag`/`hbcom`.
- Any code execution as `hbcom` or `udsdiag` can directly run
  `/bin/debug_mode_manager start`, without a root password, without an L5
  signature and without the switch file.
- Our FLIC root stage was designed to run as root; had the FLIC path worked,
  it would have invoked `debug_mode_manager start` and installed the SSH key.
  FLIC failed before chunk decode because the video pad was unlinked, so that
  stage never ran.

Services that run as `hbcom` (unit `User=hbcom`):

`HBAudioProcess`, `HBCarPia`, `HBConnectivity`, `HBDmsServerADDR`,
`HBDmsServerPIM`, `HBEngineeringServerApp`, `HBEngineeringWrapper`,
`HBErrormemoryAdapter`, `HBMediadetectorAdapter`, `HBMost`, `HBPersistency`,
`HBPersistencyAdapter`, `HBSySetSvr`, `HBTraceServer`.

Services that run as `udsdiag` (unit `User=udsdiag`):

`vmostcdcfb` (the F028 handler that forks `/bin/debug_mode_manager start`),
`demdbusserver`, `logistics-manager`, `svkmanager`.

Linked into `multi-user.target.wants/` at boot:
`HBCarPia`, `HBEngineeringServerApp`, `HBEngineeringWrapper`,
`HBErrormemoryAdapter`, `HBMediadetectorAdapter`, `HBPersistency`,
`HBPersistencyAdapter`, `HBSySetSvr`, `HBTraceServer`, and `svkmanager`
(the last runs as `udsdiag`, the others as `hbcom`).

No reachable input into one of these `hbcom`/`udsdiag` services that leads
to command execution is proven. The HB binaries under `/opt/hbshare/bin`
are not present in the EVFS extract, so their internals were not audited
here. The HBTraceServer port 65200 is only opened by the debug firewall.
The enabled engineering services (`HBEngineeringServerApp`,
`HBEngineeringWrapper`, `HBCarPia`) were not seen listening on the tested
`eth0` surface; they use the service broker/DSI/MOST internally. The
`usbDLink0` high-port surface remains untested and is the obvious place to
look for a reachable `hbcom` listener.

Only two callers exist among the extracted EVFS binaries and units:
`usr/bin/vmostcdcfb` and `lib/systemd/system/fw-debug-mode.service`. No
other EVFS binary or unit references it. That means `hbcom` is a useful
alternative target only if some `hbcom` service is first compromised; it is
not a direct trigger by itself.

## 5. Mechanism 3: UDS F028 through the gateway

The only normal software request that starts debug mode is UDS RoutineControl
F028 option 01:

```text
31 01 F0 28 01   RoutineControl startRoutine F028, option 01
```

The gateway 245C callback `0xDDBC0` checks session `0x60` and level `0x15`
only for the start branch. Prior probes of raw `10 02` and `10 41` returned
`7F 10 22`; option 01 in Default/Extended returned `7F 31 7E`. The gateway
sends the accepted request to `vmostcdcfb` (user `udsdiag`), whose Linux
handler `0x2AE14` simply runs `/bin/debug_mode_manager start`. There is no
second authentication check in Linux.

The gate-free F028 paths (option 00, or subfunction 3) perform only stop or
status. They do not reach the start branch and do not enable debug.

SecurityAccess level `0x15`:

- selector 5, BTLD module 3, RSA-1024, e=3;
- 132-byte response; MD5 over request and seed; full 16-byte comparison;
- no PKCS#1 padding gap and no e=3 forge; the verifier checks the complete
  value;
- the level-15 private key is not in PSdZData 4.63.11 or E-Sys 3.40.0;
  L3, L4 and NCD keys were recovered, L5 was not;
- no downgrade to 010.006.018 bypasses the gate;
- online ISTA/AOS is the only plausible external signer, but signing this
  non-catalog F028 start is untested and not available to us.

So F028 is the official debug switch, but it is closed to us without an L5
signer or BMW backend access. It is not a rootless software bypass.

## 6. Mechanism 4: coding and TRACE/HUTR

There is no CAFD debug or SSH coding flag in `00000DED`. CAFD group 3004 byte
`0x0B` is the TRACE function:

| Value | Meaning |
| --- | --- |
| `00` | field |
| `01` | hybrid / ext_tracing |
| `02` | int_tracing, treated as field |

`TRACE=01` (HUTR=01) gives the hybrid firewall (3490, 3804, 3806, high DSI
ports), not debug mode and not SSH. `0x021D` must not be written as a debug
value: it is the field value. Debug can only be reached through
`debug_mode_manager` or the switch logic above.

## 7. Physical route: UART and storage

- Production kernel command line from the 130.026.001 kernel image contains
  `console=ttyS0,57600n8` (the later debug-looking `console=ttyS0,115200n8
  ... init=/bin/ash` string in the image is not the production cmdline).
- EVFS contains `serial-getty@.service` (`/sbin/getty 57600 %I`) and
  `console-shell.service` (`/sbin/sulogin`).
- The root password for 130.026.001 is verified against the extracted DES
  hash and is stored in the private credential file
  `secrets/CAR26-CREDENTIALS-2026-12-28.md`; it is not repeated here.
- With physical UART access and a working console shell, root login is
  possible, followed by `/bin/debug_mode_manager start`. The UART test
  points/pinout and actual console login have not been verified on the 26
  car. Opening the unit for this is a physical-access decision, not a
  software step.
- Direct eMMC writes (switch, authorized_keys, sshd/firewall config) would
  also work with physical access, but UART is less invasive if the pads are
  accessible.

## 8. Exact procedure once access exists

Immediate, from a root shell or from a shell as `udsdiag`/`hbcom`:

```sh
/bin/debug_mode_manager start
/bin/debug_mode_manager status
```

Persistent, from root (or rely on the switch value written by `start`):

```sh
printf '\x04\x86' > /var/opt/firewall/switch
chmod 600 /var/opt/firewall/switch
reboot
```

Verification from the laptop after the debug firewall is active:

- `debug_mode_manager status` on the unit reports debug;
- TCP 22 is open on `eth0` and, with a supported adapter, on `usbDLink0`;
- root SSH login with the verified credential or an installed key is
  expected; it has not yet been hardware-tested on the 26 car (the FLIC root
  stage prepared key auth but never executed);
- optional debug services become reachable only on their allowed interfaces
  (for example HBTraceServer 65200, vmostd 1038, HifiTuner 20000/20002);
- after a reboot, confirm the switch still holds a value of the form
  `617*k+541` with `k >= 1`.

If root was obtained via an exploit, debug mode is not strictly necessary:
root can install `/home/root/.ssh/authorized_keys` (with `/root -> /home/root`),
start sshd, and add the explicit firewall rules. Our FLIC root stage did
exactly that as a fallback. The standard debug manager path is cleaner
because it uses the vendor firewall profile instead of ad-hoc rules.

## 9. Current 26-car decision tree

Can debug mode be switched on right now? **No.** Current state: field/hybrid,
sshd off, TCP 22 closed, no root or `udsdiag`/`hbcom` shell, no L5 signer,
no UART access. The car was offline at 23:47 CET.

Routes that would make debug mode available, in order of relevance:

| Route | What it yields | State | How debug follows |
| --- | --- | --- | --- |
| HFS+ workqueue port | root in kernel context | 26 hfsplus.ko vulnerable; port/exploit not built; bench validation required | root writes switch or runs `debug_mode_manager start` |
| KISU recovery USB path | root if the unsigned trigger is real | command/imports/triggers verified; USB reachability and filename control unproven | root runs manager |
| `usbDLink0` DSI/`hbcom` service | `hbcom` or `udsdiag` code execution if a reachable bug exists | interface never tested; high ports untested; no known bug | execute manager as `hbcom`/`udsdiag` |
| cemck USB exploit | unknown: could be root, UI-only, `media` shell, or nothing | unverified offer; no artifacts | only if it gives root or `udsdiag`/`hbcom`; a `media` shell alone is not enough |
| Online ISTA/AOS F028 | direct debug start | L5 signing untested; non-catalog | vendor path |
| UART / physical eMMC | root shell | pinout unverified; requires opening unit | manager start |

Non-routes, ruled out or unproven:

- CAFD `TRACE=01`: hybrid only, no SSH.
- DLT TCP 3490 injection: no callback to `debug_mode_manager`; previous
  DLT tests did not produce root or command execution.
- F028 status/stop bypasses: no start.
- Running `sshd` alone without debug firewall: port 22 is not allowed by the
  field/hybrid firewall; root is still needed to start sshd.
- Writing the switch without root: file is 0600 root.
- `fw-debug-mode.service` alone: it only reads the switch and disables SSH
  in field mode; being enabled does not make the mode debug.
- `media`-only code execution: not in `udsdiag`; needs another escalation.

## 10. Next checks (no 26-car test performed)

1. Keep debug mode as the post-root step of the HFS+ route, not as a
   precondition. The HFS+ kernel bug yields root directly.
2. If the 26 car is back online with a supported DUB-E100 or AX88772B, test
   `usbDLink0 = 192.0.2.2` from laptop `192.0.2.1`, scan 3490, 3804,
   3806 and the 13 DSI high ports including 48925, and correlate closed/open
   results with DLT. Do not claim a listener until observed.
3. Audit the enabled `hbcom` services for reachable inputs, especially
   `HBMediadetectorAdapter` (media/USB events), `HBEngineeringServerApp` /
   `HBEngineeringWrapper`, and `HBTraceServer` 65200. A single code execution
   in that user context is enough to run `debug_mode_manager start`.
4. If physical access is approved, identify the UART pads and verify a
   `ttyS0` 57600 root login; this is the only non-exploit software path that
   does not need L5. Do not guess pinouts or probe unknown pads.
5. If cemck provides artifacts, ask/verify whether the exploit runs as root,
   `hbcom`/`udsdiag`, or only a UI/media user. Only the first categories can
   switch debug mode directly.

## 11. Evidence and citations

- Verification log:
  [references/car26-2026-12-28-evidence/debug-mode-verification.txt](../references/car26-2026-12-28-evidence/debug-mode-verification.txt)
  - FIS record, binary hashes, group/passwd lines, service users, caller
    scan, debug manager strings, debug/hybrid firewall rules, production
    kernel cmdline, serial console units.
- Existing switch/F028/serial analysis:
  [docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md](../docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md)
- F028 gateway gate:
  [docs/gateway-bypass-2026-12-25.md](../docs/gateway-bypass-2026-12-25.md)
- F028 L5 verifier:
  [research/f028-crypto/README.md](../research/f028-crypto/README.md)
- CAFD TRACE/HUTR:
  [knowledge/CAFD-TRACE-HUTR-2026-12-28.md](../knowledge/CAFD-TRACE-HUTR-2026-12-28.md)
- Debug-port/service map:
  [docs/alternativen-ssh-cve-und-psm-2026-12-24.md](../docs/alternativen-ssh-cve-und-psm-2026-12-24.md)
- Issue #1 comment 20 USB-Ethernet map and comment 23 KISU lead:
  [reports/XANDER-ISSUE1-UPDATE-2026-12-28.md](XANDER-ISSUE1-UPDATE-2026-12-28.md)
- FLIC blocker and root-stage history:
  [reports/CAR26-FLIC-BLOCKER-2026-12-28.md](CAR26-FLIC-BLOCKER-2026-12-28.md)

## 12. Caveats

- The root credential is verified for 130.026.001 only; it is not repeated
  in this report and its use on any other unit is not claimed.
- `usbDLink0` has never been tested; adapter detection, IP configuration and
  listeners are unverified on the 26 car.
- F028 online signing is not tested and is not an available capability in
  this workspace.
- `hbcom` group membership proves a permission path if code execution is
  achieved; it does not prove that any reachable `hbcom` service can be
  exploited today.
- No public comment, issue, PR or other public action was performed for this
  report.
