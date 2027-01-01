# JayJay3071/nbt-android-auto #68: Porting question: wired CarPlay on first-generation HU_ENTRYNAV (F30, Business navigation, ROUTE)

- State: closed
- Created: 2026-12-01T19:47:36Z
- Author: DonShiro
- URL: https://github.com/JayJay3071/nbt-android-auto/issues/68

## Body

Has anyone investigated native wired CarPlay on the first-generation HU_ENTRYNAV with Business navigation? My F30 was built in May 2015. The navigation screen shows Road Map Europe ROUTE 2015-1 and RL_EntryNav_Nav_F14421A. This differs from EntryNav2 (WAY) and from the navigation-less base unit discussed in #20.

I understand the current binaries target the Professional NBT's QNX/x86 environment. Has anyone identified the application CPU and OS on a production EntryNav1, or found usable interfaces for Apple authentication, H.264 display and PCM audio? Is there an existing branch or bench report for this variant? If no port is known, which read-only identification data would help assess feasibility?

I have not installed the NBT payload on this unit. Thanks for any first-hand pointers.


## Comment by ozi-e (2026-12-01T21:24:48Z)
URL: https://github.com/JayJay3071/nbt-android-auto/issues/68#issuecomment-7326213727

first things first I wouldn't attempt installing this right now if I were you

to be honest you can start verifying potential compatibility by gaining terminal access first (UART or SSH) and then verifying the hardware specifications.
from what I understand HU_ENTRYNAV runs on ARM architecture (nvidia tegra) and not x86 intel.

## Comment by DonShiro (2026-12-01T22:31:07Z)
URL: https://github.com/JayJay3071/nbt-android-auto/issues/68#issuecomment-7327967343

Thanks, that lines up with what I found. I’m holding off on installing the NBT build. One of the [EntryNav software architects](https://www.freelancermap.com/profile/fedor-solodovnik) describes it as Linux on a Tegra II, and the binaries I checked in BMW’s `UPD07041` EntryNav update were 32-bit ARM. That update also has `libBMWiAP` and `libApple_plugin`. I’m still figuring out whether those are useful for CarPlay and what the unit exposes for H.264 video and PCM audio.

I looked for SSH unlock methods for EntryNav1 and couldn’t find any for my firmware (`F14421A`). I still don’t know how to get SSH access. I tried port 22 over ENET and it just timed out. Have you had terminal access on an EntryNav1 yourself, either through SSH or UART? Even a boot log from a similar unit would help.


## Comment by XanderSDK33 (2026-12-12T17:21:22Z)
URL: https://github.com/JayJay3071/nbt-android-auto/issues/68#issuecomment-7656380814

### EntryNav1 / HU_ENTRYNAV (Magneti Marelli): hardware ID, proven network lockdown, and a candidate root path (Tegra RCM / CVE-2018-6242)

Posting for others stuck on first-gen EntryNav (cf. #68, #90). All obtained non-destructively on an F31 330d (10/2015, EU-spec), over the OEM ENET/OBD link plus a label read.

**Unit ID (to help you match):**
- BMW P/N (ZB) **9399436**; Type **"NAV ECE 01DF"**; product line printed **"EN1"**; **Magneti Marelli**, built 10/2015 in Slovakia; MM p/n 503551172133.
- SVK: HWEL **000019FA** v004.002.001 · BTLD **00001ABA** v110.003.005 (older 110.x branch) · CAFD **00000DED** v003.015.007 · SWFL 00002250 family · IBAD 0000246A · FLSL 0000246E · NAVD 00001DDF. I-Step/SW F020-15-07-501.
- SoC: **NVIDIA Tegra** (the HU's own NIC uses NVIDIA OUI 00:04:4b). Generation not yet pinned; for this era it is Tegra 2 or 3.

**Network route = dead end (measured, not assumed):**
- The HU's NVIDIA-OUI interface does DHCP on the ENET segment but runs a full DROP firewall: a complete 1–65535 TCP connect-scan returns **zero open ports**, no RST, ICMP dropped → no sshd/telnet/adb/http. (Leased it an IP via Windows ICS, then scanned.) Matches the refused SSH/telnet others reported. There is no network shell to find.

**What works but is not code-exec:** read-only diagnostics over ENET (HSFZ/UDS to the FEM gateway, TCP 6801) — fine for IDs/coding/DTCs, but gateway-routed UDS; no shell/FS.

**Candidate root path (the point of this post):** NVIDIA Tegra Recovery Mode (RCM / "APX", USB VID 0x0955). Every Tegra before T186/X2 — i.e. Tegra 2/3/4 — is affected by the BootROM RCM bug **CVE-2018-6242 ("Fusée Gelée")**: unauthenticated arbitrary code execution from the bootrom USB stack, **bypassing secure boot and SBK fuses**, and the bootrom cannot be patched after the unit leaves the factory. On Tegra 3 the established flow (Surface RT; tofurky/tegra30_debrick) is: RCM payload → patch the security-mode check → nvflash unlocked → dump/flash. This looks far more promising than a UART login, which secure boot will likely gate.
- **Cheap Step 0 to confirm applicability:** force the unit into recovery and read the USB PID — `0955:7820` = Tegra 2 (AP20), `0955:7330` = Tegra 3 (T30). A pre-T186 PID ⇒ Fusée-Gelée-class exploitable.

**Caveats / open work:** you still must open the case to find the force-recovery strap and reach the Tegra device-USB D+/D−; there is no EntryNav1-specific toolchain, so adapt Tegra 2/3 community tooling; dump everything before writing; bricking is possible. I cannot find any published EntryNav1 teardown or UART/recovery pinout — so this is pioneering, but the bootrom bug makes it genuinely viable.

Happy to share the read-only HSFZ/UDS method and the full SVK/firmware details if useful.
