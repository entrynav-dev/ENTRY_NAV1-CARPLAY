# Knowledge pack

Stand 02.01.2027. Dieses Verzeichnis sammelt den gesamten technischen Wissensstand
in bereinigter Form (ohne Foren-Handles, Personennamen oder private Kontodaten):

- [LIVE-CARPLAY-2027-01-02-BEST-RUN.md](LIVE-CARPLAY-2027-01-02-BEST-RUN.md) -
  Bester Live-Lauf bislang: Ton, Lautstaerke, bewegtes CarPlay-Bild und
  iDrive-Eingabe gleichzeitig belegt. 15 fps/2 Threads, ALSA/JACK, RHMI-Proxy
  plus dauerhafte Controller-Bridge; 858 Frames, Screenshot-Deltas in allen
  drei Phasen, Pairing gespeichert, kompletter Rueckbau. Offen: Latenz/
  Fluessigkeit, CM-Tabellenwechsel 0x0100 -> 0xC7, Auto-Connect-Menue.
- [LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md](LIVE-CARPLAY-2027-01-01-AUDIO-TESTS.md) -
  Historische Audio-Tests vom Abend (durch den Lauf 2027-01-02 ueberholt):
  Big-Endian-Korrektur (0x09 war ein Testartefakt),
  Evo-ResultAck, JACK-Verbindungen J_a4aP.out_000 -> system:playback_2 und
  out_001 -> system:playback_1, aber kein Ton. Die HMI-Verbindungen
  0x0088/0x008C/0x008D sind RSE_USB; echte A4A-IDs sind 0x0100 ff. Der
  CM-Build 0x0100 scheitert am Allocate an AuxIn 24.0C (kein bereites Geraet,
  DLT: "Allocate received before device ready"), Error 0x20. Die Stock-Quelle
  nutzt F4.01.103 CreateConnection mit echten Kanaelen und F4.01.107 Evo; die
  Ersatzquelle ist implementiert und host-getestet; der Live-Test folgte am
  2027-01-02 (siehe BEST-RUN).
  Dazu Artefakte mit aktivem Audio-Backend und offene Punkte.
- [AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md](AUDIO-ROUTING-PLATFORM-RESEARCH-2027-01-01.md) -
  Externe und eigene Recherche: CIC-Nachruestungen nutzen AUX/BT-Hardware;
  EntryNav2 loest Audio per ConnectionMaster (0x03) mit AuxiliaryInput-Quelle
  (0x24.70) und 0x315/0x31A; NBT-Nutzung desselben FBlock-03-Protokolls; BlueZ-
  A2DP ist auf unserer HU ohne Zusatzhardware nicht machbar.
- [LIVE-CARPLAY-2027-01-01.md](LIVE-CARPLAY-2027-01-01.md) - erster Live-Test
  des finalen Decoderpaars am F31 (HU_ENTRYNAV 130.026.001): Video/Performance.
  Die Audio-Aussagen zu ErrorAck 0x09 sind durch die Big-Endian-Korrektur
  ueberholt; Details in der Audio-Test-Notiz.
- [ENTRYNAV-CARPLAY-AUDIO-ROUTING-ISSUE-2026-12-31.md](ENTRYNAV-CARPLAY-AUDIO-ROUTING-ISSUE-2026-12-31.md) -
  Issue #1 des Repos `entrynav-dev/ENTRY_NAV1-CARPLAY` (XanderSDK33, 31.12.2026):
  zwei Audio-Routing-Bypaesse. Route 1: lokaler BlueZ-A2DP-Source -> OEM-BT-Radio
  (Andream-MMI-Muster; ~50-150 ms Zusatzlatenz, doppelter Codec, mono; Fallback).
  Route 2: vom Audio-Manager annoncierte D-Bus-"register source"-Methode, die
  BMW-Navi fuer TTS/Systemklaenge nutzt; Methodenname/Signatur noch live zu
  isolieren (Root, gdb, Mitschnitt eines OEM-Navi-Routenstart). Autoren-These:
  `vmostFblockRegister` scheitere an einer Boot-Reihenfolge-State-Machine, nicht
  an Krypto. Unser Abgleich: stuetzt unseren A4A-Fokus-/Volume-Befund; die
  D-Bus-Schnittstelle ist in unserer Extraktion nicht belegt (dort DSI
  `AudioManagement.DMMAudioManagement`), Route 2 bleibt Live-Hypothese.
