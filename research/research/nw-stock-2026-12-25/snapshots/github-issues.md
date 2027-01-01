# GitHub-Issues, Auszuege (Abruf 25.12.2026)

Nur relevante Ausschnitte; Originale per API/URL. Namen und Zitate aus oeffentlichen Issues.

## JayJay3071/nbt-android-auto #90 (06.-24.12.2026)

URL: https://github.com/JayJay3071/nbt-android-auto/issues/90

GRlP3n, F11 2016, HU_ENTRYNAV, 130.026.001:

> "TCP connections to SSH port 22 and Telnet port 23 on the head unit itself were actively refused. No credentials were attempted."
>
> "Offline inspection of a third-party entrynav.prg suggested separate jobs named _STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION and _STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION. A single status request (31 03 28) returned 7F 31 13, so we cannot infer the debug state. The PRG's provenance is not verified."
>
> "I'm looking for evidence specific to EntryNav1, including limitations and recovery requirements."

XanderSDK33 (12.12.2026):

> "Network route = dead end (measured, not assumed) ... a complete 1-65535 TCP connect-scan returns zero open ports ... no sshd/telnet/adb/http."
>
> "Candidate root path ... NVIDIA Tegra Recovery Mode (RCM / APX, USB VID 0x0955) ... CVE-2018-6242 ... requires opening the case to find the force-recovery strap and reach the Tegra device-USB D+/D-; there is no EntryNav1-specific toolchain."

## oguzkarcan/EntryNav2-CarPlay #55 (24.12.2026, closed)

URL: https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/55

alpayhuzur:

> "Tencent KeenLab's 2018 security paper ... documents achieving root shell access specifically on a first-gen HU_ENTRYNAV unit (BMW X1, firmware MV-130.006.007 ...) via a USB firmware-update code-signing bypass. This is CVE-2018-9322."
>
> "KeenLab withheld the technical details (responsible disclosure), so there's no public PoC."

Kommentar (24.12.2026) zum UART:

> "the 'Debug UART interface' ... RX pin 11, TX pin 14, GND pin 16 ... the secondary microcontroller (MPC5668G family)."

Hinweis: Die KeenLab-EntryNav-Zuordnung wird in #1 von Xander nach Paper-Lektuere korrigiert; siehe unten.

## XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering #1 (25.12.2026)

URL: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1

XanderSDK33 (25.12.2026):

> "No - no shell yet, and definitely not passwordless."
>
> "The secondhand report is that an EntryNav1 debug job opens sshd until the next restart, but root still needs a password, and 27 SecurityAccess isn't offered in an extended session here (27 01/03/05 -> 7F 27 7F). The _STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION job exists, but a naive 31 03 28 -> 7F 31 13, so the exact routine ID isn't pinned. The Reddit root DES hash [REDACTED-ROOT-HASH] - dictionary + rules + incremental, no hit yet."
>
> "So two solder-free keys are still missing: (1) the SecurityAccess seed/key + the SID/RID for that debug-facility activation job (should be derivable from the diagnostic data in a full psdzdata - entrynav.prg / SWTL), and (2) the root password."
>
> "KeenLab 2018 paper: often cited as 'they rooted EntryNav' - read precisely, it isn't. Every demonstrated root shell is on HU_NBT ('hu-intel') via a firmware code-sign bypass; HU_ENTRYNAV only appears in their test fleet (an X1 F49, MV-130.006.007) with no EntryNav PoC."
>
> "the harness 'Debug UART' is wired to the secondary MCU (MPC5668) via a MAX3221E, not the Tegra ... there is no async UART on any reachable baseboard test point - console/USB0/JTAG exit on the NVIDIA card-edge"

## Sq00ky/Supra-iDrive6-Android-Auto #24 (Okt.-Dez. 2026)

URL: https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/issues/24

Arcide (18.11.2026): fragt, ob der Bavarian-SSH-Client auf EntryNav2 funktioniert.
Sq00ky (01.12.2026):

> "I believe that's entrynav - Bavarian doesn't support it afaik."

## JayJay3071/nbt-android-auto #68 (01.-25.12.2026)

URL: https://github.com/JayJay3071/nbt-android-auto/issues/68

DonShiro (01.12.2026):

> "I looked for SSH unlock methods for EntryNav1 and couldn't find any for my firmware (F14421A). I still don't know how to get SSH access. I tried port 22 over ENET and it just timed out."

## kdrcoding/bmw-headunit-carplay #27 (22.-25.12.2026)

URL: https://github.com/kdrcoding/bmw-headunit-carplay/issues/27

kdrcoding (25.12.2026):

> "Sorry, the original EntryNav isn't supported and we don't plan to add it. It would need a different head unit. EntryNav2 is supported."
