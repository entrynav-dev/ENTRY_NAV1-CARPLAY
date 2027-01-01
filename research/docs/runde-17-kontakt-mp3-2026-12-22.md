# Runde 17 – Kontakt-Behauptung: MP3-Overflow, GENIVI, PSdZData (22.12.2026, abends)

**Status: UNBESTÄTIGT.** Kein File, kein Log, keine SW-Version, kein Screenshot liegt vor. Der Nutzer hat jemanden aus den Reddit-Kommentaren per WhatsApp erreicht; die Aussagen sind dessen Angaben. Er will „heute Abend“ Daten und „ein paar Prompts“ nachschicken.

## Was der Kontakt behauptet (Nutzerangabe, WhatsApp)

- Er habe „seine Unit pulverisiert“ und **Zugriff**; er habe es über **PSdZData** und eine **MP3-Datei** gemacht, mit einem **normalen USB-Stick**.
- Die MP3 habe er **von einer KI (DeepSeek) erstellen lassen**; sie lasse die Headunit **neu starten** und mache „irgendwie einen Bit Overflow“.
- Die Unit sei **nicht QNX, sondern GENIVI**.
- Er fragt, ob wir **PSdZData** haben.
- Er meint, der Agent solle „mehrere Exploit-Möglichkeiten“ erstellen, um Zugriff („cyber security access“) herzustellen.
- Nachricht an den Agenten: *„Tell him that make a file via USB, that extract all the info that is available and open for the entrynav1.“* (Sinn unklar: Info-Dump-Payload oder USB-Datei, die offene Infos ausliest.)
- Er fragte nach einem **OBD2-Adapter** – vorhanden ist ein OBD2→RJ45-ENET-Kabel (Runde 16 zeigt: darüber nur read-only Diagnose).
- Der Kontakt will heute Abend „die Daten und ein paar Prompts“ schicken. Der Nutzer weiß nicht, ob es nur eine Idee war oder ob es der Kontakt wirklich ausprobiert hat; dieser sagt, er habe Zugriff.

## Einordnung (was daran stimmt / was offen ist)

- **GENIVI/Linux stimmt:** EntryNav 1 ist Linux/GENIVI auf Tegra (X11/EGL/GLES, GENIVI-LM), kein QNX. QNX ist NBT (hu-intel). Siehe [Hardware](hardware.md), [Software & Zugang](software-und-zugang.md).
- **MP3-Parser als Angriffsfläche ist plausibel:** In den Media-ELFs der UPD07041/44/52-Pakete taucht `libtag.so.1` (TagLib, liest ID3-Tags/Metadaten) auf, dazu `libtotem-plparser` und GLib. Ein MP3 mit präpariertem ID3-Tag/Cover kann dort überlaufen. Der Reboot wäre ein Crash/DoS; **ein Reboot beweist aber keinen kontrollierten Code-Exec und kein Root**.
- **Kein öffentlicher EntryNav1-USB-Exploit** bekannt (XanderSDK33, 22.12.2026). Das wäre der erste – deshalb skeptisch bleiben, bis Datei/Log/Reproduktion vorliegen.
- **Unser Stand:** HU SW **130.026.001**, HWEL **000019FA 004.003.003**, BTLD 00001ABA 130.026.001, CAFD **00000DED 003.015.041** (Runde 16). Der Kontakt muss bestätigen, dass seine Unit denselben SW-Stand hat.
- **PSdZData:** hier **nicht vorhanden**. Vorhanden: UPD07041/44/52 inkl. statischer Analyse (`references/bmw-official-updates/`), die `entrynav.prg`-SGBD-Doku (`references/ediabasx/`), sonst nur Recherche-Kopien. Kontakt soll sagen, welche Dateien er aus PSdZData braucht (SGBD, SWFL-Container, Firmware?).
- **USB-File, das Infos extrahiert:** Ein normaler USB-Stick liefert der HU nur Medien (MP3, Cover); Updates über USB sind signiert. Ohne Code-Exec kann eine Datei auf dem Stick keine Infos auslesen. Wenn sein Overflow Code-Exec liefert, wäre ein **ARMv7-hard-float-Payload** möglich (EABI5, VFPv3-D16, `/lib/ld-linux.so.3`; siehe `software-und-zugang.md`), der `id`, `uname -a`, `/proc`, `mount`, Partitionen, `ifconfig`, `lsusb`, `dmesg`, `/etc` und Logs sammelt und auf den Stick schreibt. Dafür fehlt die Ausführungsmechanik des Kontakts.

## Fragen an den Kontakt (vor jedem Test)

