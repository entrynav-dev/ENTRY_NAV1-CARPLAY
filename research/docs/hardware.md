# Hardware & Plattform – EntryNav 1 (`HU_ENTRYNAV`)

Stand **20.12.2026**. Evidenzstufen: **Doku/Code** = im Projekt/Quelltext gelesen; **Bericht** = Foren-/Besitzerangabe; **Statik** = Analyse von Vergleichs-Firmware; **Hypothese** = nicht verifiziert. Am Zielauto wurde nichts gemessen.

## Einordnung

> **Generation zuerst prüfen:** Die Besitzerangabe „EntryNav 1“ ist für einen **2018 produzierten** F31 LCI 316d nach BMW-SIB/ETK/BimmerTech untypisch. Der F31N-316d-B47-Teilekatalog führt „Head unit, basic with GPS“ (EntryNav) bis **Jul'17**, „Head unit, basic with GPS2“ (EntryNav 2) ab **Jul'17**; S6CPA (Prep Apple CarPlay) erscheint erst dort. Ein 2017 gebauter/2018 zugelassener Wagen kann EntryNav 1 sein; Tausch-Unit/Verwechslung sind möglich. Prüfen: Kartenversion `ROUTE` vs. `WAY`/`EVO` und ggf. SVT `HU_ENTRYNAV`/`HU_ENTRYNAV2`/`HU_NBT2` (read-only). Siehe [Rundenergebnis](runde-2026-12-20-ergebnisse.md#1-wichtigster-befund-die-entrynav-1-annahme-für-einen-2018er-f31-316d-ist-fraglich).

- **BMW-Familie:** EntryNav 1 = `HU_ENTRYNAV`, erste Generation der Business-Navigation von Magneti Marelli. Kartenfamilie **ROUTE**. Nicht `HU_ENTRYNAV2`/EntryEvo (EntryNav 2, Karten **WAY**), nicht NBT (NEXT) und nicht NBT EVO (EVO).
- **Lieferanten-Labels:** In Berichten tauchen `EN1`, `EN2`, `EN2/MED`, `NAV ECE 01DF` auf. Diese Labels sind **nicht** synonym mit der BMW-Familie EntryNav2; das Projekt `entrynav1-carplay` warnt ausdrücklich davor, sie gleichzusetzen.
- **Zielauto:** F31 LCI 316d (2018) laut Besitzer mit EntryNav 1. Die exakte Teilenummer, `HWEL`, `SWFL`, Displaygröße und Kartenversion sind noch nicht ausgelesen. Das ist der erste Messschritt.

## Berichtete Plattform

| Bereich | Befund | Quelle / Stufe |
|---|---|---|
| SoC | **NVIDIA Tegra**, in Berichten **Tegra 2 oder 3**; chinesische Teardown-Übersicht nennt **„NVIDIA ESOC3“**. **FCC-Spec Figuren 47/48 (PDF S. 55, Erstauswertung 26.12.2026):** 1,0 GHz, **2× Cortex-A9**, 1 MB L2, bis 1 GB LP-DDR2/DDR2, H.264 1080p24 Decode/Encode, 12-MPixel-ISP, zwei Displays. Das stützt die **Tegra-2-Klasse** (nicht quad-core Tegra 3); „ESoC3“ ist eine interne Marelli-/BMW-Bezeichnung, kein öffentlicher NVIDIA-Chipname. Exakter SKU/Chipaufdruck bleibt offen. | CarTechnology-Beitrag in Issue 68 (Bericht); [EET China](https://www.eet-china.com/mp/a19216.html) (Bericht/Teardown); [FCC-Spec-Figurenbericht](../reports/MANUAL-SOC-TEGRA-2026-12-26.md) |
| CPU/ABI | **Primär aus 66 ELFs aus UPD07041/44/52:** ELF32 little-endian ARM, EABI5, **ARMv7-A, Cortex-A9**, **VFPv3-D16, Hard-Float (`Tag_ABI_VFP_args=1`)**, **kein NEON/Advanced-SIMD-Tag**; 19 Executables mit `/lib/ld-linux.so.3`; referenzierte Symbolversionen max. `GLIBC_2.7` (UPD07041 nur 2.4), GLIBCXX bis 3.4.14. Aus Updatepaketen, nicht als installierte libc/Kernel der konkreten Unit bewiesen. | [Upd07041-Analyse](../references/bmw-official-updates/upd07041-analysis/README.md), [Rundenergebnis](runde-2026-12-20-ergebnisse.md#3-offizielle-bmw-updatepakete--primär-verifiziert-und-archiviert) |
| OS | **Linux/GENIVI**, kein QNX wie CIC. BMW-Pressemitteilung 2014 nennt die Linux-Familie; der konkrete Kernel/Prozessraum ist noch nicht gedumpt. | Tsherkin-Doku, Issue 68 (Statik/Bericht) |
| Grafik | **X11, EGL/OpenGL ES, GENIVI-Layer-Management**, Hinweise auf Tegra-Renderer. Berechtigungen/Fokusbesitz unbekannt. | Tsherkin `architecture.md` (Statik) |
| Video | **NVIDIA OpenMAX-H.264-Komponente**, zusätzlich Legacy-**GStreamer-Adapter**. Ob der installierte Decoder die nötige Auflösung/Profile/Bufferübergabe schafft, unbekannt. | ebd. (Statik) |
| Audio | **ALSA/JACK**, Routing-Manager mit Anwendungs-, Navigations- und Sprachpfaden. **FCC-Spec EN2 (Rev 1.00):** Audio-DSP **NXP SAF7741HV (Dirana II)** auf der Main-/Audio-Platine; 4-Kanal-Endstufe TDA7569, Mikrofoneingänge, Xilinx Spartan-3E XA3S100E für Audio-Routing. Mikrofonbesitz, Fokusregeln und Latenz ungemessen. | Tsherkin-Statik; [FCC-Spec](../references/fcc/RX2EN2_Technical_Specifications_EN2.txt) (RFQ-Stand) |
| USB | Host-Controller-Stack, **Stock-Accessory-Modus**, libusb-Schnittstellen. **FCC-Spec EN2:** 3× USB-2.0-Host-Controller; **USB1 Kundenport (Base)**, **USB2 optional** (HU_HW2USB), **USB3 nur für NAD/Combox** (optional); je 5 V/750 mA mit Überstrom-/Kurzschlussschutz. Ethernet 100 Mbit Base. Figuren 73/74 (PDF S. 83–84): USB1/USB2 extern über MAX16943E, USB3 nur NAD. Tabelle 46: **Ethernet und USB2 nicht gleichzeitig** nutzbar. Koexistenz mit dem Telefon-Dienst/Rollenwechsel am realen Gerät unbekannt. | Tsherkin-Statik; [FCC-Spec](../references/fcc/RX2EN2_Technical_Specifications_EN2.txt) S. 16–17, Fig. 73/74; [Figurenbericht](../reports/MANUAL-FIGURES-2026-12-26.md) |
| Netzwerk/OABR | ENET/VLAN über den Fahrzeug-ENET-Pfad liefert nur Diagnose (UDS/HSFZ) und ist von außen dicht. Ein CarTechnology-Beitrag zum EntryNav2-Umbau sagt, die OABR-Ethernet-Leitung liege beim **ENTRYNAV1 und NBT (non EVO)** ebenfalls im Quadlock. Für SSH von außen sei laut Forenpost aber **USB↔Ethernet (DUB-E100)** nötig, nicht der ENET-Weg. | [Thread 97003, Suchindex](https://cartechnology.co.uk/showthread.php?pid=707537&tid=97003); [80075](https://cartechnology.co.uk/showthread.php?page=2&tid=80075) (Bericht) |
| UART/Konsole | **FCC-Spec EN2 (RFQ 22.05.2015, S. 16, 29, 62–63):** UART ist **Option** für „Log & Trace“, verbunden mit dem **Sekundär-MCU MPC5668G über RS-232-Transceiver MAX3221E** (3,3 V) – nicht mit dem nVIDIA-SoC/Linux. 40-Pin-Fakra-Radio-Konnektor (Vorschlag): **Pin 11 = UART_RX**, **Pin 14 = UART_TX** („Debug UART interface“); RS-232-Pegel, Pinbelegung Proposal-Stand. **Figur 50 (PDF S. 58)** zeigt JTAG/NDI nur am MPC5668G; **Figur 53 (S. 62)** bestätigt MAX3221E-Pegelwandlung. Interne DB-MB-Verbindung führt 3 UARTs, ohne Pinout. **Reddit-Behauptung** (MINI-F56, 2016, Visual Boost; U-Boot `init=/bin/sh`, Login **57.600 Baud**, später „Got shell root password“) bleibt ohne Pinout/Log/Beleg; der öffentliche Radio-UART der Spec erklärt keinen Linux-Login. | [FCC-Spec](../references/fcc/RX2EN2_Technical_Specifications_EN2.txt); [Figurenbericht](../reports/MANUAL-FIGURES-2026-12-26.md); [Reddit 1x0q2k1](../references/reddit/1x0q2k1-hacking-2016-f56-mini-head-unit.md) (Bericht, unbestätigt) |
| Eingabe | Stock-HMI/Controller- und Interprozess-Pfade untersucht; sichere Event-Subscription/Übergabe unbekannt. | ebd. (Statik) |
| Speicher (FCC-Spec EN2 Rev 1.00, 22.05.2015) | **Daughter Board/Logic Core:** 1 GB DDRII SDRAM (Micron MT47H64M16), **512 MB SLC Raw NAND** (Fast-Boot für Hauptapplikationen). **Für NAV zusätzlich auf der Main-Board-Seite: 16 GB Managed NAND = Micron MTFC16GEK** (S. 15–17, 54–56, 63–64). Beide können koexistieren. | [FCC-Spec](../references/fcc/RX2EN2_Technical_Specifications_EN2.txt) (RFQ, primär) |
| Speicher (CN-Teardown) | **1 GB DDRII SDRAM**, **512 MB SLC NAND Flash** für das ca. 2015er „ID5 Entry Nav“-Board. | [EET China](https://www.eet-china.com/mp/a19216.html), Spiegel [Englisch](https://essgoo.com/blogs/news/the-bmws-head-unit-host) (Bericht) |
| Speicher (Reparaturthread) | Beim **EntryNav 1** wird eine **32-GB-eMMC von Micron** genannt; defekte Karte, Dump gesucht. | [CarTechnology #106111](https://cartechnology.co.uk/showthread.php?tid=106111) (Bericht) |
| Speicher-Fazit | **Kein einfacher 512-MB-vs-32-GB-Widerspruch mehr:** Die Spec nennt 512 MB SLC-NAND (DB) plus optional 16 GB Micron-eMMC (NAV). Der 2025er-Thread mit 32 GB kann spätere Revision/Variante oder abweichende Angabe sein. Konkret `HWEL`/Boardfoto/Teilenummer bestimmen; Kapazität ist nicht aus der Funktionsfamilie ableitbar. | FCC-Spec + Berichte; 32 GB offen |
| Stromversorgung | In den Quellen keine belastbaren Messwerte. Bench-Netzteil, Einschaltfolge und Ruhestrom wären vor jeder Arbeit zu bestimmen. | offen |

## FCC- und Teardown-Hinweise

- **FCC ID `RX2EN2`** (Marelli Europe S.p.A., Produktcode `EN2`, eingereicht 2015): Die 145-seitige **„Technical_Specifications_EN2“** (Ref. BMW_LH_HU_Entry_Nav Rev 1.00, 22.05.2015) ist über den Text-Reader als Volltext gesichert: [Text](../references/fcc/RX2EN2_Technical_Specifications_EN2.txt), [Auszug/README](../references/fcc/README.md). **Das Original-PDF mit Figuren wurde am 26.12.2026 geliefert (SHA-256 `9f4f94e9...a79a9d`, 146 S.)** und liegt lokal unter `/workspace/reports/entrynav-manual-2026-12-26/manual.pdf`; wegen der Rechte-Hinweise im Dokument selbst nicht ins öffentliche Repo übernommen. Die Figuren sind jetzt ausgewertet: [Figuren](../reports/MANUAL-FIGURES-2026-12-26.md), [Identität](../reports/MANUAL-IDENTITY-2026-12-26.md), [Bench/Zugang](../reports/MANUAL-BENCH-ACCESS-2026-12-26.md). Sie ist weiter ein **RFQ-/Proposal-Stand** (Pinbelegung „will be fixed upon agreement“), keine Serienmessung. Wichtigste Hardwarebelege: nVIDIA ESoC3 (alternativ Tunnel Creek + ConneXt), 1 GB DDRII, 512 MB SLC Raw NAND + optional 16 GB Micron MTFC16GEK (NAV), **Apple Authentication-Chip (`HU_HWAPPLEAUTH`) in der Basis-Tabelle**, UART optional am MPC5668/RS-232, 3 USB-Host-Controller, 100-MBit-Ethernet, NXP SAF7741HV Dirana-II-DSP, Xilinx Spartan-3E. Figures/Fotos fehlten im Textauszug; die FCC-Fotoseiten waren per 403 blockiert, das Original-PDF ersetzt sie teilweise (CAD-Zeichnungen/Blockdiagramme, keine Logic-Core-Fotos).
- Der Besitzer eines nachgerüsteten **EN2/MED** (F30, Teilenummer 65126821151, HW 004.003.003, MV/TV 130.006.007, ohne Navigation) fasst die FCC-Technikunterlagen so zusammen: **Cortex-A9, USB, H.264 und ein Apple-Authentifizierungs-Design**. Die Spec führt den Apple-Authentication-Chip in der Basis-Tabelle; **Fig. 4/35 (PDF S. 14/39) zeigt ihn als grüne Basis-Box mit direktem I²C-Link zum ESoC3** (nicht zum MPC5668), ohne Busnummer/Adresse/Partnummer. Das konkrete Board/die Busadresse sind damit nicht gemessen. Quelle: [Issue 15](../references/web-snapshots/issue-15-entrynav1-out-of-scope.md) (Bericht), [CarPlay-Evidenzbericht](../reports/MANUAL-CARPLAY-EVIDENCE-2026-12-26.md).
- **Offizielle Updatepakete (primär, 20.12.2026):** In `UPD07041/44/52` tragen alle SWUPs `<ECU address="99" name="EntryNav"/>` (targetECU 99). Sie enthalten App-/Middleware-ELFs (Media/Connectivity/CEConn) für EntryNav, aber **kein Kernel/Bootloader/libc/Rootfs/Partitionen**. `UPD07041/44` bringen `libApple_plugin`/`libBMWiAP` mit iAP1-Lingos; `custom.conf` setzt `APPLE=YES`, `DRM_DEVICE=/dev/i2c-0`, `AUDIO_OUT=/dev/snd/pcmC0D1p`, `COMMAND_CHANNEL=hidraw` und nennt USB-Controller `tegra-ehci.0/usb1`/`tegra-ehci.2/usb2`. Das belegt einen **I²C-/HID-basierten Apple-Auth-Softwarepfad** und Tegra-USB; physischer Chip, Busadresse und Bestückung sind damit **nicht gemessen**. Quelle: [Analysearchiv](../references/bmw-official-updates/upd07041-analysis/README.md).
- Die chinesische Teardown-Übersicht nennt zum Wechsel ab **Entry Nav EVO** (nicht EntryNav 1!) Xilinx-FPGA, Intel Atom und NVIDIA GPU. Das ist nur zur Abgrenzung; es beschreibt nicht das gesuchte Gerät. Quelle: [EET China](https://www.eet-china.com/mp/a19216.html).

## Berichtete Geräte-IDs (nicht als universelle Liste lesen)

| Quelle | Fahrzeug / Einheit | IDs |
|---|---|---|
| [Issue 68, Kommentar 12.12.2026](../references/web-snapshots/issue-68-entrynav1-porting.md) | F31 330d, 10/2015, EU, Navi ECE | BMW P/N **9399436**; Typ **NAV ECE 01DF**; Produktlinie **EN1**; Magneti Marelli, 10/2015, Slowakei; MM-P/N 503551172133. **HWEL 000019FA 004.002.001**, **BTLD 00001ABA 110.003.005**, **CAFD 00000DED 003.015.007**, SWFL-Familie 00002250, IBAD 0000246A, FLSL 0000246E, NAVD 00001DDF, I-Step/SW F020-15-07-501. NIC: NVIDIA-OUI 00:04:4b. |
| [Issue 68, OP](../references/web-snapshots/issue-68-entrynav1-porting.md) | F30, Baujahr 05/2015, Business-Navigation | Karte **Road Map Europe ROUTE 2015-1**, Software **RL_EntryNav_Nav_F14421A**; keine Hardware-IDs. |
| [Issue 90](../references/web-snapshots/issue-90-entrynav1-terminal-access.md) | F11 2016, Basis ohne Navigation | **HWEL 000019F7 004.002.001**, **BTLD 00001ABA 130.026.001**, **SWFL 00002466 130.026.001**, **CAFD 00000DED 003.015.041**, Softwarename **`TEGRA_R19064A`**, MV/TV 130.026.001. |
| [Issue 15](../references/web-snapshots/issue-15-entrynav1-out-of-scope.md) | F30 2014, nachgerüstetes EN2/MED, Basic Media ohne Navi | BMW P/N **65126821151**, Marelli P/N 503551691805, HW **004.003.003**, FCC **RX2EN2**, MV/TV **130.006.007**. |
| [Issue 1 (EntryNav1-CarPlay)](../references/web-snapshots/issue-1-hardware-identification.md) | F30 2015 (Fahrerangabe), original 8.8" nachgerüstet/codiert | **HWEL 000019FA 004.002.001**, **BTLD 00001ABA 130.020.001**, **SWFL 0000245C 130.020.001**, **CAFD 00000DED 003.015.039**, Software **RL_EntryNav_Nav_I16293A**, Karte **EUROPE WEST ROUTE 2025**. |
| [Kontaktunterlagen 23.12.2026](../references/contact-2026-12-23/27b_f101_exact_version_correlation.md) | Kontakt-HU, EntryNav 1 (F101, 23 Eintraege; nicht unser F31) | **HWEL 000019F8 04.02.01**, **FLSL 0000246E 130.08.03**, **BTLD 00001ABA 130.08.01**, **SWFL 0000245C/D/E 130.08.01**, **SWFL 0000246D/2465/2466 130.08.03**, **IBAD 0000246A 130.08.03**, **CAFD 00000DED 03.15.28**; SW-Stand **130_008_003**; HMI `EntryNav_3D1607_Release` (build 2016) |

**Lesart:** `000019FA` scheint über mehrere Navi-EntryNav-1-Berichte hinweg vorzukommen; BASIC-Einheiten können `000019F7` und andere Softwarefamilien tragen. Die konkrete Kombination entscheidet über Board/Software. Keine dieser Zeilen ist deine FIN; du musst deine eigene `HWEL/SWFL`-Kombination auslesen.

## Praktische Hardware-Fragen für den Bench-Aufbau

- Welche **Tegra-Generation** (Spezifikation nennt **nVIDIA ESoC3**; BootROM-USB-PID wäre `0955:7820` bzw. `0955:7330` laut Issue-68-Diskussion) und welcher **Boot-/Secure-Boot-Ablauf**?
- Wo sind **UART/TX/RX/GND**, Recovery-Strap und USB-D+/D−? Die FCC-Spec beschreibt optionalen **MPC5668-Debug-UART** über MAX3221E (RS-232) auf **Fakra-Pins 11/14**; das ist kein Linux-Konsolen-Pinout. Drei UARTs liegen am internen DB-MB-Connector; die Reddit-Behauptung (57600 Baud, Linux-Root) ist damit nicht erklärt. Nicht mit EntryNav2-UART-Pinouts verwechseln.
- Ist der **Apple-Authentifizierungs-Chip** bestückt? Die FCC-Spec führt ihn als Basis-Feature; `libApple_plugin`/`libBMWiAP` in UPD07041/44 nutzen einen I²C-DRM-Pfad (`/dev/i2c-0`), HID und iAP1. I²C-Adresse, genutzter Bus und Zugriffsrechte auf dem realen Gerät sind noch zu messen.
- Wie werden **Display-Layer, Aktivierung der Rückfahrkamera/PDC, Warntöne, Audio-Fokus, Mikrofon, iDrive- und Lenkrad-Eingaben** vermittelt?
- Wie sieht der **Flash-Aufbau** aus (512 MB SLC-NAND, optional 16 GB/32 GB eMMC, Bootloader-Partitionen, Secure-Boot-Prüfungen)? Öffentlich ist kein vollständiger Dump bekannt.

## Nachtrag 24.12.2026: Xander-Teardown (VCM, Chips, Header, RCM, HUD)

Bericht des Besitzers eines F31 330d (10/2015, EU), am eigenen Auto und am Bench
aufgenommen: [XanderSDK33-Repo](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering),
Snapshot `references/xander-sdk33-2026-12-24/` (README 427 Zeilen, 7 Bilder, keine
Lizenz, Commit `2434a803`). Nicht an unserem F31 nachgemessen. Analyse und
Gegenproben: [Xander-Analyse](xander-sdk33-analyse-2026-12-24.md). Kurzfassung:

- **Modulbau:** Die EntryNav 1 ist zweiteilig. Ein steckbares **NVIDIA VCM**
  (`900-60852-4223-300 S`, eigener Micron-NAND, Sockel Yamaichi `AK 22 15366 FF`)
  sitzt auf einem fahrzeugseitigen **Baseboard**. Der VCM traegt den Tegra; sein
  USB0/FORCE_RECOV/UART gehen vermutlich nur ueber die Kartenkante raus.
- **Baseboard-Chips:** SPC5668GVMG (MOST-/HUD-Gateway), APiX2 INAP375T
  (Video-Serializer), Altera EPM570 (CPLD), TI CDCE937 (Takte), Toshiba
  THGBM4G6D1KBAIR (eMMC ~4 GB), Winbond W25Q32 (SPI-NOR 4 MB), ADV7180
  (CVBS-Kamera), TEF7000HN (Tuner), SAF7741HV-Klasse (Audio), u-blox (GNSS),
  Pulse HM11PNL (ENET-Magnetics), 2x TLF4277 (LDO).
- **Header:** C 2x12 = Signale, B 2x20 = Strom/GND, A 1x5 = Luefter. Kein
  async-UART an einem erreichbaren Baseboard-Punkt; alles Rail oder synchroner
  Bus. C4b/C5o = ~307,7-kHz-Bus (Takt/Daten, Bursts ca. alle 8 s, binaer),
  C6o/C7o = MHz-Bus. B20o fuehrt 8,2 V (toetet 1,8-V-Adapter); B20b = GND.
- **Sackgassen (gemessen):** ENET-Scan 0 offene Ports, DROP; DoIP 50160/50161
  nicht bedient; SecurityAccess im Extended Session nicht angeboten; der
  "USB-C"-Verdacht war eine Reflexion; Hirose = CD-Anschluss; USB nur Host-Media.
- **RCM:** PMC-Schreibwerte `0x2 -> 0x7000E450`, `0x10 -> 0x7000E400`; von uns
  gegen Linux `tegra20/30_pmc_regs` bestaetigt. PID-Erwartung T30
  `0955:7030/7130/7330`; **`0955:7820` ist T20** (devicehunt,
  `fusee-launcher-new`). T20 kennt das klassische Fusee-Gelee nicht
  (`fusee-tools`), T30 schon; `tegra30_debrick` ist T30-only.
- **HUD:** MOST FBlock `0x82` (HUD_Terminal) als Zeichenflaeche (Polygone +
  UTF-16BE), Weg Tegra -> SPC5668 -> MOST -> KOMBI -> HUD. In unserer HMI
  (`HmiMain3D`) liegen `CPxyHUD_Terminal`, `CPxyHUDInterface`, `CAdjustHUD`,
  `CControlHUD2KOMBI` vor; die FBlock-Nummer selbst ist Xander-Bericht.

**Tegra-Generation offen:** Xander nennt Tegra 3 (String `TEGRA_R19064A`,
NVIDIA-OUI). Unser Produktions-`zImage` und das EVFS enthalten nur
Tegra-2-Symbole (`tegra2_init_sku_limits`, `tegra20_i2s`, `board_p852`,
`libTegra2Renderer.so`, `Candera*Tegra2OesFrameBuffer*`); `tegra3*`/`tegra30*` = 0.
Chip-Markung unter dem Heatspreader oder RCM-PID entscheidet.

## Bilder

Siehe [Bilder-README](../images/README.md): Teardown-Fotos aus dem chinesischen Artikel (Bild-URLs notiert), FCC-Foto-/PDF-Akten, eigene Evidenzkarte, klar markierte EntryNav2-Referenzscreenshots.
Xander-Fotos: `references/xander-sdk33-2026-12-24/vcm.jpg`, `baseboard-top.jpg`, `baseboard-bottom.jpg`, `headers-numbered.jpg` (+ `-crop.jpg`), `scope-c6o.png`, `scope-c7o.png`.