- [FINDINGS-DB-2026-12-28.md](FINDINGS-DB-2026-12-28.md) - kompakte Uebersicht der
  strukturierten Findings-Datenbank; Datenbasis:
  [FINDINGS-DB-2026-12-28.json](FINDINGS-DB-2026-12-28.json). Enthaelt 93 Findings,
  86 Quellen, 16 Geraete, 45 offene Fragen und 46 naechste Schritte (Stand 30.12.2026,
  inkl. Tony-Lieferung ENTREGA_USB_08_2026-12-29, inklusive Xander Issue #1/#2,
  GitHub-Audit, CAFD-TRACE-Test, 26-Testplan,
  zweitem DLT-Boot-Race-Versuch, Hardware-Boot-Timing, Hybrid-Oberflaeche,
  Warmup-only-Test, Latenzmessung, endgueltigem Boot-Order-Blocker,
  FLIC-USB-Hardwaretest mit unlinked-video-pad-Blocker, HFS+-26-Modulpruefung,
  HFS+-Workqueue-Port-Voraussetzungen, Tony-HFS+-v19-Paket (2026-12-29,
  Build-only) sowie Xander Issue #1 Update mit den
  Kommentaren 17-23, dem 130.011-Datenpunkt, dem usbDLink0-/Speech-DSI-48925-
  Lead, der Korrektur zu `fw-debug-mode.service`, cemcks ungeprueftem
  USB-Stick-/Emulator-Angebot und Xanders neuem `kisurecovery`-Root-Lead sowie
  Debug-Mode-Umschaltung ueber Switch/`debug_mode_manager`/udsdiag/hbcom, F028
  oder UART).
- [ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md](../reports/ISSUE1-COMMENT-INTEL-AUDIT-2026-12-29.md) -
  Audit aller 23 Kommentare aus Xanders Issue #1 gegen Wissensbasis und
  CarPlay-Angriffsplan: welche Information bereits im Repo lag, welche
  Plan-Luecken geschlossen wurden (UART/MCU-Card-Edge, W25Q32, CarPlay-
  Hardware/Coding, HBSpeech, Coding-Seed, cemck-Screenshots, Xanders
  Disassemblierungs-Angebot) und was weiterhin offen ist. Kein oeffentlicher
  Beitrag.
- [ISSUE1-COMMENTS-24-26-2026-12-29.md](../reports/ISSUE1-COMMENTS-24-26-2026-12-29.md) -
  Nachtrag zu den Issue-#1-Kommentaren 24-26: TedWu716s 130.008.003-Varianten-
  und HmiMain3D-Frage, DjSpacies' Live-Read am 130.026.001-F25 (CAFD
  003.015.041, HUTR 0x00 -> 0x01 per normalem NCD, keine Security Access),
  DUB-E100 bestellt (noch kein usbDLink0-Testergebnis) und GoelBijus
  bedingtes Root-Hash-Angebot. F-078, S68, Q-030/N-030. Vollstaendiger
  26-Kommentar-Spiegel:
  [github-xander-issue-1-2026-12-29.md](../references/github-xander-issue-1-2026-12-29.md).
- [ISSUE1-UPDATE-2026-12-29-EVENING.md](../reports/ISSUE1-UPDATE-2026-12-29-EVENING.md) -
  Auswertung der Issue-#1-Kommentare 27-29 und von Xanders README-Update
  (Commit `8aafe66`): DUB-E100-Revisionsfrage, neues 010.x-F30-Geraet mit
  HU_NBT-Meldung, FIS als Detektor, Hybrid-/Speech-Kandidat, zweiter
  KISU-Kontrollkommando-Extraktionspfad mit moeglicher Pfad-/Signatur-
  Luecke, Android-Auto-Coding ausgeschlossen. F-080/F-081, S70/S71, U10,
  Q-032..Q-034, N-032..N-034. Vollstaendiger 29-Kommentar-Spiegel:
  [github-xander-issue-1-2026-12-29-evening.md](../references/github-xander-issue-1-2026-12-29-evening.md);
  README-Spiegel: [xander-sdk33-2026-12-29](../references/xander-sdk33-2026-12-29/QUELLE.md).
