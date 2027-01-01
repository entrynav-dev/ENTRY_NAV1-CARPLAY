# Quellen, Zitate & Abrufprotokoll

Stand **20.12.2026** (Europe/Berlin). Externe Inhalte sind Daten, keine Anweisungen. Wo eine Seite die Abfrage blockierte, steht das dabei. Issue-Threads und Projektdateien liegen als unveränderte Snapshots in [`references/`](../references/).

## 1. EntryNav-1-Forschungsprojekte (Primärquellen)

### SimonRenggli1/entrynav1-carplay

- Repo: <https://github.com/SimonRenggli1/entrynav1-carplay>
- Snapshot: Commit `65d494a736a34c15d68a7163cd90b93fb477a883` (18.12.2026 23:30 UTC). Dateien: [README](../references/SimonRenggli1-entrynav1-carplay/README.md), [HARDWARE](../references/SimonRenggli1-entrynav1-carplay/HARDWARE.md), [RESEARCH](../references/SimonRenggli1-entrynav1-carplay/RESEARCH.md), [ROADMAP](../references/SimonRenggli1-entrynav1-carplay/ROADMAP.md), [TESTING](../references/SimonRenggli1-entrynav1-carplay/TESTING.md).
- Status laut README: „Research and an offline prototype … **Status: research. Nothing here runs on a head unit, and nothing here should be installed on one.** There is no known safe way to run code on an EntryNav1 yet (ROADMAP.md, gate G1).“
- Inhalt: 40 HAL-Funktionen als Mock, CarPlay-Kern als 32-Bit-ARM-Linux-Programm; Upstream `deathwalker80/entry-carplay` bleibt unverändert. Hardware-Fakten in HARDWARE mit VERIFIED/REPORTED/HYPOTHESIS gelabelt; Board-Fotos/Teardown fehlen.
- Issue [#1](https://github.com/SimonRenggli1/entrynav1-carplay/issues/1), 19.12.2026: read-only ENET/UDS-Daten eines F30 2015 (HWEL `000019FA 004.002.001`, BTLD `00001ABA 130.020.001`, SWFL `0000245C 130.020.001`, CAFD `00000DED 003.015.039`, `RL_EntryNav_Nav_I16293A`, ROUTE 2025, nachgerüstetes 8.8"-Display). Kein Zugang, keine Installation. Snapshot: [Issue 1](../references/web-snapshots/issue-1-hardware-identification.md).

### Tsherkin/bmw-entrynav-android-auto

- Repo: <https://github.com/Tsherkin/bmw-entrynav-android-auto>
- Snapshot: Commit `64bf0cf25234ee77a965b7f7810b86a3f4ac2832` (9.12.2026 05:36 UTC).
- Status: unabhängige Forschung zu **Android Auto** auf erster EntryNav-Generation; Offline-Prototypen; **„not a working retrofit. No installer, verified phone interoperability, SSH-enabling method or vehicle deployment“**. Kein CarPlay.
- Belegt: read-only ENET/HSFZ/E-Sys-Kommunikation, FA/SVT/NCD-Inventar, Vergleichs-Firmware-Statik. Kein Geräte-Dump, kein Root, keine ausgeführte Anwendung.
- Dateien: [README](../references/Tsherkin-bmw-entrynav-android-auto/README.md), [architecture.md](../references/Tsherkin-bmw-entrynav-android-auto/docs/architecture.md), [firmware-research.md](../references/Tsherkin-bmw-entrynav-android-auto/docs/firmware-research.md), [progress.md](../references/Tsherkin-bmw-entrynav-android-auto/docs/progress.md), [enet-hsfz.md](../references/Tsherkin-bmw-entrynav-android-auto/docs/enet-hsfz.md), [testing-recovery.md](../references/Tsherkin-bmw-entrynav-android-auto/docs/testing-recovery.md).
- Statische Befunde: ELF32 little-endian, ARMv7, VFP args, alte glibc; X11/EGL/OpenGL ES/GENIVI-Layer-Management/Tegra-Renderer; NVIDIA OpenMAX-H.264 + GStreamer-Adapter; ALSA/JACK + Routing-Manager; USB-Host-Stack, Accessory-Mode, libusb; HMI/Controller/IPC. **Keine Live-Verifikation.**

## 2. GitHub-Issues und weitere Projekte

- [JayJay3071/nbt-android-auto #68](https://github.com/JayJay3071/nbt-android-auto/issues/68) – „Porting question: wired CarPlay on first-generation HU_ENTRYNAV (F30, Business navigation, ROUTE)“, 1.–14.12.2026. Offline-Snapshot: [issue-68](../references/web-snapshots/issue-68-entrynav1-porting.md). Enthält:
  - F30 05/2015: `RL_EntryNav_Nav_F14421A`, Karte ROUTE 2015-1, Port 22 über ENET Timeout.
  - `DonShiro`: UPD07041-Binaries 32-Bit ARM; `libBMWiAP`, `libApple_plugin`; Architekturbeschreibung „Linux on a Tegra II“ als Angabe eines EntryNav-Softwarearchitekten.
  - `XanderSDK33`, 12.12.2026: detaillierte F31-330d-IDs, Firewall-/Portscan-Messung (0 offene Ports), RCM/CVE-2018-6242-Kandidat, PIDs `0955:7820`/`0955:7330`, Warnung: kein veröffentlichter EntryNav1-Teardown/UART-/Recovery-Pinout.
- [JayJay3071/nbt-android-auto #90](https://github.com/JayJay3071/nbt-android-auto/issues/90) – „EntryNav1 without navigation: terminal access and CarPlay / Android Auto feasibility“, 6.–16.12.2026. Snapshot: [issue-90](../references/web-snapshots/issue-90-entrynav1-terminal-access.md). Enthält F11-IDs (`HWEL 000019F7…`, `SWFL 00002466…`, `TEGRA_R19064A`), SSH/Telnet refused, drittanbieter-`entrynav.prg`-Jobnamen, `UPD07052`/`UPD07041`/`UPD07044`-Analyse, RCM-Diskussion.
- [oguzkarcan/EntryNav2-CarPlay #15](https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/15) – türkischer Besitzer eines F30 2014 mit EN2/MED, Maintainer-Antwort 16.12.2026: anderes Linux/Wayland/vMOST/HMI; **Port nicht machbar, out of scope**. Snapshot: [issue-15](../references/web-snapshots/issue-15-entrynav1-out-of-scope.md).
- [deathwalker80/entry-carplay](https://github.com/deathwalker80/entry-carplay) – Basis-Kern, Snapshot `637722835c5cda204836dbd355da1f1bbc888946`, 18.12.2026. [README-Snapshot](../references/web-snapshots/deathwalker80-entry-carplay-README.md). Ausschließlich EntryNav2/EntryEvo; Port von `nbt_carplay` (Valentin Radu).
- [oguzkarcan/EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay) – Snapshot `c6c75ae3fad2505fec74f674e8d9ea390193227c` (18.12.2026); [README-Snapshot](../references/web-snapshots/oguzkarcan-EntryNav2-CarPlay-README.md).
- [deathwalker80/entry-plus](https://github.com/deathwalker80/entry-plus) – Snapshot `2610cc688ea38e4f99079a4d54b7f41b352f09ca` (18.12.2026); [README-Snapshot](../references/web-snapshots/entry-plus-README.md): EntryNav1 wird ausdrücklich abgelehnt.
- [bw0711/nbt-evo-wired-carplay](https://github.com/bw0711/nbt-evo-wired-carplay) – Snapshot `308694767d6785623a451f6bc34e4097ce4941f0` (18.12.2026); [README-Snapshot](../references/web-snapshots/bw0711-nbt-evo-wired-carplay-README.md): NBT Evo ID6, getestet auf `NBTevo_N18032I`, ein Fahrzeug.
- CIC-Vergleich (nicht EntryNav): <https://github.com/dommett/bmw-cic-carplay>, <https://github.com/wdijahah/bmw-cic-mmi>. Im Workspace separat unter `bmw-cic-carplay/`.

## 3. Foren – der SSH-/BOLO-Lead und seine Umgebung

> Zugriffshinweis: `cartechnology.co.uk` blockt automatisierte Abrufe mit HTTP 403/Cloudflare. Die Zitate unten stammen aus dem Suchmaschinenindex (Brave/Bing/Tavily) vom 20.12.2026 bzw. aus der archivierten Index-Version; **Volltext nicht verifiziert**. Externe Seiten können sich ändern.

- **[NBT enable SSH Telnet via OBD](https://cartechnology.co.uk/showthread.php?tid=80075&page=2)** – Seite 2 jetzt im **Volltext** durch vom Nutzer bereitgestellte PDF: [`references/cartechnology-80075/`](../references/cartechnology-80075/README.md). Beiträge #11–#20:
  - #11 Wibbles (16.06.2023): „No one is going to share a L5 key on a public forum, end of.“ (NBT-Kontext)
  - #12 `bїшшёяSLO` (15.12.2026, 11:25): „can anyone help me activate SSH Telnet on entrynav1?“
  - #13 `pRoxxxDD` (15.12.2026, 16:14): „It's already open in BOLO, but like in CIC, you need DUB-E100.“
  - #14 bї (16.12.2026, 04:46): „Is there a password to enter?“
  - #15 `claw` (16.12.2026, 10:14): „On both CIC and CIC-MID units, you can connect directly to the Ethernet pins on the Quadlock. And if the car is late 2009+, you can connect on OBD port. On entrynav1 i don't know if eth pins are connected, never tried.“ – **nicht von pRoxxxDD!**
  - #16 pRoxxxDD (10:23): „It's not about eth pins, it's about system setup. In entrynav1 Linux btw.“
  - #17 bї (10:44/10:45): „Linux in Entrynav1 has support for a specific USB to Ethernet adapter. But only these two: D-Link DUB-E100 / ASIX AX88772B. You connect it to the HU USB port. Then you can connect to SSH. But probably still need the password.“
  - #18 claw (10:55): „Same adapters as CIC. Difficult to find. Didn't knew Entrynav1 was Linux. Password is not know?“
  - #19 bї (11:03/11:10): „As of now, it is not known“ (Passwort)
  - #20 bї (19:44/19:54): „DES crypt hash of the password is [REDACTED-ROOT-HASH] But I dont have a good enough GPU to solve this in a short time“
  - Frühere Suchindex-Zuordnung (pRoxxxDD habe den CIC/CIC-MID-Satz gesagt, Datum 16.12. 16:14) war falsch; PDF maßgeblich. Kein Login-Erfolg, keine IP/Port/User im Thread. Passwort-Hash nicht geknackt (eigene Hashcat-Prüfung).
- **[Entrynav wlan usb port open ssh](https://cartechnology.co.uk/showthread.php?tid=125088)** – Thread von `bkmhh`, 23.11.2026; Forenindex zeigt **0 Antworten**. Snippet: Nutzer will einen „ottocast aibox“ per USB am Entrynav betreiben; der Hersteller sage, der USB-Port müsse „unlocked“ sein; am NBT EVO funktioniere es. Keine veröffentlichte Lösung im Thread, kein Hinweis auf Root-SSH oder CarPlay. Nicht mit dem BOLO-Lead verwechseln.
- **[OrangeTool for BMW HU](https://cartechnology.co.uk/archive/index.php/thread-111203-2.html)** (Thread [111203](https://cartechnology.co.uk/showthread.php?tid=111203), Herbst 2025). Indexzitate:
  - Thread-Eröffnung `pRoxxxDD`: OrangeTool unterstützt NBT, NBT Evo, **EntryNav (f5c Short code generation)**, EntryEvo, MGU18/MGU21; u. a. Navigation Activation, CarPlay & Screen Mirroring, Virginization.
  - `Thorsten` (20.10.2025): fragt, ob das die einzige Lösung sei, um EntryNav zu patchen; im Screenshot nicht auswählbar.
  - `pRoxxxDD` (20./21.10.2025): „No, it's only for short f5c generation. EntryNav doesn't work over Enet cable, it wants USB<->Ethernet (DUB-E100, for example) for SSH“.
  - Nicht belegt: ob OrangeTool CarPlay auf EntryNav1 tatsächlich ermöglicht. Für CarPlay bräuchte die Unit einen Empfänger/ eine Implementierung; „f5c short code generation“ ist keine CarPlay-Zusage.
- **[BMW Entrynav 1 dump files](https://cartechnology.co.uk/showthread.php?tid=123954)** – 19./20.10.2026. Indexzitate:
  - `sammy3502`: sucht Dumps zur Reparatur, ausdrücklich „first generation. Not Entry Evo“.
  - `Airbus`: „much more interesting would be a way to open SSH“.
  - `Vias` antwortet mit DebugMode-/NOR-Änderungen (0x03EC0100–0x03EC0103 / 0x03FC0100–0x03FC0103; Bytes `BD 4A C3 A6`; Checksummen), danach laut Index **Korrektur**: „Sorry, I thought we were talking about Enavevo, not EntryNav.“ **Nicht auf EntryNav1 anwenden.**
- **[Entrynav (1) EMMC 32GB Dumpfile](https://cartechnology.co.uk/showthread.php?tid=106111)** – 17./21.05.2025: sucht Dump einer defekten **32-GB-Micron-eMMC** aus Entrynav 1; sichtbar keine Lösung.
- **[NBT, NBTevo, EntryNav1, EntryNav2 FlashXTool Reader v8](https://www.bimmerfest.com/threads/nbt-nbtevo-entrynav1-entrynav2-flashxtool-reader-v8.1413299/)** – Juni 2021: Reader-Tool listet u. a. Unit-Dateien/HWEL/VIN/IP/MAC; kein Root/SSH-/CarPlay-Versprechen in den sichtbaren Snippets.
- **[BMW EntryNav1/EntryNav2 UART etc.]** – Es wurde kein öffentlicher EntryNav-1-UART-/Recovery-Pinout gefunden; die Suchtreffer zu „Entrynav2 enavevo UART pinouts“ (Thread 79137) betreffen **EntryNav2**. Nicht übertragen.
- **[BimmerRoute – Free CarPlay Compatibility Check](https://bimmerroute.com/free-carplay-compatibility-check/)** – Anbieterangabe: „CarPlay only exists on NBT EVO and newer. NBT (NEXT) and EntryNav (ROUTE) can never run it.“ Außerdem: WLAN-Antenne/Port und ggf. Firmware nötig für kompatible Units.

## 3b. Reddit (r/CarHacking, r/hardwarehacking) – über öffentliches Archiv gelesen

Reddit blockte direkte Abrufe (403/„Welcome to Reddit“/RSS 429). Die Beiträge/Kommentare wurden am 20.12.2026 über die öffentlichen Archive **Arctic Shift** (`arctic-shift.photon-reddit.com/api/posts/ids`, `/api/comments/tree`) und **PullPush** gelesen; JSON- und Markdown-Snapshots liegen unter [`references/reddit/`](../references/reddit/). Benutzernamen sind öffentliche Reddit-Handles.

- **r/CarHacking, „Hacking 2016 F56 MINI Head Unit“**, `u/alfiestutoring`, Beitrag 8.10.2026 12:49 UTC, Update 12.10.2026: <https://www.reddit.com/r/CarHacking/comments/1x0q2k1/hacking_2016_f56_mini_head_unit/>. Snapshot: [1x0q2k1-md](../references/reddit/1x0q2k1-hacking-2016-f56-mini-head-unit.md).
  - Behauptung: PSDZData analysiert, Unit laufe vermutlich Linux/X; „Claude“ habe zwei UART-Wege gefunden: U-Boot `init=/bin/sh` (nur bei unterbrechbarem Bootloader) und serieller Login **57600 Baud** mit Passwort/Hash. Hashcat mit Ziffern/Kleinbuchstaben erfolglos.
  - Kommentar-Update: „Got shell root password“. Keine Details zu Pinout, Passwort, Beleg oder Methode. Ein Kommentar von `[deleted]` vom 11.10.2026 ist `[removed]`, Inhalt im Archiv nicht verfügbar.
  - Gerätetyp unbestätigt: „Visual Boost“, kein Navi; Kommentator vermutet **BIS**-Headunit, Autor nennt „EntryNav“ als Online-Bezeichnung. Ein Foto/Ausbau zur Identifikation fehlt im Thread. Händlerauflistungen führen bei MINI z. B. `BIS01` (2018–2021) und `Radio Boost` (2014–2018) als eigene Systeme ([SCP Automotive](https://scpautomotive.co.uk/products/mini-f-series-touchscreen-display-upgrade-apple-carplay-android-auto)); die Zugehörigkeit eines 2016er Visual Boost bleibt offen. → Möglicherweise nicht EntryNav 1.
- **r/CarHacking, „BMW EntryNav 1 (Magneti Marelli) – Looking for help with embedded Linux and hardware“**, `u/its-tonyy`, 4.12.2026 03:35 UTC: <https://www.reddit.com/r/CarHacking/comments/1ycdyte/bmw_entrynav_1_magneti_marelli_looking_for_help/> (Kreuzpostierung in r/hardwarehacking `1ycdz28`, dort keine Antworten im Archiv). Snapshot: [1ycdyte-md](../references/reddit/1ycdyte-entrynav1-embedded-linux.md).
  - Behauptet: originale EntryNav-1-Unit in einem BMW 2016; Ziel native Apps auf Linux; über **ENET** und **Bavarian SSH Client** keinen Zugang bekommen; Ingenieur riet zu UART und NAND-/eMMC-Untersuchung; sucht Doku/Schemata/Boardfotos.
  - Kommentare: „almost all the system reversed engineering“, seit ~3 Monaten am Projekt; `mrblahhh` sagt, er habe Programmänderungen zum Flashen bereit, brauche aber **BMWs Secret Key**; `iGalati` sagt, übliche NBT-FSC-Generatoren funktionierten bei EntryNav-Kartenupdates nicht. Keine Dateien, keine reproduzierbare Methode. `its-tonyy` suchte in einem anderen Thread nach Root-SSH.
- **r/CarHacking, „Wired carplay for BMW Entryna2 / EntryEvo with no wifi port“**, `u/Kindly_Tooth6678`, 12.12.2026 (Reddit-Link oben; Snapshot [1yj6161-md](../references/reddit/1yj6161-entrynav2-wired-carplay-reddit.md)). `its-tonyy` fragt am 13.12.2026 nach Root-SSH für EntryNav 1; der EntryNav2-Entwickler antwortet: „Yeah it is different process, i did not see anyone do it yet on entrynav1.“ Der Beitrag selbst beschreibt EntryNav2-CarPlay, nicht EntryNav 1; er verweist auf `zukica/Entrynav2-wired-carplay-no-wifi-port`.
- **r/hardwarehacking, „BMW EntryNav 1 CarPlay“**, `u/MastodonParty9065` (Nutzer), 20.12.2026 20:59 UTC: <https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/>. Snapshot: [1ypowoe-md](../references/reddit/1ypowoe-bmw-entrynav1-carplay-reddit.md). Fasst den Projektstand als offene Fragen zusammen (Root/SSH, DUB-E100/AX88772B, BOLO, Hash `[REDACTED-ROOT-HASH]`, SID/RID/SecurityAccess, Dump, Boardfotos/Bootlog). 5 Kommentare: `NIDGE11` (2018 spaet fuer ROUTE; MFi-I2C-Chip bei OG-EntryNav fraglich; PSdZData/QEMU empfohlen), `Cosmic_Raymond` (CarPlay-Option? Antwort nein, MFi vorhanden, keine WLAN-Antenne). Keine neuen Belege/Dateien (Stand 21.12.2026). **Nachtrag 22.12.2026:** 13 Kommentare (3 versteckt nachgeladen). Neue Spur: `OwnedDiesel` verlinkt das NW-Agency-SSH-Produkt (nw-agency.de, ca. 40 EUR, VIN-Tool) und berichtet (22.12.2026 12:48 UTC), der Anbieter habe gesagt, SSH auf EntryNav 1 funktioniere, sei aber nur bis zum Neustart offen; das Tool erlaube unbegrenzte Versuche. `MastodonParty9065` schreibt (13:04 UTC), Root-Credentials liessen sich vermutlich ueber PSdZData ermitteln ("don't know how exactly"), Beispiele von einem Tester angekuendigt. Unbestaetigte Drittaussagen; kein Login/Passwort/IP/Port. Archiv NW-Agency: [`references/nw-agency/`](../references/nw-agency/README.md).
- **Bewertung:** Diese Reddit-Beiträge sind Berichte/Behauptungen ohne Code oder Fotos. Der MINI-UART-Hinweis ist der spannendste Hardware-/Konsolenansatz, aber die Gerätegleichheit mit EntryNav 1 ist ungeklärt. `its-tonyy` und `u/alfiestutoring` sind naheliegende Ansprechpartner für einen Erfahrungsaustausch; keine sensiblen Daten ungefragt teilen.

## 4. Chinesische Quellen

- **[电子工程专辑 / EET China: „BMW 的Head Unit主机“](https://www.eet-china.com/mp/a19216.html)**, 2020-06-14, Autor „汽车电子设计/芝能汽车“. Inhalt:
  - Generationen-Auflistung (u. a. 2014–2017 „ID5 Entry Nav“, 2016–2018 „ID6 Entry Nav EVO“/NBT EVO, 2018+ MGU).
  - „这个是2015年左右的产品，系统核心为：CPU：nViDIA ESOC3 RAM 1GB DDRII SDRAM Flash 512 MB SLC NAND Flash“ (Screenshot-/Text-Übersetzung: ID5 EntryNav, ~2015, NVIDIA ESOC3, 1 GB DDRII, 512 MB SLC NAND).
  - „从Entry Nav EV0开始，处理核心改为了Xilinx FPGA; 英特尔 Atom CPU; nViDIA GPU“ (ab EntryNav Evo andere Plattform).
  - Bilder: 图1 Systemblöcke, 图2 Struktur, 图3 Mainboard Vorder-/Rückseite. Bild-URLs in [images/README.md](../images/README.md); Direktdownload aus der Sandbox blockiert (Host lieferte Bildinhalt an den Web-Fetch-Dienst, aber curl erhielt Timeout/HTTP2-Fehler).
- **Mirror:** [与非网/Eefocus „BMW 的Head Unit主机“](https://www.eefocus.com/article/467746.html), 2020-06-15 (gleicher Text); [englischsprachige Übernahme bei ESSGOO](https://essgoo.com/blogs/news/the-bmws-head-unit-host).
- **Chinesische Foren/Blogs zu „小主机“/FSC/EVO:** z. B. [Autohome-Thread „自己動手--無損升級EVO ID6，carplay，10.2大屏幕“](https://club.autohome.com.cn/bbs/threadowner/3df214549cc1795e/87677746-1.html) (2020) und [bbs.bmwche.cn „evo低配不带wifi口的小主机硬改高配的问题“](https://bbs.bmwche.cn/thread-2405-1-1.html) (2024). Sie beschreiben **EVO/EntryNav2-/NBT-EVO-Umgang mit FSC/Feature-Aktivierung/WiFi-Port**, nicht die erste EntryNav. Kein Treffer zu einer CarPlay-Aktivierung für EntryNav1 (ROUTE).
- **Suchhinweis:** Baidu lieferte automatisierte Abfragen nur eine CAPTCHA-Seite; chinesische Treffer kamen über Brave/Tavily/Websuche. „BOLO“-Suche auf Chinesisch ergab keinen Treffer.

## 5. FCC-Akten (Hardware)

- **[FCC ID RX2EN2](https://fccid.io/RX2EN2)** – Marelli Europe S.p.A., Produktcode `EN2`, „Bluetooth Module“, Einreichung 2015-07-16. Dazu:
  - [„EN2 Bluetooth Module Teardown Internal Photos – FCC ID RX2EN2“](https://fccid.io/RX2EN2/Internal-Photos/Internal-photo-2678197) (Dokument-ID 2678197, Internal Photos)
  - [Technical_Specifications_EN2](https://fccid.io/m/9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d.pdf) – laut Suchindex „BMW Entry Nav – Head Unit EN2“, Magneti Marelli HU Core Team, 22.05.2015, Rev. 6.00, 145 Seiten; Revisionshistorie: „Wi-Fi deleted“, Rev. 6.00.
  - [Weitere FCC-Fotodatei](https://fccid.io/m/588f2aa0edff7050001ca10164ce7fa087b8dcc9d1ecd2f93a7fec97dd362cfd.pdf) – Suchindex beschreibt Fotos eines Magneti-Marelli-EN2-Moduls (Metallgehäuse, Rückseite mit Label, u. a. „ENTRY MEDIA ECE“).
  - [FRN 0010553956 – fcc.report](https://fcc.report/FRN/0010553956).
- **Zugriff:** fccid.io/fcc.report lieferten aus der Sandbox HTTP 403 (Security-Check); Inhalte nur über Suchindex-Snippets, nicht im Volltext gesichert. Fotos/PDFs daher nicht heruntergeladen.
- **Einordnung:** `RX2EN2`/`EN2` ist eine Marelli-Akte (Bluetooth-/Media-Modul); in Issue #15 wird sie dem nachgerüsteten EN2/MED-F30 zugeordnet. Nicht automatisch jede EntryNav-1-Variante.

## 6. Russische Erfahrungsberichte

- **[Drive2: „CarPlay и AndroidAuto на Entrynav“](https://www.drive2.ru/l/614693796331918466/)** – F30 2013, Nachrüstung einer chinesischen MMI-Box am EntryNav: wireless CarPlay/Android Auto, Front-/Rückkamera, USB, HDMI; Umschaltung per langem MENU-Druck; Originalkopf bleibt; Besitzer berichtet gute Funktion. (Erfahrungsbericht, keine Messung.)
- **[Drive2: „Быть, а не казаться, или EntryNav с навигацией (S606A)“](https://www.drive2.ru/l/10044520/)** – EntryNav mit Navigation ist selten (S606A); äußerlich gleich, hat zusätzlichen GPS-FAKRA-Anschluss; nutzt ROUTE-Karten.
- **[Drive2: „Entrynav 1 Конец.“](https://www.drive2.ru/l/724742540766493002/)** – erfolglose Codierungsversuche, Verkauf der EntryNav-1-Unit, Kauf einer anderen Headunit. Anekdote zur Frustration, kein technischer Beleg.

## 7. Anbieter-/Kompatibilitätsquellen

- **[BimmerTech: Basic BMW Navigation Systems](https://www.bimmer-tech.net/blog/item/101-basic-bmw-navigation)** – u. a. ENTRY, ENTRYNAV, ENAVEVO; nach Werks-CarPlay-fähigen Units; nachrüstbare MMI-Lösung. Anbietertext.
- **[BimmerTech: How to Retrofit CarPlay into a 2016 or Older BMW](https://www.bimmer-tech.net/blog/item/49-how-to-retrofit-carplay)** – MMI-Prime für nicht CarPlay-fähige Headunits; ENTRYNAV-Besitzer als Zielgruppe genannt.
- **[CK-TEC: Apple CarPlay/Android Auto für EntryNav2/Entry EVO](https://www.cktec-germany.de/en/apple-carplay-bmw-mini-entrynav2.html)** und **[Bimmerfit: EntryNav2/EntryNav EVO WLAN/CarPlay](https://www.bimmerfit.de/en/products/entrynav2-entrynav-evo-wlan-carplay-nachruestung)** – ausdrücklich nur EntryNav2/Evo, nicht EntryNav1.
- **[FlashXCode: Wired Apple CarPlay für EntryNav2/EntryEVO](https://www.flashxcode.com/carplay-android-auto-entrynav2/)** – ausdrücklich EntryNav2/EntryEvo, WLAN-Port-Thema; nicht übertragbar. Ergänzend [FlashXCode: SSH-Aktivierung EntryNav2](https://www.flashxcode.com/guides/ssh-activation-entrynav2).

## 7b. Offizielle BMW-Update-Readmes

- Gist mit den Download-Links und Versionslisten: [miurhz/29d47fe097875cf40ca0707dd3ffb238, „BMW CIC & Combox USB Firmware Updates“](https://gist.github.com/miurhz/29d47fe097875cf40ca0707dd3ffb238). Direktlinks folgen dem Muster `https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/<VERSION>.bin` bzw. `.../pdf/Readme_<VERSION>_en.pdf` für `UPD07041`, `UPD07044`, `UPD07052`.
- **Textauszüge** der drei Readmes über `https://r.jina.ai/<PDF-URL>` abgerufen, lokal unter [`references/bmw-official-updates/`](../references/bmw-official-updates/) (README + drei `.txt`). `web_fetch` direkt scheiterte an `application/pdf`; Shell-Downloads von `static.bmw.com` an Timeout/HTTP2.
- Inhalt: BMW nennt sie „Software Update for External Devices – Multimedia and Telephone“; Zielversionen: UPD07041 `MV 110.005.011 & TV 110.005.030 & HV 130.017.032` (Readme ©2018); UPD07044 u. a. `TV 130.025.041 & MV 130.008.020 & HV 130.025.041` (©2019); UPD07052 u. a. `TV 130.027.051 & HV 130.027.051` (©2019). USB-Datei ins Hauptverzeichnis, USB in Mittelarmlehne, Menü `Software update`; „Restore software“ dokumentiert. Das sind **Multimedia-/Telefon-Updates**, keine Headunit-Betriebssystem-/Root-/CarPlay-Pakete. Die Binärdateien selbst wurden hier nicht heruntergeladen.

## 8. Bilder & Abrufstatus

- Siehe [images/README.md](../images/README.md) mit Quellen, Captions, direkten URLs und eigenen/referenziellen Bildern.
- EET-China-Bildhosts (`static.mianbaoban-assets.eet-china.com`) waren aus der Shell nicht herunterladbar (IPv6/HTTP2-Stream-Reset, IPv4-Timeout, Proxys 403/521); `web_fetch` erkannte den PNG-Inhalt, speichert ihn aber nicht. Die Bilder sind daher als Quell-URLs dokumentiert, nicht als Dateien kopiert.
- fccid.io/fcc.report: 403 (Security-Check), Fotos/PDFs nicht geladen.
- CarTechnology: 403/Cloudflare; Zitate über Suchindex. Wayback Machine hatte keine Abrufe (CDX leer).
- Baidu: CAPTCHA; Brave/Tavily/Bing-Suchen lieferten die chinesischen und russischen Treffer.
- GitHub: Raw/API und Codeload funktionierten; Schnappschüsse der relevanten Repos/Issues wurden am 20.12.2026 erstellt.

## 9. Suchbegriffe (Auszug, reproduzierbar)

- Englisch: `"entrynav1" SSH`, `"EntryNav" "DUB-E100"`, `"BOLO" "DUB-E100"`, `"Inno/ILO?"`, `"BMW EntryNav teardown"`, `"HU_ENTRYNAV" first generation CarPlay`, `"BMW EntryNav1 CarPlay"`, `"FCC ID RX2EN2 internal photos"`.
- Deutsch: `BMW F31 2018 316d EntryNav CarPlay`, `ENTRYNAV 1 SSH root DUB-E100`, `BMW EntryNav nachrüsten MMI Box`.
- Chinesisch: `宝马 ENTRYNAV 主机 CarPlay 破解 刷机`, `宝马 ENTRYNAV 主机 拆解 芯片`, `宝马 ID5 EntryNav 主板 拆解`, `宝马 ENTRYNAV SSH 开通`, `宝马 小主机 CarPlay 模块`, `宝马 主机 BOLO SSH`.
- Russisch: `EntryNav1 CarPlay своими руками`, `BMW EntryNav teardown`, `EntryNav с навигацией S606A`, `CarPlay и AndroidAuto на Entrynav`.
- Reddit/Archiv: `BMW EntryNav 1 Magneti Marelli embedded Linux hardware`, `Hacking 2016 F56 MINI Head Unit`, `site:reddit.com/r/CarHacking "EntryNav" "Tegra" OR "UART" OR "shell"`. Arctic Shift/PullPush für Beiträge/Kommentare, nachdem reddit.com direkte Abrufe blockierte.
- GitHub-Suche: `entrynav carplay`, `HU_ENTRYNAV`, `entrynav1`, `DUB-E100 BMW`, `Bolo EntryNav`, `entrynav1 SSH`.

**Nicht gefunden / weiter offen:** eine veröffentlichte, reproduzierbare Anleitung für SSH, Root oder CarPlay auf EntryNav 1; ein öffentlicher Dump; ein EntryNav-1-spezifischer Teardown/Pinout; eine gesicherte Bedeutung von „BOLO“; ein Nachweis, dass OrangeTool CarPlay auf EntryNav 1 kann; ein funktionierender CarPlay-Port für EntryNav 1; die Bestätigung, ob die MINI-„Visual Boost“-Unit aus dem UART-Reddit-Thread tatsächlich `HU_ENTRYNAV` ist und ob der gepostete Root-Zugang dort reproduzierbar ist.

## 10. Nachträge Runde 20.12.2026 (Detailbericht: [Rundenergebnis](runde-2026-12-20-ergebnisse.md))

- **Fahrzeug-/Generation:** BMW NA SIB **B65 09 16** (02/2019), S. 13–20, https://static.nhtsa.gov/odi/tsbs/2018/MC-10154755-9999.pdf (PDF-Text über `r.jina.ai`): EntryNav F30/F31 7/2014–7/2017; Entry EVO HU-B2 F30/F31 ab 7/2017. BMW NA SIB **B65 13 12** (03/2017), https://static.nhtsa.gov/odi/tsbs/2017/MC-10136361-9999.pdf (Menüweg „Navigation system Version“). F31N/316d-B47-Teilekatalog: https://www.bmwfans.info/parts-catalog/F31N/Europe/316d-B47/browse/audio_navigation_electronic_systems/head_unit_basic_with_gps (EntryNav, bis Jul'17) und `…/head_unit_basic_with_gps2` (EntryNav2, ab Jul'17, S6CPA). BimmerTech EntryNav/EntryNav Evo: https://www.bimmer-tech.net/blog/item/101-basic-bmw-navigation.
- **BOLO/V850:** CarTechnology 125203 (27.11.2026) „V850 Bolo version: 20051B / V850 App version: 20051B“ https://cartechnology.co.uk/showthread.php?tid=125203; CarTechnology 97240 (04.04.2025) pRoxxxDD „BOLO/app“ https://cartechnology.co.uk/showthread.php?tid=97240 – beide nur Index-Snippets (403).
- **MINI/Visual Boost:** minif56.com-Thread 89173, Posts #30/#34/#35 vom 30.10.2021, Wayback-Snapshot 13.09.2026: Visual Boost 6,5″ ohne Touch = EntryNav 1, mit Touch = EntryNav2/EntryEvo (u. a. `sb2002`). https://www.minif56.com/threads/entrynav2-carplay-finally-activated.89173/ ; r/MINI 1x094vg (7.10.2026) https://www.reddit.com/r/MINI/comments/1x094vg/modifying_mini_visual_boost_software/ .
- **Offizielle Update-Binaries:** https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/UPD07041.bin , `UPD07044.bin`, `UPD07052.bin`; geladen 20.12.2026, Sha256 in `references/bmw-official-updates/upd07041-analysis/SHA256SUMS.txt`, Analysebericht `references/bmw-official-updates/upd07041-analysis/README.md`.
- **Upstream-Code vollständig:** https://github.com/deathwalker80/entry-carplay Commit `637722835c5cda204836dbd355da1f1bbc888946`, Tarball lokal unter `references/upstream-entry-carplay/` (Lizenz: Kern GPL-3.0-only; `hmiapp/` PolyForm-Noncommercial).
- **Community-Fork/PR:** https://github.com/lucasdessy/bmw-entrynav-android-auto (Fork 17.12.2026, PR #1 nur CI-Workflow; kein Root-/Hardwarefortschritt).

### Nachtrag Runde 2 – Marelli EN2 (FCC) und Reddit-Bild

- **FCC-ID RX2EN2, Technical_Specifications_EN2**, Rev 1.00 vom 22.05.2015: https://fccid.io/m/9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d.pdf (Text via `r.jina.ai` am 20.12.2026 geladen; 196.695 Bytes, Textauszug mit Seitenangaben unter `references/fcc/RX2EN2_Technical_Specifications_EN2.txt` + `README.md`; Scribd-Spiegel: https://www.scribd.com/document/647946071/Manual-para-referencia-EN2). Belegt u. a.: nVIDIA ESoC3, 1 GB DDRII, 512 MB SLC RAW NAND, optional 16 GB Micron MTFC16GEK, Apple-Authentication-Chip (`HU_HWAPPLEAUTH`, Basis-Tabelle), optionaler UART am MPC5668/RS-232 (MAX3221E, Fakra-Pin 11 RX/14 TX), 3 USB-Host-Controller, 100-MBit-Ethernet, SAF7741HV/Dirana-II-DSP. RFQ-Stand, keine Serienverifikation.
- **r/MINI 1x094vg** (7.10.2026) https://www.reddit.com/r/MINI/comments/1x094vg/modifying_mini_visual_boost_software/ – Post/Kommentare archiviert unter `references/reddit/1x094vg-modifying-mini-visual-boost-software.md`; Beispielbild (nicht eigenes Foto des Autors) https://i.redd.it/0tp2c41n54uh1.png – gesichert als `images/reference-mini/visual-boost-display-identical-not-own.png`. Kein Touch-/HWEL-Nachweis; kein Root.

## 11. Nachtrag Runde 3 (Debug-Jobs, FCC-Fotos, Apple-Auth)

- **EdiabasX SGBD-Doku `entrynav.prg`:** https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/ (Datenstand 06.02.2026, Commit 08.02.2026) – dokumentiert `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION` und `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` samt Argument `0=AUS`, `1=EIN`; keine SID/RID-/SecurityAccess-Angabe. Ergänzend EntryNav2-Vergleich: https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/enavevo/ (Routinen `A0B0/A0FC/A0FD`), https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/nbtevo/ (`A0B0` = Telnet aus), https://github.com/deathwalker80/entry-plus (öffnen nur nach `27 15/16`, Schlüssel nicht öffentlich), https://github.com/HCXI2000/en2-ssh-research (Community-Bericht: ohne SecurityAccess `7F 31 33`).
- **FCC-Internal-Photos Doc-ID 2678197 / RX2EN2:** abgerufen über Wayback-Snapshot `https://web.archive.org/web/20250109112804id_/https://fcc.report/FCC-ID/RX2EN2/2678197.pdf`; Original `https://fcc.report/FCC-ID/RX2EN2/2678197.pdf` und FCC-Exhibitliste (https://apps.fcc.gov/oetcf/eas/reports/ViewExhibitReport.cfm?...fcc_id=RX2EN2) per 403 blockiert. Dateien/Hashes/Bildbefunde: `references/fcc/photos/README.md`; sechs JPEGs + PDF lokal. Kein Logic-Core/Apple-Chip/UART sichtbar.
- **Apple-Auth-Analyse:** [`docs/apple-auth-aus-elf.md`](apple-auth-aus-elf.md) – `libBMWiAP` UPD07041/44: `CAuthDevice` setzt `I2C_SLAVE` mit `r2=0x10` @ `0x42b90`, Pfad `/dev/i2c-0` aus `DRM_DEVICE`-Config; HID-Pfad `/dev/hidraw%d`. Werkzeuge: `xcrun llvm-objdump`, `nm`, Python-Literalpool-Parser. Hardwareverifikation offen.

## 12. Nachtrag 23.12.2026: Bereinigung und SSHD/Kernel-Artefakte

- PSdZData v4.63.11 (330 GB, nach Bereinigung 113 GB) - vollstaendig extrahierte F-/E60-Bestaende und Analyseartefakte unter `/workspace/carplay-f31-entrynav/extract/`; Loeschstatistik: 119.544 Dateien, 234.040.698.520 Bytes (Arbeitsdateien unter `/tmp/psdz-cleanup` danach geloescht). Bereinigungsdoku: `docs/psdzdata-bereinigung-2026-12-23.md`.
- Neue Primaerbelege: EVFS `/etc/shadow` (Hash `[REDACTED-ROOT-HASH]` in 130_016_001/130_026_001, alter Stand 010_006_019: MD5-crypt mit Klartext `[REDACTED-PASSWORD]`), `vmostcdcfb` F028-Tabelle, `debug_mode_manager-3.9.0`, `fw-debug-mode-v4`, `96-ethDLink.rules`, `startNET.sh`.

## 13. Nachtrag 23.12.2026: Kontaktunterlagen und Bavarian SSH Client

- **Kontaktunterlagen (37 Dateien, extern, spanisch):** `references/contact-2026-12-23/` (F101 130_008_003, F028/Gateway, Maintenance-Telnet, UPD07032-Analyse). Keine eigenen Fahrzeugbytes; Details: [Kontakt-Einordnung](kontakt-2026-12-23-einordnung.md).
- **Bavarian SSH Client:** https://ssh.bavarian-aa.uk/ (Abruf 23.12.2026; Seite, NBTApps-Downloadseite, Linux-Binary und alle vier Client-Pakete mit SHA-256 unter `references/bavarian-ssh-client-2026-12-23/`). Seite: ENET/HSFZ-Client fuer NBT/NBT EVO, "opens SSH until reboot, nothing is persisted"; NBTApps/nbtagent. Keine EntryNav-1-Zusage, keine F028-Bytes, keine Klartext-Credentials. Einordnung: `docs/root-ssh-exploit-2026-12-23.md` Abschnitt 11.

## 14. Nachtrag 23.12.2026 (spaet): PoC-MP4 und SSH-Host-Keys

- **PoC-MP4 vom Kontakt (23.12.2026):** `references/poc-mp4-2026-12-23/poc_frag_QUE_CRASHEO_LA_HU.mp4`, 771 Bytes, SHA-256 `2428f284...c804`; statisch analysiert in [poc-frag-mp4-2026-12-23.md](poc-frag-mp4-2026-12-23.md). Hintergrund: GStreamer qtdemux 0.10.31 im Referenz-AFS; Fehlermuster [CVE-2024-47537](https://www.cve.org/CVERecord?id=CVE-2024-47537), [GHSL-2024-094](https://securitylab.github.com/advisories/GHSL-2024-094_Gstreamer/), [GStreamer SA-2024-0005](https://gstreamer.freedesktop.org/security/sa-2024-0005.html).
- **SSH-Host-Keys (Kontaktangabe 23.12.2026):** sechs Dateien aus `evfs_130_008_003_flat/regular_files/etc/ssh/`; SHA-256 stimmt mit unseren drei EVFS-Extrakten ueberein. Kopien/Hashes: `references/ssh-host-keys-2026-12-23/`; Bewertung: [ssh-host-keys-2026-12-23.md](ssh-host-keys-2026-12-23.md).
