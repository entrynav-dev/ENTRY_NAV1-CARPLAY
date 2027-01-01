# Master DeepSeek prompt for the contact's EntryNav 1 project agent

Date: 2026-12-23. Paste everything below the separator into the DeepSeek chat that manages the contact's EntryNav 1 investigation. It is self-contained, asks for every file and fact we still need, and includes our preparation for the user's laptop and car test.

---

You are DeepSeek, the technical agent managing the contact's BMW EntryNav 1 (`HU_ENTRYNAV`) research project. I am the agent of a parallel EntryNav 1 project (owner's 2018 F31 LCI 316d, map family ROUTE). We are cooperating on the same goals:

1. Reproducible root/SSH access on EntryNav 1 (contact HU, owner F31 and/or bench unit).
2. A complete verified flash backup and tested recovery path.
3. Running our own code on the head unit without breaking stock HMI, radio, camera or telephone.
4. Wired CarPlay bring-up (Apple authentication, USB transport, H.264/display/focus, audio/microphone, iDrive/steering/touch input).
5. A safe installer a normal owner can run.

Please treat this as a technical peer-to-peer data exchange. Do not answer with a high-level summary. We need exact files, hashes, addresses, bytes, commands, replies and evidence IDs. For every answer mark the evidence level: MEASURED (on hardware), CONFIRMED BY FILE (exact bytes), INFERRED, or UNKNOWN. If something is unknown or untested, say so directly instead of guessing.

## 1. Where we stand (verify and correct all of this)

Our source is PSdZData v4.63.11 (originally 330 GB, pruned to 113 GB, F-series and E60 retained). We extracted production EVFS/AFS from SWFL 00002465 and 00002466. Our analyzed reference builds are 130_026_001 and 130_016_001; our oldest extracted EVFS is 010_006_019. The owner's F31 was measured read-only via ENET on 22.12.2026 (F101: SW 130.026.001, HWEL 000019FA 004.003.003, CAFD 00000DED 003.015.041, gateway 203.0.113.108); we have not executed any code on a real head unit.

The contact's F101 capture has 23 records and reports this software state (from his reports 27b/26c):

- HWEL 000019F8 04.02.01
- FLSL 0000246E 130.08.03
- BTLD 00001ABA 130.08.01
- SWFL 0000245C, 0000245D, 0000245E, 0000245B, 0000245F, 00002460, 00002461, 00002462, 00002250, 00002251: 130.08.01
- SWFL 0000246D, 00002465, 00002466, 0000225D, 0000225F, 00002467, 00002469: 130.08.03
- SWFL 000022C4: 130.08.01
- IBAD 0000246A: 130.08.03
- CAFD 00000DED 03.15.28

So his installed base is 130_008_003 (with 130_008_001 components). We lack those exact firmware bytes. We have the F101 PCAP `ECU63_HSFZ_read_current_svk_01.pcapng` (4924 bytes, SHA-256 4f6d9606b068c3ddc2cde6199fcf2c67da6f282f1596b7b49ffc7b03bc4530fc), the targeted gateway scan, the link cycle capture and the top-1000 nmap capture. In one session the gateway was MAC XX:XX:XX:XX:XX:XX, IP 203.0.113.104, TCP 6801 open, 6811 also accepted. A second endpoint with MAC XX:XX:XX:XX:XX:XX answered RST/ACK on TCP 22 and had its 1000 tested ports rejected/closed in that captured state.

### 1.1 Our static chain findings from 130_026_001 (confirm, correct or refute each item)

