# Software, Architektur & Zugang

> **Nachtrag 26.12.2026:** Der DES-Hash `[REDACTED-ROOT-HASH]` ist geklaert; das
> Klartextpasswort lautet `[REDACTED-ROOT-PASSWORD]` und ist im Installer hinterlegt. Der
> Installer nutzt es automatisch, wenn SSH 22 offen ist. Details:
> [ROOT-CREDENTIAL-2026-12-26.md](ROOT-CREDENTIAL-2026-12-26.md). Das Passwort
> oeffnet SSH 22 nicht; der HUTR=0-Weg bleibt weiterhin auf den FLIC-Trigger
> angewiesen.

**Nachtrag 20.12.2026 (Safari-Volltexte):** Die Seite-1-Posts von 80075 und 20 weitere CarTech-/MHH-Seiten sowie Reddit-Direktthreads wurden im echten Safari gelesen (Archiv: `references/safari-crawl/README.md`). Zwei Korrekturen: (a) `pRoxxxDD` schrieb schon **20.10.2025** in Thread 111203, EntryNav brauche **USB↔Ethernet (DUB-E100)** für SSH und funktioniere nicht über ENET. (b) **BOLO** ist in NBT-EVO-Berichten ausdrücklich die **V850-Bolo-Version** (20051B); die EntryNav-Spec enthält **kein V850/Bolo**, aber MPC5668. Die Gleichsetzung „BOLO öffnet EntryNav-1-SSH“ ist damit **nicht belegt und zweifelhaft**; bїs USB-Adapter-Angabe bleibt der konkretere Teil des Leads. **Neuer Lead:** Im Reddit-Thread 1x0q2k1 schreibt `u/alfiestutoring`, er habe den Shell-Root-Passwort-Hash aus **PSdZData** extrahiert und daraus das Passwort geknackt („Got shell root password“), aber noch keinen SSH-Port 22; sein MINI-Visual-Boost-/F56-Fall ist nicht sicher als EntryNav1 bestätigt, und das Passwort wurde nicht veröffentlicht. Direktnachrichten wurden nicht gesendet.

Stand **20.12.2026**. Für dieses Dokument gilt besonders: Was in Foren behauptet wird, ist als **Bericht** markiert; was aus Code/Statik stammt, als **Statik**; beides ist nicht mit einer Messung am Zielauto gleichzusetzen.

## 1. Was belegt ist und was nicht

- **Lesender Diagnosezugang über ENET funktioniert:** HSFZ/UDS über das FEM-Gateway (TCP 6801) liefert IDs, FA/SVT, Software-/Hardwarevarianten, Fehler und Codierung. Das ist **kein** Shell-/Dateisystemzugang.
- **Kein offenes Netzwerk:** Der Besitzer eines F31 330d (10/2015, Navigation) berichtet einen vollständigen TCP-Scan 1–65535 am NVIDIA-OUI-Interface der Headunit mit **0 offenen Ports**, keine RSTs, ICMP verworfen (Firewall DROP). Ein F11-Besitzer berichtet, SSH 22 und Telnet 23 seien **aktiv refused**; keine Credentials probiert. Ein anderer F30-Besitzer bekam auf Port 22 über ENET einen Timeout. Quellen: [Issue 68](../references/web-snapshots/issue-68-entrynav1-porting.md), [Issue 90](../references/web-snapshots/issue-90-entrynav1-terminal-access.md).
- **Kein veröffentlichter Code-Ausführungsweg in den Projekten:** `entrynav1-carplay` schreibt „There is no known safe way to run code on an EntryNav1 yet“; `Tsherkin` beschreibt keinen SSH-/Root-/Installer-Weg. Beide arbeiten offline.
- **Nicht das Gleiche wie ENET:** Der Oktober-2025-Forenpost unten sagt, EntryNav funktioniere **nicht über ENET** für SSH, sondern brauche USB↔Ethernet. Darum ist der ENET-Scan kein Ausschluss eines USB-basierten SSH-Zugangs.

## 2. Der SSH-Lead: BOLO + USB-Ethernet (DUB-E100 oder AX88772B)

**Vollständige Quelle seit 20.12.2026:** Der Nutzer stellte die heruntergeladene **Seite 2 des CarTechnology-Threads 80075** als PDF bereit. Archiv: [PDF](../references/cartechnology-80075/NBT-enable-SSH-Telnet-via-OBD-p2.pdf), [Text](../references/cartechnology-80075/NBT-enable-SSH-Telnet-via-OBD-p2.txt), [README](../references/cartechnology-80075/README.md). Damit ist der Threadverlauf dieser Seite vollständig gelesen, nicht mehr nur Suchindex. Die URL bleibt https://cartechnology.co.uk/showthread.php?tid=80075&page=2.

### Ablauf und Zitate (Posts #11–#20)