1. **MP3-Datei** + SHA-256 + Größe (Link oder Datei).
2. **SW-Stand seiner Unit**: HWEL/SWFL/I-Step; Fahrzeug/Unit-Typ.
3. Was genau passiert: nur Neustart? reproduzierbar? wie oft? was heißt „Bit Overflow“?
4. Welcher Parser: ID3-Tag, Cover-Bild, MPEG-Frame? Länge/Bytes/Trigger?
5. Wie wird sie geladen: Stick (FAT32?), Dateiname/Ordner, Medien-Menü oder automatisch beim Einstecken?
6. Was heißt „Zugriff“: Shell? root? SSH? welche IP/Port/User? Log/Screenshot?
7. Was sind die „Prompts“ (LLM-Prompts zum Erzeugen der Datei)?
8. Was genau braucht er aus PSdZData?
9. Was soll der USB-Info-Dump sammeln und wohin schreiben?

## Test- und Risikoplan

- Erst **offline** ansehen (Hash, ID3-Tags, Größe, Frames), nicht blind abspielen.
- Ein Crash kann die Unit in einen Bootloop schicken; eine Recovery ist nicht bekannt. Test am Alltagsauto ist risikobehaftet.
- Wenn Test: Spannung >13 V (Motor läuft / Ladegerät), Kopie auf FAT32-Stick, ENET read-only daneben (Antwort/DTC/Spannung prüfen), nicht mehrfach hintereinander.
- Nur Reboot → als DoS werten und weiter suchen. Code-Exec → Info-Dump-Payload, dann Persistenz/SSH, dann CarPlay-Portierung.
- Parallel realistische CarPlay-Option: **MMI-Box für EntryNav 1** (ausdrücklich HU_ENTRYNAV/ROUTE) oder Headunit-Tausch auf EntryNav2/NBT EVO.

## Ausgetauschte Daten (an den Kontakt)

> EntryNav1 via ENET read-only (UDS 0x63): SW 130.026.001, HWEL 000019FA v004.003.003, BTLD 00001ABA v130.026.001, CAFD 00000DED v003.015.041, IBAD 0000246A, SWFLs alle 130.026.001. Gateway 203.0.113.108. Kein PSdZData vorhanden; nur UPD07041/44/52 + entrynav-SGBD-Doku.

## PSdZData – was es ist, woher, wofür (Kurzfassung, recherchiert 22.12.2026)

- **Was:** BMWs Datenpaket für das Programmiersystem (E-Sys/ISTA): CAFDs, Fahrzeugauftrag-/Diagnosedaten (`swe/fafp`), Katalog. **Lite** ≈ 10 GB (Coding/Diagnose), **Full** ≈ 150 GB+ (zusätzlich SWE/SWFL/BTLD = Firmware). Neueste 4.63.x (Nov. 2026); Version muss mindestens so neu wie der I-Step des Autos sein. Quellen: [esysmax PSdZData](https://esysmax.com/psdzdata), [Bimerpro](https://bimerpro.de/en/products/psdzdata-4-63-11-full-lite-download-esys-ista), [butterflywaltz/BMW_Coding](https://github.com/butterflywaltz/BMW_Coding/blob/main/Part2_ESYS.md).
- **Woher:** offiziell BMW AOS/ISTA-P (Händler-/Lizenzzugang). Im Umlauf: Drittanbieter/Downloads (z. B. Bimerpro ~20 €) und Foren – Rechtslage unklar. Der Kontakt hat danach gefragt, vermutlich hat er es.
- **Nutzen für uns:** (1) Katalog/Namen der SWFL-Komponenten (unsere 17 SWFL-Nummern + FLSL 0000246E aus Runde 16); (2) **Full:** SWE-Container extrahieren (z. B. Application File System, APPKERN, EntryMedia) → Medien-Parser/`libtag` statisch prüfen, Kontakt-Exploit gegen die echte Firmware abgleichen; (3) Coding-Daten (eher irrelevant). **Kein Root/SSH/CarPlay**, kein Passwort.
- **Achtung:** SGBD-/`.prg`-Dateien (z. B. `entrynav.prg`) kommen aus EDIABAS/SP-Daten, nicht aus PSdZData; unsere `entrynav`-SGBD-Doku liegt in `references/ediabasx/`.
- **Nächster Schritt:** Kontakt fragen, ob er PSdZData (Lite/Full, Version) hat und uns die relevanten SWFL-Container zu 130.026.001 bzw. Katalogdaten schickt. UPD07041/44/52 haben wir bereits.