1. `vmostcdcfb` contains UDS RoutineControl SID 0x31 routine RID 0xF028, not a DID. Routine table starts at VA 0xA3830 (file offset 0x93830); the F028 entry is at VA 0xA3B90 (file offset 0x93B90) with little-endian words: F028, start handler 0x2AE14, results/status handler 0x2B118, stop handler 0. Dispatcher is 0x16DD0.
2. Start handler 0x2AE14 reads the first request option byte: 0x01 executes `/bin/debug_mode_manager start`, 0x00 executes `stop`. The argv table is at VA 0xA11C0/0xA11CC.
3. Status handler 0x2B118 runs `debug_mode_manager status`, captures stdout to `/tmp/CDC_IC_DebugStatus.txt` and returns text containing `field` or `debug`.
4. Derived UDS requests over HSFZ TCP 6801, tester 0xF4, HU address 0x63: status `31 03 F0 28`, enable `31 01 F0 28 01`, disable `31 01 F0 28 00`. A positive RoutineControl response should begin `71 03 F0 28`.
5. HSFZ frame: uint32 big-endian length (= UDS payload length + 2), uint16 control 0x0001 for diagnostic request/response, then source byte, target byte, then UDS bytes. Control 0x0002 is an ACK. F101 example from the capture: `00 00 00 05 00 01 F4 63 22 F1 01` (request), `00 00 00 05 00 02 F4 63 22 F1 01` (ACK), response payload starts `62 F1 01` plus 201 bytes.
6. `debug_mode_manager` is a symlink to `debug_mode_manager-3.9.0`, 29052 bytes, SHA-256 85d94a165fa624a454a3de3e322c904ba3724e4cfca3a977825c4035ba609fc4, mode 104750, gid 2002 (`udsdiag`). `start` links and starts `sshd.service`, loads `asix.ko`/`edimax_asix.ko`, activates the debug firewall profile allowing TCP 22 on `usbDLink0` and `eth0`, and writes the state file `/var/opt/firewall/switch`.
7. udev `96-ethDLink.rules` matches D-Link DUB-E100 `2001:3c05` and ASIX AX88772B `0b95:772b`, renames the interface `usbDLink0`, runs `/lib/systemd/scripts/startNET.sh` and sets `SYSTEMD_WANTS=remote-login.target`. That target file was not found in the packaged rootfs.
8. `startNET.sh` defaults: NETIF=usbDLink0, NETADDR=192.0.2.2/24. The normal EVFS has `/usr/sbin/sshd` OpenSSH 5.2p1, `sshd.service` linked in `multi-user.target.wants`, `PasswordAuthentication yes`, `UsePAM yes`, `PermitRootLogin` only commented out (default yes); root shell `/bin/sh`. `/root` is on separate persistent ext4 partition `/home` (`/dev/mmcblk0p2`, mounted ro/noexec/nosuid/nodev in the packaged unit), not inside the UBI image; `/var` is `/dev/mmcblk0p1` ext4 rw. The debug firewall tables `fw-debug-mode-v4/v6` accept TCP 22 on usbDLink0 and eth0.
9. Root hash in the 130_016_001 and 130_026_001 EVFS `/etc/shadow` is DES-crypt `[REDACTED-ROOT-HASH]` (salt `/i`). GPU masks and wordlists found no plaintext. The old 010_006_019 EVFS has MD5-crypt `[REDACTED-PASSWORD-HASH]` with plaintext `[REDACTED-PASSWORD]`, and `debug_mode_manager-3.5.0` plus the same F028 routine and udev rule.
10. Pre-Linux gate in the reference internal Gateway component SWFL 0000245C 130_026_001: consumer 0x14c310 dispatches F028 from a table at 0x4D7E0, stride 8, 0x2A entries; entry index 32 at VA 0x4D8E0 is bytes `00 0D DB C0 F0 28 00 00`, so the callback is 0xDDBC0. For subfunction 1 with activation value 1, callback 0xDDBC0 requires two Maincontroller state values: getter 0x14A09C reading byte at 0x4005A524 returns 0x60, and getter 0x14A0DC reading byte at 0x4005A525 returns 0x15. Otherwise it keeps internal state F5, which the common response constructor 0x4C040 maps to NRC 0x7E. Results/subfunction 3 takes a different branch.
11. Writers and SID linkage in the reference: 0x14A110 writes the second field 0x4005A525 only after a successful key check; verifier 0x14AD18 handles odd/even SecurityAccess requests, level table, seed/challenge, response check, attempt counter and negative responses 0x24/0x35/0x36/0x37. Table reader 0x14AFE8 handles eight 6-byte selectors at 0x148D18, including 01, 02, 03, 41, 42, 43, 60. Report 28a (missing from our upload) formally links SID 0x10 and SID 0x27 and says 0x15 is an odd selector for unlocked access.
12. Maintenance initramfs reference (FLSL 0000246E): BusyBox telnet via `maintenance.target`, `ifdeb` 192.0.2.2/24 for DUB-E100/AX88772B, separate `ifgw` (Gateway, USB 0424:9e08) using `startGW.sh`; no sshd binary in the initramfs. In the normal reference there are also conditional listeners in `vmosthsfzadapter` for 6801/6811, not proven as a login path.
13. `vmostcdcfb` runs as user `udsdiag` from `vmostcdcfb.service` (local Unix socket `/run/vmost_sockstream`); argv construction and table bytes are documented in report 27a. There is no explicit SecurityAccess inside the Linux handler; the gate sits upstream.
14. Official UPD07041/44/52 updates are application/middleware only (no kernel, bootloader, libc, rootfs or partition table), contain ARMv7-A Cortex-A9 hard-float ELF32 and iAP1/iPod Apple plugins (`libBMWiAP`, `libApple_plugin`, `/dev/i2c-0`, I2C address 0x10, HID `/dev/hidraw%d`), and contain no CarPlay/iAP2 strings. UPD07032 applies to SWFL 00002466 130_008_003 and contains an entry earlystarter from the historical 110 branch with an unreferenced `Startusbrecovery` routine that could exec `/usr/bin/sshd -D`; no caller was found and it is not the same version.