- [MATHIS-MINI-CARPLAY-LAB-2026-12-29.md](../reports/MATHIS-MINI-CARPLAY-LAB-2026-12-29.md) -
  Auswertung der Issue-Kommentare 30-32 und von Mathis Verleyes MINI-F55-
  EntryNav1-CarPlay-Repo (GPL-3.0, Commit `bf2d173`): Mac+iPhone-CarKit/iAP2
  bis `1D00 -> 1D01 -> 1D02` und `AA00`-Zertifikatsanfrage, aber kein MFi-
  Provider/keine Authentifizierung/keine Projektion und kein HU-Runtime;
  USB/NCM-Kandidaten in iPhone-Config 5/6, negative Album-Art-Bewegtbild-
  Probe, synthetische ARM/Video/RTSP-Labore. F-082, S72/S73, U11,
  Q-035/Q-036, N-035/N-036.
- [ISSUE1-UPDATE-2026-12-29-NIGHT.md](../reports/ISSUE1-UPDATE-2026-12-29-NIGHT.md) -
  Auswertung der Kommentare 33-44: Oeffentliche Veroeffentlichung des Root-
  Passworts (Kommentar 41, bestaetigt 42/44; Hashcat-Details), Xanders
  zurueckgehaltene neue 110.x-Arbeit und mehrplys Hardware-Angebot an cemck;
  Casto-/L5- und SWE-Creator-Behauptungen im Abgleich mit den oeffentlichen
  Casto-Seiten (kein EntryNav1-/L5-/SWE-Nachweis). F-083..F-085, S74/S75,
  U12, Q-037..Q-039, N-037..N-039.
- [SWFL-MOD-SSH-LEAD-2026-12-29.md](../reports/SWFL-MOD-SSH-LEAD-2026-12-29.md) -
  Privater Chat-Screenshot (22:53-22:57, erhalten ~23:02 CET): unbekannter
  Kontakt berichtet (mit ausdruecklichem Raetseln), eine dritte Person habe
  per "swfl mod trick" SSH geoeffnet, vermutlich durch SWFL-Dateiaenderung
  und Behandlung "des Hashes"; danach Korrektur "half bricked the files" ->
  "bricked his device". Keine Branch/SWFL-ID/Datei/Log/SSH-Beweis/Recovery.
  Unverifizierter Lead (F-086, S76, Q-040/N-040), Kontext zu F-038/F-085,
  keine Aktion an 26/08; Details ueber den Chat-Vermittler erfragen.
- [EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md](../reports/EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md) -
  Drei Bildschirm-Screenshots eines Gruppenanrufs (~23:21-23:22 CET):
  Bericht ueber EVFS-Patch an `debug_mode_manager-3.9.0` bei `0xAC20` (alte
  Bytes exakt lokal bestaetigt; neuer Stub `mov r0,#0; bx lr`), Neuaufbau
  von UBIFS/UBI/LZMA-SWFL, UDS-Flash (~1.238 s), danach SSH 22/DLT 3490
  offen und `uid=0(root)` laut Bericht; dritter Screenshot zeigt zusaetzlich
  den Reboot-/Persistenz- und Erfolgstext. Projektvorgabe (~23:32 CET):
  Operator nutzte ein "NBT Evo reverse engineering"-GitHub-Projekt, E-Sys
  lehnte ab, danach direkte Verbindung durch seinen DeepSeek und PSdZData.
  Repo/Commit, E-Sys-Fehler, Direktverbindung und PSdZData-Rolle sind
  ungeprueft; Signatur-/SWE-Akzeptanz, Einheit/Branch, Live-Logs und
  Recovery ebenfalls. F-087/F-088, S77/S78, Q-041/N-041; Update
  F-038/F-070/F-086.
