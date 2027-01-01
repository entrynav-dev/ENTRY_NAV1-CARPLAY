# Quellen und Einordnung (Stand 25.12.2026)

Alle URLs am 25.12.2026 abgerufen, soweit nicht anders vermerkt. Zitate sind gekuerzt und als Paraphrase/Zitat markiert. Keine vollstaendigen Seitenkopien; Details in `snapshots/`.

## Primaere Community-/Forenquellen

- **CarTechnology 80075, Seite 2** - https://cartechnology.co.uk/archive/index.php/thread-80075-2.html (Abruf 25.12.2026).
  - Wibbles (16.06.2023): "No one is going to share a L5 key on a public forum, end of."
  - b? (15.12.2026): "can anyone help me activate SSH Telnet on entrynav1?"
  - pRoxxxDD (15.12.2026): "It's already open in BOLO, but like in CIC, you need DUB-E100."
  - b? (16.12.2026): EntryNav1-Linux; "only these two: D-Link DUB-E100, ASIX AX88772B"; "Then you can connect to SSH. But probably still need the password."; DES-Hash `[REDACTED-ROOT-HASH]`.
  - Kein Login, keine IP, kein Port, kein Benutzername, keine Anleitung. Bedeutung von BOLO ungeklaert.
- **CarTechnology 123954** - https://cartechnology.co.uk/archive/index.php/thread-123954.html (20.-23.10.2026).
  - Vias: NOR-DebugMode-Adressen 0x03EC0100/0x03FC0100; dann ausdrueckliche Korrektur: "Sorry, I thought we were talking about Enavevo, not EntryNav." Kein EntryNav-1-Verfahren.
- **CarTechnology 111203, Seite 2** - https://cartechnology.co.uk/archive/index.php/thread-111203-2.html (20.10.2025).
  - pRoxxxDD: EntryNav funktioniert fuer SSH nicht ueber ENET; braucht USB-Ethernet (DUB-E100). Kontext: OrangeTool, EntryNav nur f5c Short-Code.
- **CarTechnology 125203** - https://cartechnology.co.uk/showthread.php?tid=125203 (27.11.2026).
  - NBT-EVO-Unit: "V850 Bolo version: 20051B / V850 App version: 20051B". Nur Suchindex/Snippet; Seite blockt teils Cloudflare.
- **CarTechnology 97240** - https://cartechnology.co.uk/showthread.php?tid=97240 (04.04.2025).
  - pRoxxxDD: "BOLO/app" im V850-/CIC-Umfeld. Nur Snippet.
- **Reddit r/CarHacking 1x0q2k1** - https://www.reddit.com/r/CarHacking/comments/1x0q2k1/hacking_2016_f56_mini_head_unit/ (08.10.2026).
  - `u/alfiestutoring`: 2016 F56 MINI Visual Boost, kein Navi; UART/57600-Idee; "Update: Got shell root password" (12.10.2026). Kein Passwort, kein Hash, kein Pinout; Unit wahrscheinlich BIS, EntryNav-1-Zuordnung nicht belegt.
  - Projekt-Snapshot: [1x0q2k1](../../references/reddit/1x0q2k1-hacking-2016-f56-mini-head-unit.md).

## GitHub-Issues (aktuelle Community-Forschung)

- **JayJay3071/nbt-android-auto #90** - https://github.com/JayJay3071/nbt-android-auto/issues/90 (06.-24.12.2026).
  - GRlP3n, F11 2016, HU_ENTRYNAV 130.026.001, HWEL 000019F7, BTLD 00001ABA 130.026.001, CAFD 00000DED: Port 22/23 aktiv refused; drittseitiges `entrynav.prg` nennt `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION` und `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION`; `31 03 28` -> `7F 31 13`; keine Aktivierung, kein Write, kein Shell. PRG-Provenienz unverifiziert.
  - Xander: F31 10/2015, ENET-Netzweg tot (0 offene Ports), RCM/CVE-2018-6242 als Kandidat; UPD07052 kein Full-Image.