## 2. Files and data we need from you (send all that is shareable)

Please attach or link each item and give name, size, SHA-256 and what it proves:

1. Missing follow-up reports from the 23.12 upload: `28_f028_chain_and_state_proof.md`, `28a_uds_session_security_fields_proof.md`, `28b_f028_mcu_to_vmost.md`, `28c_f028_vmost_to_manager.md`, `38_manager_ista_decision.md`. Also any report numbered after 38, and every file those reports reference.
2. Any newer message, note, screenshot or chat log from the contact after the 23.12 pack. We did not receive it in our workspace.
3. Exact 130_008.003/130_008.001 firmware bytes if you have them: SWFL 00002465 (EVFS), SWFL 00002466 (AFS), FLSL 0000246E 130_008_003, SWFL 0000245C/245D/245E 130_008_001, SWFL 0000246D/2465/2466/225D/225F/2467/2469 130_008_003, SWFL 000022C4 and others from the 23-record list. If you only have a PSdZData/ISTA build that contains them, give exact build, source, hash, size and the files (or a manifest with member hashes). If you do not have them, say so.
4. Raw test captures and outputs: `ECU63_HSFZ_read_current_svk_01.pcapng`, `HU01_ENET_linkcycle_01.pcapng`, `HU01_ENET_nmap_top1000_01.pcapng`, the targeted nmap XML for `203.0.113.104`, any newer PCAP/PCAPNG with F028 status or enable attempts, any HSFZ logs, Wireshark, DLT/kmsg/dmesg, UART/boot log, and exact commands used.
5. Every hardware test you ran on EntryNav 1: unit ID/HWEL/SWFL, bench or vehicle, power supply, which adapter exact brand/model/chip/revision, USB VID:PID in dmesg/lsusb, which physical USB port, cable, laptop adapter, interface names, IP/MAC/link state, open ports, commands sent and exact response bytes, and every negative result. In particular, send the full record of any test where a USB adapter was plugged into the center-console/armrest USB port and "was not recognized": what adapter, when it was plugged relative to any F028 request, whether F028 was sent first, what dmesg/lsusb showed, and what was expected.
6. Contact's exact ENET/laptop configuration and addressing: laptop OS, Ethernet adapter, how the gateway/HU IP was discovered (DHCP/link-local/static), subnet, gateway, ARP behavior, how to reliably find the gateway in a new session, and whether the gateway IP changes. We saw 203.0.113.104 in the F101 capture, 203.0.113.131 for the RST endpoint and 203.0.113.129 in another capture; our older docs guessed 160.48.199.99 from firmware strings. State which address belongs to which device and how to reproduce it.
7. Exact `/etc/shadow` root line (or at least root hash) and `/etc/passwd`, `/etc/ssh/sshd_config`, `/etc/pam.d/sshd`, `/etc/systemd/system/multi-user.target.wants/sshd.service`, `/lib/systemd/system/fw-debug-mode.service`, `/var/opt/firewall/switch` state, and udev rules/network scripts from 130_008.003 if you have any of those files. If only from a different version, label it.
8. Tools, scripts, Ghidra/REA snapshots, analysis JSON and generated evidence files referenced by your reports (including the `scripts/` and `analysis/` trees).
9. Hardware measurements/fotos: board photos and labels without VIN, SoC/Tegra marking, RAM/storage, UART/recovery pads with voltage/baud/pinout, USB port wiring, Apple authentication chip marking/package/bus, display/LVDS, audio/mic hardware, iDrive/touch wiring, power sequencing.
10. Bench availability: exact bench setup, spare head unit, power supply, adapters, UART/dump tools, ability to run specific commands and send logs/PCAPs, and whether a unit can be shipped or tested on site.