- [ISSUE1-UPDATE-2026-12-30-EARLY.md](../reports/ISSUE1-UPDATE-2026-12-30-EARLY.md) -
  Kommentar 45 auf Issue #1 (30.12.2026 00:30 UTC, `jackreddehase-collab`):
  selbst gemeldeter US-spec BMW 320i F30 LCI (02/2016), ohne Navigation,
  6,5-Zoll-Screen, MV-130.008.020; bietet Read-only-Daten, Konfigvergleich
  und Tests an, hat Windows-Laptop, ENET und USB-C-iPhone; fragt nach
  Discord/Kontakt. Keine Logs, Links oder Artefakte. MV-130.008.020 ist
  lokal als Zielversion des offiziellen BMW-Updates UPD07044 bekannt
  (EntryNav-Multimedia-/Telefon-Update, kein OS/Rootfs, kein CarPlay-Stack).
  Moeglicher Read-only-Vergleichspunkt fuer 130.008.x, kein Zugangs- oder
  CarPlay-Fortschritt; kein Reply/Kontakt, keine Schreibtest-Idee fuer das
  Daily-Driver-Auto. F-089, S79/S80, U13, Q-042/N-042.
- [ISSUE1-UPDATE-2026-12-30-AFTERNOON.md](../reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md) -
  Kommentare 46-49 auf Issue #1 (30.12.2026 15:00 CET): SirNumb ESP32-
  USB-Probe (ASIX/D-Link binden nicht in field/hybrid; nur SMSC LAN9512,
  PL2303, CDC-ACM; 0 RX), SirNumb/Eigirdas verweisen auf
  BimmerSLO/entrynav1, GoelBiju bestaetigt EVFS-Patching mit Flash fuer
  130.026.001 und verlinkt GoelBiju/entrynav-research. Beide Repos
  archiviert: BimmerSLO (MIT, caa2486) mit EVFS-Builder/UDS/GUI, nur
  130_026_001 bench-verifiziert; GoelBiju (a098347, keine Lizenz) mit zwei
  Developer-Units, Coding-/SVK-Seiteneffekten, dunklem Display durch
  Residualmodi und offenem Stock-Restore/F101 TYPE_46. Kein CarPlay, kein
  eigener Flash. 18:00-Capture: Kommentar 49 ergaenzt (weitere Firmware-
  Builds ungetestet; PSdZData + Root-Passwort noetig). F-092/F-093,
  S83-S86, U14-U16, Q-044/Q-045, N-045/N-046.
- [QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md](../reports/QUESTIONS-FOR-OTHER-OWNER-2026-12-29.md) -
  Einzelfragen-Datei fuer den anderen EntryNav1-Besitzer/Xander (72 Fragen in
  9 Abschnitten, nach Besitzer/Einheit und Prioritaet getaggt): HFS+-Artefakte
  und v1-v7, 26-Kernel/ZV, 110.x-Messungen/CAFD/Coding, KISU/SWUP,
  usbDLink0/DSI/Speech, cemck/CarPlay/HMI/Apple-Chip, Hardware/UART/Card-Edge
  und Koordination. Die Antwortdatei `ANSWERS-FOR-OTHER-OWNER-2026-12-29.md`
  soll die andere Seite bzw. deren AI mit denselben IDs erstellen. Enthaelt
  die P0-Anfragen nach dem funktionierenden USB-Stick-Exploit-Skript
  (HF-14/HF-15) und, falls von cemck erhalten, dem kompletten Paket (CP-12).
- [OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md](../reports/OTHER-OWNER-ANSWERS-ANALYSIS-2026-12-29.md) -
  Auswertung der Antworten des 08-Feldauto-Betreibers (72 IDs) und explizite
  Lueckenliste fuer den 26-HFS+-Exploit: 08-Identitaet, HFS+-Kette/Trigger,
  v1-v9-Ergebnisse, Delivery-Fehler, Artefakt-Hashes, fehlende 26-Kernel-
  symbole/ZV-Decoder, fehlende Bench/Recovery und fehlender Delivery-Kanal;
  zusaetzlich CarPlay-Luecken (HMI-Plugin, Apple-MFi-Chip, USB/NCM, Bench).
  Rohantworten und Herkunft: `references/other-owner-answers-2026-12-29/`.
