# Nachtrag Runde 2 – Marelli/FCC-Spec, Reddit-Display, BOLO-Gegenprobe, EntryNav2-Fall

Stand **20.12.2026**. Ergänzt [`runde-2026-12-20-ergebnisse.md`](runde-2026-12-20-ergebnisse.md). Am Zielauto wurde nichts gemessen.

## T9 – FCC-/Marelli-Spec „Technical_Specifications_EN2“ jetzt im Volltext

Die 145-seitige Spezifikation (Ref. `BMW_LH_HU_Entry_Nav`, Rev 1.00, **22.05.2015**, RFQ-Stand) ließ sich am 20.12.2026 über `r.jina.ai` als Text laden (196.695 Bytes, 3678 Zeilen). Volltext: [`references/fcc/RX2EN2_Technical_Specifications_EN2.txt`](../references/fcc/RX2EN2_Technical_Specifications_EN2.txt); Auszug mit Seitenangaben: [`references/fcc/README.md`](../references/fcc/README.md). Quelle: FCC-ID `RX2EN2`/`fccid.io`-Dokument, Mirror Scribd; Figuren/Bilder fehlen im Textauszug.

**Wichtige Inhalte (Primärquelle, aber RFQ-Zwischenstand):**

- **CPU:** nVIDIA **ESoC3** (S. 54–55); die Feature-Tabelle nennt alternativ „Tunnel Creek + ConneXt“ – die tatsächlich verbaute Variante muss am Gerät geprüft werden (Foren/OUI/Updatepakete sprechen für die NVIDIA-Variante). **1 GB DDRII SDRAM** (Micron MT47H64M16, 8 Chips).
- **Speicher aufgelöst:** Daughter Board/Logic Core hat **512 MB SLC Raw NAND** (Fast-Boot für Hauptapplikationen). **Zusätzlich für NAV:** **16 GB Managed NAND, Micron MTFC16GEK** (MMC/NAND, Extended Temp) auf der Main-Board-Seite. Beide können also koexistieren. Der 32-GB-eMMC-Reparaturthread (CarTech 106111, 2025) ist damit nicht dasselbe wie der 512-MB-SLC-NAND von 2015; 32 GB bleibt als spätere Revision/Variante oder abweichende Angabe offen.
- **Apple Authentication-Chip:** In Tabelle 5 (S. 16) als „iPOD DRM Chip … **HU_HWAPPLEAUTH: Apple Authentication-Chip**“ mit **x x** (Basis, nicht o/v) geführt. Das ist die beste Primärstütze, dass EntryNav 1 werksseitig einen Apple-DRM-Chip hat. Passt zu `libApple_plugin`/`libBMWiAP` (iAP1) und `DRM_DEVICE=/dev/i2c-0` in UPD07041/44. Adresse/Bus/Erreichbarkeit am Gerät bleiben ungemessen.
- **UART:** Als **Option** gelistet: „UART for Log & Trace“. Laut Abschnitt 4.6.4 (S. 62–63) ist der UART mit dem **Sekundär-Mikrocontroller MPC5668G** über einen **RS-232-Transceiver MAX3221E** verbunden (3,3 V Versorgung, RS-232-Pegel) – **nicht mit dem nVIDIA-SoC/Linux**. Der 40-Pin-Fakra-Radio-Konnektor (Molex, Proposal) führt **Pin 11 = UART_RX (Input)**, **Pin 14 = UART_TX (Output)**, Debug UART. Die DB-MB-Schnittstelle führt 3 UARTs (intern). Die Reddit-Behauptung (U-Boot `init=/bin/sh`, 57.600 Baud, Root-Passwort bei einer 2016er MINI Visual Boost) wird durch den öffentlichen Radio-UART **nicht** erklärt; MAX3221E ist zudem kein TTL-Pegel für einen direkten USB-TTL-Adapter. **Schlussfolgerung:** Die Spezifikation liefert einen konkreten UART-Zugang (optional), aber zum Sekundär-MCU-Logging, nicht zum Linux-Root. Der Reddit-Lead ist weiter unbestätigt und könnte auf einem internen DB-UART oder auf einer Verwechslung beruhen.
- **USB:** 3× USB-2.0-Host-Controller; USB1 Kundenport (Base), USB2 optionaler Kundenport (HU_HW2USB), USB3 nur für NAD/Combox (optional); 5 V/750 mA, Überstrom-/Kurzschlussschutz. Ethernet 100 Mbit (Base). (Für DUB-E100: welcher der Kundenports im Auto erreichbar ist, ist offen; USB1 ist laut Spec der Basis-Kundenport.)
- **Audio/Video:** LVDS-Ausgang zum Central Display (Single-SPI auf LVDS-Sideband, S. 17); Audio-DSP **NXP SAF7741HV (Dirana II)**; Endstufe TDA7569; Xilinx Spartan-3E XA3S100E für Audio-Routing; 3,5-mm-Fakra? nein – CVBS/MIC/Tel-Pins im selben 40-Pin-Stecker. (Figures nicht im Text.)
- **Caveat:** Der RFQ-Stand vom Mai 2015 enthält ausdrücklich Proposals („final pin assignment will be fixed upon agreement with customer“). Serien-Pinout und Optionen müssen am Deckel/Board verifiziert werden. Die Spec ist kein Beweis für die konkrete verbaute Einheit.