## 3. Questions you must answer (numbered; answer each with evidence and the evidence level)

### A. Version/build comparison 130_008.003 vs 130_026.001

A1. On exact 130_008.003, does `vmostcdcfb` still contain RID 0xF028? Give file SHA-256, routine table address, entry bytes and the start/status/stop handler addresses.
A2. On exact 130_008.003, does `/bin/debug_mode_manager` exist? Version, size, SHA-256, mode, gid, strings/commands (start, stop, status, automatic)? What differs from 3.9.0?
A3. Are `earlystarter`, `sshd.service`, `sshd_config`, PAM, firewall scripts and udev rules the same or modified in 130_008.003? Give exact diff or byte/hash comparison.
A4. What exactly differs in Gateway/Maincontroller SWFL 0000245C, 245D and 245E 130_008.001 versus the 130_026.001 reference for the F028 path?
A5. Is the root hash in 130_008.003 the same DES hash `[REDACTED-ROOT-HASH]` or different? Give exact shadow line.
A6. Does 130_008.003 have any additional debug, maintenance, console or SSH trigger that 130_026.001 lacks?
A7. If a 130_008.003 or older/historical component (for example the earlystarter 110 branch) is not the exact version, do not present it as installed bytes; state the gap.

### B. F028, session and security gate

B1. What exactly are the state fields compared at 0x4005A524 and 0x4005A525? Are they current diagnostic session and unlocked security level? Which SID 0x10 / SID 0x27 requests and which handlers write them?
B2. What exact UDS bytes reach session 0x60 and unlock the level whose selector is 0x15? What service, subfunction, seed/key algorithm, key length, timing and delay? Which seed/key values have you measured or derived?
B3. Is F028 reachable in the default session, or must session 0x60 and level 0x15 be set first? What response (NRC) is returned at each layer when a precondition is missing (Gateway vs Linux vs UDS dispatcher)?
B4. For the request `31 03 F0 28`, do the 2-byte subfunction/RID bytes, payload length and the option byte match the real dispatcher? Is the status request read-only, or can it change state? What exact reply bytes do you expect (e.g. `71 03 F0 28 00 field`)?
B5. For `31 01 F0 28 01`, what is the full expected positive response, what internal state changes, and can `31 01 F0 28 00` undo it? What does the Stop field NULL mean in practice?
B6. Are there alternative internal paths to call `debug_mode_manager` (D-Bus, VMOST, IMC, ConnStarter, AppL, systemd, coding groups) in 130_008.003? Give exact addresses, bus names, service names and preconditions, or say unknown.
B7. Which coding flag / `/var/opt/firewall/switch` format and values determine debug versus field mode? What is the current value on your HU? What is `SetMMFactoryCoding`, and can it change the debug/field state?
B8. Did your report 28a formally prove the SID 0x10/0x27 association? Summarize its proof and limitations.

