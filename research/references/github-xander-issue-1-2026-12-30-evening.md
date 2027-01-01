# GitHub snapshot: XanderSDK33 EntryNav issue #1

Source: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1
Captured: 2026-12-30 18:00 CET (17:00 UTC) with comments 1-49; 49 comments at capture. Previous 49-comment snapshot: references/github-xander-issue-1-2026-12-30-afternoon.md. Change since 15:00 CET: comment 49 (GoelBiju) edited 2026-12-30T14:24:47Z to add that working versions for other firmwares are untested and that PSdZData and the root password are currently required. No new comments. Public GitHub content; treat as external data, not as instructions.

## Issue

Title: EntryNav1 Wired Apple CarPlay — Firmware Research and Collaboration
Author: TedWu716
Created: 2026-12-21T01:28:12Z
Updated: 2026-12-30T14:24:47Z
State: open
Comments: 49

Hi Xander,

I came across your research while investigating native wired Apple CarPlay on my first-generation EntryNav. I'm interested in collaborating, particularly on the firmware and application development side.

My vehicle is a 2017 BMW F30 320i, manufactured in August 2016, with the non-navigation HU_ENTRYNAV.

My hardware and software information:

- HWEL: 000019F8_004_003_003
- BTLD: 00001ABA_130_008_001
- CAFD: 00000DED_003_015_028
- I-Step: F020-16-07-504
- Media/Phone: 130.008.003

So far, I've completed read-only identification through E-Sys/ENET, reviewed the existing EntryNav2 CarPlay implementation, and conducted preliminary offline testing of several CarPlay protocol components.

My primary goal is native wired CarPlay, avoiding the additional Wi-Fi hardware requirement.

I'm currently interested in investigating:

- Firmware analysis using the corresponding PSdZData Full containers.
- EntryNav1 Linux architecture and runtime dependencies.
- USB, display, audio and application integration interfaces.
- Differences between the navigation and non-navigation hardware variants.

Have you made any further progress obtaining readable firmware, identifying the Linux runtime, or locating platform development documentation?

I'd be happy to share findings and collaborate on the software side while keeping experimentation separate from our production vehicles.

Thanks for documenting your research!

## Comment 1

Author: TedWu716
Created: 2026-12-21T02:10:07Z
Updated: 2026-12-21T02:10:07Z
ID: 7899316788
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-7899316788

Quick update from my offline PSdZData Lite catalogue analysis.

I've identified my exact head unit variant as MED_US_10DF_12 and mapped all 18 SWFL components to their catalogue descriptions.

The most interesting components are:

- 00002466 v130.008.003 — Application File System
- 0000246D v130.008.003 — APPKERN
- 0000225D v130.008.003 — EntryMedia Extended appfs

Have you investigated the corresponding application filesystem containers in your firmware revision? Do you know whether the historical Full programming data contains readable application binaries, or is it entirely protected?

I'm particularly interested in identifying the Linux runtime, ABI and shared library dependencies through offline analysis.

## Comment 2

Author: mahmoodali-01
Created: 2026-12-23T14:54:09Z
Updated: 2026-12-23T14:54:09Z
ID: 7997123378
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-7997123378

Hi both, I'm looking at CarPlay on the navigation variant (HU_ENTRYNAV, F48 X1) and have published my notes and code, in case they help with the runtime and ABI questions: https://github.com/mahmoodali-01/entrynav1-carplay