- **oguzkarcan/EntryNav2-CarPlay #55** - https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/55 (24.12.2026, geschlossen).
  - alpayhuzur: KeenLab 2018 habe Root auf HU_ENTRYNAV gezeigt; CVE-2018-9322; spaeter UART-Fund (Fakra Pin 11/14/16). Diese KeenLab-Zuordnung ist nach Xanders Paper-Lesen falsch (siehe #1).
  - HINWEIS: Der Issue-Text ist eine Behauptung; im selben Issue keine EntryNav-Implementierung.
- **XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering #1** - https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1 (21.-25.12.2026).
  - Xander (25.12.2026): "No - no shell yet, and definitely not passwordless."; `27 01/03/05` -> `7F 27 7F` in Extended Session; Debug-Job existiert, `31 03 28` -> `7F 31 13`, Routine-ID nicht gepinnt; DES-Hash `[REDACTED-ROOT-HASH]` mit Dictionary/Rules/Incremental ohne Treffer; volle PSdZData-Extraktion fuer `entrynav.prg`/SWTL laeuft.
  - Xander: "KeenLab: Every demonstrated root shell is on HU_NBT ... HU_ENTRYNAV only appears in their test fleet ... no EntryNav PoC."
  - Xander: Harness-Debug-UART geht an MPC5668 (MCU) via MAX3221E, nicht an Tegra; kein async UART auf Baseboard; Tegra-Konsole/USB0/JTAG an NVIDIA-Kartenkante.
- **Sq00ky/Supra-iDrive6-Android-Auto #24** - https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/issues/24 (Okt.-Dez. 2026).
  - Arcide fragt, ob der Bavarian-SSH-Client auf EntryNav2 laeuft; Sq00ky (01.12.2026): "I believe that's entrynav - Bavarian doesn't support it afaik." Kein EntryNav-Support.
- **JayJay3071/nbt-android-auto #68** - https://github.com/JayJay3071/nbt-android-auto/issues/68 (01.-25.12.2026).
  - DonShiro (01.12.2026): keine SSH-Unlock-Methode fuer EntryNav1/F14421A gefunden; Port 22 ueber ENET timeout.
- **kdrcoding/bmw-headunit-carplay #27** - https://github.com/kdrcoding/bmw-headunit-carplay/issues/27 (22.-25.12.2026).
  - Maintainer (25.12.2026): "original EntryNav isn't supported and we don't plan to add it"; EntryNav2 supported.
- **salihsavuran/EntryNav-Research** - https://github.com/salihsavuran/EntryNav-Research (25.12.2026).
  - Community-Hardwareatlas/Update-Analyse; keine Zugangsprozedur, keine Shell. **EntryNavLab** (QEMU) unter https://github.com/salihsavuran/EntryNavLab.

## SGBD / Coding / Debug-Jobs

- **EdiabasX SGBD-Referenz `entrynav.prg`** - https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav (GitHub: https://github.com/emdzej/ediabasx-docs-sgbd).
  - `_STEUERN_CODING_MM_FACTORY`: "Set and restore coding data for MM factory test"; Arg 0x00 restore default, 0x01 set MM Factory Test.
  - `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION`; `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION`: Arg 0x00 Off, 0x01 On.
  - Keine Request-Bytes, keine SecurityAccess-Angabe, keine Erreichbarkeitsgarantie.
- **BimmerCode Expert Mode / HU_ENTRYNAV** - Community-Guide: https://gizliozellikacma.com/en/coding-auto-steering-heat-bmw-all-g-series-bimmercode-expert-mode-guide
  - "For Esys: HU_MGU or HU_NBT2 or HU_EntryNav -> Right Click -> Read Coding Data -> Edit FDL"; "For BimmerCode: HeadUnit -> Expert Mode". Zeigt FDL-Bearbeitung auf HU_EntryNav, aber keinen Hybrid/Debug/System-Adjustment-Parameter.
- **Bimmerpost F30 6.5->8.8 Thread** - https://f30.bimmerpost.com/forums/showthread.php?t=1213730&page=59 (u.a. BimmerCode HU_ENTRYNAV 3000 HMI/3001 ExBox).
- **BimmerFest CAFD HU_ENTRYNAV** - https://www.bimmerfest.com/threads/cafd-file-for-hu_entrynav-disappeared-idrive-dead-after-unsuccessful-coding.889045/
  - CAFD_00000DED; FDL-Aenderung ONLINE_SERVICES; kein Debug/Hybrid.

## Security-Research / Exploit-Kontext

- **KeenLab, "Experimental Security Assessment of BMW Cars"** - https://keenlab.tencent.com/en/whitepapers/Experimental_Security_Assessment_of_BMW_Cars_by_KeenLab.pdf (2018).
  - Root-Shells auf HU_NBT; HU_ENTRYNAV nur Testflotte; keine technischen Details/PoC.
- **CVE-2018-9322** - https://nvd.nist.gov/vuln/detail/CVE-2018-9322
  - Code-Signatur-Bypass fuer Firmware-Updates, Root-Shell (NBT-Kontext); kein oeffentlicher EntryNav-PoC.
- **CVE-2018-6242 (Fusee Gelee / Tegra RCM)** - https://nvd.nist.gov/vuln/detail/CVE-2018-6242
  - BootROM-Codeexec auf Tegra 2/3/4; physischer Zugriff, EntryNav-Toolchain fehlt.
- **Projekt-Dokumente** (lokal, nicht oeffentlich):
  - [root-ssh-exploit](../../docs/root-ssh-exploit-2026-12-23.md)
  - [gate-freie-routen](../../docs/gate-freie-routen-2026-12-25.md)
  - [GESAMTSTAND](../../docs/GESAMTSTAND-2026-12-25.md)
  - [hu-schwachstellen](../../docs/hu-schwachstellen-internet-2026-12-25.md)
  - [dlt-injection](../../docs/dlt-injection-2026-12-25.md)
  - [gesamter Quellenbestand](../../docs/quellen.md)

## Abruf-/Pruefstatus

- CarTech 80075/123954/125203/97240: teils Cloudflare; Inhalte aus Archiv/ Suchindex + Projekt-Snapshots; 80075-Seite-2-Volltext am 20.12.2026 gelesen (Projekt).
- GitHub-Issues per API gelesen; Zitate gekuerzt.
- BimmerCode-Guide und F30-Thread am 25.12.2026 per Web-Fetch gelesen.
- Keine Konten, keine Nachrichten, keine Kaeufe, keine Fahrzeugkommandos.