| Post | Zeit (laut PDF) | Autor | Inhalt (wesentlich) |
|---|---|---|---|
| #11 | 16.06.2023, 11:51 | Wibbles | „No one is going to share a L5 key on a public forum, end of.“ (NBT-Kontext; nicht EntryNav) |
| #12 | **15.12.2026, 11:25** | `bїшшёяSLO` | „can anyone help me activate SSH Telnet on entrynav1?“ |
| #13 | **15.12.2026, 16:14** | `pRoxxxDD` | „It's already open in BOLO, but like in CIC, you need DUB-E100.“ |
| #14 | 16.12.2026, 04:46 | `bїшшёяSLO` | „Is there a password to enter?“ |
| #15 | 16.12.2026, 10:14 | `claw` | „On both CIC and CIC-MID units, you can connect directly to the Ethernet pins on the Quadlock. And if the car is late 2009+, you can connect on OBD port. On entrynav1 i don't know if eth pins are connected, never tried.“ |
| #16 | 16.12.2026, 10:23 | `pRoxxxDD` | „It's not about eth pins, it's about system setup. In entrynav1 Linux btw.“ |
| #17 | 16.12.2026, 10:44 (geändert 10:45) | `bїшшёяSLO` | „Linux in Entrynav1 has support for a specific USB to Ethernet adapter. But only these two: **D-Link DUB-E100 / ASIX AX88772B**. You connect it to the **HU USB port**. Then you can connect to SSH. But probably still need the password.“ |
| #18 | 16.12.2026, 10:55 | `claw` | „Same adapters as CIC. Difficult to find. Didn't knew Entrynav1 was Linux. Password is not know?“ |
| #19 | 16.12.2026, 11:03 (geändert 11:10) | `bїшшёяSLO` | „As of now, it is not known“ (Passwort) |
| #20 | 16.12.2026, 19:44 (geändert 19:54) | `bїшшёяSLO` | „DES crypt hash of the password is **`[REDACTED-ROOT-HASH]`**. But I dont have a good enough GPU to solve this in a short time“ |