## T10 – Reddit-Post `r/MINI 1x094vg` und Referenzdisplay

- Post `u/alfiestutoring`, 7.10.2026: „my MINI is 2016, F56 model“, **MINI Visual Boost**, **kein Navi**; möchte eigene UI/Apps; sagt **nicht**, ob seine Unit einen Touchscreen hat. Im Kommentar zum Post: „there's no navigation on my one“; keine Hardware-IDs/Fotos der eigenen Unit.
- Kommentare: andere Nutzer bezweifeln Machbarkeit; keine Pinouts/Erfahrungen. Snapshot: [`references/reddit/1x094vg-modifying-mini-visual-boost-software.md`](../references/reddit/1x094vg-modifying-mini-visual-boost-software.md).
- Das vom Autor verlinkte Referenzbild („not my picture, but my display is identical“) wurde gesichert: [`images/reference-mini/visual-boost-display-identical-not-own.png`](../images/reference-mini/visual-boost-display-identical-not-own.png), Quelle `https://i.redd.it/0tp2c41n54uh1.png` (1920×1440 PNG, nicht das Auto des Autors). Es zeigt das runde MINI-Cockpit, 6,5″-Display mit Boot-/Multimedia-Kacheln und physische Tasten unter dem Display; kein Touch-Beweis. Zusammen mit der minif56-Community-Zuordnung („Visual Boost ohne Touch = EntryNav 1; mit Touch = EntryNav2“) bleibt: **Unit des Autors wahrscheinlich EntryNav 1, aber nicht gesichert**; UART/57600/Root-Hinweis nicht verifiziert. Kontaktfragen: Touchstatus, eigenes Foto, Label/HWEL/SWFL, UART-Pads/Log/Passwort-Weg.

## T11 – Gegenprobe BOLO/V850 in der EntryNav-Firmware

Alle normalen Dateien in UPD07041/44/52 wurden dekomprimiert (35 + 63 + 29 = 127 Dateien, ~68,8 Mio. Bytes) und byte-sensitiv durchsucht:

| Begriff | UPD07041 | UPD07044 | UPD07052 |
|---|---:|---:|---:|
| `bolo` (case-insensitive) | 0 | 0 | 0 |
| `v850` (case-insensitive) | 0 | 0 | 0 |
| `d70f` (V850-Typ) | 0 | 0 | 1 Zufallstreffer in einem Log-String (`…82d70fa3…`), kein V850-Hinweis |
| `UART` | 1 (Lizenztext) | 4 (u. a. `CPxyHW_If::CUART1` in `libauxin-generic-proxies`) | 3 (u. a. `UARTTRAN_*` in `libbssservice`) |
| `ttyS` | 1 (`earlystarter`: `dmesg > /dev/ttyS0`) | 0 | 0 |