- [REMAINING-ASKS-TONY-2026-12-29.md](../reports/REMAINING-ASKS-TONY-2026-12-29.md) -
  Gezielte Folgefragen nur an Tony on Reddit (Eigentuemer des 08-Feldautos)
  und den 08-Operator: Eigentuemer-Freigabe, vollstaendiges Manifest,
  tatsaechliche HFS+-Skripte/Images/Kernel-/ROP-Artefakte, fehlende Hashes,
  Delivery-Empfehlung und 26-Port-Hinweise. Enthaelt bewusst keine
  Xander-, Bench- oder cemck-Fragen.
- [TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md](../reports/TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md) -
  Auswertung von Tonys Folgeantworten (T-01..T-20, Stand 29.12.2026): Korrektur
  installiertes 08-`hfsplus.ko` (`0d74d67f...`) vs. Laborreferenz `f5eab534...`
  (gleicher `.text`, 22 Bytes `.rodata`-Pfadstrings verschieden; 26-AFS passt
  zur Referenz), vollstaendiges 213-Dateien-Manifest (196.059.720 Bytes,
  Genehmigung/Transfer weiter pending), korrigierte 72-ID-Antwortdatei
  `8ca8d376...`, 08-NCD HUTR=0x00, v8/v9-Klarstellung, Non-Reboot-
  Delivery-Entwurf und aktualisierte 26-HFS+-Lueckenliste. Keine Dateien
  uebertragen, kein oeffentlicher Beitrag.
- [00_SERVER-UEBERGABE-2026-12-29.md](../docs/00_SERVER-UEBERGABE-2026-12-29.md) -
  Uebergabe an den Server-Agenten fuer den PSdZData-Abgleich am 26-Fahrzeug:
  alle heutigen Rohantworten, Artefakt-Hashes, Besitzzuordnung, konkrete
  Vergleichsauftraege (26-APPKERN 246D/ZV-Kernel, 26-hfsplus.ko, CAFD
  003.015.041/TRACE, HmiMain3D-SWFL-Zuordnung, 130.008.003-Verfuegbarkeit)
  und aktuelle Blocker. Keine PSdZData-Payloads im Repo, nur Metadaten und
  die bereits extrahierten Baeume.
- [TONY-BUNDLE-STATUS-2026-12-29.md](../reports/TONY-BUNDLE-STATUS-2026-12-29.md) -
  Status zu Tonys gemeldeter Freigabe (Projektleiter, 03:05 CET): Genehmigung
  liegt vor, aber keine Bundle-Dateien, kein korrigiertes 72-ID-Dokument und
  kein Transferlink sind angekommen. Erklaert, warum die originalen
  Python-Builder nicht ausgegeben und Root-Helper/Shell nicht aus Hashes
  nachgebaut werden koennen, dokumentiert die vier v11-Validator-/Evidence-
  Dateien ohne v10/v11-Builder-/Image-Eintrag und verweist auf das getestete
  Intake-/Feldmonitor-Paket `repro/tony_hfsplus/`.
- [DEBUG-MODE-SWITCHING-2026-12-28.md](../reports/DEBUG-MODE-SWITCHING-2026-12-28.md) -
  Debug-Mode-Umschaltung: Switch-Datei, setuid-Manager (FIS 04750, Gruppe
  `udsdiag`, `hbcom` in `udsdiag`), F028/L5-Gate, TRACE/HUTR-Grenze, UART und
  was davon auf dem 26-Fahrzeug aktuell erreichbar ist. Kein Fahrzeugtest.
- [Update Flash-Probleme und Loesungen](../reports/UPDATE-FLASH-PROBLEME-LOESUNGEN-2026-12-30.md) -
  konsolidierte Liste der sechs Flash-Probleme am 26er (F15A, BTLD, korrupte
  SWFL, Spannung, Display/Backlight, Coding-Verlust) mit Symptom, Ursache und
  Loesung; alle geloest, Stand 2026-12-30.
