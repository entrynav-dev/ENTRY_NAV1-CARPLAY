# XanderSDK33: Teardown, Header, RCM, HUD, SWFL-Rollen (24.12.2026)

Quelle: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering
(Snapshot: `references/xander-sdk33-2026-12-24/`, README.md SHA-256
`a589fdb2a91b9601e053f7ca7ec9855dc401f130c5c61a1950225e7472cbb669`, 28.323 Bytes,
427 Zeilen, 7 Bilder; Commit `2434a803685abef135acd8574db41e6eea55e67f` vom
22.12.2026 08:58 +0100; 6 Stars; **keine Lizenzangabe**; read-only, nicht
beschrieben). Das Repo ist ein Bericht des Besitzers eines F31 330d (10/2015,
EU), aufgenommen am eigenen Auto und am Bench-Tisch, plus eine Andream-Box im
Anhang. Nichts davon wurde an unserem F31 oder am Bench nachgemessen; die
Abschnitte "Geprueft" nennen unsere Gegenproben an EVFS/AFS/Kernel 130_026_001.

Verwandt: Issue #1 (offen, 4 Kommentare, Stand 24.12. 16:31 UTC) mit
TedWu716 (F30 320i, non-nav, 130_008.003, `MED_US_10DF_12`, 18 SWFL),
mahmoodali-01 (eigenes Repo, siehe `references/mahmoodali-entrynav1-carplay-2026-12-24/`)
und GoelBiju (Reddit-Thread 1ypowoe, DES-Hash, Frage "root via shell already
possible? passwordless?"). Einordnung: `docs/open-source-repos.md`.

## 1. Was neu ist gegenueber unserem Stand (23./24.12.)

Grep ueber unsere docs/README vor diesem Bericht: **0 Treffer** fuer SPC5668,
INAP375T, EPM570, CDCE937, THGBM4G6D1KBAIR, W25Q32, ADV7180, HM11PNL,
TLF4277, `AK 22 15366`, `900-60852`, `307.7`, `7000E450`, `7F 27 7F`,
`50 03 00 32`, `22 F186`, `HUD_Terminal`, `CPxyHUD`, `SPHE8388`,
`NavigationNextTurn`, `ttyS0::respawn` und `2468` (nur 225D/M unflektiert;
vorhanden waren TEF7000, SAF7741, `0955:7820/7330`, 225D/2467/2469/268D).
Daraus die neue Information in Stichworten:

| Thema | Xander-Befund | Status bei uns |
|---|---|---|
| Modulbau | **NVIDIA VCM** `900-60852-4223-300 S`, steckbar, eigener Micron-NAND, Sockel Yamaichi `AK 22 15366 FF` | voellig neu |
| Baseboard-Chips | SPC5668GVMG (MOST/HUD-Gateway), APiX2 INAP375T, Altera EPM570, CDCE937, Toshiba THGBM4G6D1KBAIR, Winbond W25Q32, ADV7180, u-blox, Pulse HM11PNL, 2x TLF4277 | voellig neu |
| Header-Messung | Header C 2x12, B 2x20, A 1x5 (Luefter); Pin-Tabellen mit Volt + Decode | voellig neu |
| Busse | 307,7-kHz-SPI-artige Leitung (C4b Takt, C5o Daten), ~MHz-Bus (C7o Takt, C6o Daten), Bursts alle ~8 s | voellig neu |
| UDS live | `10 03` -> `50 03 00 32 01 F4`, `22 F186` -> `03 81`, `27 01/03/05` -> `7F 27 7F`, `31 03 28` -> `7F 31 13` | neu (deckt sich mit EdiabasX-Doku) |
| RCM | PMC-Schreibwerte `0x2 -> 0x7000E450`, `0x10 -> 0x7000E400`; PID-Erwartung `0955:70xx/73xx` | neu; von uns gegen Linux verifiziert, s. Abschnitt 4 |
| HUD | MOST FBlock **0x82 (HUD_Terminal)**, Zeichenflaeche (Polygone + UTF-16BE) ueber `vmostd`/`libvmostclient.so.1` | FBlock-Nummer neu; unsere HMI-Klassen liegen vor |
| Andream | SPHE8388, BusyBox 1.24 + Qt 5.3.2 + DirectFB, root ohne Passwort, Firmware unsigniert | voellig neu |
| Firmware | Manifest 21 SWFL; offene Frage "SWFL signiert oder verschluesselt?" | von uns beantwortet, s. Abschnitt 6 |

## 2. Hardware-Karte

**VCM (das "Gehirn"):** NVIDIA `900-60852-4223-300 S`, Made in China, eigener
**Micron-NAND** (29F-Serie), beides unter einem genoppten Heatspreader (nicht
entfernt). Der Tegra darauf ist laut Xander **Tegra 3** (Begruendung:
Softwarestring `TEGRA_R19064A`, NVIDIA-OUI `00:04:4b`). USB0/FORCE_RECOV/UART
verlassen das Modul "almost certainly" nur ueber die Kartenkante; fuer Board
und Sockel gibt es keinen oeffentlichen Pinout. Ein `900-60852`-VCM soll
frueher auch in Tesla Model S (2x) gesteckt haben - reine Anfrage, nicht
belegt.

**Baseboard (Fahrzeugseite):**

| Chip | Markierung | Funktion laut Xander |
|---|---|---|
| Power-MCU/MOST | NXP/Freescale **SPC5668GVMG** | MOST-/HUD-Gateway (Bruecke zu KOMBI/HUD) |
| Video-Serializer | inova **APiX2 INAP375T** | CID 8.8" ueber eine APIX/HSD-Koaxleitung |
| Glue Logic | Altera **EPM570F100A5N** (MAX II CPLD) | neben dem SPC5668 |
| Clock-Synth | TI **CDCE937PW** | programmierbare Takte |
| eMMC | Toshiba **THGBM4G6D1KBAIR** (~4 GB, Datecode 1539) | Datenspeicher |
| SPI-NOR | Winbond **W25Q32** (4 MB, SOIC-8) | vermutlich BCT/Bootloader des Tegra |
| CVBS-Decoder | **ADV7180** | Rueckfahrkamera |
| Tuner | NXP **TEF7000HN** | Radio |
| Audio-DSP | NXP **SAF7741HV**-Klasse (Die `ZSD15381`/`58R154.1`) | Audio |
| GPS | **u-blox** | GNSS |
| Ethernet-Magnetics | Pulse **HM11PNL** | ENET-PHY-Pfad |
| LDOs | 2x Infineon **TLF4277** | Stromversorgung |

Damit ist der HUD-Datenpfad laut Xander **Tegra -> SPC5668 -> MOST -> KOMBI ->
HUD**; die 307,7-kHz-Leitung wird als genau diese Bruecke vermutet. Der
SPC5668 ist auch die MPC5668-Familie aus der FCC-Spec EN2 (dort als
Debug-UART-MCU ueber MAX3221E beschrieben) - Xander nennt keinen UART an
diesem Chip.

**Header (eigene Nummerierung des Autors: Buchstabe + Spalte + Reihe,
b = oben, o = unten):**

- Header **C (2x12)** Signale: Pos 1/2/3 oben bzw. unten 3,3 V Rails; **Pos 4
  oben (C4b) = 307,7-kHz-Takt**; **Pos 5 unten (C5o) = dessen Daten**; Pos 6-9
  = MHz-Bus (C6o Daten, C7o Takt); Pos 10-12 = GND.
- Header **B (2x20)** Strom/GND: fast alles 0 V; **B5b = 5,2 V**,
  **B20o = 8,2 V** (Vorsicht, s. unten); **B20b = GND-Referenz**.
- Header **A (1x5)** = Luefter (alle Pins GND); keine Konsole.
- **Kein async-UART** an irgendeinem erreichbaren Baseboard-Punkt; alles Rail
  oder synchroner Bus. 1-MHz-Abtastung reicht nicht (Puls ~1 us im Sample-
  Raster); 4 MHz noetig. Analyzer-Falle: Probe-Label CHn = PulseView D(n-1).
- **307,7-kHz-Bus:** C4b Takt (Medianperiode 3,25 us), C5o Daten; 64 % der
  Datenflanken innerhalb 2 Samples einer Taktflanke; SPI-Decode binaer, kein
  ASCII; Bursts ca. alle 8 s. **MHz-Bus:** C7o 38,2 M Transitionen/50 s, C6o
  11,4 M, Run-Laengen 1-12 us - synchron, kein UART (ein async-Decoder
  lieferte nur scheinbar ASCII).

**Falle:** Xander hat einen 1,8-V-USB-UART-Adapter auf **B20o** gesetzt, ohne
vorher zu messen; der Pin hat 8,2 V, der FTDI starb sofort. Regel: jeden Pin
vor dem Anklemmen mit dem Multimeter messen. Zweiter, reversibler Vorfall:
offener MOST-Lichtwellenleiter haelt den Ring wach (TX-LED flackert); HU-
Quadlock-Strom ziehen, Faser neu stecken.

**Sackgassen (gemessen):** ENET-Scan 1-65535 = 0 offene Ports, DROP-Firewall,
kein RST; DoIP 50160/50161 wird nicht bedient (nur HSFZ 6801); SecurityAccess
im Extended Session nicht angeboten; der silberne "USB-C"-Verdacht war eine
Reflexion; der leere Hirose-Stecker ist der CD-Wechsler-Anschluss (ST
STA1050 + Amtek AM5810); Media-USB ist Host-only.

## 3. UDS-Messungen (HU 0x63, direkt HSFZ, ohne ISTA)

| Request | Antwort | Bedeutung |
|---|---|---|
| `10 03` | `50 03 00 32 01 F4` | Extended Session OK, P2 = 50 ms, P2* = 5 s |
| `22 F186` | `03 81` | aktive Session 0x03 bestaetigt |
| `27 01` / `27 03` / `27 05` | `7F 27 7F` | SecurityAccess in dieser Session nicht angeboten |
| `31 03 28` | `7F 31 13` | falsche Laenge/Format; Routine-ID ist 2 Byte |

Deckt sich mit unserer EdiabasX-Doku (Status-/Steuer-Jobs
`_STATUS_/..._ACTIVATION`, ARG `0x00`/`0x01`, SID/RID nicht dokumentiert):
die Aktivierung ist eine RoutineControl mit 2-Byte-RID; SecurityAccess liegt
hinter `10 02` + Seed/Key (BMW-signiert). Kein Code-Ausfuehrungsweg.

## 4. RCM / Fusee Gelee: Xanders Werte, unsere Verifikation

Xander (Trigger software-seitig, "T30 values still to be verified"):
PMC-Recovery-Bit setzen, dann Reset: `0x2 -> 0x7000E450`, `0x10 -> 0x7000E400`.
Erwartete RCM-PID `0955:70xx/71xx/73xx`, "Tegra USB0".

**Gegenprobe gegen Upstream Linux (v6.6) `drivers/soc/tegra/pmc.c`:** PMC-Basis
`0x7000e400`; `PMC_CNTRL` Offset 0, `MAIN_RST = BIT(4) = 0x10`; `SCRATCH0`
Offset `0x50` -> `0x7000E450`; `PMC_SCRATCH0_MODE_RCM = BIT(1) = 0x2`;
`tegra30_pmc_soc.regs = &tegra20_pmc_regs` (gleiche Registeroffsets fuer
Tegra 20 und 30). Xanders Adressen und Werte sind damit **bestaetigt**.

**PIDs:** `devicehunt` fuehrt `0955:7820` = Tegra 2 (T20), `0955:7030` =
Tegra 3 (T30). `libre-tegra/fusee-launcher-new` `SoC.py`:
`T20_PIDS = [0x7420, 0x7820, 0x7F20]`, `T30_PIDS = [0x7030, 0x7130, 0x7330]`
(SKU-abhaengig; Ouya 7030, Surface RT 7130, Nexus 7 7330). **Korrektur zu
unserer frueheren Notiz:** `0955:7820` ist **T20**, nicht T30. Xanders
"70xx/73xx" ist die T30-Familie; bei T20 waere 7820 zu sehen.

**T20-Caveat (wichtig gegen voreilige Hoffnung):**
`libre-tegra/fusee-tools` README: "Unlike newer generations, the Tegra 2 does
not support the classic Fusee Gelee exploit"; SBK-Dump ueber `fusee-launcher`
(Script `dump_sbk.sh -s T20`, Aufruf mit `--skip-smash`), Bootloader-Laden per
`nvflash_t20 ... --sbk`. `fusee-launcher-new` fuehrt T20 als `IRAMHax`
(Payload muss manuell per `--skip-smash` gesendet werden, Linux-only), T30 als
`RCMHax` (klassischer Ablauf). `tofurky/tegra30_debrick` ist ausdruecklich
T30-only. CVE-2018-6242 (NVD: Tegra vor 2016, Pufferueberlauf im BootROM-RCM;
physischer USB-Zugang + erzwungener RCM-Reboot noetig; Referenz NVSA-2018-001)
trifft also den T30-Pfad; der T20-Weg ist ein anderer, weniger gut
dokumentierter Ablauf.

**Geprueft/weiter:** Xanders Host-Anforderungen (Linux + USB3/XHCI; Windows-
Pfad mit TegraRcmSmash/Zadig "unproven on T30") entsprechen dem
`fusee-launcher-new`-README (Linux braucht XHCI oder gepatchten EHCI-Treiber).
Eigenes BCT ueber `--getbct`; read-only-Ablauf Payload -> `--getbct` ->
`--read` -> STOP, kein `--download`/`--sync`. Einen EntryNav-1-RCM-Versuch gab
es nicht; der VCM-Heatspreader wurde nicht entfernt.

## 5. HUD-Endpunkt und unsere Gegenprobe

Xander: HUD haengt an **MOST FBlock `0x82` (HUD_Terminal)**; es ist eine
**Zeichenflaeche** (Polygone fuer den Pfeil, UTF-16BE fuer Strasse/Distanz),
nicht ein fester Turn-Icon-Satz. Sauberer Weg: HU-residente Bruecke, die
Android-Auto-Navigation ueber den vorhandenen `vmostd` /
`libvmostclient.so.1` als `0x82` sendet (EntryNav2-Android-Auto implementiert
das). Die FBlock-Nummer `0x82` ist Xander-Bericht; seine Layoutdaten stammen
aus F52-6WA + F20/F30 und sind auf F3x/6WB ungeprueft.

**Geprueft (EVFS/AFS 130_026_001):** `vmostd`, `libvmostclient.so.1.5.8` und
`libvmost.so` sind vorhanden. `extract/appdirs/hmi/bin/HmiMain3D` (SHA-256
`005c406bf77c6157bcb28d5aa98d37531677f3e2d0879dfd4d26bac93e18acc0`) enthaelt
`CPxyHUD_Terminal`, `CPxyHUDInterface`, `CAdjustHUD`, `CHUDSelection`,
`CControlHUD2KOMBI`, `CStatusHUD2`, `va_GUIDING_KOMBI_HUD_*`: die HUD-Anbindung
ist also auch in unserer HMI da. Die FBlock-Nummer selbst konnten wir aus
unseren Dateien nicht verifizieren.

Xander-Aussage zur BMW-Terminal-UI (nicht Teil dieses Berichts, aber passend):
der Terminal-UI-Pfad ist stark belegt; ein allgemeiner Video-Eingang ist nicht
bewiesen (siehe `references/mahmoodali-entrynav1-carplay-2026-12-24/docs/STATIC-ANALYSIS.md`).

## 6. Firmware: SWFL-Rollen, Signatur, Manifeste

Xanders Manifest (BTLD `00001ABA` `sweseq`, gegen F101): **21 SWFL**:
2250 2251 225D 225E 225F 22C4 245B 245C 245D 245E 245F 2460 2461 2462 2465
2466 2467 2468 2469 246D 268D. Offene Frage im Repo: "is the BMW SWFL
signed/encrypted? If so, may the readable firmware exist nowhere online?"

**Unsere Antwort (130_026_001):** Die SWE-XMLs
(`PSdZData/extracted/psdzdata/swe/swfl/swfl_0000XXXX.xml.130_026_001`) tragen
`SignatureStatus=SIGNED`, `SignatureKeyLength=1024`, `SignatureHashMode=MD5`,
`SignatureMode=rsa`, `SignatureByteOrder=MOTOROLA` -> **RSA-1024/MD5-signiert,
nicht verschluesselt**. Die Payloads sind in PSdZData lesbar; wir haben EVFS,
AFS und den Kernel extrahiert. Fuer 130_008.003 gilt das nicht automatisch
(keine Dateien in PSdZData).

| SWFL | Rolle laut XML-DESC | Format/Abmessung (XML) |
|---|---|---|
| 225D | EntryMedia applications directories | EMMC p6, tar.lzma, 0x1EA00000 |
| 225E | EntryNav applications directories | EMMC p6, 0x1EA00000 |
| 225F | HMI data | EMMC p3, tar.lzma |
| 22C4 | SPEECH dictionary | EMMC p3, tar+SquashFS, 0x73800000 |
| 2465 | Linux Early Video File System (EVFS) | lzma UBI, 0x03500000 |
| 2466 | Linux Application File System (AFS) | lzma UBI, 0x08000000 |
| 2467 | HDR firmware | tar.lzma, 0x1DE00000 |
| 2468 | DAB firmware | tar.lzma, 0x1E200000 |
| 2469 | SDARS firmware | tar.lzma, 0x1E600000 |
| 246D | Linux Application Kernel (AK) | binary, KERNEL_PRIMARY, 0x03000000 |
| 268D | EN speech dictionary addition | EMMC p3, tar+SquashFS, 0xC1800000 |

2250/2251/245B-2462 sind in den XMLs vorhanden, DESC aber leer (im XML nur
TARGET-Adressen); Inhalt nicht bestimmt.

**Manifest-Vergleich:** unser F101 (130.026.001) = **17** SWFL (245B-2462,
2250, 2251, 246D, 2465, 2466, 225E, 225F, 22C4, 268D). Xander = **21**
(dieselben 17 plus 225D, 2467, 2468, 2469). TedWu716 (non-nav, `MED_US_10DF_12`,
130_008.003) = **18**, nennt 2466, 246D, 225D. Alle drei sind F101-Listen
verschiedener Units/Staende, kein Widerspruch.

## 7. Widersprueche und offene Punkte

**Tegra 2 vs. Tegra 3.** Xander: Tegra 3 (L4T-R19-String `TEGRA_R19064A`,
NVIDIA-OUI). Unsere Dateien sprechen fuer **T20**: `tegra2_init_sku_limits` (1),
`tegra20_i2s` (1), `board_p852` (1) im Produktions-`zImage`; `tegra3*`,
`tegra30*`, `t30_*` = 0; EVFS `etc/sysrel` = `TEGRA_R19064A`,
`usr/lib/layermanager/renderer/libTegra2Renderer.so`; HmiMain3D-Klassen
`Candera*Tegra2OesFrameBuffer*`. Der String `TEGRA_R19064A` bezeichnet bei
uns die Software-/Projektkennung, nicht zwingend den SoC. **Entscheidung
offen:** Chip-Markung unter dem Heatspreader oder RCM-PID (`7820` = T20 vs.
`7030` = T30). Der Konfigurationsstand in `mahmoodali` (CAPABILITY-AUDIT,
"T20", "Tegra 2") stuetzt T20.

**USB-Gadget-Konfiguration.** mahmoodali (CAPABILITY-AUDIT, Tabelle) liest aus
der **Produktions**-IKCONFIG: `USB_EHCI_TEGRA=y`, `USB_NET_CDC_NCM=m`,
`USB_GADGET=m`, `USB_DUMMY_HCD=m`, `USB_AUDIO=m`, `USB_OTG_UTILS=y`,
`USB_TEGRA`/`USB_TEGRA_OTG` unset, `USB_G_NCM`/`USB_ETH`/`USB_GADGETFS` unset.
Unsere IKCONFIG stammt dagegen aus dem **Maintenance**-Kernel in
`flsl_0000246e.bin.130_026_001` (SHA-256
`3affd941c7ef18f95e914a4c921fde11712d9c95cafec78b31fbf740326e1e1e`) und sagt
`# CONFIG_USB_GADGET is not set` (Zeile 2025), `CONFIG_USB_OTG_UTILS=y`,
`CONFIG_USB_TEGRA_OTG=y`, `CONFIG_USB_EHCI_TEGRA=y`, `CONFIG_USB_NET_CDC_NCM=y`.
Module gibt es im AFS: `.../kernel/drivers/usb/gadget/{udc-core,dummy_hcd,g_audio}.ko`
(205 `.ko`, vermagic `3.1.10-WR3.0.2ax_standard SMP preempt mod_unload ARMv7`,
`g_audio.ko` enthaelt `tegra-udc`; `cdc_ncm.ko` vorhanden). **Das sind
verschiedene Images; die Produktions-Konfiguration ist bei uns
unverifiziert.** Kein Widerspruch zu Xander, aber offen.

**Kernel-Herkunft (Methodik).** Unser IKCONFIG-Auszug kommt aus dem
Maintenance-Kernel im FLSL-Container 246E: zweites `ANDROID!` bei Offset 93475,
ksize 2.743.220, page 2048 -> Raw-Kernel (`a172ce64...`), Gzip-Stream ab
Offset 15683 -> 5.662.996 Bytes (`1e0a03b7...`), IKCFG 4335872..4351770,
Config 69.985 Bytes (`94851c36...`). **Der Produktions-APPKERN 246D** hat
ANDROID!-Header bei 0, ksize 4.367.598, und die Payload beginnt mit `5a 56 01`
(ZV-Kompression, 2.825 Marker) - von uns **nicht entpackbar** (gzip, zlib,
raw-deflate, LZMA, bz2, lz4, zstd scheitern). Die Datei endet mit `b0 2b 8c
e7` = little-endian `0xe78c2bb0` = genau der Trailer-CRC32, den mahmoodali fuer
das entpackte 5.807.812-Byte-Image nennt (CRC ueber das entpackte Image, nicht
ueber die ZV-Datei). Produktions-Kernel-Strings: `3.1.10-WR3.0.2ax_standard
(mmes@itpsmrent01)`, Pfad `TEGRA_R19064A-2019-02-07`. **Produktions-Config
bleibt unverifiziert**, bis der ZV-Decoder gebaut ist.

**Maintenance-IKCONFIG (nur dieses Image):** `CONFIG_ARCH_TEGRA=y`,
`CONFIG_ARCH_TEGRA_2x_SOC=y`, `# CONFIG_ARCH_TEGRA_3x_SOC is not set`,
`CONFIG_MACH_P852=y`, `# CONFIG_USB_GADGET is not set`, `# CONFIG_WLAN is not
set`, `# CONFIG_SECURITY is not set`, `# CONFIG_CC_STACKPROTECTOR is not set`,
`# CONFIG_SECCOMP is not set`, `CONFIG_DEVMEM=y`, `CONFIG_DEVKMEM=y`,
`CONFIG_DEVPORT=y`, `# CONFIG_STRICT_DEVMEM is not set`, `# CONFIG_KALLSYMS is
not set`, `# CONFIG_SECURITY_DMESG_RESTRICT is not set`, `CONFIG_DEVTMPFS=y`,
`CONFIG_DEVTMPFS_MOUNT=y`, `CONFIG_COMPAT_BRK=y`, `CONFIG_VMSPLIT_2G=y`,
`CONFIG_PAGE_OFFSET=0x80000000`.

**Andream-Box im Anhang A** (Fremdgeraet, nicht EntryNav): MStar/SigmaStar
**SPHE8388** ("Gemini"), RTL8811-USB-WLAN, separater Fahrzeug-MCU; BusyBox
1.24 + Qt 5.3.2 + DirectFB (kein Android, keine APK); Firmware `ISPBOOOT.BIN`
(XBUT) + `GEMINI_PACK.BIN` (GEMINI) von FAT32-USB; SquashFS 4.0 LZO (rootfs
4.2 MB, spsdk 51.5 MB, spapp 17.7 MB), 7-Zip liest direkt; **root ohne
Passwort** (`root::0:0`, `/etc/shadow` leer, `/etc/inittab`
`ttyS0::respawn:-/bin/sh`); **Firmware unsigniert** (MD5/Partition + CRC32);
USB nur Host; kein DRM; Turn-by-Turn `NavigationNextTurn`/`isNavigation` in
der Box vorhanden, per `NavigationStatus=false` in `androidauto_config.xml`
abgeschaltet; verstecktes Factory-Menue PIN 8888/88888888, `runtime_cfg`
plaintext, Logo-Update nur mtd; **nicht auf MOST**, erreicht den HUD daher
nie.

**Zusatzbefund aus unserem EVFS (offen, keine Behauptung).**
`extract/evfs_root/1608752697/ev_fs/bin/earlystarter` enthaelt eine
Datentabelle mit `/dev/mem`, `/dev/kmem`, `/dev/port` (Modus 0640, Gruppe
`kmem`; je 12-Byte-Eintrag). Ob und an welcher Stelle earlystarter daraus
Nodes anlegt, haben wir nicht bis zum Code zurueckverfolgt (nur ein
`__xmknod`-Aufruf in `main`, Bezug ungeklaert). Unabhaengig davon setzt
`lib/udev/rules.d/50-udev-default.rules:22` fuer `mem|kmem|port|nvram`
`GROUP="kmem", MODE="0640"`; `/etc/group` Zeile 6: `kmem:x:9:browser`; der
Benutzer `browser` (uid 2019) laeuft in `HBBrowserBIN.service` und
`HBBrowserBON.service`. Im Maintenance-IKCONFIG sind `DEVMEM`, `DEVKMEM` und
`DEVPORT` gesetzt und `STRICT_DEVMEM` aus. Ob die Browser-Dienste auf der Unit
laufen (sie stehen in keinem `.wants`-Verzeichnis des Snapshots), ob udev die
Rechte so setzt und wie der Produktions-Kernel konfiguriert ist, ist nicht
geprueft. Als Hypothese notiert, nicht als Vuln bestaetigt.

**Offene Punkte (Reihenfolge):**
1. Chip-Markung VCM oder RCM-PID `0955:7820` vs. `0955:7030` klaeren -> Tegra-
   Generation und damit der konkrete RCM-Ablauf.
2. ZV-Kernel des Produktions-APPKERN 246D entpacken -> Produktions-IKCONFIG
   pruefen (USB-Gadget-Frage).
3. VCM-/Sockel-Pinout (`900-60852`, `AK 22 15366 FF`) fuer USB0/UART/
   FORCE_RECOV; Tesla-Model-S-Unterlagen als moegliche Quelle.
4. `w25q32`-Inhalt (SPI-NOR, SOIC-8, Clip) lesen - kein Tegra-Root, aber
   SPC5668-/MOST-Bootseite.
5. HUD-FBlock `0x82`-Feldlayout auf F3x/6WB bestaetigen; unsere HMI-Klassen
   als Ansatzpunkt.
6. Andream-Box: nur als Vergleich/Fremdgeraet, kein HUD-Weg.
7. earlystarter-`/dev/mem`-Tabelle + `kmem`-Gruppe `browser`: Laufzeit pruefen.

## 8. Quellen

- Xander-Repo: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering
  (Commit `2434a803...`, README im Snapshot)
- Issue #1: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/issues/1
- mahmoodali-Repo: https://github.com/mahmoodali-01/entrynav1-carplay (MIT)
- Linux v6.6 `drivers/soc/tegra/pmc.c`, `arch/arm/boot/dts/nvidia/tegra20.dtsi`
  und `tegra30.dtsi`
- `libre-tegra/fusee-tools` (Codeberg): README T20/T30
- `libre-tegra/fusee-launcher-new` (Codeberg): `SoC.py`, `rcm_backend.py`
- `tofurky/tegra30_debrick` (GitHub)
- NVD CVE-2018-6242 (NVIDIA BootROM-RCM; NVSA-2018-001)
- devicehunt `0955:7820` / `0955:7030`
- PSdZData `swe/swfl/*.xml.130_026_001`; EVFS/AFS/Kernel 130_026_001