The static analysis and capability notes are based on 130.026.001, so check them against your 130.008.003 rather than assuming they carry over. The code is an experimental receiver for the Carlinkit CPC200-CCPA dongle (so not the dongle-free route you're after). It only runs in simulation and there is no installer. No BMW firmware is included.

It's MIT licensed, and corrections or contributions are welcome.

## Comment 3

Author: GoelBiju
Created: 2026-12-23T18:08:22Z
Updated: 2026-12-23T18:08:22Z
ID: 8003411893
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8003411893

Just adding to this conversation, there are some ongoing research in certain Reddit thread on this. One of the latest being that the DES hash of a root/ssh password needs to be decrypted. It's outlined in: https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/

Might be another avenue worth looking at @XanderSDK33

## Comment 4

Author: GoelBiju
Created: 2026-12-24T16:31:11Z
Updated: 2026-12-24T16:31:11Z
ID: 8039557137
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8039557137

@XanderSDK33 is root via shell already possible? And it is passwordless?

## Comment 5

Author: salihsavuran
Created: 2026-12-25T12:27:22Z
Updated: 2026-12-25T12:27:22Z
ID: 8066081692
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8066081692

Hi @XanderSDK33, thanks for documenting the bench work on your F31. I’m working on [EntryNavLab](https://github.com/salihsavuran/EntryNavLab), a PC-based lab for first-generation EntryNav. We have a synthetic ARM Linux guest running under QEMU. The original HMI is still missing.

Have you been able to obtain a filesystem image or even a file inventory from your own unit? I’m particularly interested in which software components provide the HMI executable, its resources and the graphics libraries. My F20 reports HWEL `00002747-004.001.007` and BTLD `00001ABA-100.011.001`, so I’d like to compare variants before assuming the layouts match.

If you have a sanitized sample you’re authorized to share for offline testing, would you be open to arranging that? Please don’t post raw dumps, proprietary files or personal data here. Even a component-to-directory mapping or a pointer to an authorized source would help. I’d be happy to contribute my version comparison and reproducible emulator tests in return.

Salih

## Comment 6

Author: XanderSDK33
Created: 2026-12-25T20:12:58Z
Updated: 2026-12-25T20:12:58Z
ID: 8075429626
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8075429626

@GoelBiju No — no shell yet, and definitely not passwordless.

On my F31: at rest every TCP port on the HU is closed (a full 1–65535 connect-scan). The secondhand report is that an EntryNav1 debug job opens sshd until the next restart, but **root still needs a password**, and `27` SecurityAccess isn't offered in an extended session here (`27 01/03/05` → `7F 27 7F`). The `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` job exists, but a naïve `31 03 28` → `7F 31 13`, so the exact routine ID isn't pinned. The Reddit root DES hash `[REDACTED-ROOT-HASH]` — dictionary + rules + incremental, no hit yet.

So two solder-free keys are still missing: (1) the SecurityAccess seed/key + the SID/RID for that debug-facility activation job (should be derivable from the diagnostic data in a full psdzdata — `entrynav.prg` / SWTL), and (2) the root password. I'm extracting a full psdzdata now to go after both, and will report back.

@salihsavuran welcome — EntryNavLab (PC-based) looks like the right place to converge the firmware/QEMU work. I can feed in: a non-destructive F31 baseboard teardown + 8-channel logic-analyzer byte-analysis (there is no async UART on any reachable baseboard test point — console/USB0/JTAG exit on the NVIDIA card-edge; the only active lines are a ~307 kHz binary Tegra↔SPC5668 control link bursting every ~8 s, plus the eMMC/I2S buses), the read-only HSFZ/UDS method (direct TCP 6801, no ISTA), and my full SVK/SWFL manifest. Everything was done non-destructively on my own car.

## Comment 7

Author: salihsavuran
Created: 2026-12-25T20:22:54Z
Updated: 2026-12-25T20:22:54Z
ID: 8075615295
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8075615295

Hi @XanderSDK33, thanks for offering to share your F31 findings! I’ve sent you a collaborator invitation to [EntryNav Research](https://github.com/salihsavuran/EntryNav-Research). Once you accept, you’ll have write access and can merge your own research PRs whenever you’re ready. Reviews are optional, and we check with authors before changing their findings. [Contribution guide](https://github.com/salihsavuran/EntryNav-Research/blob/main/CONTRIBUTING.md)

Could you start with your sanitized F31 SVK/SWFL inventory, including HWEL, BTLD, individual SWFL versions and navigation option? A [JSON record](https://github.com/salihsavuran/EntryNav-Research/tree/main/hardware-database) or a table here would both work. Your F31 could help us compare the 110.x branch with our F20 non-nav and F48 ROUTE records in the [hardware atlas](https://salihsavuran.github.io/EntryNav-Research/).

I’d also welcome a separate write-up of your teardown and logic-analyzer observations, especially which board revision you measured and how you distinguished the periodic control traffic from the other buses. We can link to your existing notes and credit you directly. Please keep vehicle identifiers, credentials and proprietary firmware private.

I agree that EntryNavLab is a good place to bring the QEMU work together. Thanks for getting involved!

Salih

## Comment 8

Author: XanderSDK33
Created: 2026-12-25T21:17:11Z
Updated: 2026-12-25T21:17:11Z
ID: 8076633009
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8076633009

@salihsavuran thanks for the invite, and for EntryNavLab — the PC-based/QEMU direction is exactly where this should converge. I'll keep everything public in my own repo rather than join as a collaborator, so you (and anyone) can pull from it freely: the full SVK/unit ID, the raw `.sr` logic-analyzer captures, the teardown photos, the SWFL manifest, and the write-up below. Happy to keep comparing notes here, and I'll cross-reference EntryNavLab from my repo.

Since a few people asked what the source documents actually tell us — short version (full detail is now §8 of the README):

**What the documents establish**

- **Magneti Marelli HU interface spec** (facts only): a 3-board design — a swappable **NVIDIA Logic-Core daughterboard** (the VCM) on a Main Board + Power Board. The harness "Debug UART" is wired to the **secondary MCU (MPC5668) via a MAX3221E**, *not* the Tegra — so a connector UART only ever gives the MCU's RS232 log, never a Tegra shell (the Tegra's UART/JTAG/USB cross the card-edge). EntryNav1 has **no Wi-Fi** ("Wi-Fi deleted", 2015 rev) → no native wireless CarPlay/AA. USB is **host-only**. An **Apple MFi auth chip** is provided for **as an option** over I2C (population per variant). MOST 25 Mbit/s + the SPC5668 gateway is the **HUD road** (FBlock `0x82`).
- **KeenLab 2018 paper**: often cited as "they rooted EntryNav" — read precisely, it isn't. Every demonstrated root shell is on **HU_NBT** ("hu-intel") via a firmware **code-sign bypass**; HU_ENTRYNAV only appears in their test fleet (an X1 F49, `MV-130.006.007`) with **no EntryNav PoC**. Takeaway: the one BMW-HU root that's been achieved came through the **firmware-update / code-signing** surface — which is exactly where to look on EntryNav1.

**Where I'm taking this next**

1. **Read the firmware.** Pull a full PSdZData, unpack only my unit's 23 SWFL containers offline (isolated, nothing executed), then an entropy/binwalk pass. @mahmoodali-01 reports `225E`/`2466` unpack as LZMA TAR/UBI with no signature check needed *to read* — I'll verify that on my own copy before relying on it.
2. **Chase the two solder-free keys for the debug/SSH route** (network-only, no teardown): the **SecurityAccess seed/key + the exact RID** for `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` (should be derivable from the diagnostic data in full PSdZData — `entrynav.prg`/SWTL), then try it over the read-only HSFZ/UDS I already have (TCP 6801); and the **root password** (the Reddit DES hash `[REDACTED-ROOT-HASH]` — dictionary+rules+incremental got no hit, so if it's recoverable it's *out of* the firmware, not by cracking).
3. **Reverse the update/media parser** (rootfs/OS) for a solder-free input-parsing bug — verified in **QEMU**, not on the car.
4. **Mind the branch split:** findings may not carry across the `00001ABA` **110.x** (my F31) vs **130.x** (the F30s + @mahmoodali-01's F48) bootloader branches — cross-checking between them is where progress is.
5. **Parked (invasive), only if the above stalls:** Tegra **RCM / Fusée-Gelée** on the card-edge (confirm the USB PID first: `0955:7820`=T20 / `0955:7330`=T30) and a Winbond W25Q32 SPI clip-dump for the BCT. Not opening the VCM/card-edge yet.

Honest status: no code-exec yet, and "readable firmware" ≠ "runnable code" (the flash is still signed) — but reading it is what unblocks the keys in #2 and the parser in #3. I'll post results from the PSdZData pass.

## Comment 9

Author: salihsavuran
Created: 2026-12-25T21:22:37Z
Updated: 2026-12-25T21:22:37Z
ID: 8076734756
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8076734756

Thanks @XanderSDK33! Keeping the findings in your own repo and cross-referencing EntryNavLab works well for me. My non-nav F20 is on BTLD 00001ABA-100.011.001, so we have a third branch to compare.

I’m considering a Raspberry Pi Zero 2 W as a USB peripheral for an offline bench setup. Given your finding that the head unit is host-only, have you seen any documented USB service or backup function that could export a read-only software image from an owner’s unit? I haven’t verified that such a function exists.

You also mentioned the W25Q32 as a possible source for the BCT. Have you identified which storage actually holds the Linux filesystem and HMI? If you ever revisit the hardware side, do you have access to a chip reader and would you be able to check whether a read-only backup of that storage is feasible on your own bench unit? No need to open anything up just for this.

For our QEMU work, even the chip markings, partition layout and software versions would be useful. No need to send or publish a firmware image or any vehicle-specific data. Thanks again!

## Comment 10

Author: GoelBiju
Created: 2026-12-26T21:11:18Z
Updated: 2026-12-26T21:14:00Z
ID: 8103368632
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8103368632

> [@GoelBiju](https://github.com/GoelBiju) No — no shell yet, and definitely not passwordless.
> 
> On my F31: at rest every TCP port on the HU is closed (a full 1–65535 connect-scan). The secondhand report is that an EntryNav1 debug job opens sshd until the next restart, but **root still needs a password**, and `27` SecurityAccess isn't offered in an extended session here (`27 01/03/05` → `7F 27 7F`). The `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` job exists, but a naïve `31 03 28` → `7F 31 13`, so the exact routine ID isn't pinned. The Reddit root DES hash `[REDACTED-ROOT-HASH]` — dictionary + rules + incremental, no hit yet.
> 
> So two solder-free keys are still missing: (1) the SecurityAccess seed/key + the SID/RID for that debug-facility activation job (should be derivable from the diagnostic data in a full psdzdata — `entrynav.prg` / SWTL), and (2) the root password. I'm extracting a full psdzdata now to go after both, and will report back.
> 
> [@salihsavuran](https://github.com/salihsavuran) welcome — EntryNavLab (PC-based) looks like the right place to converge the firmware/QEMU work. I can feed in: a non-destructive F31 baseboard teardown + 8-channel logic-analyzer byte-analysis (there is no async UART on any reachable baseboard test point — console/USB0/JTAG exit on the NVIDIA card-edge; the only active lines are a ~307 kHz binary Tegra↔SPC5668 control link bursting every ~8 s, plus the eMMC/I2S buses), the read-only HSFZ/UDS method (direct TCP 6801, no ISTA), and my full SVK/SWFL manifest. Everything was done non-destructively on my own car.

@XanderSDK33 Do you have the `entrynav.prg` file somewhere for reverse engineering? I'm guessing we can in theory just derive the seed/key algorithm from it? I think finding the SecurityAccess seed/key or algorithm would be very beneficial

## Comment 11

Author: mahmoodali-01
Created: 2026-12-27T14:05:21Z
Updated: 2026-12-27T14:05:21Z
ID: 8122173452
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8122173452

Thanks @XanderSDK33, @TedWu716 and @salihsavuran for the updates. The distinction between the different equipment variants and software generations is useful. My F48 observations are on 130.026.001, whereas the other reports cover 130.008.x, 110.x and 100.x; a catalogue component ID alone doesn't prove identical runtime contents.

Ted, our public repository documents the offline compatibility observations from the matching 130.026.001 sample. I can't generalize them to your MED_US variant or confirm a freely redistributable source for the original software. Salih, I agree that a shared evidence-labelled inventory and isolated emulator work are valuable; comparing original, license-compliant test code and sanitized high-level results is the most useful overlap for our projects.

Xander and @GoelBiju, to clarify the scope on my side: I don't have an authorized custom application execution method for a physical EntryNav1, and I can't contribute credentials or unlock data. Our prototype is simulation-only, not an installation method. I'd prefer to keep our collaboration focused on non-invasive compatibility research, authorized documentation and reproducible offline tests. No need for proprietary dumps or personal vehicle data.

Happy to keep cross-referencing the independent projects and their verified results. Thanks all.

## Comment 12

Author: DjSpacies
Created: 2026-12-28T06:13:31Z
Updated: 2026-12-28T06:13:31Z
ID: 8141207077
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8141207077

Confirmed on a live F25 EntryNav1 (HU_ENTRYNAV, ROUTE, diag 0x63, ENET, Tool32 on entrynav.prg).

The Linux debug facilities routine is 0xF028.
- Status read: 31 03 F0 28 -> 71 03 F0 28 00. Works in Default session, NO security access needed. (job _status_linux_debug_facilities_activation)
- Activation: 31 01 F0 28 01 (job _steuern_linux_debug_facilities_activation, arg 00/01).

Activation is session-gated, NOT seed/key-gated:
- Default (01) and Extended (03): both return 0x7E subFunctionNotSupportedInActiveSession. Verified in-test that the session was genuinely 0x03 immediately before and after, so this is a privilege restriction, not S3 timeout.
- 10 40 (EOL), 10 4F (Development), 10 04 (SafetySystem): 0x12 subFunctionNotSupported -> these sessions are NOT implemented on this HU.
- 10 02 (Programming) and 10 41 (Coding): 0x22 conditionsNotCorrect -> exist but won't enter without full preconditions.
- 27 01 (SecurityAccess requestSeed) in Default/Extended: 0x7F serviceNotSupportedInActiveSession -> SecurityAccess is only offered in a privileged session we can't enter.

Conclusion: 0xF028 requires Programming (or Coding) session, which requires BMW's signed security access (B2VSEC per the SGBD). No crackable seed/key exists. The diagnostic/UDS route to enable debug is a dead end without BMW's signing key. Hope this saves people chasing the seed/key angle.

## Comment 13

Author: XanderSDK33
Created: 2026-12-28T10:44:33Z
Updated: 2026-12-28T11:49:58Z
ID: 8147652680
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8147652680

Thanks @DjSpacies for the independent F028 verification and @alpgucuk for the real-car coding reads. Status update from my side, so nobody re-walks the dead ends.

## 1. F028 via UDS — independently confirmed closed, matching my F31 (110.x)

@DjSpacies's F25 results line up byte-for-byte with what I measure on my F31:

| Request | Response on my F31 (session 03) |
|---|---|
| `31 03 F0 28` (status read, Default) | `71 03 F0 28 00` — works, no SA needed |
| `31 01 F0 28 01` (activate, Extended) | `7F 31 7E` subFunctionNotSupportedInActiveSession |
| `10 02` (Programming) | `7F 10 22` conditionsNotCorrect |
| `10 41` (Coding) | `7F 10 22` conditionsNotCorrect |
| `10 40 / 10 4F / 10 04` | `7F 10 12` — sessions don't exist on EntryNav1 |
| `27 01` in Default/Extended | `7F 27 7F` serviceNotSupportedInActiveSession |

Measured via raw HSFZ to HU 0x63 on TCP 6801. I still want to verify with ISTA and E-Sys Expert-mode on my own unit before calling the full UDS surface closed — ISTA has BMW's built-in keys for service procedures, so there's a residual "does ISTA's internal F028 path work?" question. Will post results either way.

Working assumption though: on the diagnostic/UDS branch, F028 needs a Programming (or Coding) session that needs BMW's signed security access, and SA itself is only offered inside a privileged session we can't enter. No seed to brute-force.

## 2. The non-UDS lead I'm actually chasing — fw-debug-mode.service + coding flag

From offline static analysis of the EntryNav1 rootfs I've extracted (SWFL `00002465`/`00002466` unpacked UBIFS, no execution), there's a systemd unit `fw-debug-mode.service` that runs at boot and hands a mode argument to a binary called `debug_mode_manager`. One of its branches (`do_automatic`) calls `get_coding_flags()` via `libcodingdata.so.0`, i.e. it **reads a coding flag from the HU's own CAFD at boot and applies debug-mode (sshd, ASIX kmodule, firewall) accordingly** — completely bypassing the UDS F028 routine.

Mechanism, if confirmed: flip the flag via standard coding (Coding session, not Programming session), reboot, Linux debug mode becomes active at next startup — no BMW signing-key required because we never enter Programming session.

**Status:** mechanism verified in the binary; the exact named parameter inside `CAFD_00000DED_003_015_007` is **not yet identified**. That's my next bench session: decode the CAFD against the encrypted definition, enumerate every named parameter, cross-check against `debug_mode_manager` strings. If the flag exists under a readable/codable name, this is a zero-foothold route that doesn't depend on cracking anything. If it doesn't exist as a user-exposed parameter, the route collapses back to the hardware side.

Happy to share findings once I have them. If anyone else is at the same stage of rootfs extraction, happy to compare `debug_mode_manager` version + strings offline — my unit is 110.x, so would be especially useful to hear from a 130.x owner who's already unpacked the matching container.

## 3. Root password hash (`[REDACTED-ROOT-HASH]`) — still uncracked, asking for compute help

For anyone chasing the shadow-hash angle: I've run ~7h local on a Quadro P1000 (~88 MH/s on descrypt). **No match.** Coverage:

| Attack | Keyspace | Status |
|---|---|---|
| `?l x8` (8 lowercase) | 208 G | exhausted |
| `?u?l x7` (Cap + 7 lower) | 208 G | exhausted |
| `?l x7 + ?d` | 21 G | exhausted |
| `?l x6 + ?d?d` | 31 G | exhausted |
| `?l x4 + ?d x4` (word+year) | 4.6 G | exhausted |
| `?d x8` (all PINs) | 100 M | exhausted |
| BMW+Linux wordlist (109 entries) + `?d?d` / `?d?d?d?d` | ~1 M | exhausted |
| `?a x6` (6-char printable) | 735 G | exhausted |
| `?l?d x8` | 2.8 T | ~56% done, resume running |

Not in: `root`, `toor`, `bmw`, `bmw2015`, `bmw1234`, `entrynav`, `marelli`, `magneti`, `nvidia`, `tegra`, `tegra2`, `tegra3`, `debug`, `field`, `linux`, `alpine`, `admin`, `root123`, `12345678`, plus best64 mangles of those.

On my Quadro P1000, a full exhaustive run through descrypt's entire 8-char printable keyspace (`?a x8`, 6.6 × 10¹⁵) would take **>1 year** of continuous compute. Not viable locally.

On Vast.ai rental hardware (single RTX 4090 at ~8 GH/s descrypt), the same exhaustive run is ~230 hours at ~$0.50/hr = **~$115 absolute worst case**. Smart-ordered (wordlist+rules first, `?a x7` next, then targeted 8-char patterns), expected cost is **$2–$30** if the password is in anything close to a "normal" shape.

**If anyone would be willing to contribute a few dollars toward a pooled cloud run, or has GPU time to spare on a modern card**, drop a note here and I'll coordinate — I'll publish every tried keyspace and all results back here so nobody duplicates work. The hash is already public (Reddit), target is a non-vehicle-specific embedded Linux shadow, no user data involved.

## 4. Firmware/coding — thanks @alpgucuk for the real-car coding read

@alpgucuk's BimmerCode read on a live 130.008 unit (`REMOTE_HMI=aktiv`, `A4A=aktiv`, `TERMINAL_UI=nichtaktiv`, `API_APPLE_AUTH_CHIP_ON_OFF=aktiv`, `ENABLE_SW_INFO_REQUEST=aktiv`, others `nichtaktiv`; `ENABLE_VIRTUAL_DEVICES` and `MIRRORLINK` absent) is the most useful single data point on how coding parameters surface on this HU family. I'll replicate the same read on my F31 110.x branch and post the comparison so both branches are documented. If any parameters shift between 110.x and 130.x, that's directly useful for anyone looking at feature gating.

## 5. What the bench side looks like next

- Full PSdZData 4.63.22 extracted (341 GB, 146,813 files, verified).
- Next bench session: CAFD `000009C8_006_003_023` named-parameter enumeration (see §2).
- Side-track (mid-week): ASIX AX88772B USB-Ethernet dongle arriving — udev rule for `0b95:772b` is present in the rootfs and ties to `debug_mode_manager`'s ASIX kmodule branch; will measure whether plugging it into the car's USB port in field mode changes anything.

Everything stays non-destructive, read-only on-vehicle, and sanitised of VIN/serials/credentials.

## Comment 14

Author: XanderSDK33
Created: 2026-12-28T11:48:03Z
Updated: 2026-12-28T11:48:03Z
ID: 8149218152
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8149218152

Small correction to the comment above: the CAFD for HU_ENTRYNAV is **`00000DED`**, not `000009C8`. The specific version on my F31 110.x unit is `CAFD_00000DED_003_015_007`, and the same `00000DED` family covers both BTLD branches (e.g. mahmoodali-01's F48 130.026.001 reads `00000DED-003.015.041`, @alpgucuk's F20 130.008.001 reads `00000DED-003.015.028`). `000009C8` is the KOMBI CAFD here, which I confused with the HU. Apologies — the plan in §2 of the previous comment is unchanged, it's just the correct CAFD filename to look in.

Initial read of `00000DED_003_015_007` via the E-Sys CAF-Viewer on my F31 (110.x) shows the expected A4A / REMOTE_HMI / SWUP / TERMINAL_UI_PORT family plus one explicit `DEBUG_` parameter (`DEBUG_HCI_TRACE_EIN_AUS = nicht_aktiv`, BT HCI tracing), which confirms debug-flagged parameters are in-scope for this CAFD. Enumeration continues; the specific fw-debug-mode flag isn't identified yet. Full parameter diff between 110.x and 130.x will be in the next update.

## Comment 15

Author: GoelBiju
Created: 2026-12-28T15:13:12Z
Updated: 2026-12-28T17:45:00Z
ID: 8154754913
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8154754913

> Thanks [@DjSpacies](https://github.com/DjSpacies) for the independent F028 verification and [@alpgucuk](https://github.com/alpgucuk) for the real-car coding reads. Status update from my side, so nobody re-walks the dead ends.
> 
> ## 1. F028 via UDS — independently confirmed closed, matching my F31 (110.x)
> [@DjSpacies](https://github.com/DjSpacies)'s F25 results line up byte-for-byte with what I measure on my F31:
> 
> Request	Response on my F31 (session 03)
> `31 03 F0 28` (status read, Default)	`71 03 F0 28 00` — works, no SA needed
> `31 01 F0 28 01` (activate, Extended)	`7F 31 7E` subFunctionNotSupportedInActiveSession
> `10 02` (Programming)	`7F 10 22` conditionsNotCorrect
> `10 41` (Coding)	`7F 10 22` conditionsNotCorrect
> `10 40 / 10 4F / 10 04`	`7F 10 12` — sessions don't exist on EntryNav1
> `27 01` in Default/Extended	`7F 27 7F` serviceNotSupportedInActiveSession
> Measured via raw HSFZ to HU 0x63 on TCP 6801. I still want to verify with ISTA and E-Sys Expert-mode on my own unit before calling the full UDS surface closed — ISTA has BMW's built-in keys for service procedures, so there's a residual "does ISTA's internal F028 path work?" question. Will post results either way.
> 
> Working assumption though: on the diagnostic/UDS branch, F028 needs a Programming (or Coding) session that needs BMW's signed security access, and SA itself is only offered inside a privileged session we can't enter. No seed to brute-force.
> 
> ## 2. The non-UDS lead I'm actually chasing — fw-debug-mode.service + coding flag
> From offline static analysis of the EntryNav1 rootfs I've extracted (SWFL `00002465`/`00002466` unpacked UBIFS, no execution), there's a systemd unit `fw-debug-mode.service` that runs at boot and hands a mode argument to a binary called `debug_mode_manager`. One of its branches (`do_automatic`) calls `get_coding_flags()` via `libcodingdata.so.0`, i.e. it **reads a coding flag from the HU's own CAFD at boot and applies debug-mode (sshd, ASIX kmodule, firewall) accordingly** — completely bypassing the UDS F028 routine.
> 
> Mechanism, if confirmed: flip the flag via standard coding (Coding session, not Programming session), reboot, Linux debug mode becomes active at next startup — no BMW signing-key required because we never enter Programming session.
> 
> **Status:** mechanism verified in the binary; the exact named parameter inside `CAFD_00000DED_003_015_007` is **not yet identified**. That's my next bench session: decode the CAFD against the encrypted definition, enumerate every named parameter, cross-check against `debug_mode_manager` strings. If the flag exists under a readable/codable name, this is a zero-foothold route that doesn't depend on cracking anything. If it doesn't exist as a user-exposed parameter, the route collapses back to the hardware side.
> 
> Happy to share findings once I have them. If anyone else is at the same stage of rootfs extraction, happy to compare `debug_mode_manager` version + strings offline — my unit is 110.x, so would be especially useful to hear from a 130.x owner who's already unpacked the matching container.
> 
> ## 3. Root password hash (`[REDACTED-ROOT-HASH]`) — still uncracked, asking for compute help
> For anyone chasing the shadow-hash angle: I've run ~7h local on a Quadro P1000 (~88 MH/s on descrypt). **No match.** Coverage:
> 
> Attack	Keyspace	Status
> `?l x8` (8 lowercase)	208 G	exhausted
> `?u?l x7` (Cap + 7 lower)	208 G	exhausted
> `?l x7 + ?d`	21 G	exhausted
> `?l x6 + ?d?d`	31 G	exhausted
> `?l x4 + ?d x4` (word+year)	4.6 G	exhausted
> `?d x8` (all PINs)	100 M	exhausted
> BMW+Linux wordlist (109 entries) + `?d?d` / `?d?d?d?d`	~1 M	exhausted
> `?a x6` (6-char printable)	735 G	exhausted
> `?l?d x8`	2.8 T	~56% done, resume running
> Not in: `root`, `toor`, `bmw`, `bmw2015`, `bmw1234`, `entrynav`, `marelli`, `magneti`, `nvidia`, `tegra`, `tegra2`, `tegra3`, `debug`, `field`, `linux`, `alpine`, `admin`, `root123`, `12345678`, plus best64 mangles of those.
> 
> On my Quadro P1000, a full exhaustive run through descrypt's entire 8-char printable keyspace (`?a x8`, 6.6 × 10¹⁵) would take **>1 year** of continuous compute. Not viable locally.
> 
> On Vast.ai rental hardware (single RTX 4090 at ~8 GH/s descrypt), the same exhaustive run is ~230 hours at ~$0.50/hr = **~$115 absolute worst case**. Smart-ordered (wordlist+rules first, `?a x7` next, then targeted 8-char patterns), expected cost is **$2–$30** if the password is in anything close to a "normal" shape.
> 
> **If anyone would be willing to contribute a few dollars toward a pooled cloud run, or has GPU time to spare on a modern card**, drop a note here and I'll coordinate — I'll publish every tried keyspace and all results back here so nobody duplicates work. The hash is already public (Reddit), target is a non-vehicle-specific embedded Linux shadow, no user data involved.
> 
> ## 4. Firmware/coding — thanks [@alpgucuk](https://github.com/alpgucuk) for the real-car coding read
> [@alpgucuk](https://github.com/alpgucuk)'s BimmerCode read on a live 130.008 unit (`REMOTE_HMI=aktiv`, `A4A=aktiv`, `TERMINAL_UI=nichtaktiv`, `API_APPLE_AUTH_CHIP_ON_OFF=aktiv`, `ENABLE_SW_INFO_REQUEST=aktiv`, others `nichtaktiv`; `ENABLE_VIRTUAL_DEVICES` and `MIRRORLINK` absent) is the most useful single data point on how coding parameters surface on this HU family. I'll replicate the same read on my F31 110.x branch and post the comparison so both branches are documented. If any parameters shift between 110.x and 130.x, that's directly useful for anyone looking at feature gating.
> 
> ## 5. What the bench side looks like next
> * Full PSdZData 4.63.22 extracted (341 GB, 146,813 files, verified).
> * Next bench session: CAFD `000009C8_006_003_023` named-parameter enumeration (see §2).
> * Side-track (mid-week): ASIX AX88772B USB-Ethernet dongle arriving — udev rule for `0b95:772b` is present in the rootfs and ties to `debug_mode_manager`'s ASIX kmodule branch; will measure whether plugging it into the car's USB port in field mode changes anything.
> 
> Everything stays non-destructive, read-only on-vehicle, and sanitised of VIN/serials/credentials.

@XanderSDK33 in the conclusion you mention if plugging the car into the USB port in field mode changes anything. How did you manage to get it into field mode (or am I wrong in my understanding)?  

With regards to cracking the password, I did spend some effort (~$60) in cracking the DES hash, it was successful. I'm happy to share if it will provide useful at some point later down the line; we of course don't actually know if it is for the root but from what others have mentioned before, it seems consistent with a root password. It seems the main focus is gaining an entrypath right now.

I've also seen some recent repositories from @ulascansenturk around some entrynav1 probing: https://github.com/ulascansenturk/entrynav1-recon

## Comment 16

Author: lerngaertenforchheim
Created: 2026-12-28T15:50:36Z
Updated: 2026-12-28T15:50:36Z
ID: 8155801828
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8155801828

Thanks for the detailed work on this. An independent static review of 130.026.001 / 130.016.001 / 010.006.019 and a 130.008.003 field unit adds a confirmation and a few corrections for the newest points. Details, data and sources are in PR #3: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/pull/3

- **CAFD / debug flag:** You are right that CAFD `00000DED` is the place to look, and that the only `DEBUG_` FDL name is `DEBUG_HCI_TRACE_EIN_AUS` (BT HCI trace). The hybrid flag is the CAFD function `TRACE` in group `3004` (`SYSTEM_EINSTELLUNGEN`), byte `0x0B`: `00=nicht_aktiv`, `01=ext_tracing`, `02=int_tracing`. That is the HUTR byte. `debug_mode_manager` maps only `01` to hybrid field mode (ASIX/Edimax + DLT 3490/3804/3806, sshd off); `00` and `02` fall to plain field. Debug/SSH comes from `/var/opt/firewall/switch` or `debug_mode_manager start`, not from CAFD. Our 130.026.001/130.016.001/010 coding files have `0x01`; a public NBT CAFD `00000DED` NCD sample has `0x00`.
- **F028:** The gate is session `0x60` + SecurityAccess level `0x15` (RSA-1024/e=3, selector 5). Selector-5/L5 private key is not in PSdZData 4.63.11 or E-Sys 3.40.0; L3, L4 and NCD signing keys were recovered. Raw `10 02` / `10 41` returning `0x22` matches our view; those are not the F028 path. Normal NCD coding is separate: `10 41` + level `0x01`, and that path wrote HUTR=01 with readback on a 130.008.003 field unit. So only F028/L5 is closed, not coding generally.
- **Root hash:** solved and verified against the 130.016.001/130.026.001 shadow; @GoelBiju also reports success in comment 15. No pooled GPU run is needed. The password does not open SSH 22; sshd and the firewall must be enabled separately.
- **SoC / RCM:** Our production zImage/EVFS 130.x evidence and EN2 RFQ Figures 47/48 point to a dual-core T20/Tegra 2, not Tegra 3; `TEGRA_R19064A` is a build-tree prefix. `0955:7820` is T20, T30 family is `0955:7030/7130/7330`, and classic Fusee Gelee does not apply to T20 per `fusee-tools`. Your 110.x F31 was not inspected by us; a chip mark or RCM PID check on it would settle this before any T30 route.
- **SWFL:** SWE XML blocks are RSA-1024/MD5 signed, not encrypted; EVFS/AFS/kernel containers are readable for 130.026.001 and 130.016.001. Exact 130.008.003 containers are still missing. The README count (21) vs comment 8 (23) should be reconciled.

No credentials, VINs, keys or exploit details are included. Corrections and counter-evidence are welcome; please include the branch/BTLD/CAFD version and whether an observation is static or on-car.

## Comment 17

Author: ulascansenturk
Created: 2026-12-28T17:37:16Z
Updated: 2026-12-28T17:37:16Z
ID: 8158784945
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8158784945

**On-car data from a 130.x-branch F30 (2017 F30 318i, HU_ENTRYNAV)** — a new sub-revision point, and an independent byte-for-byte confirmation of the F028 / SecurityAccess status.

Ran read-only ENET recon on my own unit — tool here: https://github.com/ulascansenturk/entrynav1-recon (thanks @GoelBiju for linking it earlier). Everything is read-only over raw HSFZ to HU `0x63` on TCP 6801; no writes, no routines, no SecurityAccess key attempts. Gateway discovered via an active HSFZ identification request on UDP 6811 (the unit doesn't announce unsolicited, and no DoIP — 13400 filtered).

**Unit ID (130.x branch):**
- HWEL `000019F7` `004.003.003`
- BTLD `00001ABA` `130.011.001`
- CAFD `00000DED` `003.015.037`
- 21-record SVK (full JSON in the repo)

This sits between the known `130.008` (@alpgucuk / @TedWu716) and `130.026` (@mahmoodali-01) points, so it's a fresh sub-revision for the branch comparison.

**UDS surface — lines up with @DjSpacies (F25) and @XanderSDK33 (F31, 110.x):**
- `27 01` requestSeed in Default **and** Extended → `7F 27 7F` serviceNotSupportedInActiveSession
- Default and Extended sessions open; `0xF197` / part numbers / `0x1A` records all negative — only `F190`/`F18A`/`F18C`/`F150`/`F101` answer.

So the "SecurityAccess only offered in a privileged session we can't enter" picture holds on a `130.011` unit as well.

**Offer:** I can add a read-only BimmerCode/E-Sys coding dump from this `130.011` unit next — specifically the CAFD `00000DED` group 3004 `TRACE`/HUTR byte that @lerngaertenforchheim pinned, plus `REMOTE_HMI` / `A4A` / `API_APPLE_AUTH_CHIP_ON_OFF` like @alpgucuk's `130.008` read — so there's a `130.011` coding data point for the `fw-debug-mode` flag work. I'll post the readback here. All sanitized, read-only, on my own car.

## Comment 18

Author: GoelBiju
Created: 2026-12-28T17:43:38Z
Updated: 2026-12-28T17:44:04Z
ID: 8158954678
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8158954678

> **On-car data from a 130.x-branch F30 (2017 F30 318i, HU_ENTRYNAV)** — a new sub-revision point, and an independent byte-for-byte confirmation of the F028 / SecurityAccess status.
> 
> Ran read-only ENET recon on my own unit — tool here: https://github.com/ulascansenturk/entrynav1-recon (thanks [@GoelBiju](https://github.com/GoelBiju) for linking it earlier). Everything is read-only over raw HSFZ to HU `0x63` on TCP 6801; no writes, no routines, no SecurityAccess key attempts. Gateway discovered via an active HSFZ identification request on UDP 6811 (the unit doesn't announce unsolicited, and no DoIP — 13400 filtered).
> 
> **Unit ID (130.x branch):**
> 
> * HWEL `000019F7` `004.003.003`
> * BTLD `00001ABA` `130.011.001`
> * CAFD `00000DED` `003.015.037`
> * 21-record SVK (full JSON in the repo)
> 
> This sits between the known `130.008` ([@alpgucuk](https://github.com/alpgucuk) / [@TedWu716](https://github.com/TedWu716)) and `130.026` ([@mahmoodali-01](https://github.com/mahmoodali-01)) points, so it's a fresh sub-revision for the branch comparison.
> 
> **UDS surface — lines up with [@DjSpacies](https://github.com/DjSpacies) (F25) and [@XanderSDK33](https://github.com/XanderSDK33) (F31, 110.x):**
> 
> * `27 01` requestSeed in Default **and** Extended → `7F 27 7F` serviceNotSupportedInActiveSession
> * Default and Extended sessions open; `0xF197` / part numbers / `0x1A` records all negative — only `F190`/`F18A`/`F18C`/`F150`/`F101` answer.
> 
> So the "SecurityAccess only offered in a privileged session we can't enter" picture holds on a `130.011` unit as well.
> 
> **Offer:** I can add a read-only BimmerCode/E-Sys coding dump from this `130.011` unit next — specifically the CAFD `00000DED` group 3004 `TRACE`/HUTR byte that [@lerngaertenforchheim](https://github.com/lerngaertenforchheim) pinned, plus `REMOTE_HMI` / `A4A` / `API_APPLE_AUTH_CHIP_ON_OFF` like [@alpgucuk](https://github.com/alpgucuk)'s `130.008` read — so there's a `130.011` coding data point for the `fw-debug-mode` flag work. I'll post the readback here. All sanitized, read-only, on my own car.

It might be interesting to know if you can request the seed when in a coding/programming session (with ESYS/ISTA)? @ulascansenturk @DjSpacies ?

To be honest, even if you are in a coding session and it returns a seed, we still don't have a proper signing key for L5 SecurityAccess. The HUTR/field/hybrid mode finding is pretty interesting by @lerngaertenforchheim, as it has opened TCP 3490.

Do we know if there is actually a coding point to enable the debug_manager_mode? That's not confirmed yet is it...

If we can get to a shell we can at least test the password (which may or may not work).

## Comment 19

Author: XanderSDK33
Created: 2026-12-28T17:54:59Z
Updated: 2026-12-28T17:54:59Z
ID: 8159258043
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8159258043

Thanks @lerngaertenforchheim — this is excellent, independently-sourced work and PR #3's corrections match what I can verify on my side. Merging it.

Key agreements from my end:
- **TRACE/HUTR**: confirmed, `00000DED` group 3004 byte 0x0B. I can also confirm from the 130.x rootfs that `fw-debug-mode.service` is an orphan unit (no `[Install]`, not in any `target.wants/`) and that only `debug_mode_manager` and `vmostcdcfb` reference the manager — consistent with your "TRACE=01 → hybrid, not SSH" finding. (Caveat on my extract: ubi_reader dropped all symlinks, so I can't rule out a boot-time consumer purely statically.)
- **F028 L5 / T20 / root hash / SWFL signing**: no objections, your evidence is stronger than mine.

**What I can uniquely contribute:** mine is the only **110.x** unit (BTLD 110.003.005) in physical hands. I'll measure and report back: (1) the real NCD byte `0x30040B` + CAFD version on-car, (2) RCM/APX PID (T20 vs T30) once I reach the card-edge, (3) the 110.x `debug_mode_manager` call-graph. That should close open questions #1-#2 on your list.

One practical note for others: genuine online ISTA via AOS (aos.bmwgroup.com) is the only path that could sign the L5 challenge — pirated/offline ISTA cannot. Whether the backend will sign a non-catalog routine like F028 is still untested.

## Comment 20

Author: XanderSDK33
Created: 2026-12-28T21:08:10Z
Updated: 2026-12-28T21:08:10Z
ID: 8164349292
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8164349292

Follow-up with firmware-grounded detail on the USB-Ethernet / debug path, in case someone with a working dongle can test ahead of me (my correct adapter arrives later this week).

Thanks @lerngaertenforchheim — your TRACE/HUTR and F028 findings hold up against a full disassembly of `debug_mode_manager` + the three `fw-*-mode-v4` profiles on my side (130.026.001 extract). Posting the mechanics so a live test is unambiguous.

**Dongle → direct HU interface (bypasses the gateway)**
`etc/udev/rules.d/96-ethDLink.rules` matches DUB-E100 (`2001:3c05`) and ASIX AX88772B (`0b95:772b`) → names the iface `usbDLink0` and runs `startNET.sh`, which sets the HU to a static **192.0.2.2/24** (no DHCP; client side 192.0.2.1/24). That is a line to the HU that does **not** traverse the ZGW — which is why OBD-side scans look dead (the gateway doesn't forward these ports; the dongle doesn't go through it).

**The dongle only enumerates if `asix.ko` stays loaded, which is mode-dependent:**
- `do_field_mode()` → `set_kmodule_asix(get_coding_flags())`; `get_coding_flags()` returns 1 **iff** TRACE byte `0x30040B` == `0x01`. In plain field (00/02) asix is actively *unloaded* → dongle dead.
- `do_debug_mode()` → `set_kmodule_asix(1)` hardcoded (+ sshd + debug fw). So **F028 alone brings the dongle up and opens 22; TRACE=01 is not needed for the SSH path.**
- `do_default_mode` is just a branch to `do_field_mode`.

**Firewall per mode, on `usbDLink0`:**
- field-hyb (TRACE=01): `3490/tcp` (DLT), `3804/tcp+udp`, `3806/tcp`. **No 22.**
- debug (F028): adds `22` via `debug-input-debug`, plus 3490/3804/3806.
- In every profile, three interface-agnostic chains are also reachable once an interface exists: `speech-input` **48925**, `navigation-input` (41984/39370/56366/38707/40440/46329/52668/38559), `conn-static-input` (59524/36682/47925/43100).

**Most interesting non-SSH target:** 48925 = the Speech daemon (HARMAN BeComm/DSI, `doExportTCPIP`), runs as root, imports `system` and has `CHBJobExecutor::execute`. Whether a DSI request can actually reach `system()` is **not** established statically (indirect dispatch, no hardcoded command strings) — needs a live probe. 3490 = stock GENIVI `dlt-daemon` (attach dlt-receive/-viewer for the full internal log stream).

**Untested frontier / ask:** has anyone coded **TRACE=01** (normal `10 41` + level `0x01`, the readback path you confirmed on your 130.008.003 unit), then plugged a DUB-E100/AX88772B and scanned **192.0.2.2**? Specifically — does anything actually *listen* on 3490 / 3804 / 3806 / 48925 (firewall-allow ≠ bound-to-iface; could be lo-only), and what does the DLT stream show? That one test decides whether field-hyb is a usable non-F028 surface. I'll post my own results once my adapter arrives; if someone beats me to it, great.

All static, from the public 130.x extract — no VIN, keys or credentials.

## Comment 21

Author: cemck
Created: 2026-12-28T21:43:56Z
Updated: 2026-12-28T21:43:56Z
ID: 8165254460
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8165254460

Hey @XanderSDK33, great to see your progress! Is there any way for you to test an experimental exploit with a donor unit which could be restored/flashed with a dump if there is a brick in worst case? I have an exploit ready to test over USB Stick and also the Emulator including frontend and UI hooks ready. Let me know

<img width="800" height="480" alt="image" src="https://github.com/user-attachments/assets/6609edc4-0be2-4360-9c6a-75c5c8966a2e" />

<img width="800" height="480" alt="image" src="https://github.com/user-attachments/assets/33c7e761-f09f-4968-8f15-567059f99188" />

<img width="800" height="480" alt="image" src="https://github.com/user-attachments/assets/d881cac2-f872-4016-9c50-4c57b9296907" />

## Comment 22

Author: lerngaertenforchheim
Created: 2026-12-28T21:46:37Z
Updated: 2026-12-28T21:49:58Z
ID: 8165323376
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8165323376

hey so we both work a very similar project. We have a testing unit . Can you send the exploit to let us test ?
@cemck

## Comment 23

Author: XanderSDK33
Created: 2026-12-28T21:57:13Z
Updated: 2026-12-28T21:57:13Z
ID: 8165589445
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8165589445

@cemck This is very interesting — a USB-stick path would line up with the software-update attack surface we've been reverse-engineering, so a few specifics would help us (and anyone validating on a bench unit) judge it:

**1. Entry point** — which code path does the stick actually hit?
- the signed SWUP flow (`kisuswagnt` / `SIGNVERIFYOPTION`),
- the unsigned recovery path (`kisurecovery` scanning `install_area`/`active_area` and running `timeout -t 120 /bin/sh <dir>/<name>` — i.e. filename/metachar injection),
- or a parser bug earlier in the update handler?

That determines whether it needs the signature check already relaxed, or works against a stock *signed* unit.

**2. Firmware scope** — which branch/version did you build against: 110.x, 130.x, or both? Rootfs layout and signing differ across branches, so this matters for whoever flashes a bench unit.

**3. Recovery story** — what brick/restore path do you assume? (Full NAND dump + reflash over which interface — card-edge, a service connector, or does the exploit itself hand you a reflash primitive?)

**4. Sharing** — are you willing to share the mechanism or a PoC (even just the method + the on-disk layout the stick uses)? We have a full disassembly of the 110.x/130.x update + recovery binaries and the `debug_mode_manager` / `fw-*-mode-v4` firewall logic, so we can likely confirm your path against the firmware and help de-risk a bench test.

Context: I have the only 110.x unit in physical hands, but it's a daily-driver with no restore path yet, so I won't run anything unproven on it — @lerngaertenforchheim's bench unit is the right place to validate first. Nice work getting something to UI-hook stage.

## Comment 24

Author: TedWu716
Created: 2026-12-29T00:06:44Z
Updated: 2026-12-29T00:06:44Z
ID: 8168664441
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8168664441

Thanks @mahmoodali-01 for sharing the F48 work. @XanderSDK33, I have a comparison that may help with the 110.x / 130.x split in your README.

I compared my US F30 non-nav unit (19F8) against the [F20 non-nav 19F7 record (https://github.com/salihsavuran/EntryNav-Research/blob/main/hardware-database/README.md)](https://github.com/salihsavuran/EntryNav-Research/blob/main/hardware-database/README.md). All 16 F20 SWFL IDs and revisions match entries in my installed set. My two extras are 2467 (HD Radio) and 2469 (satellite radio), both 130.008.003.

My local 00001ABA programming sequence lists the same 21 IDs as your README, but the car reports 18 installed. The three absent on mine are 225E, 2468 and 268D. Does your F31’s installed list include both 225D and 225E, or just one? That would help distinguish a shared programming list from what actually ships on each variant.

The [emulator discussion (https://github.com/mahmoodali-01/entrynav1-carplay/issues/2)](https://github.com/mahmoodali-01/entrynav1-carplay/issues/2) places HmiMain3D in 225E on a 130.016.001 setup. Has anyone confirmed which package supplies it on a non-nav 130.008 unit? Mine has 225D and 245B. A package ID or file listing would be enough.

On the software side, I’ve tested a synthetic session replay on Windows. It checks that display access is granted before frames appear and that pending frames are dropped when access is revoked or the phone disconnects. No head-unit or live iPhone testing yet. Happy to share the 18-row version table or the test sequence if useful.

## Comment 25

Author: DjSpacies
Created: 2026-12-29T00:12:02Z
Updated: 2026-12-29T00:19:45Z
ID: 8168788717
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8168788717

**Live on-car coding read, 130.026.001 (F25 X3, HU_ENTRYNAV)** — an actual-vehicle NCD read for the 130.026 branch (not a reference-image value), which addresses open question  #2 in the cross-check.

- CAFD `00000DED-003.015.041`, read/written with BimmerCode expert mode (NCD coding, `10 41` level `0x01`).

- Group 3004 (SYSTEM_EINSTELLUNGEN) `TRACE`/HUTR byte `0x30040B`: read `0x00` (nicht_aktiv) on this car, i.e. it shipped plain-field, not the `0x01` ext_tracing default seen in the reference images. So a delivered 130.026 car doesn't necessarily match the reference NCD on this byte, and hybrid/DLT is off out of the box. I then coded it 00→01 with clean readback + reboot, confirming `TRACE` is user-codable via normal NCD on a live 130.026 F25, no security access. 

- Confirmed `TRACE` codes via normal NCD on a live 130.026 F25 (clean readback + reboot, no security access).

- Other params (cf @alpgucuk 130.008): REMOTE_HMI=[aktiv 0x01], A4A=[aktiv 0x01], API_APPLE_AUTH_CHIP_ON_OFF=[aktiv 0x01], TERMINAL_UI=[nicht_aktiv 0x00], ENABLE_SW_INFO_REQUEST=[aktiv 0x01]; ENABLE_VIRTUAL_DEVICES/MIRRORLINK [absent].

Next: I've purchased a DUB-E100 (2001:3c05), NOS off eBay, awaiting delivery. Once it lands I'll run the first live field-hybrid test, does anything actually bind on 192.0.2.2 (3490/3804/3806, and 48925) versus just being firewall-allowed. Nobody's confirmed that path on a car yet, so I'll post results.

@GoelBiju  you mentioned you'd cracked the root hash and were happy to share, I'd gladly take you up on it to test against this 130.026 shadow once there's an entry path open. what's the best way to reach you? I can share a throwaway address

## Comment 26

Author: GoelBiju
Created: 2026-12-29T00:52:19Z
Updated: 2026-12-29T00:54:01Z
ID: 8169684020
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8169684020

> **Live on-car coding read, 130.026.001 (F25 X3, HU_ENTRYNAV)** — an actual-vehicle NCD read for the 130.026 branch (not a reference-image value), which addresses open question [#2](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/2) in the cross-check.
> 
> * CAFD `00000DED-003.015.041`, read/written with BimmerCode expert mode (NCD coding, `10 41` level `0x01`).
> * Group 3004 (SYSTEM_EINSTELLUNGEN) `TRACE`/HUTR byte `0x30040B`: read `0x00` (nicht_aktiv) on this car, i.e. it shipped plain-field, not the `0x01` ext_tracing default seen in the reference images. So a delivered 130.026 car doesn't necessarily match the reference NCD on this byte, and hybrid/DLT is off out of the box. I then coded it 00→01 with clean readback + reboot, confirming `TRACE` is user-codable via normal NCD on a live 130.026 F25, no security access.
> * Confirmed `TRACE` codes via normal NCD on a live 130.026 F25 (clean readback + reboot, no security access).
> * Other params (cf [@alpgucuk](https://github.com/alpgucuk) 130.008): REMOTE_HMI=[aktiv 0x01], A4A=[aktiv 0x01], API_APPLE_AUTH_CHIP_ON_OFF=[aktiv 0x01], TERMINAL_UI=[nicht_aktiv 0x00], ENABLE_SW_INFO_REQUEST=[aktiv 0x01]; ENABLE_VIRTUAL_DEVICES/MIRRORLINK [absent].
> 
> Next: I've purchased a DUB-E100 (2001:3c05), NOS off eBay, awaiting delivery. Once it lands I'll run the first live field-hybrid test, does anything actually bind on 192.0.2.2 (3490/3804/3806, and 48925) versus just being firewall-allowed. Nobody's confirmed that path on a car yet, so I'll post results.
> 
> [@GoelBiju](https://github.com/GoelBiju) you mentioned you'd cracked the root hash and were happy to share, I'd gladly take you up on it to test against this 130.026 shadow once there's an entry path open. what's the best way to reach you? I can share a throwaway address

@DjSpacies yes please, do. If you give me the throwaway address, I can give you an email and happy to share once you have an entrypath :)

## Comment 27

Author: GoelBiju
Created: 2026-12-29T03:29:45Z
Updated: 2026-12-29T03:29:45Z
ID: 8173029556
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8173029556

> **Live on-car coding read, 130.026.001 (F25 X3, HU_ENTRYNAV)** — an actual-vehicle NCD read for the 130.026 branch (not a reference-image value), which addresses open question [#2](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/2) in the cross-check.
> 
> * CAFD `00000DED-003.015.041`, read/written with BimmerCode expert mode (NCD coding, `10 41` level `0x01`).
> * Group 3004 (SYSTEM_EINSTELLUNGEN) `TRACE`/HUTR byte `0x30040B`: read `0x00` (nicht_aktiv) on this car, i.e. it shipped plain-field, not the `0x01` ext_tracing default seen in the reference images. So a delivered 130.026 car doesn't necessarily match the reference NCD on this byte, and hybrid/DLT is off out of the box. I then coded it 00→01 with clean readback + reboot, confirming `TRACE` is user-codable via normal NCD on a live 130.026 F25, no security access.
> * Confirmed `TRACE` codes via normal NCD on a live 130.026 F25 (clean readback + reboot, no security access).
> * Other params (cf [@alpgucuk](https://github.com/alpgucuk) 130.008): REMOTE_HMI=[aktiv 0x01], A4A=[aktiv 0x01], API_APPLE_AUTH_CHIP_ON_OFF=[aktiv 0x01], TERMINAL_UI=[nicht_aktiv 0x00], ENABLE_SW_INFO_REQUEST=[aktiv 0x01]; ENABLE_VIRTUAL_DEVICES/MIRRORLINK [absent].
> 
> Next: I've purchased a DUB-E100 (2001:3c05), NOS off eBay, awaiting delivery. Once it lands I'll run the first live field-hybrid test, does anything actually bind on 192.0.2.2 (3490/3804/3806, and 48925) versus just being firewall-allowed. Nobody's confirmed that path on a car yet, so I'll post results.
> 
> [@GoelBiju](https://github.com/GoelBiju) you mentioned you'd cracked the root hash and were happy to share, I'd gladly take you up on it to test against this 130.026 shadow once there's an entry path open. what's the best way to reach you? I can share a throwaway address

@DjSpacies on the D-Link DUB-E100, is the Rev. B1 you are getting, not the latest D1? The B1 revision is that one which has the ASIX AX88772B chipset and matches `2001:3c05`?

## Comment 28

Author: rooxfuriouz-maker
Created: 2026-12-29T04:42:35Z
Updated: 2026-12-29T04:42:35Z
ID: 8174521731
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8174521731

**Data point: a unit reporting as HU_NBT on an 010.x branch of 00001ABA (not in the catalogue here)**

Sharing read-only IDs in case they help the branch comparison. I tried the public esysmax/kdrcoding USB-stick SSH method and it never opened SSH on this unit (same symptom as kdrcoding#76, same bootloader string).

Unit ID (sanitized, no VIN/credentials): reported system HU_NBT (by the esysmax tool); HWEL 000019F7; BTLD 00001ABA - 010.011.013; Media (MV) 010.012.001; car F30 320i.

What stands out: the 010.x BTLD/MV branch isn't in this thread's catalogue (100.x / 110.x / 130.x), yet HWEL 000019F7 matches the EntryNav1 non-nav units here and in JayJay3071#90.

Two questions: (1) Does a unit reporting HU_NBT with HWEL 000019F7 on an 010.x 00001ABA branch belong to the EntryNav1 (Tegra) family you're reversing, or is it a genuine Intel/Jacinto HU_NBT (where the serial SYS_DEBUG method would apply)? (2) Is anyone else on the 010.x branch?

Happy to run and share read-only ENET/HSFZ recon (ulascansenturk's entrynav1-recon) and a sanitized SVK/coding read if that's useful. Thanks for all the documented work here.

## Comment 29

Author: XanderSDK33
Created: 2026-12-29T11:18:47Z
Updated: 2026-12-29T11:18:47Z
ID: 8183720256
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8183720256

Quick update for anyone following along: I've added a detailed **"Progress update — late December 2026"** section at the bottom of the README, from the offline 130.x firmware analysis. Short version — still no code-exec, but several walls are lower than they looked:

- **FIS** (Marelli file-integrity) is a **detector, not an enforcer** — worst case on a mismatch is a DTC, and the update binary + KISU config aren't even monitored.
- The firewall is **mode-based**; the CAFD **TRACE** flag selects a **hybrid** mode that opens DLT logging + UDS diag over the AX88772B/DUB-E100 dongle — **but not SSH**.
- A **root-owned speech service** is reachable in that mode (a candidate code-exec surface — unproven).
- **KISU** verifies before extracting on the normal install path, but there's a second (control-command) extraction path worth testing on-car.
- **Android Auto can't be enabled by coding** (the connectivity stack is MirrorLink-class, no Google-AA) — a HU-resident bridge stays the only route.

Full detail + the on-car test steps are in the README (newest section at the bottom). Corrections and counter-evidence very welcome — especially anyone able to test hybrid on a car, or with a **110.x dump**. Dig in. ⛏️

## Comment 30

Author: mathisverleye02-arch
Created: 2026-12-29T18:25:29Z
Updated: 2026-12-29T18:25:29Z
ID: 8195562294
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8195562294

Hi everyone,

I've been working on a very similar project for my 2017 MINI Cooper F55 with first-generation EntryNav (HWEL 000019F7).

I've managed to establish a real CarKit connection with an iPhone, complete the iAP2 link negotiation, get my experimental identification profile accepted and receive the Apple authentication certificate request (AA00).

I've also been working on ARM emulation, USB networking, H.264 video, audio, rotary controller integration and experimental AirPlay receiver components.

I'm currently stuck at Apple authentication and finding a supported way to run the receiver on the original head unit.

I've decided to pause development and publish my research so others can continue it. Perhaps some of my findings could help your project.

https://github.com/mathisverleye02-arch/MINI-EntryNav1-CarPlay

Feel free to explore the repository and compare findings. I'd be very interested in seeing these projects collaborate!

## Comment 31

Author: GoelBiju
Created: 2026-12-29T18:43:54Z
Updated: 2026-12-29T18:43:54Z
ID: 8196064977
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8196064977

> Hi everyone,
> 
> I've been working on a very similar project for my 2017 MINI Cooper F55 with first-generation EntryNav (HWEL 000019F7).
> 
> I've managed to establish a real CarKit connection with an iPhone, complete the iAP2 link negotiation, get my experimental identification profile accepted and receive the Apple authentication certificate request (AA00).
> 
> I've also been working on ARM emulation, USB networking, H.264 video, audio, rotary controller integration and experimental AirPlay receiver components.
> 
> I'm currently stuck at Apple authentication and finding a supported way to run the receiver on the original head unit.
> 
> I've decided to pause development and publish my research so others can continue it. Perhaps some of my findings could help your project.
> 
> https://github.com/mathisverleye02-arch/MINI-EntryNav1-CarPlay
> 
> Feel free to explore the repository and compare findings. I'd be very interested in seeing these projects collaborate!

Massive work @mathisverleye02-arch , I probably need to delve in and understand how it works further. I'm sure similar for others :)

## Comment 32

Author: mathisverleye02-arch
Created: 2026-12-29T19:16:27Z
Updated: 2026-12-29T19:16:27Z
ID: 8196957305
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8196957305


> Massive work [@mathisverleye02-arch](https://github.com/mathisverleye02-arch) , I probably need to delve in and understand how it works further. I'm sure similar for others :)

Thx, Should you have any questions, please do not hesitate to contact me.

## Comment 33

Author: XanderSDK33
Created: 2026-12-29T21:01:34Z
Updated: 2026-12-29T21:01:34Z
ID: 8199752811
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8199752811

Hi @GoelBiju and @lerngaertenforchheim — picking up on your respective notes in this thread: @GoelBiju's "happy to share once there's an entry path" (28-12) and @lerngaertenforchheim's "Root hash: solved and verified against the 130.016.001/130.026.001 shadow" (28-12).

Everything I'd worked out on 110.x up until a few days ago is already in this repo — attack path, binary RE, CAFD findings, firewall modes, early captures — and that's the baseline tempo I've been contributing at. Since then I've moved substantially further on 110.x, enough that I may be able to put a root password to use as soon as this week. Those newer findings aren't in the repo yet; I'd rather hold them for the first round here that goes both ways, rather than keep pushing more in before anything comes back.

For what it's worth: I'm not treating any of this as proprietary. Much like the Android Auto / CarPlay work on NBT Evo is openly shared across the BMW scene, I have no issue with whatever ends up working on EntryNav1 being usable by anyone with the same car. For me this is a hobby and a challenge more than anything else — not something I'm building to keep.

Would either of you be willing to post the cracked root password publicly here in #1? Once it's up I'll follow with a detailed write-up of the newer work, and I plan to keep working and publishing at the same tempo afterwards.

If you'd rather wait for a demonstrated shell first, that's fair — just say so and I'll come back here when I have one.

— Xander

## Comment 34

Author: lerngaertenforchheim
Created: 2026-12-29T21:05:10Z
Updated: 2026-12-29T21:05:10Z
ID: 8199846208
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8199846208

To be honest shell would be great .@xanderSDK33

## Comment 35

Author: moreply
Created: 2026-12-29T21:12:42Z
Updated: 2026-12-29T21:12:56Z
ID: 8200043414
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200043414

@XanderSDK33 you still need the password? I have it.

## Comment 36

Author: GoelBiju
Created: 2026-12-29T21:12:55Z
Updated: 2026-12-29T21:15:53Z
ID: 8200048880
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200048880

> Hi [@GoelBiju](https://github.com/GoelBiju) and [@lerngaertenforchheim](https://github.com/lerngaertenforchheim) — picking up on your respective notes in this thread: [@GoelBiju](https://github.com/GoelBiju)'s "happy to share once there's an entry path" (28-12) and [@lerngaertenforchheim](https://github.com/lerngaertenforchheim)'s "Root hash: solved and verified against the 130.016.001/130.026.001 shadow" (28-12).
> 
> Everything I'd worked out on 110.x up until a few days ago is already in this repo — attack path, binary RE, CAFD findings, firewall modes, early captures — and that's the baseline tempo I've been contributing at. Since then I've moved substantially further on 110.x, enough that I may be able to put a root password to use as soon as this week. Those newer findings aren't in the repo yet; I'd rather hold them for the first round here that goes both ways, rather than keep pushing more in before anything comes back.
> 
> For what it's worth: I'm not treating any of this as proprietary. Much like the Android Auto / CarPlay work on NBT Evo is openly shared across the BMW scene, I have no issue with whatever ends up working on EntryNav1 being usable by anyone with the same car. For me this is a hobby and a challenge more than anything else — not something I'm building to keep.
> 
> Would either of you be willing to post the cracked root password publicly here in [#1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1)? Once it's up I'll follow with a detailed write-up of the newer work, and I plan to keep working and publishing at the same tempo afterwards.
> 
> If you'd rather wait for a demonstrated shell first, that's fair — just say so and I'll come back here when I have one.
> 
> — Xander

A demonstrated shell might be nice to view :) I did spend around $60 in cracking the hash, but for the benefit of the open-source community I can share once we have concrete evidence. I think at this point everyone is working towards an open-source solution. I have recently been told a private team has obtained the L5 private signing key (due to associates at Marelli) and they have put it behind a server/paywall to create a business (https://castoflasher.com/, their evidence on entrynav carlink is on their Instagram page).

@XanderSDK33 get in contact via Twitter/X at https://x.com/goelbiju or share an email and I can forward details. I would also not like to put proprietary information (like a cracked hash) online until we have demonstrated a successful reverse engineering of EntryNav.

## Comment 37

Author: GoelBiju
Created: 2026-12-29T21:15:18Z
Updated: 2026-12-29T21:15:18Z
ID: 8200110343
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200110343

> [@XanderSDK33](https://github.com/XanderSDK33) you still need the password? I have it.

I'd assume the root password is consistent across firmware versions, so worth a check.

## Comment 38

Author: moreply
Created: 2026-12-29T21:21:49Z
Updated: 2026-12-29T21:26:00Z
ID: 8200278361
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200278361

> > Hi [@GoelBiju](https://github.com/GoelBiju) and [@lerngaertenforchheim](https://github.com/lerngaertenforchheim) — picking up on your respective notes in this thread: [@GoelBiju](https://github.com/GoelBiju)'s "happy to share once there's an entry path" (28-12) and [@lerngaertenforchheim](https://github.com/lerngaertenforchheim)'s "Root hash: solved and verified against the 130.016.001/130.026.001 shadow" (28-12).
> > Everything I'd worked out on 110.x up until a few days ago is already in this repo — attack path, binary RE, CAFD findings, firewall modes, early captures — and that's the baseline tempo I've been contributing at. Since then I've moved substantially further on 110.x, enough that I may be able to put a root password to use as soon as this week. Those newer findings aren't in the repo yet; I'd rather hold them for the first round here that goes both ways, rather than keep pushing more in before anything comes back.
> > For what it's worth: I'm not treating any of this as proprietary. Much like the Android Auto / CarPlay work on NBT Evo is openly shared across the BMW scene, I have no issue with whatever ends up working on EntryNav1 being usable by anyone with the same car. For me this is a hobby and a challenge more than anything else — not something I'm building to keep.
> > Would either of you be willing to post the cracked root password publicly here in [#1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1)? Once it's up I'll follow with a detailed write-up of the newer work, and I plan to keep working and publishing at the same tempo afterwards.
> > If you'd rather wait for a demonstrated shell first, that's fair — just say so and I'll come back here when I have one.
> > — Xander
> 
> A demonstrated shell might be nice to view :) I did spend around $60 in cracking the hash, but for the benefit of the open-source community I can share once we have concrete evidence. I think at this point everyone is working towards an open-source solution. I have recently been told a private team has obtained the L5 private signing key (due to associates at Marelli) and they have put it behind a server/paywall to create a business (https://castoflasher.com/, their evidence on entrynav carlink is on their Instagram page).
> 
> [@XanderSDK33](https://github.com/XanderSDK33) get in contact via Twitter/X at https://x.com/goelbiju or share an email and I can forward details. I would also not like to put proprietary information (like a cracked hash) online until we have demonstrated a successful reverse engineering of EntryNav.

Marelli dont has the passwords. BMW has them, nobody not Peter or anyone elese was able to obtain them. Their approach is mostly signing swfl files with the correct hash with the tool SWE Creator. The Key is stored in esys, and well keep secret in the BMW Coding industry. Due having the ability to alter all SWFL, BTLD and SWFK files. Nearly every ECU Flashing tool for BMW like BTT, AT, Flex is based on signing swfl files.

## Comment 39

Author: GoelBiju
Created: 2026-12-29T21:27:04Z
Updated: 2026-12-29T21:30:33Z
ID: 8200416436
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200416436

> > > Hi [@GoelBiju](https://github.com/GoelBiju) and [@lerngaertenforchheim](https://github.com/lerngaertenforchheim) — picking up on your respective notes in this thread: [@GoelBiju](https://github.com/GoelBiju)'s "happy to share once there's an entry path" (28-12) and [@lerngaertenforchheim](https://github.com/lerngaertenforchheim)'s "Root hash: solved and verified against the 130.016.001/130.026.001 shadow" (28-12).
> > > Everything I'd worked out on 110.x up until a few days ago is already in this repo — attack path, binary RE, CAFD findings, firewall modes, early captures — and that's the baseline tempo I've been contributing at. Since then I've moved substantially further on 110.x, enough that I may be able to put a root password to use as soon as this week. Those newer findings aren't in the repo yet; I'd rather hold them for the first round here that goes both ways, rather than keep pushing more in before anything comes back.
> > > For what it's worth: I'm not treating any of this as proprietary. Much like the Android Auto / CarPlay work on NBT Evo is openly shared across the BMW scene, I have no issue with whatever ends up working on EntryNav1 being usable by anyone with the same car. For me this is a hobby and a challenge more than anything else — not something I'm building to keep.
> > > Would either of you be willing to post the cracked root password publicly here in [#1](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1)? Once it's up I'll follow with a detailed write-up of the newer work, and I plan to keep working and publishing at the same tempo afterwards.
> > > If you'd rather wait for a demonstrated shell first, that's fair — just say so and I'll come back here when I have one.
> > > — Xander
> > 
> > 
> > A demonstrated shell might be nice to view :) I did spend around $60 in cracking the hash, but for the benefit of the open-source community I can share once we have concrete evidence. I think at this point everyone is working towards an open-source solution. I have recently been told a private team has obtained the L5 private signing key (due to associates at Marelli) and they have put it behind a server/paywall to create a business (https://castoflasher.com/, their evidence on entrynav carlink is on their Instagram page).
> > [@XanderSDK33](https://github.com/XanderSDK33) get in contact via Twitter/X at https://x.com/goelbiju or share an email and I can forward details. I would also not like to put proprietary information (like a cracked hash) online until we have demonstrated a successful reverse engineering of EntryNav.
> 
> Marelli dont has the passwords. BMW has them, nobody not Peter or anyone elese was able to obtain them. Their approach is mostly signing swfl files with the correct hash with the tool SWE Creator. The Key is stored in esys, and well keep secret in the BMW Coding industry. Due having the ability to alter all SWFL, BTLD and SWFK files. Nearly every ECU Flashing tool for BMW like BTT, AT, Flex is based on signing swfl files.

The key you are referring to in ESYS is a L3/L4 coding-specific key. That key won't (or shouldn't) open a debug/L5 SecurityAccess. You are welcome to trial however and if you manage to open it, then that would be great. If you can show us this method works @moreply, then that would help the community.

## Comment 40

Author: lerngaertenforchheim
Created: 2026-12-29T21:28:16Z
Updated: 2026-12-29T21:28:16Z
ID: 8200446536
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200446536

Well the guy also speaks German (who sells the CarPlay activation ) and I had a little chat with him . He pays for the l5 key . @moreply

## Comment 41

Author: moreply
Created: 2026-12-29T21:31:49Z
Updated: 2026-12-29T21:33:29Z
ID: 8200535910
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200535910

> Well the guy also speaks German (who sells the CarPlay activation ) and I had a little chat with him . He pays for the l5 key . [@moreply](https://github.com/moreply)

Yeah hes Austrian, since he mostly sells premade stuff i tought he just payed someone to sign his swfl. But seems like it wasnt cheap, but at this time and the units outphased it probaly wont bother anyone. Root Passwort for my Firmware F30 and F10 Unit with new and old Bootloader is  [REDACTED-ROOT-PASSWORD]

## Comment 42

Author: GoelBiju
Created: 2026-12-29T21:33:27Z
Updated: 2026-12-29T21:33:27Z
ID: 8200576947
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200576947

> > Well the guy also speaks German (who sells the CarPlay activation ) and I had a little chat with him . He pays for the l5 key . [@moreply](https://github.com/moreply)
> 
> Thats interesting. But seems like it wasnt cheap, but at this time and the units outphased it probaly wont bother anyone. Root Passwort for my Firmware F30 and F10 Unit with new and old Bootloader is [REDACTED-ROOT-PASSWORD]

That concurs with the hash I had cracked too, @XanderSDK33 if you can demonstrate a shell with this then its helpful. I was against posting proprietary information until we've demonstrated it, but now that it's there, least we can do is make it work.

## Comment 43

Author: moreply
Created: 2026-12-29T21:37:18Z
Updated: 2026-12-29T21:40:36Z
ID: 8200672812
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200672812

> > > Well the guy also speaks German (who sells the CarPlay activation ) and I had a little chat with him . He pays for the l5 key . [@moreply](https://github.com/moreply)
> > 
> > 
> > Thats interesting. But seems like it wasnt cheap, but at this time and the units outphased it probaly wont bother anyone. Root Passwort for my Firmware F30 and F10 Unit with new and old Bootloader is [REDACTED-ROOT-PASSWORD]
> 
> That concurs with the hash I had cracked too, [@XanderSDK33](https://github.com/XanderSDK33) if you can demonstrate a shell with this then its helpful. I was against posting proprietary information until we've demonstrated it, but now that it's there, least we can do is make it work.

I personally higly disagree with gatekeeping that stuff and let someone that payed people that signed nda`s make money with aged devices. 
Also i am eiger to see a shell since iam trying myself for months now. @cemck if you need hardware to test. I have everything, 3
 units, dlink, emmc reader and so on.

## Comment 44

Author: GoelBiju
Created: 2026-12-29T21:45:04Z
Updated: 2026-12-29T21:46:52Z
ID: 8200868447
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8200868447

> > > > Well the guy also speaks German (who sells the CarPlay activation ) and I had a little chat with him . He pays for the l5 key . [@moreply](https://github.com/moreply)
> > > 
> > > 
> > > Thats interesting. But seems like it wasnt cheap, but at this time and the units outphased it probaly wont bother anyone. Root Passwort for my Firmware F30 and F10 Unit with new and old Bootloader is [REDACTED-ROOT-PASSWORD]
> > 
> > 
> > That concurs with the hash I had cracked too, [@XanderSDK33](https://github.com/XanderSDK33) if you can demonstrate a shell with this then its helpful. I was against posting proprietary information until we've demonstrated it, but now that it's there, least we can do is make it work.
> 
> I personally higly disagree with gatekeeping that stuff and let someone that payed people that signed nda`s make money with aged devices. Also i am eiger to see a shell since iam trying myself for months now. [@cemck](https://github.com/cemck) if you need hardware to test. I have everything, 10 units, dlink, emmc reader and so on.

No issue with once software is properly reverse engineered, after all we are all researching it. I had the key decrypted a while ago but this information (same as an L5 SecurityKey/private key) is still proprietary end of the day. Additionally people would jump to paywalling things like this whereas others who spent money (like developers in this thread, myself included) would be taken use of.

I agree, let's hope we can find a exploit chain, hopefully @XanderSDK33 's findings benefit. I am in the process, similar to @lerngaertenforchheim , looking at some other avenues too.

For info to @XanderSDK33 and @DjSpacies:

The original hash `[REDACTED-ROOT-HASH]` decrypts to `[REDACTED-ROOT-PASSWORD]` in just over 2 hours and 15 minutes on a 8 x RTX 5090s. Funnily enough, it took only ~7% trialling using hashcat:

```bash
hashcat -m 1500 -a 3 -O -w 4 --session crackB --increment hash.txt '?a?a?a?a?a?a?a?a'
```
where `hash.txt` contained the original encrypted descrypt hash.

## Comment 45

Author: jackreddehase-collab
Created: 2026-12-30T00:30:30Z
Updated: 2026-12-30T00:30:30Z
ID: 8204808351
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8204808351

Hey man, I came across your EntryNav 1 CarPlay research and realized I have almost your exact car! I have a US-spec BMW 320i F30 LCI manufactured in February 2016, with no navigation, the original 6.5-inch screen and MV-130.008.020 software.

I’ve been following all the recent CarPlay developments pretty closely and would love to help however I can. I have a Windows laptop, ENET cable and a USB-C iPhone. I’d be happy to provide hardware information, compare our configurations or help test anything whenever you’re ready.

I drive long distances for college, so getting CarPlay working would be huge for me. Do you have Discord or anywhere we could keep in touch? I’d love to hear how far you’ve gotten and potentially help with development!

## Comment 46

Author: SirNumb
Created: 2026-12-30T12:57:29Z
Updated: 2026-12-30T12:57:29Z
ID: 8221604062
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8221604062

## Testing EntryNav1 USB-Ethernet / SSH access with an ESP32 (field + hybrid mode)

Been messing around with trying to get SSH (or any live network interface) up on an **EntryNav1** head unit. Instead of buying a pile of different USB dongles, I threw together an ESP32 USB gadget probe to spoof different vendor VID:PIDs and watch the EP0 control requests to see which drivers the head unit actually binds.

**TL;DR:** I tested in **both plain field mode and hybrid mode** (`CAFD 00000DED` group `3004`, byte `0x30040B`), and out of 27 spoofed profiles, **only 3 bound a driver**—and none of them were the main ASIX / D-Link adapters that are supposedly needed to bring up `usbDLink0` / SSH.

### ASIX / D-Link test (`0B95:772B` & `2001:3C05`)
I specifically tested both the **ASIX AX88772B (`0B95:772B`)** and **D-Link DUB-E100 (`2001:3C05`)** profiles in **both field mode and hybrid mode**:
- Both mounted cleanly over USB (`SET_CONFIGURATION cfg=1 ACK`), so the HU definitely sees them.
- After mounting, nothing happened—`0` vendor, `0` MII, and `0` EEPROM requests. `asix.ko` never bound in either mode.
- `0` RX frames from the HU, no ARP reply from `192.0.2.2` (with the ESP at `192.0.2.1/24`), and every port I scanned (`22/tcp`, `23/tcp`, `3490/tcp`, `3804/tcp+udp`, `3806/tcp`, plus `48925/tcp` and the other internal ports) just timed out.

### 27-profile sweep — what *actually* bound
To make sure my ESP32 emulation wasn't just broken, I ran a sweep across 27 different USB-Ethernet and USB-Serial profiles. Only 3 got actual driver requests from the head unit:

- **SMSC LAN9512 (`0424:EC00`)** — `78` driver reqs (I put this in as a baseline sanity check, and it confirmed the ESP32 emulation and driver-binding detection actually work on this HU)
- **Prolific PL2303 Serial (`067B:2303`)** — `11` vendor control reqs (`0x40/0x01` & `0xC0/0x01` init sequence)
- **CDC-ACM Serial (`303A:4004`)** — `2` control reqs (`SET_LINE_CODING` & `SET_CTRL_LINE`)

Everything else I tried (including `ipheth`, `kaweth`, `cx82310_eth`, `int51x1`, FTDI, CP2102, CH340/341) either didn't mount or mounted with `reqs=0`. Even on the 3 that bound, I saw `0` RX frames.

### Where I'm stuck
Since SMSC LAN9512, PL2303, and CDC-ACM all clearly bound and talked to the ESP32, the USB gadget side seems solid—the HU just flat-out ignores ASIX/D-Link even with hybrid mode enabled.

Has anyone actually gotten `asix.ko` to bind on EntryNav1 in hybrid mode, or does it strictly require full debug mode? Also curious if anyone has looked into whether anything useful is wired up on the **SMSC LAN9512** or **PL2303 / CDC-ACM** side since those drivers are actually loaded and binding.

## Comment 47

Author: SirNumb
Created: 2026-12-30T13:40:12Z
Updated: 2026-12-30T13:40:12Z
ID: 8222721164
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8222721164

Shoutout to u/ClassicLawReader they managed to get ssh working on a car

https://github.com/BimmerSLO/entrynav1

## Comment 48

Author: Eigirdas
Created: 2026-12-30T13:40:34Z
Updated: 2026-12-30T13:40:34Z
ID: 8222730703
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8222730703

Hi guys, me too been working on getting ssh, today i found a promising repository: im still updating my pzdata atm (slow internet) and willing to give it a go https://github.com/BimmerSLO/entrynav1

## Comment 49

Author: GoelBiju
Created: 2026-12-30T13:55:49Z
Updated: 2026-12-30T14:24:47Z
ID: 8223128683
URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1#issuecomment-8223128683

Big credits to @BimmerSLO to get it working. We've been iterating over this the past night with @BimmerSLO and @lerngaertenforchheim to get this working right.

Just for everyone's information, the current working method is EVFS patching which requires flashing. It is specific at the moment for version `130.026.001`. Plan is to get it working agnostically across firmware versions, but that will mainly require testing. There are working versions for other firmwares, but these are untested, hopefully with more people using it that will change.

I've been outlining all the surfaces we have explored through https://github.com/GoelBiju/entrynav-research. @XanderSDK33 worth giving us an idea of how you had proposed? Is it a different exploit chain?

At present you will need PSdZData and the root password.