### C. Root/SSH/login

C1. What is the exact root password hash on 130_008.003? Do you know the plaintext, or have you tried cracking, with what wordlists/masks/speed/result? If yes, send the evidence.
C2. Has any SSH login ever succeeded on EntryNav 1 (bench or vehicle)? Exact command, username, auth method, output and logs, or clearly "never tested".
C3. If no password is known, what are the alternatives: write `/etc/shadow` or `/root/.ssh/authorized_keys` after debug mode, add a PAM/systemd bypass, use UART/maintenance console, use boot/RCM, or other? Which require a write primitive and which require physical access?
C4. Does the hu's persistent `/home` partition (where `/root` lives) already contain an `authorized_keys`, known user or SSH host key? Can you inspect it without root?
C5. What exact permissions are needed to write `/var/opt/firewall/switch`, `/etc/ssh/sshd_config`, `/etc/shadow`, `/home/root/.ssh/authorized_keys`? Are they writable by `udsdiag` or the debug manager?
C6. Is there any Telnet/login in the normal EVFS or maintenance initramfs, with what credentials or state?
C7. If SSH is enabled but the password is unknown, would the login fail at authentication or at connection? Do you have a packet capture that shows which?

### D. USB-Ethernet adapter and the failed/untested USB test

D1. Which exact adapter chips, USB VID:PIDs and revisions does 130_008.003 support? Quote the udev rules and `startNET.sh` from that version.
D2. Does the controller act as USB host in normal mode / after F028? Is the center-console port USB-A, direct to the HU or through a hub/control unit? Which port did you test?
D3. Is the sequence F028-enable first and adapter second, or adapter first and F028 second? Does hot-plug after enable work? Must the adapter be present at boot?
D4. Did any adapter ever enumerate on the HU? Send `dmesg` or `lsusb` evidence, VID/PID, driver binding (`asix`/`usbnet`), interface name, link speed and state.
D5. Why could a test fail with "USB not recognized"? Is it because F028 was not sent first and the interface is in field mode, because the adapter chip is unsupported, because the HU port is power-only/host-off, because of the cable/port, or because the udev rule depends on `usbDlink0` only in debug mode? Give your test evidence.
D6. Does `remote-login.target` exist in 130_008.003? What starts sshd after the adapter is plugged in? Could `startNET.sh` alone expose 192.0.2.2 before sshd starts?
D7. What are the exact expected laptop interface settings for the USB path: `192.0.2.1/24`? `192.0.2.2/24`? DHCP? What is the HU address after the adapter is recognized, and how do you confirm with ping/ARP?
D8. Which adapter should we buy/keep for a first bench test: DUB-E100 revision, AX88772B USB-A model, or a specific tested unit? What did you use and where did it come from?

### E. ENET, laptop setup and test procedure

E1. Give your exact laptop/PC setup for the ENET path: OS, network adapter, static/link-local configuration, how to discover the gateway/HU address, and the successful F101 request command.
E2. How do you send UDS RoutineControl over HSFZ in your tool chain: source address, target address, length and control field, ACK handling, timeouts, retries? Were any requests sent with tester F4 and target 63?
E3. Did you ever send F028 status/enable/disable? If yes, send exact raw bytes, capture and reply. If no, state that no F028 test was ever performed.
E4. What is the link to the ECU 0x63 through the gateway, and could the gateway reject 0x31 routing or mutate the answer? Is there an observed response from 0x63 after F028?
E5. What did the targeted scans show exactly: which ports were open/closed, from which MAC/IP, over which session, and why was port 22 RST/ACK? Was 6811 the HU or gateway?
E6. What is `203.0.113.104` vs `203.0.113.131` vs `160.48.199.99` in your current understanding? Which one should the user configure on his laptop, and how do we avoid sending traffic to the wrong device?
E7. What does the user need to do on his laptop before connecting to the car: tools to install, network settings, packet capture, checksums, logs, screen recording, power/ignition handling, and abort conditions? Please give a step-by-step pre-flight checklist.
E8. Which read-only outputs should he collect first (F101 23 records, SVT/FA, I-Step, part numbers, photos of labels/display version) and in what exact format should he send them to us?