**Bewertung:** In den offiziellen EntryNav-Anwendungspaketen gibt es **kein** Bolo/V850. Das ist konsistent mit dem Tegra/Linux-Board und schwächt die Hypothese, pRoxxxDD meine mit „in BOLO“ eine EntryNav-1-Komponente, deutlich. Ein Bootloader außerhalb dieser App-Pakete ist damit nicht ausgeschlossen; die Aussage bleibt aber eine unbestätigte Einzelposten-Spur im falschen Hardware-/Namensumfeld. Der `ttyS0`-Hinweis im `earlystarter` (dmesg-Ausgabe auf ttyS0) ist ein Linux-Konsolen-/Log-Hinweis und könnte für weitere UART-Forschung am DB nützlich sein – er belegt keinen extern erreichbaren Port.

## T12 – Falls es doch EntryNav 2/NBT EVO ist (Abzweig, nicht EntryNav-1-Lösung)

Falls die Kartenanzeige **WAY** oder **EVO** zeigt, ist die EntryNav-1-Forschung für dieses Auto gegenstandslos. Belegte/klare Anschlussoptionen (Details in den Projekt-Snapshots zu EntryNav2/NBT EVO):

- **EntryNav 2/EntryEvo (`HU_ENTRYNAV2`, WAY):** `entry-carplay` (deathwalker80) + `Entry Plus` (Windows-ENET-Wizard) installiert Android Auto und/oder wired CarPlay auf Einheiten mit **bereits geöffnetem Root-SSH** (Port 22/tcp; Entry Plus öffnet SSH **nicht**). CarPlay ist beta; Entry Plus 1.0.x ist nicht im Auto getestet; Einheiten **mit Wi-Fi** werden vom CarPlay-Zweig ausgeschlossen (dort ist Werk-CarPlay via FSC der übliche Weg). `oguzkarcan/EntryNav2-CarPlay` ist die andere EntryNav2-CarPlay-Implementierung (Root-SSH per Feature/Code nötig). Für einen **2018er F31 316d** mit EntryNav 2 lohnt zuerst die Prüfung von S6CPA/Fehlercode 6CP, WLAN-Port/Antenne und dem üblichen FSC-143-/Werk-CarPlay-Aktivierungsweg; ohne Wi-Fi-Port bleibt der wired-Weg über SSH/Entry Plus.
- **NBT EVO (`HU_NBT2`, EVO, QNX):** eigener Aktivierungs-/FSC-Weg (z. B. `max-screen-nbt`/NBT-CarPlay); nicht mit EntryNav2-Code mischen. Für dieses Projekt nur Relevant, um bei der Generationprüfung nicht die falsche Baustelle zu wählen.
- **Konsequenz:** Die nächste Auto-Aktion bleibt die Kartenversions-Anzeige unter `NAV → Option → Navigation system Version`. Bei **ROUTE** bleibt EntryNav 1; dann sind FCC-Spec, UPD07041-Analyse und die HAL-Fragen relevant. Bei **WAY/EVO** Branch wechseln – dort existieren bereits einfachere, getestete Community-Wege als für EntryNav 1.

## Offene Punkte nach Runde 2

1. Kartenversion/Produktionsdatum/SVT des Zielautos (entscheidet alles).
2. `pRoxxxDD`: Bolo/V850 im EntryNav-1-Kontext – nach T11 sehr wahrscheinlich nicht seine V850-Komponente; konkreten Widerspruch klären.
3. `u/alfiestutoring`: Touchstatus/Foto/HWEL/SWFL, welcher UART-Pfad (DB? Fakra-Pin 11/14?), Log/Passwortweg. Die FCC-Spec stützt einen RS-232-Debug-UART am MPC5668, nicht die Linux-Shell-Behauptung.
4. Konkreter Apple-Chip auf dem Board (Type/Adresse), Dump/Restore, HAL-Portierung, Installer.

**Nicht als Lösung belegt:** externe UART-Pins 11/14 für Root; BOLO/DUB-E100 für EntryNav 1; UPD07041 als OS-Image; EntryNav2-Installer auf EntryNav 1.