(Die PDF-Zeitstempel sind maßgeblich; frühere Index-Angaben „16.12. 16:14“ für #13 waren versehentlich um einen Tag verschoben. Die Datumsangaben #11/#15–#20 sind aus der PDF; #13 zitiert #12 mit „15-12-2026 11:25 AM“.)

### Korrektur früherer Lesarten

1. **Der Satz zu „CIC und CIC-MID … Ethernet pins on Quadlock“ stammt von `claw` (#15), nicht von `pRoxxxDD`.** pRoxxxDD widerspricht sogar: Es gehe nicht um Ethernet-Pins, sondern um „system setup“; EntryNav 1 sei Linux. Frühere Doku-Zitate, die den Satz pRoxxxDD zuschrieben, sind hiermit korrigiert.
2. **Der Lead ist konkreter als gedacht:** Ein zweiter Forenteilnehmer (`bїшшёяSLO`, Donator, 248 Beiträge) beschreibt **zwei unterstützte USB-Ethernet-Adapter** – **D-Link DUB-E100** und **ASIX AX88772B** –, deren Anschluss an den **HU-USB-Port**, und dass man danach „connect to SSH“ könne. Das passt zu `pRoxxxDD`s DUB-E100-Aussage und zur Linux-Plattform. **Das ist die stärkste bisherige Beschreibung eines Zugangswegs.**
3. **BOLO bleibt unklar:** pRoxxxDD sagt „already open in BOLO“, später „system setup“ und „entrynav1 Linux“. Ob „Bolo“ die V850-Firmwarekomponente meint, ein Firmwarezustand/Tool ist oder ein Tippfehler/Jargon, ist nicht geklärt. Die im Projekt diskutierte V850-Assoziation bleibt eine Hypothese; in den offiziellen UPD-Anwendungspaketen gibt es keine Bolo/V850-Strings. Die neue Konversation beweist nicht, dass SSH ohne jede Aktivierung offen ist; bї spricht von „probably still need the password“.
4. **Kein Login-/Erfolgsbericht:** Niemand im Thread sagt, dass er sich erfolgreich per SSH verbunden hat. Es gibt **keine IP-Adresse, keinen Port, keinen Benutzernamen, keinen Login-Befehl** und keine Bestätigung, dass der SSH-Dienst nach Anstecken des Adapters erreichbar ist. Der Beitrag ist eine Forenbehauptung (wenn auch von mehreren Beteiligten gestützt), kein Test.

### Passwort-Hash `[REDACTED-ROOT-HASH]`

- bїшшёяSLO bezeichnet ihn als DES-crypt-Hash des Passworts. Format: 13 Zeichen, Salt `/i`, `crypt(3)` Traditional DES. Der Hash ist öffentlich im Forum gepostet; er ist **kein Klartext**. Ein erfolgreicher Crack würde voraussichtlich das SSH-Passwort (vermutlich für `root`) liefern, aber Benutzername/SSH-Erreichbarkeit bleiben separat zu klären.
- Eigene Prüfungen am 20.12.2026 (lokale Hashcat-8.1.0-Installation auf Apple M1 Pro, Mode 1500, ca. 17,3 MH/s Metal): Top-10-Mio-Listen (Pwdb/Xato), RockYou (14,3 Mio), Best66-Regeln auf RockYou/Pwdb10M, Web2-Wörterbuch, domänenspezifische Varianten (EntryNav/BMW/Magneti/Tegra/Bolo/DUB-E100 inkl. Ziffern-/Jahresanhängen), 7-/8-stellige Ziffernmasken, 6 Kleinbuchstaben und 8 Hex-Zeichen: **kein Treffer**. Online-Lookup hashes.com: „0 found“. Die langsamen Masken 6 Kleinbuchstaben+Ziffern und 7 Kleinbuchstaben wurden abgebrochen; eine starke/komplexere Passphrase bleibt außerhalb der Testabdeckung. Der Hash ist damit **nicht geknackt** und nicht als Zugang zu behandeln.

### Praktische Konsequenzen

- **Adapter:** bї nennt ausschließlich **DUB-E100** und **AX88772B**. Ob „AX88772B“ für Adapter mit genau diesem ASIX-Chipsatz oder für jede AX88772-Familie gilt, ist offen. Ein Adapter mit anderem Chip ist laut bї nicht unterstützt. Ein beliebiger USB-C/LAN-Dongle ist **nicht** garantiert.
- **Anschluss:** Der Adapter kommt an den **HU-USB-Port** (beim F31 die serienmäßige USB-Datenbuchse, meist Mittelarmlehne). ENET/OBD ist nicht dieser Weg (pRoxxxDD: „not about eth pins … system setup“; ENET bleibt Diagnose). Die Ethernet-Seite geht zu einem Laptop/RJ45; siehe `docs/`-Erläuterung.
- **Nächster Test:** zuerst Kontakt zu `bїшшёяSLO` (Frage: IP/Subnetz, Benutzername, Port 22/23, Adapterkonfiguration, wie getestet, woher Hash; BOLO-Definition) und `pRoxxxDD`. Wenn Kontakt nicht möglich: Bench-Unit mit DUB-E100 oder AX88772B-Adapter, Passwort-Hash cracken, SSH-Port prüfen. **Keine Passwort-Bruteforce gegen ein Auto-/Fahrzeugnetz**, keine fremden Tools am Alltagsauto.
- Der Hash `[REDACTED-ROOT-HASH]` ist **keine Zugangsberechtigung**; er nützt ohne Klartext und ohne SSH-Erreichbarkeit nicht unmittelbar. Er darf nicht in öffentliche Logs/Commits außerhalb dieses Forschungsarchivs gelangen.

## 3. Weitere Zugangskandidaten (ungelöst)

### 3a. Tegra Recovery Mode / CVE-2018-6242 („Fusée Gelée“)

Ausführlich in [Issue 90, Kommentar XanderSDK33 vom 12.12.2026](../references/web-snapshots/issue-90-entrynav1-terminal-access.md) (Bericht/Hypothese, nicht am EntryNav1 reproduziert):

- NVIDIA Tegra RCM/APX: USB-VID `0x0955`. Wenn das Gerät in den Recovery-Mode gezwungen werden kann, wäre der USB-PID `0955:7820` = Tegra 2 (AP20) oder `0955:7330` = Tegra 3 (T30) ein Hinweis auf die Generation.
- Der Beitrag nennt **CVE-2018-6242**: BootROM-Bug im USB-Stack, der unauthentifizierte Codeausführung **vor Secure Boot/SBK-Fuses** ermöglicht; der BootROM sei nach der Fertigung nicht patchbar. Für Tegra 3 wird der Community-Ablauf `tegra30_debrick` (RCM-Payload → Security-Mode-Check patchen → `nvflash` entsperren → dumpen/flashen) genannt.
- **Was fehlt:** Ein EntryNav-1-spezifischer Teardown/Pinout für Recovery-Strap und USB D+/D− ist nicht veröffentlicht; der Beitrag schreibt selbst „no published EntryNav1 teardown or UART/recovery pinout – so this is pioneering“.
- **Risiko:** Öffnen, Stromversorgung, unbekannte Testpunkte und ein falscher Payload können das Gerät zerstören. Nur Bench-Gerät, vorher Ersatz und Recovery planen. Diese Recherche enthält keine Anleitung, die man am Alltagsauto ausprobieren sollte.

### 3b. UART / Debug-Jobs

- Der Beitrag rät, UART sei wohl durch Secure Boot „gated“; ein öffentlicher EntryNav-1-UART-Pinout wurde nicht gefunden.
- `GRlP3n` fand in einer **drittanbieter-`entrynav.prg`** die Jobnamen `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION` und `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION`; ein einzelner Request `31 03 28` lief mit `7F 31 13` (falsche Länge/Format) zurück. **Runde 3:** Beide Jobs sind jetzt in der öffentlichen [EdiabasX-SGBD-Doku zu `entrynav.prg`](https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/) dokumentiert (Datenstand 06.02.2026, 105 Jobs): Status ohne Argument, Steuerung mit `ARG_LINUX_DEBUG_FACILITIES_ACTIVATION`: **`0x00` = AUS, `0x01` = EIN**, `0xFF` undefiniert. **SID/RID und SecurityAccess stehen dort nicht**; `31 03 28` ist mit nur einem RID-Byte formal ungültig. Niemand hat den Aktivierungsjob nachweislich gesendet/verifiziert. EntryNav2-Debug-Routinen (`0xA0B0` an, `0xA0FC` aus, `0xA0FD` Status; `27 15/16` RSA) sind **nicht übertragbar**; auf NBT EVO bedeutet `0xA0B0` sogar „Telnet aus“. Einziger nächster risikoarmer Schritt: mit passender PRG-Version den argumentlosen Status-Job lesend in Tool32 ausprobieren, Request/Response protokollieren; keine geratenen UDS-Frames. Details: [Runde 3](runde-3-ergebnisse.md#1-debug-jobs-nun-öffentlich-dokumentiert--aber-noch-kein-uds-weg).

### 3c. Falscher DebugMode-/NOR-Tipp

Im CarTechnology-Thread [„BMW Entrynav 1 dump files“](https://cartechnology.co.uk/showthread.php?tid=123954) taucht in Suchsnippets ein Tipp auf, direkt im NOR den DebugMode zu setzen (u. a. Adressen `0x03EC0100–0x03EC0103`/`0x03FC0100–0x03FC0103`, Bytes `BD 4A C3 A6`, Checksummen bei `0x03EC0008`/`0x03FC0008`). Im selben Thread folgt laut Suchindex eine Korrektur: **„Sorry, I thought we were talking about Enavevo, not EntryNav.“** Das ist also ein **EntryEvo/EntryNav2-Tipp**, kein EntryNav-1-Verfahren. Nicht anwenden.

### 3d. UART-/Konsolen-Hinweis aus einem MINI-F56-Thread (unbestätigt; Visual-Boost-Gleichheit teilweise gestützt)

Reddit r/CarHacking, [„Hacking 2016 F56 MINI Head Unit“](https://www.reddit.com/r/CarHacking/comments/1x0q2k1/hacking_2016_f56_mini_head_unit/) von `u/alfiestutoring`, 8.10.2026. Snapshot: [references/reddit/1x0q2k1-…](../references/reddit/1x0q2k1-hacking-2016-f56-mini-head-unit.md). Ergänzender r/MINI-Post desselben Autors vom 7.10.2026 („my MINI is 2016, F56 model“, Visual Boost, kein Navi): https://www.reddit.com/r/MINI/comments/1x094vg/modifying_mini_visual_boost_software/ (Archiv-Snapshot nicht separat gespeichert).

- Der Autor hat nach eigener Aussage **PSdZData** analysiert, hält die Unit für **Linux/X-Server** und beschreibt zwei UART-Wege, die „Claude“ aus den Dateien abgeleitet habe:
  1. U-Boot `init=/bin/sh` (passwortlos, aber nur wenn der Bootloader unterbrechbar ist; `bootdelay=0` vermutet).
  2. **Serieller Login an einem COM-Port mit 57.600 Baud**, passwortgeschützt. Einen Hash habe er gefunden; Hashcat mit Ziffern/Kleinbuchstaben sei erfolglos gewesen.
- Kommentar vom 12.10.2026: **„Update: Got shell root password“**. Ein technischer Ablauf, Pinout, Passwort oder Nachweis der Quelle wird im Thread **nicht** genannt.
- Ein Kommentator fragt, ob es eine **BIS**-Headunit sei; der Autor ist selbst unsicher: Das Gerät heiße **„Visual Boost“**, habe kein Navi, werde online aber auch „EntryNav“ genannt; ein Ausbau/Photo zur Bestätigung fehlt im Thread.
- **Bewertung/Visual-Boost-Zuordnung:** Ein Foren-Volltext (minif56.com-Thread 89173, Wayback-Snapshot 13.09.2026; Post #30/#34/#35, 30.10.2021) stützt: **Visual Boost 6,5″ ohne Touchscreen = EntryNav (erste Generation), mit Touch = EntryNav2/EntryEvo**; `sb2002` schreibt ausdrücklich „*if you have visual boost without a touchscreen, you have an entrynav headunit … the original entrynav cannot* [CarPlay]“. Ein 2016er F56 „Visual Boost ohne Navi“ ist damit wahrscheinlicher EntryNav 1; der Reddit-Autor nennt aber **weder Touch-Status noch eigenes Foto/HWEL** (er verlinkte nur ein Beispielbild eines identischen Displays: [Bild](../images/reference-mini/visual-boost-display-identical-not-own.png)). **Gegenprobe durch die Marelli/FCC-Spec EN2 (Rev 1.00, 2015):** Der optionale externe UART auf Fakra-Pin 11/14 ist ein **RS-232-Debug-UART des Sekundär-MCU MPC5668 über MAX3221E** („Log & Trace“), **nicht** der Linux-/Tegra-Konsole; die drei UARTs zum SoC liegen laut Spec am internen DB-MB-Connector. Damit erklärt die öffentliche Doku den behaupteten U-Boot-/Root-Login per USB-TTL an einem Stock-Board-Pin **nicht**; möglich wären nur interne UART-Pads/andere Pins oder eine Fehlangabe. **Konsequenz:** Der 57.600-Baud-/Root-Passwort-Hinweis bleibt der interessanteste UART-Lead, ist aber ohne Fotos/Log/Pinout und mit der Spec als Gegenindicium weiter **unbestätigt**. Details: [Nachtrag Runde 2](runde-2026-12-20-nachtrag.md#t9--fccmarelli-spec-technical_specifications_en2-jetzt-im-volltext).
- **Kommentar-Lücke:** Ein Kommentar von `[deleted]` vom 11.10.2026 ist im Archiv `[removed]`; der Inhalt ist nicht abrufbar. Er könnte eine Antwort/Hinweis enthalten haben – nicht als Quelle verfügbar, nicht rekonstruieren.
- `u/alfiestutoring` hat im öffentlichen Archiv keine weiteren technischen Details hinterlassen (nur diese Kommentare zum Thema; geprüft 20.12.2026).

### 3e. Weitere unabhängige Forscher (Reddit, 2026)

- `u/its-tonyy` schrieb am 4.12.2026 in r/CarHacking: [„BMW EntryNav 1 (Magneti Marelli) – Looking for help with embedded Linux and hardware“](https://www.reddit.com/r/CarHacking/comments/1ycdyte/bmw_entrynav_1_magneti_marelli_looking_for_help/). Er hat eine **originale EntryNav-1-Unit in einem BMW von 2016**, Ziel eigene native Anwendungen auf dem Linux-OS. **ENET-Verbindung** und **Bavarian SSH Client** hätten keinen Zugang gebracht; ein Ingenieur habe UART und NAND-/eMMC-Untersuchung vorgeschlagen. Er sucht Hardware-Doku, Pläne, bekannte Entwicklerschnittstellen. Snapshot: [references/reddit/1ycdyte-…](../references/reddit/1ycdyte-entrynav1-embedded-linux.md).
  - Kommentare: Er sagt, er habe „fast das gesamte System reversed engineered“ und sei seit ~3 Monaten an dem Projekt; ein anderer Nutzer (`mrblahhh`) will Programmänderungen bereit haben, braucht aber **BMWs Secret Key** zum Flashen („without bmw's secret key I cant get it on the hardware“). Das ist eine Behauptung zweier Nutzer, kein veröffentlichter Code. Es ist unklar, ob sich die Aussagen auf dieselbe Unit/Revision beziehen.
  - Ein dritter Nutzer (`iGalati`) berichtet, FSC-Codes für EntryNav-Kartenupdates ließen sich nicht mit den üblichen NBT-Generatoren erzeugen; „pretty secure HU“. Auch das ist Anekdote.
  - In einem [EntryNav2-Reddit-Thread](https://www.reddit.com/r/CarHacking/comments/1yj6161/wired_carplay_for_bmw_entryna2_entryevo_with_no/) fragte `its-tonyy` am 13.12.2026 nach Root-SSH für EntryNav 1; `Kindly_Tooth6678` (Autor von `zukica/Entrynav2-wired-carplay-no-wifi-port`) antwortete: **„Yeah it is different process, i did not see anyone do it yet on entrynav1.“** Snapshot: [references/reddit/1yj6161-…](../references/reddit/1yj6161-entrynav2-wired-carplay-reddit.md).
- **Nutzung:** Beide sind mögliche Ansprechpartner für verifizierte Bench-Erkenntnisse. Keine der Aussagen ersetzt einen nachvollziehbaren technischen Bericht oder Code.

## 4. Firmware, Dumps, Update-Pakete

### Offizielle BMW-Updatepakete: was sie laut BMW selbst sind

Die Pakete `UPD07041.bin`, `UPD07044.bin`, `UPD07052.bin` sind **am 20.12.2026 erfolgreich von `static.bmw.com` geladen, gehasht und statisch ausgewertet** (Originale, Manifeste, Configs, Reports und `analyze_updates.py` unter [`references/bmw-official-updates/upd07041-analysis/`](../references/bmw-official-updates/upd07041-analysis/README.md); SHA-256 in `SHA256SUMS.txt`). Die offiziellen BMW-Readmes (Textkopien unter `references/bmw-official-updates/`) nennen sie **„BMW Software Update for External Devices – Multimedia and Telephone“**. **Die Manifeste zeigen präziser:** Alle drei SWIP-Container haben `targetECU=99`, und **jede SWUP trägt `<ECU address="99" name="EntryNav"/>`** – es ist also ein SWIP/SWUP-Anwendungsupdate für die Headunit-ECU `EntryNav`, aber **kein OS-/Kernel-/Bootloader-/Rootfs-Image** (OS-Marker-Scan: keine Treffer):

- **UPD07041** (Readme ©2018, 4 Seiten): Zielzustände `MV 110.005.011 & TV 110.005.030 & HV 130.017.032`; verfügbar für bestimmte Fahrzeuge mit USB-Audio-Interface; behebt Fehler bei Anruflisten-Übertragung für iOS 11.
- **UPD07044** (Readme ©2019, 5 Seiten): u. a. `TV 130.025.041 & MV 130.008.020 & HV 130.025.041`; ConnectedDrive-Verbesserungen.
- **UPD07052** (Readme ©2019, 4 Seiten): u. a. `TV 130.027.051 & HV 130.027.051`; ConnectedDrive/Bluetooth-Stabilität (iPhone/Apple Watch), Anruflisten für iOS 11/Android.
- Installation laut BMW: `.bin` in das Hauptverzeichnis eines USB-Datenträgers, USB im **Mittelarmlehnen-Port** anschließen, im Fahrzeug `My Vehicle → iDrive settings → Software update`; eine „Restore software“-Option ist dokumentiert. Das ist der vorgesehene **Multimedia-/Telefon-Updateweg**, kein Root- oder CarPlay-Weg.
- **Primär verifizierter Inhalt (alle 66 ELF aus drei Paketen):** ELF32 Little-Endian, ARM EABI5, ARMv7-A, CPU-Attribut Cortex-A9 (DYN) bzw. 7-A (EXEC), **VFPv3-D16, Hard-Float (`Tag_ABI_VFP_args=1`), kein NEON/Advanced-SIMD-Tag**; 19 Executables mit Interpreter `/lib/ld-linux.so.3`. Referenzierte GLIBC-Symbolversionen: UPD07041 nur `GLIBC_2.4`, in UPD07044/52 zusätzlich `GLIBC_2.7` in `Connectivity`; GLIBCXX bis `3.4.14`. UPD07041 enthält `vmostMMP`, `vmostAuxInUSB`, `ceconn`, `libApple_plugin.so.0.0.1`, `libBMWiAP.so.0.0.1`, `libAndroid_plugin`, `libMtp_plugin`, `libMassStorage_plugin`, `libDummy_plugin`, Connectivity- und HMI-Lizenz-Payloads; **kein Kernel, Bootloader, libc, Rootfs, keine Partitionstabelle** (Dateinamen-Scan). UPD07044 erweitert Multimedia/Connectivity (u. a. Qt4/QML-, EGL/GLES-, ALSA-Bezüge, riesiges `Connectivity`-Binary 18.421.220 B) und enthält ebenfalls Apple-Plugin/BMWiAP; UPD07052 enthält nur Connectivity und HMI-Lizenz. **Kein `CarPlay`-/`carplay`-/AirPlay-String, kein iAP2-/AirPlay-Protokoll in den Paketen**; Apple-Plugin/BMWiAP sind iAP1-/iPod-Lingo (SimpleRemote, DigitalAudio, DisplayRemote, Storage, Metadaten) – **kein CarPlay-fähiger Stack**.
- **Apple-/Device-Pfade aus `ceconn/etc/custom.conf`:** `APPLE=YES`, `APPLE_PATH=/opt/ceconn/lib/ceconn/plugins/libApple_plugin.so`, **`DRM_DEVICE=/dev/i2c-0`**, `AUDIO_OUT=/dev/snd/pcmC0D1p`, `COMMAND_CHANNEL=hidraw`; USB-Namen `KDZ_PORT_PATH=…/tegra-ehci.0/usb1`, `SIA_PORT_PATH=…/tegra-ehci.2/usb2`. `libBMWiAP` enthält `CAuthDevice::i2cRead/i2cWrite` und `/dev/hidraw%d`; `libApple_plugin` initialisiert die Apple-DRM-Authentifizierung. Das belegt einen **I²C-/HID-basierten Apple-Auth-Softwarepfad** auf EntryNav; physischer Chip, Busadresse und Bestückung der konkreten Unit bleiben trotzdem ungemessen (kein alleiniger Hardwarebeweis aus dem Paket). Siehe [Ergebnisbericht](runde-2026-12-20-ergebnisse.md#3-offizielle-bmw-updatepakete--primär-verifiziert-und-archiviert).
- **Grenzen:** Ein SWIP-Updatepaket ist **kein komplettes Headunit-Image, kein Backup und kein Installations-/Root-Weg**; es belegt App-/Middlewareschichten und ELF-ABI, nicht die installierte Rootfs/Kernel/Partitionierung und nicht die Schreib-/Signatur-Akzeptanz im Auto. Die Pakete wurden **nicht installiert, nicht ausgeführt**. Download-/Analyseprotokoll: `upd07041-analysis/README.md`.

### Dumps und Paketgrenzen

- **Kein öffentlicher EntryNav-1-Full-Dump** in den gefundenen Threads. In [CarTechnology #106111](https://cartechnology.co.uk/showthread.php?tid=106111) sucht ein Nutzer einen Dump einer defekten **32-GB-eMMC**; in [#123954](https://cartechnology.co.uk/showthread.php?tid=123954) sucht jemand erfolglos EntryNav-1-Dumps. Die Forenseiten blocken automatisierte Vollabrufe; die sichtbaren Snippets zeigen keine Datei-Lösung.
- **Öffentliche Update-Pakete** sind für statische Analyse nutzbar, aber **kein vollständiges Geräteimage**: `GRlP3n` prüfte `UPD07041`, `UPD07044`, `UPD07052` offline. `UPD07052` nannte sein SWFL als Abhängigkeit in zwei Paketen; die Paket-Hashes passten zum Manifest, die Signatur wurde nicht verifiziert; kein vollständiges Firmware-Image/Partitionslayout gefunden. Die eigene statische Analyse (Abschnitt oben) bestätigt: App-/Middleware-Payloads, keine OS-/Kernel-/Rootfs-Bestandteile; kein CarPlay-Stack. Nichts davon wurde installiert oder ausgeführt.
- **Firmware-Image ist nicht Backup:** Ein vollständiger eMMC-/NAND-Dump wäre erst nach Zugang möglich. Bis dahin gibt es nur Codier-/Konfigurations- und SVT/FA-Exporte.

## 5. Software-Architektur und Portierungsaufwand

Aus der statischen Analyse von Vergleichs-Firmware durch [Tsherkin](../references/Tsherkin-bmw-entrynav-android-auto/docs/architecture.md) (nicht der exakte Dump der Ziel-Unit):

| Schicht | Evidenz | Was für CarPlay gebraucht wird |
|---|---|---|
| CPU/ABI | **UPD07041/44/52 (66 ELF): ARMv7-A, Cortex-A9, EABI5, VFPv3-D16, Hard-Float, `/lib/ld-linux.so.3`; referenziert max. GLIBC_2.7.** Tsherkin-Statik aus Vergleichs-Release nennt ARMv7/ELF32/VFP-Args. | Binary für ARMv7-A hard-float/EABI5 und alte glibc bauen; keine x86/QNX-CIC-Binaries verwenden. Kernel/installierte libc bleiben offen. |
| Grafik | X11, EGL/OpenGL ES, GENIVI-LM, Tegra-Renderer | Layer anfordern, Bild in den Fokus bringen und den Stock-HMI danach sauber zurückgeben; Rechte/Fokusbesitz unklar. |
| Video | NVIDIA OpenMAX-H.264 + GStreamer-Adapter | H.264-Stream vom iPhone decodieren und in gesicherter Größe/Format (z. B. i420) anzeigen; Backpressure, Pufferbesitz, Resize/Drain unbekannt. |
| Audio | ALSA/JACK + Routing-Manager (App/Navi/Sprache) | PCM-Wiedergabe und Mikrofon; Fokus für Warnungen/Anrufe/Navi, Mikrofonfreigabe; unbekannt. |
| USB | Host-Stack, Stock-Accessory-Mode, libusb | iPhone-Erkennung, USB-Rollenwechsel (Device/Host bzw. Accessory), CarPlay-USB-Transport; tatsächliche physische Ports ungeklärt. |
| Eingabe | HMI/Controller/IPC | iDrive-Dreh-/Tastenereignisse abonnieren, an CarPlay geben und danach an Stock-HMI zurückgeben. |
| Apple-Auth | **UPD07041/44: `libBMWiAP` mit `CAuthDevice::i2cRead/i2cWrite`, `libApple_plugin` mit Apple-DRM-Init, `DRM_DEVICE=/dev/i2c-0`, `COMMAND_CHANNEL=hidraw`**; Softwarepfad belegt, physischer Chip/Adresse/Bestückung nicht. | Vorhandenen Chip nutzen (Bus/Adresse unbekannt) oder – wie beim CIC – passende MFi-Identität; I²C-Adresse erst read-only messen. Kein Beweis für Bestückung jeder Boardvariante. |
| Systemstart/Persistenz | Paket-/Update-Mechanismen bekannt, aber keine akzeptierte App-Startmethode | Eine belastbare, wieder entfernbare Startmethode + Recovery; „einfach `copie_scr.sh`“ gibt es hier nicht. |

**Code-Basis:** Der CarPlay-Protokollkern [deathwalker80/entry-carplay](../references/web-snapshots/deathwalker80-entry-carplay-README.md) (Wired CarPlay, USB, eigenes Geräte-Auth) ist auf EntryNav2 erprobt und wurde von Simon Renggli für ARM-Linux gebaut; in `entrynav1-carplay` sind **40 HAL-Funktionen** als Mock vorhanden. Was fehlt, ist die echte EntryNav-1-Hardwareanbindung und der Zugang zum Gerät – nicht die komplette CarPlay-Protokollentwicklung von Null.

**Unterstützende Funktionen, die man auf dem Dump prüfen muss:** `libBMWiAP`, `libApple_plugin`, OpenMAX-Decoder, X11/EGL, ALSA/JACK, USB-Accessory-Daemon, HMI/Plugins, Kernel-Treiber, I²C/Apple-Chip, Boot-/Recovery-Sicherheit.

## 6. Was das für die K.I.-Frage bedeutet

- KI kann **nach** Vorliegen eines Dumps/Shellzugangs sehr viel übernehmen: Firmware diffen, ELF/ABI-Kompatibilität prüfen, Kernel-/Treiber- und IPC-Pfade finden, HAL-Funktionen schreiben, Tests generieren.
- Sie kann **nicht** die fehlende Hardwarebeobachtung ersetzen: RCM-Strap/D+/D−, USB-PID, UART, Board-Revision, Apple-Chip, Display-/Audio-Rechte, Fokusbesitz, Kaltstartverhalten. Jede dieser Fakten braucht ein Gerät, Messungen und (bei Schreibzugriffen) Recovery.
- Der SSH-Lead ist deshalb so wichtig: **Wenn** BOLO+DUB-E100 reproduzierbar ist, sinkt der Aufwand dramatisch von „BootROM-Lötprojekt“ auf „Root-Dump + Portierung“. **Wenn nicht**, bleibt der RCM-/BootROM-Weg der einzige technische Zugangskandidat – unerforscht, mit Brick-Risiko.

## Nachtrag 23.12.2026: Kontaktunterlagen und F101-Stand der Kontakt-HU

Ein externer Kontakt (37 Dateien, spanisch, archiviert unter `references/contact-2026-12-23/`) hat seine eigene EntryNav-Untersuchung geteilt. Es sind **externe Berichte, keine Messung an unserem F31**; die dort verlinkten Folgedokumente 28/28a-c/38 fehlen.

- **F101 der Kontakt-HU:** 23 Registrierungseintraege, u. a. HWEL `000019F8` 04.02.01, FLSL `0000246E` 130.08.03, BTLD `00001ABA` 130.08.01, SWFL `0000245C/D/E` 130.08.01, SWFL `0000246D/2465/2466` 130.08.03, IBAD `0000246A` 130.08.03, CAFD `00000DED` 03.15.28. Die Kontakt-HU laeuft damit auf **130_008_003**; unsere Referenz-Extrakte sind 130_026_001. Die passenden 130_008-Bytes fehlen in PSdZData.
- **F028 / Gateway:** F028 ist RoutineControl RID (SID 0x31), kein DID. In `vmostcdcfb` liegt der Eintrag bei VA `0xA3B90` (Tabelle ab `0xA3830`); Start `0x2AE14`, Status `0x2B118`, Stop NULL. Im Referenz-Gateway 245C prueft der vorgelagerte Callback Session `0x60` und Security-Level `0x15`, sonst `0x7E`. Im Linux-Handler selbst ist kein SecurityAccess codiert.
- **Maintenance (Referenz):** initramfs hat Telnet (BusyBox) via `maintenance.target`, `ifdeb` 192.0.2.2/24 mit DUB-E100/AX88772B; `startGW.sh` nutzt `ifgw`. Kein sshd-Binary darin.
- **Normal-EVFS (Referenz):** sshd OpenSSH 5.2p1, `sshd.service` in `multi-user.target.wants`, `fw-debug-mode.service` -> `debug_mode_manager automatic`; Debug-Firewall TCP/22 auf `usbDLink0`/`eth0`; `remote-login.target` fehlt als Datei.
- **CarPlay-/Multimedia-Befunde (UPD07032, anwendbar auf 130_008.003):** A4A ist die Android-Branch, getrennt von `CAppleDevice`/`libApple_plugin`; Video-Pfad X11/Phonon/GStreamer mit OpenMAX, EGL/GLES und WAL. Kein H.264-Nachweis ausserhalb der Lizenztexte; kein iAP2/MFi-Nachweis in `vmostAuxInUSB`.
- **Einordnung:** Die Kontaktunterlagen bestaetigen die Plattformrichtung, ersetzen aber keine eigenen Bytes fuer den F31. Details: [Kontakt-Einordnung](kontakt-2026-12-23-einordnung.md).

## Nachtrag 23.12.2026: statische Kette aus dem EVFS/AFS

Die Referenz-Rootfs aus SWFL 00002465 (Staende 130_016_001 und 130_026_001; nicht die Kontakt-Basis 130_008_003) belegt den Debug-Pfad: `debug_mode_manager-3.9.0` ist per FIS setuid root (mode 104750, gid 2002), die UDS-Routine `0xF028` in `vmostcdcfb` startet ihn mit `start`/`stop`, und `start` aktiviert sshd, USB-Ethernet und die Debug-Firewall (TCP/22 auf `usbDLink0` und `eth0`). Der Root-Hash `[REDACTED-ROOT-HASH]` (DES) bleibt ohne Klartext; die GPU-Masken sind ohne Treffer abgeschlossen. Alter Stand 010_006_019 hat MD5-crypt mit Klartext `[REDACTED-PASSWORD]`. Keine Live-Verifikation am Fahrzeug; Details: `docs/root-ssh-exploit-2026-12-23.md`.

**Nachtrag Bavarian-Client 23.12.2026 (erneut statisch):** Aus der Android-Bibliothek `libbavarian_client_android.so` (APK) ergibt sich, dass `enable_ssh` SSH "through the server" oeffnet und `find_head_unit` die Headunit-Adresse ueber denselben Server erfragt (WebSocket `ws://`/`wss://`, Release ueber TLS); die Plattformkennung im Client ist `hu-omap`, oeffentlich belegt als HMI-Knoten von **NBT EVO** (`hu-jacinto` = sshd, `hu-omap` = HMI; NBTApps setzt NBT Evo mit root SSH voraus). Keine `EntryNav`-/`F028`-Bytes, keine Klartext-Credentials. Damit ist der Client ein NBT-EVO-Werkzeug mit unbekannter Server-Logik, kein EntryNav-1-Beleg. Details: `references/bavarian-ssh-client-2026-12-23/README.md`.

## Nachtrag 23.12.2026: identische SSH-Host-Schluessel ueber alle EVFS-Staende

Die Host-Schluessel `/etc/ssh/ssh_host_rsa_key`, `ssh_host_dsa_key` und `ssh_host_key` (mit `.pub`) sind in 010_006_019, 130_016_001 und 130_026_001 bytegleich; der Kontakt meldet fuer 130_008_003 dieselben SHA-256-Werte (fuenf explizit genannt). Sie sind Serveridentitaet, keine Autorisierung: keine `authorized_keys`/`.ssh`-Eintraege im Extrakt. RSA-Fingerprint `SHA256:vzV4M5OnWwoUcu1ByuBjxsWiYA5MqBZvRVw+CCBflX4`, DSA `SHA256:ViIQav9RMiqH8663a0z9yr0GPqHeCDW7scNtqKLcrsM`. Details: `docs/ssh-host-keys-2026-12-23.md`.

## Nachtrag 24.12.2026: UDS-Messungen und RCM-Praezisierungen (Xander)

Aus dem [Xander-Repo](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering)
(Snapshot `references/xander-sdk33-2026-12-24/`, Commit `2434a803`, Bericht am eigenen
F31 330d) und unserer Gegenprobe. Details: [Xander-Analyse](xander-sdk33-analyse-2026-12-24.md).

- **UDS live (HU 0x63, direkt HSFZ):** `10 03` -> `50 03 00 32 01 F4` (P2 = 50 ms,
  P2* = 5 s); `22 F186` -> `03 81` (Session 0x03); `27 01/03/05` -> alle `7F 27 7F`
  (SecurityAccess in Extended Session nicht angeboten); `31 03 28` -> `7F 31 13`
  (Routine-ID ist 2 Byte). Deckt sich mit unserer EdiabasX-Doku aus Abschnitt 3b:
  die Aktivierung ist eine RoutineControl mit 2-Byte-RID; SecurityAccess liegt
  hinter `10 02` + Seed/Key (BMW-signiert).
- **RCM-Praezisierung:** Xander nennt die PMC-Schreibwerte `0x2 -> 0x7000E450` und
  `0x10 -> 0x7000E400`. Gegen Upstream Linux v6.6 (`drivers/soc/tegra/pmc.c`)
  bestaetigt: PMC-Basis `0x7000e400`, `PMC_CNTRL` Offset 0 mit `MAIN_RST = BIT(4) =
  0x10`, `SCRATCH0` Offset 0x50 -> `0x7000E450`, `MODE_RCM = BIT(1) = 0x2`, gleiche
  Offsets fuer Tegra 20 und 30. **PID-Korrektur:** `0955:7820` = Tegra 2 (T20),
  `0955:7030` = Tegra 3 (T30); Xander erwartet die T30-Familie `0955:70xx/71xx/73xx`.
  **T20-Caveat:** `libre-tegra/fusee-tools` schreibt, Tegra 2 unterstuetzt das
  klassische Fusee Gelee nicht (SBK-Dump per `fusee-launcher` mit `--skip-smash`,
  Bootloader per `nvflash` mit SBK); `tofurky/tegra30_debrick` ist T30-only.
- **IKCONFIG-Herkunft:** Unser dekodierter Config-Auszug stammt aus dem
  **Maintenance**-Kernel in `flsl_0000246e.bin.130_026_001`, nicht aus dem
  Produktions-APPKERN 246D. Der Produktions-Kernel ist ZV-komprimiert (`5a 56 01`)
  und von uns nicht entpackbar; sein Trailer-CRC32 `0xe78c2bb0` passt zu dem
  entpackten 5.807.812-Byte-Image, das mahmoodali nennt. Die USB-Gadget-Frage
  (`USB_GADGET=m` laut mahmoodali aus dem Produktions-Config vs. `not set` in
  unserem Maintenance-Config) bleibt offen, bis der ZV-Decoder gebaut ist.
- **SWFL-Firmware ist signiert, nicht verschluesselt:** Die SWE-XMLs zu
  130_026_001 tragen `SignatureStatus=SIGNED`, RSA-1024, MD5; EVFS/AFS/Kernel sind
  in PSdZData lesbar. Xanders offene Frage ist damit fuer 130.026.001 beantwortet
  (nicht fuer 130_008.003). Rollen der SWFL-IDs: 225D EntryMedia-Dirs, 225E
  EntryNav-Dirs, 225F HMI-Daten, 22C4 Speech, 2465 EVFS, 2466 AFS, 2467 HDR, 2468
  DAB, 2469 SDARS, 246D Kernel, 268D Speech-Ergaenzung - Details in der
  Xander-Analyse Abschnitt 6.