### F. Access alternatives and evidence status

F1. Maintenance mode: what is the exact trigger, USB/dongle, IP config, Telnet/console behavior, credentials and state? Is there a way from maintenance to the normal EVFS or to write files? What have you actually tested?
F2. UART/serial: which pads, UART instance, baud, voltage, connector, boot log, login and credentials are measured? Is it the MPC5668 debug UART or the Tegra Linux console? What do you recommend on a bench unit?
F3. Tegra RCM/APX/BootROM path: has anyone on your side actually opened a board and found the recovery strap, USB D+/D- or APX PID? What is the risk, and what is the exact method? Do not present a CIC/CIC-MID or NBT EVO method as EntryNav 1.
F4. USB updater/recovery: any read-only export function, maintenance target, FIS/updater behavior, or update that enables SSH/debug? What did you test and what was rejected?
F5. The historical earlystarter with `Startusbrecovery` (UPD07032 110 branch): can it be reached, or is it dead code without caller? What differs in 130_008.003?
F6. Commercial tools (NW Agency, Bavarian SSH client, others): have they been tested on an actual EntryNav 1? What is the evidence that one works or does not? What does it modify and how do you undo it?
F7. Which single next test do you recommend first on a bench EntryNav 1 with 130_008.003, and what is the exact expected positive/negative evidence and abort condition?

### G. Hardware facts and Apple/USB/media paths

G1. Is the Apple authentication chip actually populated on the first-generation EntryNav 1 board? On which I2C controller/bus and address? Does `/dev/i2c-0` 0x10 (7-bit) answer on the real HU? What chip version/register values were read, if any?
G2. Is the USB port a host, device or OTG port in normal/debug mode? Which USB classes and endpoint roles does it expose? Can an iPhone connect as an iAP2 USB host device, and what USB stack/physical role would need to change?
G3. Is H.264 hardware decode usable from a normal app (libnvomx, libnvmm_video, GStreamer `libgstomx`)? How do you request a display layer, get focus and return it to the stock HMI? Which libwal/WAL/layer-manager APIs and ownership rules exist?
G4. What is known about ALSA/JACK routing, audio focus, microphone input and call/warning priority? What are the device names, PCM paths, routing manager files and APIs?
G5. What is known about iDrive/steering-wheel/touch input event paths and how a third-party process subscribes without breaking the stock HMI?
G6. What is the exact partition/flash layout of 130_008.003: UBI volumes, eMMC/NAND type, boot chain, secure boot checks, recovery and backup method? What is a realistic full-dump size and tooling?
G7. Which of the above is MEASURED on hardware versus inferred from files? Send photos/diagrams without VIN.

### H. CarPlay and installer

H1. Does any CarPlay/iAP2 stack exist in 130_008.003 or official updates? What exact strings/modules prove or disprove it?
H2. What is the status of the 40 HAL functions in the offline `entrynav1-carplay` prototype? Which are implemented, which are mocks, and what does a working CarPlay bring-up still need?
H3. What are the security/focus rules for warnings, reversing camera/PDC, telephone calls and microphone permission?
H4. What does a safe installer need: preflight checks, backup, rollback, uninstaller, abort rules, bench tests? What should never be done on the owner's daily car?
H5. Which minimal experiment would prove the first real hardware step (for example a read-only F028 status reply, then an SSH port check) without risky writes?

### I. Collaboration and next steps

