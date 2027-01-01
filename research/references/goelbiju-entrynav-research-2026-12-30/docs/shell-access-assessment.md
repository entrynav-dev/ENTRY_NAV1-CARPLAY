# EntryNav1 shell access: route assessment and current test plan

**Date:** 2026-12-29 (updated 2026-12-30)

**Target context:** owner-authorised 2015 BMW 318d HU_ENTRYNAV (EntryNav1,
Magneti Marelli/NVIDIA).
The owner's read-only SVK is now confirmed: HWEL `00001703` `004.002.001`,
BTLD `00001ABA` `130.026.001`, CAFD `00000DED` `003.015.041`, with EVFS
`00002465`, AFS `00002466` and APPKERN `0000246D` at `130.026.001`.
Version-specific conclusions below still name the branch they came from.

## Bottom line

**This project has not reproduced the chain on hardware; our car remains stock.** Two developer reports now describe success on matching 130.026.001 units: the original bench unit and a second F31 car. On both, EVFS `00002465` was modified and flashed through raw HSFZ/UDS while retaining the stock SWE descriptor and accepting a temporary `CheckMemory` mismatch. The stable state is stock `debug_mode_manager-3.9.0` plus a two-byte `/var/opt/firewall/switch` value `04 86` and root SSH over ENET.

The second-car handoff adds two operational facts: the raw flash overwrote vehicle-specific `/coding` and the SVK record. NCD/CPS and `/coding` had to be restored from a pre-flash backup; the F101 SVK entry remained a placeholder. The display stayed dark until residual flash/CommunicationControl state was cleared. Our builder reproduces the second car's hardware-tested SWFL (`2e575f98…`) exactly. Our own car, a brick-recovery path and cold-power persistence remain untested. A [stock-restore method](evfs-stock-restore-2026-12-30.md) and offline kit checker are now documented, but the stock reflash still needs bench execution. See the [second-car assessment](evfs-second-car-handoff-2026-12-30.md) and [psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md).

The E-Sys question is resolved: **E-Sys was not required** for version alignment or programming authorisation. The units already had the exact 130.026.001 inventory. The raw flash itself overwrites `/coding` and the SVK record; the second car restored NCD/CPS and `/coding` from its own backup without E-Sys, while the first used E-Sys for the PDU trace and CAFD/SVK repair. The patched EVFS was written by a raw HSFZ/UDS client using L3 SecurityAccess from the BTLD `00001ABA` key. Our car's relevant inventory matches. E-Sys/SVKManager is still the tool named for the remaining F101 `TYPE_46` placeholder after coding restore. See [psdzdata-verification-2026-12-30.md](psdzdata-verification-2026-12-30.md).

If the EVFS result does not reproduce, the direct USB-Ethernet test remains useful for DLT/UDS observation: code `TRACE=01`, attach the matching DUB-E100 to the armrest USB port, and measure what binds on `192.0.2.2`. That is a recon test, not an expected shell: firmware disassembly says `TRACE=01` enables the hybrid firewall and DLT, not `sshd`. The most credible software attack surface in that case is the **KISU update/recovery staging path**, not F028 and not a generic NBT exploit. The official 110-branch `post_inst.scr` has a concrete root-level file-selection pattern; whether an attacker can place a file in the staging directory on a stock signed unit is still unknown.

The cracked DES password is useful, but only after reaching a login prompt or enabling `sshd`. It does not itself open a route. It should also be verified against the target branch: the cross-check verified the hash against 130.016.001/130.026.001 shadows, while 010.006.019 uses a different `root` hash.

## 1. What is settled

