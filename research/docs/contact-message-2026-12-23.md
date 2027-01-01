Hi,

thanks for the 37 files and for the ssh.bavarian-aa.uk link. We checked the client:
it is an ENET/HSFZ Rust client for NBT/NBT EVO with an NBTApps agent; the page does
not claim EntryNav 1 support. That fits your result that ENET gave no login.

Could you please also send your newest message/notes and any results that came
after the 37 files? They did not reach us.

We studied the official PSdZData v4.63.11 and found a complete static root/SSH
path in the production EVFS/AFS from 130_026_001. Please check and correct it
against your files:

- UDS RoutineControl (SID 0x31), RID 0xF028 in vmostcdcfb. Routine table at VA
  0xA3830, F028 entry at VA 0xA3B90 with start handler 0x2AE14, status handler
  0x2B118 and stop NULL. Dispatcher 0x16DD0.
- Start handler: first option byte 0x01 runs /bin/debug_mode_manager start, 0x00
  runs stop. Status handler runs debug_mode_manager status, writes stdout to
  /tmp/CDC_IC_DebugStatus.txt and returns field/debug.
- Derived UDS requests over HSFZ TCP 6801, tester 0xF4, HU 0x63: status
  31 03 F0 28, enable 31 01 F0 28 01, disable 31 01 F0 28 00.
- /bin/debug_mode_manager -> debug_mode_manager-3.9.0, mode 104750, setuid root,
  gid 2002 (udsdiag). start links/starts sshd.service, loads asix.ko and
  edimax_asix.ko, and enables the debug firewall profile with TCP 22 on usbDLink0
  and eth0.
- udev 96-ethDLink.rules matches DUB-E100 (2001:3c05) and AX88772B (0b95:772b)
  -> usbDLink0; startNET.sh sets 192.0.2.2/24. remote-login.target is
  referenced but was not found as a file.
- sshd is OpenSSH 5.2p1. sshd_config has PasswordAuthentication yes, UsePAM yes
  and PermitRootLogin only commented out. Root hash in 130_016/130_026 is
  [REDACTED-ROOT-HASH] (DES); we have not cracked it. The old 010_006_019 EVFS has
  [REDACTED-PASSWORD-HASH] with plaintext [REDACTED-PASSWORD].
- Pre-Linux gate in the reference internal Gateway SWFL 0000245C 130_026.001:
  callback 0xDDBC0 compares state bytes at 0x4005A524 and 0x4005A525 and requires
  0x60 and 0x15 for activation value 1; otherwise internal F5 becomes NRC 0x7E.
  Status/subfunction 3 takes another branch. There is no explicit SecurityAccess
  in the Linux handler.

Your F101 reports 130_008_003 (HWEL 000019F8 04.02.01, FLSL 0000246E 130.08.03,
BTLD 00001ABA 130.08.01, SWFL 0000245C/D/E 130.08.01, SWFL
0000246D/2465/2466/225D/225F/2467/2469 130.08.03, SWFL 000022C4 130.08.01,
IBAD 0000246A 130.08.03, CAFD 00000DED 03.15.28). Our bytes are 130_026_001, so
we lack the exact 130_008.003/130_008.001 files and the missing reports 28, 28a,
28b, 28c and 38. We do not know whether the same F028 routine, gate, debug
manager, sshd, USB-Ethernet rules and root hash exist on 130_008.003. That is
the central question for us.

Could you send privately whatever is shareable:

1. Reports 28, 28a, 28b, 28c, 38 and all newer ones, plus any scripts, JSON,
   Ghidra/REA snapshots or evidence files they reference.
2. The exact 130_008.003/130_008.001 bytes if available: SWFL 00002465 (EVFS),
   SWFL 00002466 (AFS), FLSL 0000246E 130_008_003, SWFL 0000245C/245D/245E
   130_008_001 and the other SWFLs from the 23-record F101 list, or the exact
   PSdZData/ISTA build that contains them with hashes. If you do not have them,
   please say so.
3. Raw files from your tests: F101 PCAP ECU63_HSFZ_read_current_svk_01.pcapng,
   HU01_ENET_linkcycle_01.pcapng, HU01_ENET_nmap_top1000_01.pcapng, the targeted
   nmap XML, any newer PCAP/PCAPNG/logs/dmesg/lsusb/DLT/UART or boot log, and the
   exact commands used.