- [ATTACK-PLAN-2026-12-29.md](../reports/ATTACK-PLAN-2026-12-29.md) -
  CarPlay-Zielplan (Root/SSH nur als Enabler) mit vollstaendiger
  Routen-Statusmatrix (funktioniert / im Fahrzeugtest gescheitert / blockiert
  / ungetestet), kleinen Test-Chunks und CarPlay-Liefer-Workstream:
  HFS+-Workqueue-Port, ZV-Kernel-/Symbolgewinnung, KISU-Recovery,
  cemck-USB-Angebot, usbDLink0/DSI/hbcom, F028/L5, lokale LPEs, UART,
  Debug-Mode, HMI-Plugin und gated Installer. Ordnet die GitHub-Kommentare
  17-23 und die Gates fuer Bench und 26 zu.
- [CAFD-TRACE-HUTR-2026-12-28.md](CAFD-TRACE-HUTR-2026-12-28.md) - Goel's CAFD/debug
  claim getestet: HUTR ist die CAFD-Funktion TRACE (Gruppe 3004, Byte 0x0B) mit
  00=nicht_aktiv, 01=ext_tracing, 02=int_tracing. Nur 01 waehlt Hybrid/DLT; Debug/SSH
  kommt weiterhin nur ueber Switch-Datei oder `debug_mode_manager start`.
- Vollstaendige Spiegelung des oeffentlichen Wissens: aktueller Xander-README
  (`../references/xander-sdk33-2026-12-28/`), PR-#3-Dokumente
  (`../references/xander-public-pr-3-2026-12-28/`) und alle Issue-Kommentare
  inklusive unserer Antworten
  (`../references/github-xander-issue-1-2026-12-28.md`,
  `../references/github-xander-issue-2-2026-12-28.md`).
- [Tony requested-files delivery review](../reports/TONY-ENTREGA-USB-08-2026-12-29-REVIEW.md) -
  zip ENTREGA_USB_08_2026-12-29 (base pair, v19 raw/meta/monitor/writer,
  nine sanitized v1-v9 builders, corrected 72-ID answers, 08 vmlinux/config/
  ROP/NCD); all 21 MANIFEST rows verified; v19 and all nine builders
  reproduce documented hashes; 198 of 213 manifest originals still missing.
  Archive: `../references/entrega-usb-08-2026-12-29/`.
- [Tony HFS+ USB v19 package review](../reports/TONY-V19-HFSPLUS-PACKAGE-2026-12-30.md) -
  the 08 side's v19 builder/README/USB image (offline build only, direct
  debug-firewall + nc 65200 design, no field result); archive in
  `../references/tony-hfsplus-v19-2026-12-29/`. Missing base pair and v19
  monitor/writer are listed there.
- [26er CarPlay-Display-/ILM-/OMX-Diagnose 2026-12-30](../reports/CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md) -
  Laufzeitbefunde mit Root-SSH/iPhone: OMX-Decode des Testclips funktioniert,
  sichtbare EGL-/X11-/ILM-Ausgabe bleibt schwarz; ILM-Layer/Surface und
  OMX_GetHandle funktionieren, nativer 010-Daemon scheitert danach mit
  `rc=-4`; `shm`-Backend wird `ready`. Enthaelt Testmatrix, Wrapper-Logs,
  Evidenz unter `../research/car26-carplay-display-2026-12-30/` und
  Assessment-Review [CAR26-EXTERNAL-AI-ASSESSMENT-REVIEW-2026-12-30.md](../reports/CAR26-EXTERNAL-AI-ASSESSMENT-REVIEW-2026-12-30.md).
- [Entwickler-Handoff 130.026.001 (EN)](../reports/CAR26-DEVELOPER-HANDOFF-EN-2026-12-30.md) -
  englischer Handoff (Flash, Finalize, Coding-Restore, CarPlay-Test, QEMU;
  Quellen separat in [CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md](../reports/CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md)).
  Externe Designanalyse (statisch, nicht hardwaregetestet):
  `../references/entrynav-130-carplay-assessment-2026-12-30/`.