| Claim | Status | Evidence |
|---|---|---|
| Ordinary ENET/OBD route exposes no shell before modification | Measured, plain field mode | Full TCP scan returns zero open ports; only gateway-routed HSFZ/UDS on gateway TCP 6801 works. Developer evidence claims debug-patched software changes this; not yet verified on our car. |
| F028 is not available in Default/Extended sessions | Measured on 110.x, 130.011 and F25 | `31 01 F0 28 01` returns `7F 31 7E`; `31 03 F0 28` is a read-only status check. |
| There is no offline seed/key shortcut for F028 | Strong static evidence | Gate is session `0x60` plus SecurityAccess level `0x15` (selector 5, RSA-1024/e=3). L5 private key is absent from tested PSdZData/E-Sys; L3/L4/NCD keys are separate. |
| TRACE/HUTR is not a hidden debug switch | Static, cross-checked in two debug_mode_manager versions and live-coded on 130.026 | CAFD `00000DED` group `3004`, byte `0x30040B`: `00` plain field, `01` external tracing -> hybrid field, `02` internal tracing -> plain field. SSH remains off. |
| Root password alone is insufficient | Logical consequence + firmware | `sshd` is stopped/off in normal and hybrid field modes; network firewall also blocks SSH outside debug. |
| KeenLab rooted EntryNav1 over USB | **Not supported by the supplied paper** | The paper's root chains and CVE details target NBT `hu-intel` (QNX/Intel). HU_ENTRYNAV appears in their test-fleet table (an X1, MV/TV-130.006.007), but no EntryNav-specific exploit or root result is shown. Do not rely on the recurring issue comment that says otherwise. |
| A single public exploit transfers from NBT/NBT Evo | No | NBT USB-Ethernet is QNX and uses different services; the 2019 nav-update bugs are in NBT's `manage_upd.nzdf`/`apnnavc`. Only the general methodology transfers. |
| Tegra generation and the Fusée Gelée route | Earlier notes alternated between T20 and T30 | The exact 130.026.001 kernel selects `CONFIG_ARCH_TEGRA_2x_SOC=y`, supporting a Tegra 2/T20-family unit. The second developer's public 110.x teardown identifies that separate unit as Tegra 3/T30 and found no async UART on its baseboard. Hardware details must be matched to the branch; for our 130.026.001 kernel, a pre-shell RCM route is not established. |

