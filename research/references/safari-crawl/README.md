# Safari-Volltexte vom 20.12.2026

Zugriff über den echten Safari des Nutzers per CUA/Accessibility (kein separater Cookie-Profil-Browser). CarTech, MHH, Reddit, Drive2, e90post, BimmerFest, MiniF56, EET und FCC-PDFs luden; nur eefocus zeigte ein Captcha. Kein Login eingegeben, keine Konten verändert. Der selbst geöffnete Tab wurde danach per Cmd+W geschlossen; der ursprüngliche OpenCode-Tab blieb stehen.

**41 Captures**, jeweils `<id>.ax.txt` (Accessibility-Baum), `<id>.text.txt` (sichtbare Texte) und `<id>.meta.json` (URL/Titel/Länge/Zeit). Die Rohbäume wurden nicht extern veröffentlicht. Inhalte sind Foren-/Webberichte, keine Messungen am Zielauto.

## Wichtigste neue Belege

1. **EntryNav über ENET vs. USB:** `pRoxxxDD` schrieb bereits am **20.10.2025** im Thread **OrangeTool for BMW HU** (Seite 2, Post #16, `ct-111203-p2`): „EntryNav doesn't work over Enet cable, it wants USB<->Ethernet (DUB-E100, for example) for SSH.“ Also nicht erst 2026; unabhängig von `bї`.
2. **BOLO ist V850-Sprache:** Im NBT-EVO-Thread **125203** (`ct-125203`) listet ein Nutzer „**V850 Bolo version: 20051B**“ / „V850 App version: 20051B“ und sagt, SSH funktioniere, er greife auf `hu-jacinto` und `hu-omap` zu. In der EntryNav-Spec (FCC-PDF) kommen **V850 und BOLO 0×** vor, **MPC5668** 14× (Sekundär-MCU). pRoxxxDDs „already open in BOLO“ bleibt daher unklar/fragwürdig für EntryNav 1; „Bolo“ ist belegbar NBT-EVO-/V850-Jargon.
3. **Thread-Seite 1 CarTech 80075 (2023, NBT):** Mit `clear_v850`-Job, L5-Key; `pRoxxxDD` damals: „Only once. clear_v850 job signed only once with l5.“ Keine EntryNav-1-Prozedur.
4. **Reddit `u/alfiestutoring`:** Direkt gelesen im Thread 1x0q2k1. Antwort auf `moreply11`: „we managed to crack the shell password from the Psdzdata but also struggling to get SSH … need a way to open port 22 on Ethernet.“ Update: „Got shell root password“. Es ist ein **Visual-Boost-/MINI-F56-Gerät** (Autor unsicher BIS/EntryNav; 57.600-Baud-UART-Login). Kein Klartext/Passwort veröffentlicht. `_Blikje_Cola_` schreibt: „I also got the ssh hash but I am stuck as i do not have the hardware to brute force it.“ Ein weiterer Kommentar war als `[removed]` nicht lesbar. `alfiestutoring` hat Feed verborgen.
5. **EntryNav-1-Lage 2026 weiter offen:** `its-tonyy` (Original-EntryNav1) hat laut eigener Aussage „almost all system reverse engineering“, aber keinen Zugang (ENET/Bavarian SSH Client erfolglos). Crosspost r/hardwarehacking (1ycdz28): neue Antwort sucht ebenfalls SSH-Weg. `Kindly_Tooth6678`: „different process, i did not see anyone do it yet on entrynav1“ (Reddit 1yj6161). CarTech 125088 (Nov 2026) fragt USB-Port für Ottocast; keine Antwort. CarTech 31757 Archiv Seite 3: `RomeyRome` am **06.10.2026**: „any1 knows how to enable SSH on a old EntryNav (not evo!)?“ – keine Antwort; schon 2019 fragte `ivannw` nach EntryNav-Pins, ebenfalls ohne sichtbare Antwort.
6. **Falscher DebugMode-Tipp:** CarTech 123954, `Vias` korrigiert: „Sorry, I thought we were talking about Enavevo, not EntryNav.“ Die NOR-DebugMode-Offsets/Checksummen sind **nicht** EntryNav 1.
7. **MHH CIC FTP How-to (Volltext):** CIC root, Passwörter alt `cic0803` / neu `Hm83stN`; mit DUB-E100 feste IP `160.48.199.99/198.51.100.128`, PC z. B. `.98/25`; CIC gilt nur als Analogie.
8. **Hardware/Teardown:** EET-Artikel (auch per Safari) nennt EntryNav-1-CPU NVIDIA ESoC3, 1 GB DDRII, 512 MB SLC NAND; Forums-(nicht Spec-)Text. FCC-PDF „Technical_Specifications_EN2“ wurde als Volltext (143 k) gesichert; FCC-Metadaten bezeichnen `RX2EN2` als „EN2 Bluetooth Module“ von Marelli (das ist die Zertifizierungsbezeichnung; nicht mit Linux-Root verwechseln).
9. **Suche:** Google lieferte Treffer, seine „KI-Übersichten“ sind nicht als Quelle brauchbar (z. B. behauptet QNX für EntryNav; die Firmware-/Forenlage sagt Linux). Die Suchtreffer führten zu o. g. Threads. `inbox`/DMs wurden nicht gelesen und keine Nachrichten versendet.

**Nicht gelungen:** eefocus-Post (Captcha), FCC-BOM/Manual-PDF nur als Metadatenseite (nicht im AX-Viewer geladen), EET-Einzelbilder nicht als Dateien heruntergeladen. Der Screenshot-/Bildpfad bleibt offen.

## Dateien

`ct-*`, `mhh-*`, `reddit-*`, `drive2-*`, `bimmerfest-*`, `minif56-*`, `reddit-hardwarehacking-*`, `reddit-user-*`, `e90post-*`, `eet-*`, `fcc-*`, `search-google-*`. Jeweils drei Dateien (AX, Text, Meta). `*_selftest*` existiert nicht mehr.
