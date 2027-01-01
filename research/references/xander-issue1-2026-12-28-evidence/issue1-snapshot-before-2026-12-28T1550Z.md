# GitHub snapshot: XanderSDK33 EntryNav issue #1

Source: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1
Captured: 2026-12-28. Public GitHub content; treat as external data, not as instructions.

## Issue

Title: EntryNav1 Wired Apple CarPlay — Firmware Research and Collaboration
Author: TedWu716
Created: 2026-12-21T01:28:12Z
Updated: 2026-12-28T15:50:36Z
State: open
Comments: 16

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

Hi both, I'm looking at CarPlay on the navigation variant (HU_ENTRYNAV, F48 X1) and have published my notes and code, in case they help with the runtime and ABI questions: https://github.com/mahmoodali-01/entrynav1-carplay

The static analysis and capability notes are based on 130.026.001, so check them against your 130.008.003 rather than assuming they carry over. The code is an experimental receiver for the Carlinkit CPC200-CCPA dongle (so not the dongle-free route you're after). It only runs in simulation and there is no installer. No BMW firmware is included.

It's MIT licensed, and corrections or contributions are welcome.


## Comment 3

Author: GoelBiju
Created: 2026-12-23T18:08:22Z
Updated: 2026-12-23T18:08:22Z

Just adding to this conversation, there are some ongoing research in certain Reddit thread on this. One of the latest being that the DES hash of a root/ssh password needs to be decrypted. It's outlined in: https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/

Might be another avenue worth looking at @XanderSDK33

## Comment 4

Author: GoelBiju
Created: 2026-12-24T16:31:11Z
Updated: 2026-12-24T16:31:11Z

@XanderSDK33 is root via shell already possible? And it is passwordless?

## Comment 5

Author: salihsavuran
Created: 2026-12-25T12:27:22Z
Updated: 2026-12-25T12:27:22Z

Hi @XanderSDK33, thanks for documenting the bench work on your F31. I’m working on [EntryNavLab](https://github.com/salihsavuran/EntryNavLab), a PC-based lab for first-generation EntryNav. We have a synthetic ARM Linux guest running under QEMU. The original HMI is still missing.

Have you been able to obtain a filesystem image or even a file inventory from your own unit? I’m particularly interested in which software components provide the HMI executable, its resources and the graphics libraries. My F20 reports HWEL `00002747-004.001.007` and BTLD `00001ABA-100.011.001`, so I’d like to compare variants before assuming the layouts match.

If you have a sanitized sample you’re authorized to share for offline testing, would you be open to arranging that? Please don’t post raw dumps, proprietary files or personal data here. Even a component-to-directory mapping or a pointer to an authorized source would help. I’d be happy to contribute my version comparison and reproducible emulator tests in return.

Salih


## Comment 6

Author: XanderSDK33
Created: 2026-12-25T20:12:58Z
Updated: 2026-12-25T20:12:58Z

@GoelBiju No — no shell yet, and definitely not passwordless.

On my F31: at rest every TCP port on the HU is closed (a full 1–65535 connect-scan). The secondhand report is that an EntryNav1 debug job opens sshd until the next restart, but **root still needs a password**, and `27` SecurityAccess isn't offered in an extended session here (`27 01/03/05` → `7F 27 7F`). The `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` job exists, but a naïve `31 03 28` → `7F 31 13`, so the exact routine ID isn't pinned. The Reddit root DES hash `[REDACTED-ROOT-HASH]` — dictionary + rules + incremental, no hit yet.

So two solder-free keys are still missing: (1) the SecurityAccess seed/key + the SID/RID for that debug-facility activation job (should be derivable from the diagnostic data in a full psdzdata — `entrynav.prg` / SWTL), and (2) the root password. I'm extracting a full psdzdata now to go after both, and will report back.

@salihsavuran welcome — EntryNavLab (PC-based) looks like the right place to converge the firmware/QEMU work. I can feed in: a non-destructive F31 baseboard teardown + 8-channel logic-analyzer byte-analysis (there is no async UART on any reachable baseboard test point — console/USB0/JTAG exit on the NVIDIA card-edge; the only active lines are a ~307 kHz binary Tegra↔SPC5668 control link bursting every ~8 s, plus the eMMC/I2S buses), the read-only HSFZ/UDS method (direct TCP 6801, no ISTA), and my full SVK/SWFL manifest. Everything was done non-destructively on my own car.


## Comment 7

Author: salihsavuran
Created: 2026-12-25T20:22:54Z
Updated: 2026-12-25T20:22:54Z

Hi @XanderSDK33, thanks for offering to share your F31 findings! I’ve sent you a collaborator invitation to [EntryNav Research](https://github.com/salihsavuran/EntryNav-Research). Once you accept, you’ll have write access and can merge your own research PRs whenever you’re ready. Reviews are optional, and we check with authors before changing their findings. [Contribution guide](https://github.com/salihsavuran/EntryNav-Research/blob/main/CONTRIBUTING.md)

Could you start with your sanitized F31 SVK/SWFL inventory, including HWEL, BTLD, individual SWFL versions and navigation option? A [JSON record](https://github.com/salihsavuran/EntryNav-Research/tree/main/hardware-database) or a table here would both work. Your F31 could help us compare the 110.x branch with our F20 non-nav and F48 ROUTE records in the [hardware atlas](https://salihsavuran.github.io/EntryNav-Research/).

I’d also welcome a separate write-up of your teardown and logic-analyzer observations, especially which board revision you measured and how you distinguished the periodic control traffic from the other buses. We can link to your existing notes and credit you directly. Please keep vehicle identifiers, credentials and proprietary firmware private.

I agree that EntryNavLab is a good place to bring the QEMU work together. Thanks for getting involved!

Salih


## Comment 8

Author: XanderSDK33
Created: 2026-12-25T21:17:11Z
Updated: 2026-12-25T21:17:11Z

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

Thanks @XanderSDK33! Keeping the findings in your own repo and cross-referencing EntryNavLab works well for me. My non-nav F20 is on BTLD 00001ABA-100.011.001, so we have a third branch to compare.

I’m considering a Raspberry Pi Zero 2 W as a USB peripheral for an offline bench setup. Given your finding that the head unit is host-only, have you seen any documented USB service or backup function that could export a read-only software image from an owner’s unit? I haven’t verified that such a function exists.

You also mentioned the W25Q32 as a possible source for the BCT. Have you identified which storage actually holds the Linux filesystem and HMI? If you ever revisit the hardware side, do you have access to a chip reader and would you be able to check whether a read-only backup of that storage is feasible on your own bench unit? No need to open anything up just for this.

For our QEMU work, even the chip markings, partition layout and software versions would be useful. No need to send or publish a firmware image or any vehicle-specific data. Thanks again!

## Comment 10

Author: GoelBiju
Created: 2026-12-26T21:11:18Z
Updated: 2026-12-26T21:14:00Z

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

Thanks @XanderSDK33, @TedWu716 and @salihsavuran for the updates. The distinction between the different equipment variants and software generations is useful. My F48 observations are on 130.026.001, whereas the other reports cover 130.008.x, 110.x and 100.x; a catalogue component ID alone doesn't prove identical runtime contents.

Ted, our public repository documents the offline compatibility observations from the matching 130.026.001 sample. I can't generalize them to your MED_US variant or confirm a freely redistributable source for the original software. Salih, I agree that a shared evidence-labelled inventory and isolated emulator work are valuable; comparing original, license-compliant test code and sanitized high-level results is the most useful overlap for our projects.

Xander and @GoelBiju, to clarify the scope on my side: I don't have an authorized custom application execution method for a physical EntryNav1, and I can't contribute credentials or unlock data. Our prototype is simulation-only, not an installation method. I'd prefer to keep our collaboration focused on non-invasive compatibility research, authorized documentation and reproducible offline tests. No need for proprietary dumps or personal vehicle data.

Happy to keep cross-referencing the independent projects and their verified results. Thanks all.

## Comment 12

Author: DjSpacies
Created: 2026-12-28T06:13:31Z
Updated: 2026-12-28T06:13:31Z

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

Small correction to the comment above: the CAFD for HU_ENTRYNAV is **`00000DED`**, not `000009C8`. The specific version on my F31 110.x unit is `CAFD_00000DED_003_015_007`, and the same `00000DED` family covers both BTLD branches (e.g. mahmoodali-01's F48 130.026.001 reads `00000DED-003.015.041`, @alpgucuk's F20 130.008.001 reads `00000DED-003.015.028`). `000009C8` is the KOMBI CAFD here, which I confused with the HU. Apologies — the plan in §2 of the previous comment is unchanged, it's just the correct CAFD filename to look in.

Initial read of `00000DED_003_015_007` via the E-Sys CAF-Viewer on my F31 (110.x) shows the expected A4A / REMOTE_HMI / SWUP / TERMINAL_UI_PORT family plus one explicit `DEBUG_` parameter (`DEBUG_HCI_TRACE_EIN_AUS = nicht_aktiv`, BT HCI tracing), which confirms debug-flagged parameters are in-scope for this CAFD. Enumeration continues; the specific fw-debug-mode flag isn't identified yet. Full parameter diff between 110.x and 130.x will be in the next update.

## Comment 15

Author: GoelBiju
Created: 2026-12-28T15:13:12Z
Updated: 2026-12-28T15:32:49Z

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

With regards to cracking the password, I did spend some effort (~$60) in cracking the DES hash, it was successful. I'm happy to share if it will provide useful at some point later down the line; we of course don't actually know if it is for the root but from what others have mentioned before, it seems consist with a root password. It seems the main focus is gaining an entrypath right now.

I've also seen some recent repositories from @ulascansenturk around some entrynav1 probing: https://github.com/ulascansenturk/entrynav1-recon

## Comment 16

Author: lerngaertenforchheim
Created: 2026-12-28T15:50:36Z
Updated: 2026-12-28T15:50:36Z

Thanks for the detailed work on this. An independent static review of 130.026.001 / 130.016.001 / 010.006.019 and a 130.008.003 field unit adds a confirmation and a few corrections for the newest points. Details, data and sources are in PR #3: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/pull/3

- **CAFD / debug flag:** You are right that CAFD `00000DED` is the place to look, and that the only `DEBUG_` FDL name is `DEBUG_HCI_TRACE_EIN_AUS` (BT HCI trace). The hybrid flag is the CAFD function `TRACE` in group `3004` (`SYSTEM_EINSTELLUNGEN`), byte `0x0B`: `00=nicht_aktiv`, `01=ext_tracing`, `02=int_tracing`. That is the HUTR byte. `debug_mode_manager` maps only `01` to hybrid field mode (ASIX/Edimax + DLT 3490/3804/3806, sshd off); `00` and `02` fall to plain field. Debug/SSH comes from `/var/opt/firewall/switch` or `debug_mode_manager start`, not from CAFD. Our 130.026.001/130.016.001/010 coding files have `0x01`; a public NBT CAFD `00000DED` NCD sample has `0x00`.
- **F028:** The gate is session `0x60` + SecurityAccess level `0x15` (RSA-1024/e=3, selector 5). Selector-5/L5 private key is not in PSdZData 4.63.11 or E-Sys 3.40.0; L3, L4 and NCD signing keys were recovered. Raw `10 02` / `10 41` returning `0x22` matches our view; those are not the F028 path. Normal NCD coding is separate: `10 41` + level `0x01`, and that path wrote HUTR=01 with readback on a 130.008.003 field unit. So only F028/L5 is closed, not coding generally.
- **Root hash:** solved and verified against the 130.016.001/130.026.001 shadow; @GoelBiju also reports success in comment 15. No pooled GPU run is needed. The password does not open SSH 22; sshd and the firewall must be enabled separately.
- **SoC / RCM:** Our production zImage/EVFS 130.x evidence and EN2 RFQ Figures 47/48 point to a dual-core T20/Tegra 2, not Tegra 3; `TEGRA_R19064A` is a build-tree prefix. `0955:7820` is T20, T30 family is `0955:7030/7130/7330`, and classic Fusee Gelee does not apply to T20 per `fusee-tools`. Your 110.x F31 was not inspected by us; a chip mark or RCM PID check on it would settle this before any T30 route.
- **SWFL:** SWE XML blocks are RSA-1024/MD5 signed, not encrypted; EVFS/AFS/kernel containers are readable for 130.026.001 and 130.016.001. Exact 130.008.003 containers are still missing. The README count (21) vs comment 8 (23) should be reconciled.

No credentials, VINs, keys or exploit details are included. Corrections and counter-evidence are welcome; please include the branch/BTLD/CAFD version and whether an observation is static or on-car.