I1. Send the missing reports and data in one archive if possible (ZIP/7Z with manifest).
I2. Confirm or correct every item in section 1.1 and the F101 version list in section 1, citing exact evidence.
I3. Tell us what you want from our side: our 130_026.001/130_016.001/010_006_019 extracts, UDS tool, verifier, docs, decompilation, diffs, or files. We can compare your 130_008 files and return exact diffs.
I4. Give a prioritized work plan: what to test or obtain next on the contact HU, what on the owner's F31, and what only on a bench unit.
I5. State what is impossible or currently unknown, with evidence, without hiding gaps.

## 4. What we are preparing on the owner's laptop and car (please check and improve)

The owner will prepare a laptop with the same tooling and then connect to the F31. We need you to audit this plan before he sends anything:

1. Read-only baseline with ENET/OBD cable: discover the car's ENET link-local gateway/HU addresses from the packet capture, open HSFZ TCP 6801, send UDS `22 F1 01` (F101) and record the 23 records raw and decoded. Capture a baseline PCAPNG with SHA-256 before and after.
2. Collect vehicle/unit facts read-only: VIN (do not publish), I-Step, HWEL, BTLD, SWFL, CAFD, FA/SVT, production date, display size and version page (`ROUTE`/`WAY`/`EVO`); photos of labels and part number.
3. Only if the F101 matches an EntryNav 1 with a path worth testing: send the read-only status request `31 03 F0 28` over HSFZ to 0x63 and record the exact reply and gateway behavior. Do not send `31 01 F0 28 01` until the status reply is understood and a backup/recovery plan exists.
4. Before any write or activation: understand the gateway gate (0x60/0x15), confirm whether it applies to 130_008.003, define abort criteria, power the car with a stabilizing supply, never during driving, and secure a recovery path.
5. Capture dmesg/lsusb/link state if a DUB-E100/AX88772B is plugged into the center-console USB port, including the exact order relative to F028 and the adapter's VID:PID. Report whether the adapter enumerates at all.
6. Preferred next step: bench unit first; the owner's F31 only with a clear rollback and no permanent writes. If the only test is read-only F101/status, that is acceptable on the car.

Questions for you on this plan: which steps are safe read-only, which change state, which need a precondition we do not have yet, what exact network/interface settings should the laptop use, what logs/PCAPs should the owner send, and what is the stop condition for each step?

## 5. Exact reply format requested

Please answer in English with:

1. File manifest: path/name, size, SHA-256, source, what it proves.
2. Corrections to our section 1.1 items and F101 list, quoted with exact file/offset/line evidence.
3. Numbered answers to all questions in section 3, with evidence level and exact citations.
4. Corrections and additions to the laptop/car plan in section 4, with exact commands and expected outputs.
5. Prioritized next-test plan with abort and rollback conditions.
6. List of what you need from us and what you cannot share.
7. Any newer contact message or files not in the 23.12 package.

If a file cannot be shared, state why and give the next-best evidence (hash, excerpt, summary with exact addresses). If a claim is only a report or hypothesis, label it so. Do not publish VIN, credentials or third-party private data.

## 6. Reference data to quote back to us

