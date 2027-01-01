# JayJay3071/nbt-android-auto #90: EntryNav1 without navigation: terminal access and CarPlay / Android Auto feasibility

- State: closed
- Created: 2026-12-06T14:30:10Z
- Author: GRlP3n
- URL: https://github.com/JayJay3071/nbt-android-auto/issues/90

## Body

Hi! I'm researching native CarPlay and Android Auto on a first-generation HU_ENTRYNAV, and would appreciate first-hand experience with legitimate terminal access or developing for this platform. Related: #68, but this car has the basic unit without navigation.

**Vehicle and unit**
- 2016 BMW F11 520d, original 6.5-inch display; actual resolution not verified.
- BimmerUtility identifies HU_ENTRYNAV (Headunit Basis), diagnostic address 0x63. No built-in navigation.
- HWEL-000019F7-004.002.001, BTLD-00001ABA-130.026.001, CAFD-00000DED-003.015.041.
- SWFL-00002466-130.026.001; media and phone MV/TV-130.026.001. The read-only software-name response was TEGRA_R19064A.

**What we have tried**
- Connected via ENET and read the gateway, F101 identification, head-unit IP, software name and hardware-variant data. F101 identifiers matched the exported SVT. We have an FA/SVT export and the HU coding file, but no complete firmware or filesystem backup.
- TCP connections to SSH port 22 and Telnet port 23 on the head unit itself were actively refused. No credentials were attempted.
- Offline inspection of a third-party entrynav.prg suggested separate jobs named _STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION and _STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION. A single status request (31 03 28) returned 7F 31 13, so we cannot infer the debug state. The PRG's provenance is not verified. We did not send the activation job, change diagnostic sessions or flash/write to the unit.
- We inspected BMW's public UPD07052 media update offline. Its manifest lists SWFL-00002466-130.026.001 as a dependency for two packages; their hashes match the manifest. The signature has not been verified, the package is not a full firmware image, and nothing was installed. We also inspected UPD07041 and UPD07044.
- EntryNav2 projects appear useful as references, but their installers and platform-specific components have not been tested or installed on this EntryNav1.

**Questions**
1. Has anyone obtained a shell, SSH or serial-console access on this first-generation, navigation-less hardware or the same software version? Is there a documented, recoverable method?
2. Does anyone know why this debug-status request returns 7F 31 13, or have verified documentation for the corresponding EntryNav1 diagnostic jobs?
3. Are there known read-only ways to obtain the OS, logs or a complete firmware image, or documented UART / bench approaches for this variant?
4. Has anyone attempted an EntryNav1 port and identified the display, audio, input, USB or Apple authentication interfaces needed for native CarPlay or Android Auto?

I'm looking for evidence specific to EntryNav1, including limitations and recovery requirements. I have not flashed an EntryNav2/NBT image or installed any experimental package. Thanks for any pointers!

## Comment by XanderSDK33 (2026-12-12T17:20:37Z)
URL: https://github.com/JayJay3071/nbt-android-auto/issues/90#issuecomment-7656368724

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

## Comment by XanderSDK33 (2026-12-12T19:16:28Z)
URL: https://github.com/JayJay3071/nbt-android-auto/issues/90#issuecomment-7658156849

Thanks for the detailed writeup @GRlP3n — we're clearly looking at the same locked platform from two sides. A few questions where your findings could open a non-invasive path, plus things I can share back:

**From your side, if you're willing:**
1. **The debug-related job names** you found in the entrynav.prg — ideally the full `_JOBS` list, or at least the debug/activation ones with their arguments/results. (My ISTA-EDIABAS refuses `_JOBS` offline — it insists on a live connection — and the .prg stores identifiers compiled, so I can't dump them locally without the car.)
2. **`31 03 28` → `7F 31 13`**: NRC 0x13 is incorrectMessageLength/invalidFormat, and RoutineControl normally wants a **2-byte** routineIdentifier — so was it maybe `31 01 28 xx` (start) rather than `31 03 28`? What does the SGBD job definition list as the full routine ID + arguments?
3. **Session / SecurityAccess**: did you try it inside an extended/programming session (`10 03` / `10 02`) first, and does the job description imply a `27` SecurityAccess level? If so — is the seed/key computed inside the SGBD, or delegated (i.e. potentially liftable)?
4. **UPD07052**: what's inside — a full firmware image, a partition layout, anything cleartext? Even the structure would help.

**What I can share back:**
- My read-only HSFZ/UDS method over ENET (reliable for IDs/coding/DTCs).
- The RCM / CVE-2018-6242 ("Fusée Gelée") angle in detail — on Tegra 2/3/4 it should bypass secure boot **and** SecurityAccess entirely, i.e. independent of whatever gates the debug job.
- I'm opening my unit soon and will post teardown photos + the recovery-mode USB PID (`0955:xxxx`) to pin the exact Tegra generation — the first public EntryNav1 board shots as far as I can find.

Happy to pool notes as this develops.

## Comment by GRlP3n (2026-12-16T18:29:12Z)
URL: https://github.com/JayJay3071/nbt-android-auto/issues/90#issuecomment-7781399089

Thanks @XanderSDK33 for both comments! The hardware comparison is helpful. My F11 has the non-navigation 19F7 unit on the 130.x software branch, so I’d be careful about generalizing between our two units.

I double-checked my notes. The status request was recorded as written in the original post. I didn’t change diagnostic sessions or run the activation job. The result was inconclusive, and I can’t verify the third-party PRG’s job definitions or access requirements.

I inspected UPD07052 offline. Its manifest lists my software version as a dependency for two packages. Both package hashes matched the manifest, but I haven’t verified the signature. I didn’t find a full firmware image or a partition map in that update. Nothing was installed or written to the head unit.

Thanks again for sharing your findings. If you come across any public documentation on display or audio compatibility across the navigation and non-navigation variants, I’d be interested to compare notes.