4. A full record of every hardware test, especially any USB-Ethernet adapter test
   in the center-console/armrest USB port that reported "USB not recognized":
   adapter brand/model/chip/revision, USB VID:PID, physical port, cable and
   laptop side, interface names, IP/MAC/link state, and exact order relative to
   F028 (was F028 sent at all, before or after plugging?). What was expected and
   what was observed? Also any positive result: did something enumerate, which
   driver bound, did port 22 answer?
5. The root hash on 130_008.003 (or the full shadow line), and whether any SSH
   login ever succeeded on EntryNav 1; if not, please state "never tested". Also
   exact sshd config, PAM, udev rules, startNET and firewall files if you have
   them from 130_008.
6. ECU 0x63 and gateway facts: how you discover the gateway/HU IP in a session,
   what 203.0.113.104, 203.0.113.131 and 203.0.113.129 were in your captures,
   whether 6811 is the HU or the gateway, and why TCP 22 answered RST/ACK.
7. Bench status and hardware measurements: do you have a bench EntryNav 1, a
   DUB-E100 or AX88772B, UART wiring, a power supply, and what can you run on the
   unit? What exactly have you tested: maintenance Telnet, UART/57600, Tegra RCM,
   USB updater/recovery, earlystarter Startusbrecovery (110 branch), Apple auth
   chip/I2C 0x10, partitions/flash, or any commercial tool? Please mark each item
   as measured, confirmed by file, inferred, or unknown.
8. Please also pass the questions to your DeepSeek agent or answer them yourself:
   - On exact 130_008.003, does vmostcdcfb still contain RID 0xF028? Table
     address, entry bytes and handler addresses? Does debug_mode_manager exist
     and what version/mode? Are earlystarter, sshd, PAM, firewall and udev rules
     identical or changed?
   - Does Gateway/Maincontroller 245C/245D/245E 130_008.001 apply the 0x60/0x15
     gate? What are the SID 0x10 and SID 0x27 messages, session 0x60, security
     level 0x15, seed/key algorithm, timing and any measured values? Is F028
     reachable in the default session? What NRC comes from each layer on
     rejection?
   - What is the exact root hash on 130_008.003? Has anyone logged in? If the
     password is unknown, which write paths exist for /etc/shadow,
     /root/.ssh/authorized_keys, sshd_config, PAM or the firewall switch?
   - USB-Ethernet: which chips/VID:PIDs does 130_008.003 support, does the port
     work as USB host before/after F028, and what is the order (F028 then adapter
     or adapter then F028)? Why would an adapter not be recognized?
   - What is the exact flash/partition layout, backup/recovery and dump method,
     and what is measured on the board versus inferred?
   - Apple auth chip status, I2C bus/address, USB port role, H.264/display/focus
     path, ALSA/JACK routing, microphone and iDrive/steering/touch input. Which
     of these have been executed, not just read statically?
   - What is the shortest single next test on a bench EntryNav 1 with 130_008.003,
     with expected positive/negative evidence and abort condition? What can be
     done read-only on a car?
   - What do you need from our side? We can send our 130_026.001/130_016.001/
     010_006_019 extracts, the UDS client, the verifier and docs, or diff your
     130_008 files against ours.

On our side, we are preparing a laptop with the same tools and will connect to a
2018 F31 LCI 316d. Plan: clone the project repo, run the static verifier (11/11),
then read-only over ENET: capture a baseline, discover the gateway/HU link-local
address from capture/ARP, send UDS 22 F1 01 (F101), store raw bytes and PCAP with
SHA-256, and note the car's map version page (ROUTE/WAY/EVO). No F028 enable, no
adapter experiments and no writes on the daily car until a backup/recovery path
and the 130_008 gate are understood. Please correct this plan and give the exact
laptop network settings and commands you use.

For every answer, please mark evidence as measured, confirmed by file, inferred or
unknown, and give file name/size/SHA-256 plus offset or line where possible. If
something cannot be shared, say why and give the next-best evidence (hash, excerpt,
exact addresses). Please do not post VIN, credentials or private data publicly;
send them privately.

Thanks. A file manifest with sizes and SHA-256 for everything you send would be
ideal. If easier, send one archive and a short text answer.