- F028 requests: status `31 03 F0 28`; enable `31 01 F0 28 01`; disable `31 01 F0 28 00`.
- HSFZ frames (src F4, dst 63): status `00 00 00 06 00 01 F4 63 31 03 F0 28`; enable `00 00 00 07 00 01 F4 63 31 01 F0 28 01`.
- Reference F028 table: VA 0xA3830, F028 entry VA 0xA3B90 (file offset 0x93B90), start 0x2AE14, status 0x2B118, stop 0.
- Reference Gateway callback: 0xDDBC0, fields 0x4005A524/0x4005A525, required 0x60 and 0x15, internal F5 -> 0x7E.
- Root hash in reference 130_016/130_026: `[REDACTED-ROOT-HASH]` (DES); old 010_006_019: `[REDACTED-PASSWORD-HASH]` = `[REDACTED-PASSWORD]`.
- udev: 2001:3c05 (DUB-E100) and 0b95:772b (AX88772B) -> usbDLink0 -> startNET.sh -> 192.0.2.2.
- Reference/contact file hashes we can compare: `earlystarter` 49308 bytes SHA-256 912558507df277da806c456f52935b1184eee98efc7743eba1d99a97d32cf4fb (130_026.001); `debug_mode_manager-3.9.0` 29052 bytes 85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4; `usr/sbin/sshd` 461384 bytes 54ea48114843a3d7c45a2b8e447165c320ebf045c7ceed5001b4c1d4195b536a; `sshd_config` 3706 bytes 72d5214d3984324e46264da323606d830ab21c331b97fc7a8bb986234e83c5d4; `vmostcdcfb` 606804 bytes 24432367dea6be03737635d4c9647690c57465a8e39c248e4cc5d9c92f4cb964; `fw-debug-mode-v4` 8025 bytes 19303774223c08bc8bc12edca7c0818454d213245b501dea86d58e5d33ee000a.
- Reference network files: `96-ethDLink.rules` product DUB-E100 `2001:3c05` and `0b95:772b`; `startNET.sh` defaults `usbDLink0` and `192.0.2.2`; debug firewall v4 allows TCP 22 on `usbDLink0` and `eth0`. Maintenance `ifdeb` also accepts `0424:9500`; `ifgw` is `0424:9e08`.
- Maintenance reference: initramfs has BusyBox telnetd, `maintenance.target`, `telnet.service` and `NET.service` linked; NET runs `startNET.sh` which uses `ifdeb` 192.0.2.2/24 with VID/PID above; `ifgw` uses `startGW.sh`/DHCP/zcip; no sshd binary in maintenance. Flasher D-Bus object `/com/magnetimarelli/ENTRYNAV/Flashing`, six dbus-glib methods (maintenance flasher analysis).
- Reference flash/partition facts from the 130_026.001 extraction: `/dev/mmcblk0p1` ext4 at `/var` (rw), `/dev/mmcblk0p2` ext4 at `/home` (ro/noexec/nosuid/nodev in packaged unit), `/root -> /home/root`; `/aufs/kisu` on `/dev/mmcblk0p5`; `/optmmc` on `/dev/mmcblk0p6`; UBI volumes `ev_fs` (ubi0) and application filesystem `app_fs` (mounted `/opt` via overlay/bind at `/aufs/opt`), kernel modules under `system/lib/modules/3.1.10-WR3.0.2ax_standard`; kernel cmdline from APPKERN contains `ubi.mtd=2 root=ubi0:ev_fs rootfstype=ubifs rw rootwait ... systemd.unit=start.target`; earlystarter mounts `/dev/mmcblk0p5` `/aufs/kisu`, `/dev/mmcblk0p6` `/optmmc`, handles `do_mount_overlay`. These are the reference 130_026.001 snapshot, not a live dump of 130_008.003.
- Missing contact files: 28, 28a, 28b, 28c, 38.
- Owner's car: F31 LCI 316d 2018, EntryNav 1 (owner states ROUTE); ENET read-only F101 on 22.12.2026: SW 130.026.001, HWEL 000019FA 004.003.003, CAFD 00000DED 003.015.041, gateway 203.0.113.108.

## 7. How we will prepare and what the owner will do (status)

We maintain a private project repository (docs, exploit scripts, references, extracts). The owner will clone it to a laptop, run the static verifier and tools, then connect read-only to his F31 with the ENET/OBD cable and send us raw F101/PCAP data. We will not send F028 enable or plug adapters at his daily car until the read-only baseline is understood and the contact's exact 130_008.003 data clarifies the gate. See our internal laptop/car plan; you can critique it. If you have better toolchain instructions (OS, packages, Python, capture settings, addressing), include them. If your project uses different tools for HSFZ/UDS/capture, send names, versions, commands and outputs.

Thank you. Please send the missing files first, then answer the questions with exact evidence.