Primary public sources: [Xander's repo](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering), [issue #1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1), [merged cross-check PR #3](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/pull/3), the [Reddit thread](https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/), the [first developer's public implementation](https://github.com/BimmerSLO/entrynav1), and the [second developer's public hardware teardown](https://github.com/lerngaertenforchheim/bmw-entrynav1--entrynav-reverse-engineering).

## 2. What the uploaded documents actually add

### EntryNav reference PDF

The 146-page file is `Technical_Specifications_EN2`, BMW EntryNav RFQ, ref. `BMW_LH_HU_Entry_Nav`, revision 1.00, dated **22 May 2015**. It is a proposal/specification, not a production service manual or pin-level schematic of every shipped variant.

Useful proposals in it:

- Logic Core / daughter board: NVIDIA ESoC3-class CPU, 1 GB DDR2, 512 MB SLC NAND.
- Main board carries the secondary microcontroller (NXP/Freescale MPC5668G) and vehicle interfaces.
- Three USB 2.0 host controllers/ports; the design lists host functions, not a gadget role.
- The optional harness “Debug UART” is the **MPC5668's UART via a MAX3221E RS-232 transceiver**, not the Tegra console.
- Three UARTs, three USB controllers and one JTAG interface are listed among signals crossing the daughter-board/main-board connector. This supports the teardown conclusion that a Tegra console/UART or recovery USB0, if exposed, must be sought on the compute module/card edge rather than the accessible baseboard headers.
- The section describing a 230-pin MXM-style DB-MB connector shows a picture, not a published pinout. There is no Tegra UART pin number, FORCE_RECOV strap, or USB0 test point in the extracted text.

### `MM_RED_BMW_EntryNAV_REV1.pdf`

This is a two-page Magneti Marelli EU declaration of conformity dated 7 June 2017: product EntryNav, type EN2, HW D5, SW `Tegra_D5`. It is regulatory paperwork. It contains no hardware map, exploit information, or shell-enabling detail. It also should not be used to infer that a 2015 EN1 vehicle unit is identical to the 2017 EN2 revision.

### KeenLab 2018

[Experimental Security Assessment of BMW Cars](https://keenlab.tencent.com/en/whitepapers/Experimental_Security_Assessment_of_BMW_Cars_by_KeenLab.pdf) is relevant for the architecture and attack-surface pattern. Its demonstrated local/remote root chains are on HU_NBT (`hu-intel`, QNX): USB-Ethernet exposure, a signed diagnostic tunneling TOCTOU, and an unsigned navigation-update parser overflow. The paper deliberately withholds technical exploit detail. It is not an EntryNav1 exploit recipe.

### Cai / Black Hat 2019

[0-Days and Mitigations](https://i.blackhat.com/USA-19/Thursday/us-19-Cai-0-Days-And-Mitigations-Roadways-To-Exploit-And-Secure-Connected-BMW-Cars-wp.pdf) gives useful NBT detail: a D-Link USB-Ethernet adapter reached internal services, a diagnostic tunneling routine used `/dev/shmem/tunneling`, and `apnnavc` parsed `manage_upd.nzdf` without bounds checks. The software stack, file formats and vulnerable binaries are NBT-specific. They support prioritising EntryNav's own USB/update parsers, not replaying NBT payloads.

## 3. New static evidence from the official 110-branch update

I downloaded only BMW's public software-update files into a separate offline analysis workspace and inspected them there. No payload was executed or installed. Those BMW binaries and their extracted contents are intentionally **not** redistributed in this repository; the hashes and static observations below are the evidence record.

### 3.1 `earlystarter` and the dormant USB-recovery/sshd routine

Artifact: `SWUP_00002452_110_005_010.bin` from public `UPD07041.bin` / `UPD07032.bin`.

- `bin/earlystarter` is an ARM EABI5 ELF, SHA-256 `ba8d16883a66caf208bebc0b8991534f4c0c37696801a1bd530391afb41f35d2`.
- It contains an exported function `Startusbrecovery` at `0x9f64`.
- If called, it forks, sleeps 30 seconds, checks `/dev/sda`, loads `.../kernel/drivers/usb/host/ehci-hcd.ko`, then `execl("/usr/bin/sshd", "/usr/bin/sshd", "-D", NULL)`. That would launch an SSH daemon from the recovery path.
- **But a call-site scan of `.text` found no branch to `0x9f64`**, and the only literal pointer to it is its dynamic-symbol entry, not an in-binary function-pointer table. It is not called from `main` in this build. Other exported helpers are similarly unreferenced. The practical reading is: dormant/exported recovery helper, not a stock boot trigger.
- This is 110.005.010, not proof of what the 110.003.005 or 130.x `earlystarter` does. The exact binary from the target SWFL must be checked before drawing a conclusion about that car.

This is a good example of why “the binary contains `sshd`” is not enough. The call graph and the build version matter.

### 3.2 `post_inst.scr`: a real privileged staging boundary

The same official boot-config package contains a root post-install shell script. It does this repeatedly:

```sh
INSTALLED_EARLY_STARTER_ABSOLUTE_PATH=$(/bin/find /aufs/kisu/install_area/ -type f -name earlystarter)
...
/bin/cp -p $INSTALLED_EARLY_STARTER_ABSOLUTE_PATH /bin/earlystarter
```

and similarly copies/selects files named `wait_start_bootwart.sh`, `bootwart-vmost-signal.service`, `load-cddriver.service` and `15034A.xml` from `/aufs/kisu/install_area/`.

Implications:

1. If attacker-controlled content can be placed in the KISU staging area under those names, the post-install script would copy a chosen `earlystarter` into `/bin` or a chosen unit into `/lib/systemd/system`, i.e. a direct root-code/persistence primitive.
2. The official SWUP is covered by an outer RSA/SHA-256 signature, so changing this official archive is not a stock attack. The open question is whether an earlier extraction, archive, USB-file or recovery path lets a file reach `install_area` before this script runs or before recovery chooses a script to execute.
3. Unquoted command substitution alone is not automatic shell-metacharacter execution. Word-splitting/glob/option tricks are possible, but the stronger and simpler target is getting a same-named malicious file into the staging directory.
4. The exact `/sbin/kisurecovery` binary is now available from the matching EVFS. It runs as root and contains `/usr/bin/timeout -t 120 /bin/sh`, `ExecuteScript` messages, `system()`, staging paths and overlay-selection code. The inputs that select script names and the trigger conditions have not yet been fully traced. This is no longer a missing-binary question.

This update path was the leading non-hardware candidate before the developer's
EVFS result. It remains a strong secondary route, especially if the EVFS bench
test fails. It is also the one most likely to brick a daily driver, so validate
only on a spare or after a proven full restore.

### 3.3 `dlt-daemon` license metadata

The 110-branch HMI license file lists GENIVI `dlt-daemon`, `dlt-system` and DLT adaptor, with copyright years through 2014/2015. That confirms an old DLT 2.x-era daemon, but not its exact version. The target binary/protocol response is needed before deciding whether any historical CVE applies.

## 4. Route scorecard

| Route | What is known | Decisive next test | Verdict |
|---|---|---|---|
| Modified EVFS direct flash + debug-manager patch | Two developer reports document successful raw-UDS EVFS flash/finalize on matching 130.026.001 units. The second car restored its overwritten NCD/CPS and `/coding` from a pre-flash backup and fixed a dark display by clearing residual flash/CommunicationControl state; the F101 SVK entry remained a placeholder. E-Sys was not a prerequisite. Our stock EVFS/manager hashes, L3 key and offline restore-kit checker are verified. Our builder reproduces the second-car `2e575f98…` image; the first developer's public builder reproduces a separately bench-tested `a44b39…` image. | Read our own car's F15A, back up its coding, capture the original switch and execute the [stock-restore method](evfs-stock-restore-2026-12-30.md) on a spare. Test cleanup, final CheckMemory, cold power and the F101 placeholder. | **Two developer units reported; our own car and recovery remain unproven** |
| Enable F028 to get debug/`sshd` | Correct gate is session 0x60 + L5 RSA signing, not ordinary coding; no offline key | Only genuine online ISTA/AOS could test backend authorisation | Closed for an owner with offline tools |
| Find a CAFD debug flag | Only TRACE=01 -> hybrid; no DEBUG_/SSH/Linux function exists in CAFD 00000DED | None; do not search further in CAFD | Closed |
| Code TRACE=01, plug DUB-E100, use direct Ethernet | Firewall profiles and ASIX rules are static; binds unknown | Fallback if EVFS bench path stalls: scan 192.0.2.2, capture DLT, identify 3804/3806/48925 | Recon only; no longer an SSH prerequisite |
| Exploit DLT on 3490 | Old daemon, unauthenticated control channel. CVE-2020-36244 is a ring-buffer overflow before 2.18.6, but reachability from a remote client is not established | Fingerprint daemon version; reproduce on local ARM/emulated build | Research lead, not a proven remote exploit |
| Exploit 48925 speech/DSI or 3804/3806 | Unknown services; DSI/BeComm strings and root process are in the stack; no request-to-`system()` mapping | Confirm bind, protocol and process ownership from exact rootfs | High-value secondary target if live-open |
| Signed SWUP parser / KISU extraction | Exact root-owned agent extracts SWPC entries to `/tmp/kisu/control_command_chk/` using libarchive `0xE7` and prefix-plus-raw-path construction, omitting secure traversal/symlink flags. The name filter and pre-verification ordering remain untested. | Isolated archive/filter harness, then a restorable bench; no vehicle package | **Strongest userspace root-write candidate; not yet proven** |
| KISU recovery | Exact `/sbin/kisurecovery` is available and runs as root; script execution and overlay/staging logic are present | Trace script-name selection and recovery-trigger inputs on a bench | **Promising second KISU primitive; unproven** |
| Malformed USB filesystem/media / kernel bug | Exact 130.026.001 kernel/module confirmed affected by CVE-2012-2319 and lacking stack protector/KASLR; HFS+ is mounted read-only on USB insertion. Exploit and kernel observability are unresolved. | UART-equipped spare or emulated ARM32 test kernel; TRACE/DLT is not a kernel console | **Confirmed vulnerability; parked pending instrumentation** |
| Card-edge UART or RCM | Manual puts UARTs/JTAG/USB0 across the module edge; no public pinout; SoC generation uncertain | Identify SoC and test points on a spare module | Hardware fallback; possibly easiest with physical access, but risk/reward must be understood |
| Test cracked password | Useful only at a login service; branch-specific shadow must match | Try after a shell/`sshd`/login path exists, not before | Do not treat as an entry route |

### DLT caveat in more detail

CISA rated CVE-2020-36244 9.8 and described it as remotely exploitable. The original [dlt-daemon issue #265](https://github.com/COVESA/dlt-daemon/issues/265) describes a heap overflow in `dlt_buffer_push3`/`dlt_buffer_write_block` when an oversized message is placed in the client ring buffer. In the v2.18.5 source I inspected, that buffer is used for messages the daemon is holding while no TCP client is consuming, or while draining buffered data. TCP clients normally act as log consumers and control-request senders; log producers use local IPC. I did not find a one-packet TCP client path that supplies the oversized message directly. Therefore:

- `3490` is excellent for leaking internal logs and fingerprinting; obtaining an unauthenticated `GET_SOFTWARE_VERSION` is safe and useful.
- Do not fire public CVE payloads or fuzz the daemon on the car. First identify the exact version and model the trigger against a local build.

## 5. Direct-Ethernet fallback test (if the EVFS route is unavailable)

### Preconditions

1. Read and record the car's HWEL, BTLD, CAFD version and full SWFL list. Do not assume Xander's F31 is the same branch as your 318d.
2. Back up the current HU NCD/coding. Confirm it is for `HU_ENTRYNAV` address `0x63`.
3. Read CAFD `00000DED` group `3004`, byte `0x30040B`.
   - `01` (`ext_tracing`): hybrid is already coded; no write needed.
   - `00`: only a controlled, backed-up NCD coding change of this byte to `01` is relevant. Normal coding is `10 41` plus level `0x01`; it is not F028.
   - `02`: stop and report; reference binaries treat it as plain field.
4. Use stable vehicle power. Coding is already known to be reversible from the live 130.026 report, but this is your daily car; take the usual battery-support precautions.

### Adapter and host network

- Plug the DUB-E100 (or an AX88772B adapter) into the **armrest USB media port**, not the OBD port.
- Use a Linux host if possible; otherwise verify macOS enumerates the ASIX adapter. The HU loads `asix.ko` and names the interface `usbDLink0` only in a mode that enables it.
- Put the host Ethernet adapter on `192.0.2.1/24`, no default gateway. Never bridge it to Wi-Fi or your LAN.
- Example on macOS (replace `enX`):

```sh
networksetup -listallhardwareports
sudo ifconfig enX inet 192.0.2.1 netmask 255.255.255.0 up
ifconfig enX
netstat -rn
```

### Probe and capture

From the repository root:

```sh
python3 tools/hu_direct_probe.py preflight
python3 tools/hu_direct_probe.py scan --preset all-known --grab
python3 tools/hu_direct_probe.py dlt-version
python3 tools/hu_direct_probe.py dlt-capture --seconds 30
```

The tool is standard-library-only and tested against mock services. `scan` only performs TCP connects (optional passive banner read). `dlt-version` sends exactly one well-formed DLT `GET_SOFTWARE_VERSION` (service `0x13`) control request and saves the whole returned stream. `dlt-capture` is passive. Reports go to `reports/private/`; treat them as vehicle data.

### How to interpret it

- **3490 open:** DLT reachable. Capture startup logs and the version response. This likely gives useful internal names/paths, but no shell by itself.
- **3804 and/or 3806 open:** new application surface. Capture only passive banner/initial bytes first. The owning process must be identified from the rootfs.
- **48925 or navigation/conn ports open:** important finding. Fingerprint protocol and process; do not send fuzz cases to the running car.
- **22 open in TRACE=01:** contradicts the static hybrid profile. Save proof; only then is trying the known root password reasonable.
- **Everything closed:** first check that the adapter enumerated and `192.0.2.2` ARPs/is reachable at L2. “Allowed by firewall” does not prove a listener is bound to that interface. Absence of open ports does not prove hybrid is useless, but it removes the network route as an immediate priority.

## 6. The firmware work that actually decides the exploit paths

Once exact SWFL containers are available, extract only copies, offline. The key questions and files are:

1. **`dlt-daemon`:** exact version string/build ID and `dlt.conf` (TCP enable/port, configured ring size, logstorage); compare its code with the vulnerable functions. Also extract `libdlt.so.2` if the daemon binary is stripped and has a version symbol.
2. **Network services:** `debug_mode_manager` and all `fw-*-mode-v4` profiles for your branch; find which binaries call `bind()`/`listen()` on 3490, 3804, 3806 and 48925. The firewall rule proves only that packets are allowed.
3. **Speech/DSI:** `/opt/speech/Speech`, `ConnStarter`/`Connectivity`, DSI service libraries and any `CHBJobExecutor`. Determine whether remote message handlers can reach a process, file or shell primitive.
4. **KISU update/recovery:** `/opt/system/bin/kisuswman`, `kisuswagnt`, the recovery executable, systemd units and scripts. Map:
   - how a USB file is selected and verified;
   - what is extracted and with which path sanitisation;
   - what `install_area` and `active_area` are, who can write them, and when the recovery script runs;
   - whether a signature check covers the entire payload or only metadata.
5. **Exact `earlystarter`:** confirm whether `Startusbrecovery` has a caller in your build, not in the newer public update.
6. **Authentication:** `/etc/shadow`, `/etc/ssh/sshd_config` and PAM configs; verify whether your cracked DES plaintext matches the exact shadow on your unit. Do not publish the plaintext.

Useful public extraction references already found by other researchers: [entrynav1-carplay static analysis](https://github.com/mahmoodali-01/entrynav1-carplay/blob/main/docs/STATIC-ANALYSIS.md) and [EntryNavLab](https://github.com/salihsavuran/EntryNavLab). The 130.026 rootfs is readable offline (LZMA/UBI/UBIFS); signed does not mean encrypted. The exact 110.x/130.008 binary may differ, so always match version and record hashes.

## 7. Recommendation

1. **Use the two developer runs as the working protocol.** Raw HSFZ/UDS, L3 programming auth, F15A auto-read, captured EVFS recipe, post-flash cleanup and coding restore are documented. The BTLD `00001ABA` L3 key has passed the captured-response self-test.
2. **Use the exact PSdZData/SWFL set and a matching builder.** EVFS `00002465` `130.026.001`, the stock manager and patch bytes are verified. Our builder reproduces the second car's hardware-tested SWFL, while the first developer's public builder yields the separately bench-tested `a44b39…` variant. Do not use another EVFS version or the superseded `7cb624db…` candidate.
3. **Do the EVFS experiment only on a spare with a restore path.** The initial flash is boot-critical, accepts a check mismatch, overwrites vehicle-specific coding and can leave the display dark until cleanup. Take an NCD/CPS + `/coding` backup, restore it, verify the full menu and CheckMemory, and test cold power. Do not treat the daily car as a test bench.
4. **If the flash route is unavailable, pursue KISU first.** The exact agent has a concrete root-owned pre-verification extraction candidate; validate its entry filter and ordering in isolation. HFS+ is parked pending a kernel-observable bench. The TRACE=01 direct-Ethernet recon remains a logging fallback, not a shell.
5. **Keep credentials and exact unpublished exploit artifacts private until a real login is independently confirmed.** Then verify the password against the exact target shadow and reduce SSH exposure on the bench.

## 8. Repository artifacts and data handling

- [README](../README.md) — project status and index.
- [identifying-your-unit.md](identifying-your-unit.md) — how to read the installed HWEL/BTLD/CAFD/SWFL inventory and what tooling is needed.
- [evfs-second-car-handoff-2026-12-30.md](evfs-second-car-handoff-2026-12-30.md) — the second successful-car report, coding restore, display cleanup and corrected image build.
- [research-log.md](research-log.md) — dated running record of work and open questions.
- [hu_direct_probe.py](../tools/hu_direct_probe.py) — direct-interface scan, DLT version request, DLT capture.
- [test_hu_direct_probe.py](../tests/test_hu_direct_probe.py) — offline tests, including a mock DLT daemon; all six pass.
- [test_evfs_patch_builder.py](../tests/test_evfs_patch_builder.py) — synthetic tests for the UBIFS index-branch update.
- [entrynav1-recon](../third_party/entrynav1-recon/README.md) — attributed copy of the MIT-licensed read-only ENET recon tool used to read the SVK.
- `reports/private/` — destination for live test output; ignored except for a placeholder. Do not commit raw captures without reviewing them for VIN, serial numbers and other vehicle identifiers.

Deliberately excluded from Git: downloaded BMW update archives, extracted firmware, proprietary binaries, PSdZData, credentials, NCD/FA/SVT backups, and live vehicle captures. The official UPD07041/UPD07032 files used for the `earlystarter` and `post_inst.scr` observations were analysed only as separate local copies.