- [26er CarPlay 130.026.001 - OMX-Patches, USB/iAP2, Firewall, AirPlay](../reports/CAR26-CARPLAY-130-PATCH-2026-12-30.md) -
  der 130er-Build scheitert am 26er an 176-vs-96-Byte-Portdefinition und
  Input-Buffer-Clamp 8 statt 10; nach zwei Binary-Patches `video:
  backend=1 ready (800x480)`. USB/NCM, Pairing, iAP2/MFi und
  `CarPlayStartSession` funktionieren; die IPv6-Firewall blockiert
  AirPlay auf Port 7000. Mit temporaerer usb0-Regel steht TCP 7000, der
  verschluesselte AirPlay-/HAP-Handshake mit iOS 27.2.1 schliesst aber
  nicht ab. Patch-Skript, Tools und Evidenz unter
  `../research/car26-carplay-130-patch-2026-12-30/`; englische
  Entwickler-Zusammenfassung
  [CAR26-CARPLAY-130-DEVELOPER-SUMMARY-EN-2026-12-30.md](../reports/CAR26-CARPLAY-130-DEVELOPER-SUMMARY-EN-2026-12-30.md).
- [26-Low-Risk-Testplan](../docs/26-LOW-RISK-TESTPLAN-2026-12-28.md) - Stufenplan
  nur fuer den 130.026.001-F31: erst lesen, Backup/Rueckweg, dann einzelne
  Gates, CarPlay erst nach Root/SSH. Die Findings-DB enthaelt die Trennung
  "zwei Autos, zwei Varianten" als F-040 und F-041.
- [ALLES-2026-12-23.md](ALLES-2026-12-23.md) - vollstaendige Wissensbasis:
  eigene ENET-Live-Messung am F31 (22.12.2026), Root-/SSH-Kette, F028/Gate,
  F101-Listen, ENET/HSFZ, USB-Ethernet, Maintenance, UART/Partitionen,
  Apple-Auth/HAL, Updates, offene Punkte, Kommandos, Quellen.
- [MASTER-PROMPT-DEEPSEEK-2026-12-23.txt](MASTER-PROMPT-DEEPSEEK-2026-12-23.txt) -
  grosser englischer Fragen-/Dateikatalog fuer den Kontakt-Agenten.
- `clean/` - anonymisierte Kopien von README, docs, reports, exploit-Runbook und
  scripts-README (Stand 23.12.2026 mittags). Die abends ergaenzten Rohdokumente
  (Runden 14-20, Server-Uebergabe u. a.) sind nicht erneut saniert worden; ihre
  Inhalte stehen in ALLES. Die Sanitize-Mappingdatei liegt nicht im Repo.
- [sanitize_to_clean.py](sanitize_to_clean.py) - erzeugt die bereinigten Kopien.

Die Rohbelege (Referenzen, Kontaktarchive, Bilder, Firmware-Extrakte) liegen
unveraendert unter `references/` und `extract/`.

## Laptop-Sync: was im Repo liegt (inkl. Secrets)

Fuer den Laptop-Abgleich liegt der komplette Projektstand im privaten Repo:

- `references/workspace-airdrop-2026-12-24/` - AELTERE Fassungen von ALLES/Master-Prompt/Laptop-Vorbereitung/Komplettbericht und das alte Projekt-ZIP.
- `reports/archive-2026-12-24/` - Reports F31/E61/PSdZData/Root-SSH.
- `references/psdzdata-2026-12-24/` - Torrent, PSdZData-Skripte und Status.
- `secrets/` - PSdZData-/Torrent-Zugang (qBittorrent/Mullvad) und Stack (Details `secrets/README.md`); Wiederherstellung per `scripts/restore-secrets.sh`.

Das Repo ist privat, Secret Scanning ist nicht aktiv. Die Zugangsdaten nicht in oeffentliche Issues, Logs oder Screenshots kopieren.
