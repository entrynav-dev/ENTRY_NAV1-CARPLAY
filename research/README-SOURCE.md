> **Archive note (2027-01-01):** This is the working README of the active
> `carplay-f31-entrynav` repository as of 2026-12-31, imported into this
> curated archive. Credentials, host paths, session addresses and other
> identifiers are redacted. `secrets/`, `extract/`, `images/`, `dist/` and
> binary captures are not part of this archive. See
> [SANITIZATION.md](SANITIZATION.md) and [EXCLUSIONS.md](EXCLUSIONS.md). The
> current final project summary is [../README.md](../README.md).

# EntryNav 1 CarPlay – Installer und Forschung (F31-Projekt)

> **KORREKTUR 26er EVFS-Bootstrap (2026-12-30):** Der im Paket gelieferte
> SWFL-Rebuild `bd7346cf...` hatte einen korrupten LZMA-Stream und ist gesperrt.
> Gueltig ist der Rebuild `2e575f98...` (UBI `4ca5737b...`, Known-Size-LZMA1).
> F15A wird jetzt automatisch aus dem F101-Header gelesen
> (`20 01 08 8a 04 d2 01 00 00 10 00 00 00`), der Flasher verweigert unter 13,0 V.
> Stock-Recovery `6ed24c...` ist vorbereitet. Details:
> [CAR26-BOOTSTRAP-CORRECTION-2026-12-30.md](reports/CAR26-BOOTSTRAP-CORRECTION-2026-12-30.md).

> **CarPlay-Decoder 26er (Update 2026-12-31):** Der Stock-TVMR-Pfad bleibt
> fuer den CarPlay-Strom (H.264 High Profile 3.1, CABAC/8x8) unbrauchbar und
> liefert Y=0/UV=127. Inzwischen ist der Blocker durch einen
> Software-H.264-Helfer (`h264sb`) und einen OMX-Shim (`libnvomx.so`)
> umgangen: Auf der HU wurden damit 60/60 High-Profile-Frames mit echtem
> Bildinhalt decodiert; der echte 130er-Daemon laedt den Shim und startet
> den Helfer. Der echte iPhone-/HMI-Anzeigelauf steht noch aus. Details:
> [CAR26-CARPLAY-130-SWDECODE-2026-12-31.md](reports/CAR26-CARPLAY-130-SWDECODE-2026-12-31.md);
> Decoder-Grenze:
> [CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md](reports/CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md).

Ein vollstaendiges Handoff fuer weitere Fahrzeuge mit SW 130.026.001
(Preflight-Backup, Flash, Finalize, Coding-Restore, CarPlay-Test und
QEMU-Grenzen) steht in
[CAR26-DEVELOPER-HANDOFF-2026-12-30.md](reports/CAR26-DEVELOPER-HANDOFF-2026-12-30.md).

> **Root-Passwort verifiziert (26.12.2026):** Der DES-Hash `[REDACTED-ROOT-HASH]` hat
> das Klartextpasswort `[REDACTED-ROOT-PASSWORD]` (Benutzer `root`). Der Installer nutzt es
> automatisch, sobald SSH 22 offen ist. Das Passwort oeffnet SSH 22 nicht; der
> HUTR=0-/FLIC-Trigger bleibt fuer geschlossene Ports notwendig. Details:
> [docs/ROOT-CREDENTIAL-2026-12-26.md](docs/ROOT-CREDENTIAL-2026-12-26.md).
> Das Repository muss privat bleiben, solange dieser Klartext enthalten ist.
> **Nachtrag 29.12.2026:** Der Klartext wurde in Issue #1 (Kommentare 41-42)
> oeffentlich gepostet; das aendert nur die Geheimhaltung, nicht den Zugang.
> Details: [ISSUE1-UPDATE-2026-12-29-NIGHT.md](reports/ISSUE1-UPDATE-2026-12-29-NIGHT.md).


> **Verbindliche Leitlinien (25.12.2026):** [AGENTS.md](AGENTS.md). Ziel ist der
> CarPlay-Installer mit Oberflaeche fuer die zwei Adapter (HU-USB-Ethernet
> DUB-E100/AX88772B plus Laptop-Ethernet). Keine Alternativvorschlaege, keine
> Absagen; Wissensbasis gebuendelt in [docs/GESAMTSTAND-2026-12-25.md](docs/GESAMTSTAND-2026-12-25.md)
> und im Installer. Hauptprodukt: `installer/`.

> **Aktuelle Prioritaet (28.12.2026):** Zuerst wird das 130.008.003-Fahrzeug
> komplett fertig gemacht (Zugang, dann CarPlay); der 130.026.001-F31 kommt
> erst danach. Der Installer bleibt das Endprodukt. MMI-Box und
> Headunit-Tausch sind ausgeschlossen.

> **Zwei Autos, zwei Varianten (28.12.2026):** Das 130.008.003-Feldauto (08)
> und der 130.026.001-F31 (26) sind verschiedene Fahrzeuge. Sticks, Images,
> Installer und Adressen werden nicht gekreuzt. Fuer 26 gilt der separate
> [Low-Risk-Testplan](docs/26-LOW-RISK-TESTPLAN-2026-12-28.md): erst lesen,
> dann Backup und Rueckweg, dann einzelne Gates; CarPlay erst nach Root/SSH.

> **Tony v19 Paket (30.12.2026):** Die 08-Seite hat ein v19-USB-Paket
> geliefert (Builder, Original-README, 9,4-MB-USB-Image). Es ist ein
> Offline-Build ohne Feldergebnis: direkte Debug-Firewall per
> `iptables-restore`, Root-`nc`-Listener auf TCP 65200 und 120-s-SysRq-Marker
> nur ohne Client. Fuer 26 nicht verwendbar (feste 08-Adressen, kein
> 26-Kernel/Chain); Basis-Images und Monitor/Writer fehlen noch. Review:
> [TONY-V19-HFSPLUS-PACKAGE-2026-12-30.md](reports/TONY-V19-HFSPLUS-PACKAGE-2026-12-30.md),
> Archiv: [references/tony-hfsplus-v19-2026-12-29/](references/tony-hfsplus-v19-2026-12-29/README.md).

> **Tony Lieferung (30.12.2026):** Das Paket
> `ENTREGA_USB_08_2026-12-29.zip` ist da: Basis-Images, v19-Raw/Metadaten/
> Monitor/Writer, neun sanitisierte v1-v9-Builder, korrigierte 72-ID-Antworten,
> 08-`vmlinux.elf`, Kernel-Config, ROP-Report und rohes NCD. Alle 21
> Manifest-Zeilen stimmen; v19- und v1-v9-Builder reproduzieren ihre
> Raw/USB-Hashes. Es fehlen weiter 198 der 213 Manifest-Originale und die
> v11-Artefakte; v19 bleibt offline. Review:
> [TONY-ENTREGA-USB-08-2026-12-29-REVIEW.md](reports/TONY-ENTREGA-USB-08-2026-12-29-REVIEW.md),
> Archiv: [references/entrega-usb-08-2026-12-29/](references/entrega-usb-08-2026-12-29/README.md).

> **Stand 29.12.2026 (Server-Abgleich):** Die vollstaendigen 08-Antworten
> (erste 72 IDs plus Follow-up T-01..T-20 mit 213-Dateien-Manifest), die
> Auswertungen und die PSdZData-Vergleichsauftraege fuer den 26-F31 liegen im
> privaten Repo: [Server-Uebergabe](docs/00_SERVER-UEBERGABE-2026-12-29.md),
> [Tony-Analyse](reports/TONY-FOLLOWUP-ANSWERS-ANALYSIS-2026-12-29.md),
> [Rohantworten](references/other-owner-answers-2026-12-29/README.md),
> [neue Issue-Kommentare 24-26](reports/ISSUE1-COMMENTS-24-26-2026-12-29.md).
> Tonys Freigabe ist gemeldet, aber das 213-Dateien-Bundle ist noch nicht
> angekommen; Intake-Pruefung und Feldmonitor liegen in
> [repro/tony_hfsplus](repro/tony_hfsplus/README.md), Status in
> [TONY-BUNDLE-STATUS-2026-12-29.md](reports/TONY-BUNDLE-STATUS-2026-12-29.md).
> **Abend-Update 29.12.2026:** Issue #1 hat jetzt 29 Kommentare; neu sind die
> DUB-E100-Revisionsfrage, ein 010.x-F30-Geraet mit HU_NBT-Meldung und
> Xanders README-Update (FIS-Detektor, Hybrid-/Speech-Kandidat, zweiter
> KISU-Extraktionspfad, Android-Auto-Coding ausgeschlossen). Details:
> [ISSUE1-UPDATE-2026-12-29-EVENING.md](reports/ISSUE1-UPDATE-2026-12-29-EVENING.md).
> **Nachtrag 29.12.2026:** Issue #1 hat 32 Kommentare; Mathis Verleyes
> MINI-F55-CarPlay-Labor (CarKit/iAP2 bis `AA00`, MFi-Auth und HU-Runtime
> offen) ist archiviert und fuer CP1/CP2a/CP4 eingeordnet:
> [MATHIS-MINI-CARPLAY-LAB-2026-12-29.md](reports/MATHIS-MINI-CARPLAY-LAB-2026-12-29.md).
> **Nachtrag 29.12.2026 (22:57 CET):** Issue #1 hat 44 Kommentare; das
> Root-Passwort ist oeffentlich gepostet, Xander haelt neue 110.x-Findings
> zurueck, Casto-/L5-/SWE-Behauptungen sind unverified. Analyse:
> [ISSUE1-UPDATE-2026-12-29-NIGHT.md](reports/ISSUE1-UPDATE-2026-12-29-NIGHT.md).
> **Privater SWFL-Mod-Lead (29.12.2026 ~23:02 CET):** Ein unbenannter
> Chatkontakt behauptet (mit ausdruecklichem Raetseln), eine dritte Person
> habe per "swfl mod trick" SSH geoeffnet, vermutlich ueber SWFL-Dateien
> und "den Hash", und habe danach das Geraet gebrickt. Kein Branch/SWFL-ID/
> Log/Beweis/Recovery; unverifiziert, keine Aktion an 26/08:
> [SWFL-MOD-SSH-LEAD-2026-12-29.md](reports/SWFL-MOD-SSH-LEAD-2026-12-29.md).
> **EVFS-Patch-/UDS-Flash-Bericht (29.12.2026 ~23:21 CET):** Ein
> bildschirmgeteilter Bericht behauptet einen EVFS-Patch an
> `debug_mode_manager-3.9.0` bei `0xAC20` (`mov r0,#0; bx lr`), Neuaufbau
> von UBIFS/UBI/LZMA-SWFL, UDS-Flash und danach SSH 22 + `uid=0(root)`.
> Patch-Bytes und Debug-Semantik sind an unserem 26-Binary lokal bestaetigt;
> Flash/SWE-Akzeptanz und Live-SSH waren am 29.12. ungeprueft. Der
> 30.12.-Evidence-Report belegt sie an einem anderen 130.026.001-Referenz-
> fahrzeug, nicht am 26er. Kein Flash an 26/08:
> [EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md](reports/EVFS-DEBUG-PATCH-SSH-CLAIM-2026-12-29.md).
> **Nachtrag 23:22/23:32 CET:** Ein dritter Screenshot zeigt den
> Reboot-/Persistenz- und Erfolgstext. Laut Projektvorgabe nutzte der
> Operator ein "NBT Evo reverse engineering"-GitHub-Projekt, E-Sys lehnte
> ab, danach verband sein DeepSeek das Geraet direkt und er nutzte PSdZData.
> Repo/Commit, E-Sys-Fehler, Direktverbindung und PSdZData-Rolle sind
> ungeprueft; die schnelle Repo-Suche fand keinen exakten Treffer. Weiterhin
> kein Flash an 26/08; Details im obigen Bericht und in
> [USER-CONTEXT.md](references/evfs-debug-patch-ssh-claim-2026-12-29/USER-CONTEXT.md).
> **Issue-#1-Kommentar 45 (30.12.2026, 03:00 CET):** Neuer Freiwilliger
> (`jackreddehase-collab`, 00:30 UTC) mit selbst gemeldetem US-spec BMW 320i
> F30 LCI (02/2016), ohne Navigation, 6,5 Zoll, `MV-130.008.020`; bietet
> Hardwareinfos, Konfigvergleich und Tests an (Windows, ENET, USB-C-iPhone),
> fragt nach Kontakt. Keine Logs/Artefakte/Links. `MV-130.008.020` ist lokal
> als Zielversion des offiziellen UPD07044 bekannt (EntryNav-Multimedia/
> Telefon-Update, kein OS/Rootfs, kein CarPlay). Moeglicher Read-only-
> Datenpunkt; dieser Kommentar bringt keinen Zugangs-/CarPlay-Fortschritt.
> Kein Reply/Kontakt, keine Schreibtest-Idee fuer das Daily-Driver-Auto:
> [ISSUE1-UPDATE-2026-12-30-EARLY.md](reports/ISSUE1-UPDATE-2026-12-30-EARLY.md).

## Nachtrag 2026-12-30: 26er gebootstrappt, Display wieder an, CarPlay nicht installiert

Der 2026-12-29-Bericht ist jetzt durch einen sanitisierten Evidence-Report
belegt: An einem **anderen** 130.026.001-Referenzfahrzeug wurde die EVFS
`swfl_00002465` gepatcht und per rohem HSFZ/UDS geflasht (E-Sys lieferte nur
die Trace-Sequenz). Die stabile Endloesung dort ist der Debug-Switch
`/var/opt/firewall/switch = 04 86` plus das urspruengliche
`debug_mode_manager-3.9.0`; danach SSH auf `eth0`, FIS gueltig. Der
8-Byte-Patch (`check_debug_mode` bei `0xAC20`, Fileoffset `0x2C20`,
`mov r0,#0; bx lr`) ist nur der Bootstrap. Der 30-MB-SWFL ist die
Transportgroesse des ganzen LZMA-UBI-Images, nicht die Groesse der
Aenderung. Details und Hashes:
[REPORT.md](references/entrynav-ssh-evidence-2026-12-30/REPORT.md),
[Dossier](docs/26-CAR-DOSSIER-2026-12-30.md) / [PDF](docs/26-CAR-DOSSIER-2026-12-30.pdf),
[Plan](docs/ENET-SSH-CARPLAY-PLAN-2026-12-29.md),
[Runbook](docs/26-FIRST-RUN-2026-12-30.md).

**Stand 30.12.2026 (26er EVFS-Bootstrap abgeschlossen, Display und volles Menue wieder da):**
Der 26er wurde ueber den EVFS-Bootstrap geflasht (F15A `6E F1 5A`, 7.403
Bloecke, CheckMemory `71 01 02 02 01`) und finalisiert: Switch `04 86`,
Stock-`debug_mode_manager-3.9.0`, Root-SSH auf `eth0`, Status `debug`.
Der anfaengliche Display-/Backlight-Ausfall kam von residualem
Flash-/Kommunikationszustand (`28 01 01`/Flash-Modus); `cleanup-modes`
hat das Display sofort zurueckgebracht. Der Flasher erledigt das jetzt
automatisch. **CarPlay ist nicht installiert** (kein Dienst, keine Dateien
unter `/var/local/data/EntryCarPlay`). Nach dem Flash mussten ausserdem
NCD/CPS und die `/coding`-Dateien aus dem Backup vom 28.12. wiederhergestellt
werden; seitdem ist das volle Menue (Telefon, Navigation, Kontakte,
ConnectedDrive) zurueck ([Coding-Restore](reports/CAR26-CODING-RESTORE-2026-12-30.md)). ACP-Crash des Payloads wurde auf
NEON zurueckgefuehrt und mit einem NEON-freien Rebuild behoben. Der
Testclip wurde am Nachmittag bei eingeschaltetem Display erneut geprueft:
OMX/GStreamer dekodiert den Clip (304/608 Bilder, PLAYING/EOS), aber er wird
**nicht sichtbar**; mit gestoppter HMI bleibt das Display schwarz (Backlight
an), X-Root schwarz. Ursache ist die sichtbare EGL-/X11-/ILM-Anbindung, nicht
der Decoder. Details:
[CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md](reports/CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md),
[Evidenzkorrektur](reports/CAR26-TESTCLIP-EVIDENCE-CORRECTION-2026-12-30.md).
Alle Flash-Probleme und -Loesungen am 26er in einer Datei:
[UPDATE-FLASH-PROBLEME-LOESUNGEN-2026-12-30.md](reports/UPDATE-FLASH-PROBLEME-LOESUNGEN-2026-12-30.md).
Fuer weitere Fahrzeuge mit 130.026.001: englischer Handoff
[CAR26-DEVELOPER-HANDOFF-EN-2026-12-30.md](reports/CAR26-DEVELOPER-HANDOFF-EN-2026-12-30.md)
und Quellenliste
[CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md](reports/CAR26-DEVELOPER-HANDOFF-SOURCES-2026-12-30.md).
Externe Designanalyse und Einordnung:
[ENTRYNAV-130.026.001-CarPlay-Assessment-EN.md](references/entrynav-130-carplay-assessment-2026-12-30/ENTRYNAV-130.026.001-CarPlay-Assessment-EN.md),
[Review](reports/CAR26-EXTERNAL-AI-ASSESSMENT-REVIEW-2026-12-30.md).

## Nachtrag 2026-12-30 (Abend): 130.026.001-Build gepatcht, USB/iAP2/Firewall/AirPlay

Der vom Entwickler gelieferte 130.026.001-Build
(`entrynav-carplay-130_026_001-armv7.tar`, SHA-256
`6e2b507ff016e65a65396fb34aefb515c8194bc75880e1d2d865545902e4ba4b`)
scheiterte am 26er zunaechst weiter mit `video: backend unavailable
(rc=-4)`. Zwei OMX-ABI-Inkompatibilitaeten wurden gefunden und in einer
Kopie des Daemons gepatcht:

- `OMX_PARAM_PORTDEFINITIONTYPE`: Der Daemon nutzt 176 Byte, der
  26er-`libnvomx` (gst-openmax 0.10.1 nvidia-version 0.0004) erwartet
  96 Byte. `GetParameter` mit `nSize=176` liefert `0x80001005`
  (`OMX_ErrorBadParameter`). Sechs `mov r3, #176` -> `#96`.
- Input-Port: `nBufferCountMin=10`, der Daemon begrenzte den
  `nBufferCountActual` auf 8 und allokierte nur 8 Buffer; der Port
  blieb `populated=0`, der Idle-Uebergang lief in den Timeout.
  `cmp/movge r10, #8` -> `#10` an `0x1fe90`/`0x1fe94`.

Der gepatchte Daemon (SHA-256
`0d96b2c800e4f4d5519126868325e3cda2e192f8b9f1d6004c2795bc5dce2695`)
meldet `video: backend=1 ready (800x480)` und bleibt in TCP-/USB-Tests
stabil. USB/NCM, Pairing, iAP2/MFi und `CarPlayStartSession`
funktionieren. Die IPv6-Firewall der HU blockiert jedoch die eingehende
AirPlay-Verbindung auf Port 7000; mit temporärer
`ip6tables -I INPUT 1 -i usb0 -j ACCEPT`-Regel steht die TCP-Verbindung.
Der anschliessende verschluesselte AirPlay-/HAP-Handshake mit dem
iPhone 15 Pro (iOS 27.2.1) schliesst nicht ab (86/170-Byte-Payloads
alle ~2 s). Das iPhone bleibt auf dem Home-Bildschirm, das Display zeigt
weiter iDrive. Auch ein geloeschter CarPlay-Eintrag auf dem iPhone und
ein frischer Pairing-Store brachten dasselbe Ergebnis.

Das Installationsziel `/aufs/kisu` ist auf dem 26er read-only; der
Preflight meldet FAIL. Es wurde nichts installiert oder geflasht. Die
`dlsym`-Tracer-Laeufe korrelierten mit HU-Reboots (Nutzer bestaetigte:
keine Zuendungsumschaltung); keine Tracer-Tests mehr am Fahrzeug.

Details, Root Causes, Patch-Skript, Tools und Evidenz:
[CAR26-CARPLAY-130-PATCH-2026-12-30.md](reports/CAR26-CARPLAY-130-PATCH-2026-12-30.md),
[englische Entwickler-Zusammenfassung](reports/CAR26-CARPLAY-130-DEVELOPER-SUMMARY-EN-2026-12-30.md),
[Forschungsordner](research/car26-carplay-130-patch-2026-12-30).

## Nachtrag 2026-12-30 (Nacht): H.264-Blocker auf dem 26er

Der 130.026.001-Daemon in der Fassung v2 ist mit sechs
`OMX_PARAM_PORTDEFINITIONTYPE`-Korrekturen (176 -> 96 Byte) und dem
Input-Buffer-Clamp (8 -> 10) startfaehig. Der v3-Patch vergroessert den
ersten Output-Buffer per `OMX_AllocateBuffer` auf 4 MB; das behebt den
Bufferfehler, aber nicht das schwarze Bild.

HAP/AirPlay, RTSP `/info`/`SETUP`/`RECORD`, Displaystream (Typ 110),
Screen-Data-TCP und der 130er-HMI-Plugin funktionieren. Der iPhone-Strom
ist High Profile 3.1: direkt aus dem 6.085-Byte-Keyframe geparst
(`profile_idc=100`, `level_idc=31`, CABAC=1, 8x8=1). Apple verlangt fuer
CarPlay High Profile 3.1 und Full Range (WWDC 2016, Session 722,
Folie 53). Der 26er-TVMR-Pfad decodiert nachweislich Baseline und
Main/CAVLC mit echten Bildern; Main/CABAC, High/CAVLC+8x8 und High
bleiben schwarz (Y=0, UV=127). Derselbe iPhone-Keyframe ergibt mit
ffmpeg ein echtes 800x480-CarPlay-Bild. Der schwarze Schirm ist daher
die Decoder-Grenze, kein iPhone-, Display-, Layer- oder Buffer-Problem.

Evidenz, Messmatrix und naechster technischer Weg:
[CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md](reports/CAR26-CARPLAY-130-H264-BLOCKER-2026-12-30.md),
[Forschungsordner](research/car26-carplay-130-h264-profile-2026-12-30),
[v3-Patch-Skript](research/car26-carplay-130-patch-2026-12-30/patch_130_daemon_alloc4m.py).
Das Fahrzeug wurde aufgeraeumt: HMI/ceconn aktiv, Daemon aus,
HMI-Plugin deaktiviert, keine `usb0`-Firewallregeln, 8 Stock-ILM-Layer.
Kein Flash, keine Installation.

> **Issue-#1-Kommentare 46-49 (30.12.2026, 15:00 CET):** SirNumb meldet
> eine ESP32-USB-Probe: ASIX/D-Link binden in field/hybrid nicht, nur SMSC
> LAN9512, PL2303 und CDC-ACM (alle 0 RX). SirNumb und Eigirdas verweisen
> auf das neue `BimmerSLO/entrynav1`-Repo; GoelBiju bestaetigt
> EVFS-Patching mit Flash fuer 130.026.001 und verlinkt
> `GoelBiju/entrynav-research`. Beide Repos sind archiviert: BimmerSLO (MIT)
> liefert EVFS-Builder/UDS/GUI, 130_026_001 bench-verifiziert; GoelBiju
> berichtet zwei Developer-Units, Coding-/SVK-Ueberschreiben, dunkles
> Display durch Residualmodi und offenen Stock-Restore/F101 TYPE_46. Kein
> CarPlay, kein Flash durch dieses Watch; der Referenzlauf ist vom
> Nutzer-26er zu trennen (laut EVFS-Report bleibt der Nutzer-26er
> unflasht). GoelBiju ergaenzte Kommentar 49 um 14:24 UTC: weitere
> Firmware-Versionen sind ungetestet; PSdZData und das Root-Passwort werden
> derzeit benoetigt. Kein oeffentlicher Reply/Kontakt. Details:
> [ISSUE1-UPDATE-2026-12-30-AFTERNOON.md](reports/ISSUE1-UPDATE-2026-12-30-AFTERNOON.md).

## Nachtrag 2026-12-31: Software-H.264-Decoder und OMX-Shim auf dem 26er

Der H.264-Blocker des 26er ist auf der vorhandenen Hardware umgangen, aber
noch nicht im echten iPhone-/HMI-Lauf bestaetigt:

- `h264sb` (statisch, ARMv7 soft-float/musl, FFmpeg 7.1.1, 2 Threads)
  decodiert High Profile 3.1 mit CABAC/8x8 und liefert I420-Frames
  (800x480 = 576.000 Byte). Auf der HU: 60/60 Frames im Standalone-Test
  mit Shim, echter Bildinhalt in Frame 0/30, Frame-Hashes identisch zum
  QEMU-Lauf.
- `libnvomx.so` ist ein Ersatz fuer `OMX.Nvidia.h264.decode`. Der
  unveraenderte 130er-Daemon v3 laedt ihn per `LD_LIBRARY_PATH` statt der
  Stock-Bibliothek, allokiert 10 Input- und 10 Output-Buffer, startet
  `h264sb` und meldet `video: backend=1 ready (800x480)`.
- Decoder-Benchmark (800x480 High Profile, 60 Frames): 42,4 fps
  (1 Thread) bzw. 61,2 fps (2 Threads) fuer einen UI-nahen Clip; 25,7
  bzw. 41,0 fps fuer `testsrc2`. Die fruehere Annahme, Softwaredecode
  sei auf dem Tegra 2 nicht wirtschaftlich, ist damit widerlegt.
- Der echte iPhone-Strom mit 130.026.001-Daemon, 130er-HMI-Plugin und
  sichtbarer Wiedergabe auf dem Display steht noch aus (iPhone war zuletzt
  nicht angeschlossen). Der Daemon-/Shim-Vorabtest ohne iPhone und ohne
  HMI-Neustart war erfolgreich.
- Die Dateien lagen im Test nur unter `/tmp/carplay130-sw`; keine
  dauerhafte Installation, kein Flash, keine Aenderung an `/aufs`.
  `/aufs/kisu` ist auf dem 26er `ro`; fuer den spaeteren Installer ist ein
  persistenter Pfad auf `/` (UBIFS, `rw`) oder eine Kombination mit
  `/var` (`rw,noexec`) plus `/tmp`-Kopie zu pruefen.

Details, Messmatrix, OMX-ABI, Evidenz und offene Punkte:
[CAR26-CARPLAY-130-SWDECODE-2026-12-31.md](reports/CAR26-CARPLAY-130-SWDECODE-2026-12-31.md),
[Forschungsordner](research/car26-carplay-130-swdecode-2026-12-31),
[Bench-Evidenz](evidence/automotive-job-2026-12-30_f31-car26-bootstrap/2026-12-31-softdecode-bench),
[Automation](evidence/automotive-job-2026-12-30_f31-car26-bootstrap/test_130_carplay_real.py).

## Version 0.10.0

Version 0.10.0 (27.12.2026) adds a Start page with a two-click automatic
path: **Start** triggers direct coding over OBD2/ENET (UDS, no E-SYS), sets
hybrid mode (HUTR 01) with a fresh signature, restarts the display and
prepares the armrest network; **Install CarPlay** starts the installation.
The Start page also selects one-port or two-port laptop operation before Start.
The release is shipped as two labeled EXEs: **with E-SYS** (automatic path
plus optional manual E-SYS fallback) and **without E-SYS** (automatic-only;
the E-SYS mode and fallback are hidden and rejected). Direct coding verifies
its write with readback tests
and restores the original coding from the backup if the write or verification
fails; if that restore cannot be confirmed, automatic retry is locked and the
log and backup must be reviewed. The safety lock is stored in the installer
data folder, survives a restart, and blocks both automatic coding and the
Install CarPlay action. The install runs a first service test, an
automatic second service test if the first fails, and an automatic safety
rollback if both fail. The source ZIP does not contain the direct coding
keys; both labeled release EXEs do. The repository must remain private.
Automatic coding is unavailable in source builds.
The experimental USB stick/FLIC fallback is a separate, explicitly selected
path; a prepared FLIC file does not override automatic mode.
In two-port mode automatic preparation tests the active non-OBD Ethernet
interfaces until the head unit answers; in one-port mode it adds the OBD2/ENET
link-local address itself before discovery if needed.

**Verification status (field run 27.12.2026):** the build environment has no
physical head unit attached. The first real-car run of 0.10.0 on a friend's
F31 was **outside scope**: F101 reports software 130.008.003 (BTLD 00001ABA
v130.8.1, FLSL 0000246E v130.8.3, HWEL 000019F8 v4.2.1, CAFD 00000DED
v3.15.28), not the supported 130.026.001 or 130.016.001. The installer's
automatic vehicle check validated only BTLD 00001ABA and CAFD 00000DED and
wrote HUTR 01 anyway. CarPlay was not installed; there is no install backup,
no service test, no rollback and no restore lock. The vehicle remains on
HUTR 01. Network preparation failed (no ARP host on 192.0.2.2), but that
finding is overlaid by the unsupported profile and is not a valid test of the
supported path. The installer process ended before the authorized restart
check. Review and next steps:
[reports/FELDTEST-0.10.0-2026-12-27.md](reports/FELDTEST-0.10.0-2026-12-27.md).
This is not a valid 0.10.0 acceptance pass; a supported-profile run, the
coding recovery and all install/CarPlay gates remain open.

- Release notes: [docs/INSTALLER-0.10.0-RELEASE-NOTES-EN.md](docs/INSTALLER-0.10.0-RELEASE-NOTES-EN.md)
- Real head-unit acceptance test plan: [docs/REAL-HEADUNIT-TEST-0.10.0-EN.md](docs/REAL-HEADUNIT-TEST-0.10.0-EN.md)
- Field-test review (unsupported 130.008.003 profile; continuation prompts are obsolete for this car): [reports/FELDTEST-0.10.0-2026-12-27.md](reports/FELDTEST-0.10.0-2026-12-27.md)
- Rootfs topology, persistence and DirtyCow assessment: [reports/ROOTFS-PERSISTENCE-DIRTYCOW-2026-12-27.md](reports/ROOTFS-PERSISTENCE-DIRTYCOW-2026-12-27.md)
- Installer README (English): [installer/README.md](installer/README.md)
- Labeled release EXEs in the private repo: [with E-SYS](dist/EntryNav1-CarPlay-Installer-0.10.0-with-ESYS.exe) and [without E-SYS](dist/EntryNav1-CarPlay-Installer-0.10.0-without-ESYS.exe). Mirrored in `/workspace/AirDrop/`; hashes in `/workspace/AirDrop/EntryNav1-CarPlay-Installer-0.10.0-NOTES.md`.
- Tester package in the private repo: [F31-EntryNav1-CarPlay-0.10.0-Tester-Package.zip](dist/F31-EntryNav1-CarPlay-0.10.0-Tester-Package.zip) (SHA-256 `6b2bb1389232d8c390a5dcb2e3d1a325a461776031171adb761d5bc12086add4`). Contains the runbook, both EXEs, findings template, acceptance plan and notes.

The German section for 0.9.1 and the history below are unchanged.

## Nachtrag 2026-12-28: EntryNav v7 root/SSH probe and CarPlay verdict

Two Spanish field reports from the external root/SSH work (workqueue probes
v1-v7 and the CarPlay decision) were reviewed. The v7 probe did not trigger;
no root/SSH was obtained. The white screen is an HBMost service failure
(HBMost.service chain, harmanmost terminated by SIGABRT in timerServer, root
cause unknown, no dmesg or core), not the SysRq marker; after the white screen
the HU was manually restarted by holding the button for 30 seconds and ended
at `.150.189`. The field answer reports a Windows Ethernet profile switch to
Public that silently ignored inbound rules for ports 81/8888; it was corrected
to Private at 18:59:35. The project lead reports that everything is now
unplugged. The reports confirm the HFS+ CVE-2012-2319 -> ROP ->
workqueue helper path on hardware in v3 (and, per the update note, v5),
explain the v1-v3 listener failure by the missing `/dev/null` in the helper's
mount namespace, and leave v4's blocker at the field firewall. For the
record, the project lead reports about 20 stick iterations with frequent
restarts and no usable shell; reboot timing varied (about 8 s, about 45 s or
no restart) and a restart alone is not success. For the
130.008.003 unit the CarPlay verdict is: no OEM CarPlay stack; `HBCarPia` is
PIA over MOST; an MMI box and a head-unit swap are absolutely excluded from
consideration, and only the native EntryNav1 research port remains in scope.
The project's installer goal on the supported 130.026.001 F31 is unchanged,
and the v7 root work is the relevant lead for the installer. Analysis,
evidence grades, conflicts and next steps:
[reports/ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md](reports/ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md).
Source archive (verbatim Spanish reports, hashes, field clarifications):
[references/entrynav-v7-2026-12-27/](references/entrynav-v7-2026-12-27/).

**Nachtrag 2026-12-28, Feldantworten:** 16 Text-Updates und das White-Screen-Foto
sind jetzt im Archiv `references/entrynav-v7-2026-12-28-field-answers/`.
Neu sind unter anderem: v5-Details (Helper lief, 60-Sekunden-Timeout, SysRq b,
USB-Stick steckte noch, Reboot-Schleife); Feld-Firewall (Port 3806 auf `eth0`
erlaubt, OUTPUT DROP ausser 80, 81 und 3804 UDP, Port 22 nur Debug); der
Widerspruch zu v1 (Text.txt nennt 16:43:09 echten SysRq und Root-Beweis, der
INFORME haelt v1 fuer nicht belastbar); HBMost-SIGABRT in `harmanmost`; und
die HBS/HBSHARE- sowie sshd-Hinweise. Analyse:
[reports/ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md](reports/ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md).

**Findings-Datenbasis:** Alle gesammelten Befunde, Quellen, Geraete, offenen
Fragen und naechsten Schritte stehen jetzt strukturiert im Repo:
[knowledge/FINDINGS-DB-2026-12-28.md](knowledge/FINDINGS-DB-2026-12-28.md) und
[knowledge/FINDINGS-DB-2026-12-28.json](knowledge/FINDINGS-DB-2026-12-28.json).
Der GitHub-Issue-Snapshot von Xander #1 liegt unter
[references/github-xander-issue-1-2026-12-28.md](references/github-xander-issue-1-2026-12-28.md);
Issue #2 (Tesla-VCM-Pinout-Lead und HasAppleAuth) liegt unter
[references/github-xander-issue-2-2026-12-28.md](references/github-xander-issue-2-2026-12-28.md).
Der vollstaendige Abgleich des oeffentlichen Xander-Repos und aller 15
Issue-#1-Kommentare gegen unsere 130.026.001-, 130.016.001- und
130.008.003-Befunde steht in
[reports/XANDER-GITHUB-ABGLEICH-2026-12-28.md](reports/XANDER-GITHUB-ABGLEICH-2026-12-28.md).
Der neue CAFD-Test zu Goels Debug-Flag-Behauptung (HUTR = CAFD-Funktion TRACE,
Gruppe 3004/0x0B; 01=ext_tracing/Hybrid, 02=int_tracing, kein Debug/SSH-Flag)
steht in [knowledge/CAFD-TRACE-HUTR-2026-12-28.md](knowledge/CAFD-TRACE-HUTR-2026-12-28.md).
Eine oeffentliche, secrets-freie Fassung wurde als PR #3 im Xander-Repo
angeboten; Issue #1 und #2 haben je eine kurze Antwort mit den Korrekturen
(F-047). PR: https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering/pull/3
**Live 26-car test and Tool32 setup (2026-12-28):** Der erste echte Test am
26-Auto mit nur OBD2/ENET (ohne USB-Ethernet-Adapter) ist dokumentiert in
[reports/CAR26-ENET-DLT-2026-12-28.md](reports/CAR26-ENET-DLT-2026-12-28.md):
TRACE/HUTR 00 -> 01 mit Backup/Readback, danach TCP 3490 auf HU-`eth0`
(`203.0.113.10`) offen. Zwei kontrollierte DLT-Boot-Race-Versuche scheiterten
am libc-Leak vor jedem Overflow (kein Root/SSH; Auto erholt). Ein passiver
DLT-Boot-Mitschnitt zeigt, dass die HMI 44 ms nach dem LayerManager-Marker
verbindet und 54 ms danach die erste Surface committet, waehrend die
Warmup-Bestaetigung 3-5 s braucht. Ein Warmup-only-Test mit einer einzelnen
Injektion (kein Leak/Overflow) kam zu spaet fuer einen echten Pre-Marker-Test
und zeigte selbst dann **1,356 s** ACK-Latenz. Hybrid-Modus bietet sonst nur
DLT 3490; 3804/3806 und 13 DSI-Ports RST, SSH zu. Hybrid-Oberflaeche,
DLT-Callbacks und Boot-Timing:
[reports/CAR26-HYBRID-SURFACE-2026-12-28.md](reports/CAR26-HYBRID-SURFACE-2026-12-28.md).
Logs, Backup und Snapshots: [references/car26-2026-12-28-evidence/](references/car26-2026-12-28-evidence/);
Skripte: [scripts/car26-2026-12-28/](scripts/car26-2026-12-28/).
Tool32 4.0.3 laeuft aus [tools/bmw-tool32/](tools/bmw-tool32/) in der
Parallels-Windows-11-VM; Details und CUA-Zugang:
[reports/TOOL32-WINDOWS-VM-2026-12-28.md](reports/TOOL32-WINDOWS-VM-2026-12-28.md).


## Nachtrag 2026-12-27: Externe EntryNav-Simulator-Evidenz

Ein externer, selbst berichteter Session-Log (F18 HU_ENTRYNAV, Firmware
010_006_019) zeigt den originalen EntryNav-HMI-Stack in QEMU mit
GLES/EGL-Capture, vMOST-IMC-Mock, ZBE-Eingabe, CarPlay-Overlay und
Fokus-Rueckgabe: drei Runs, 11.236 CarPlay-Frames, 0 Praesentationsfehler,
keine Key-Leaks. Laut Nutzer laeuft alles auf einem Windows-Laptop mit
emuliertem Linux: Das iPhone steckt direkt per USB am Laptop (kein Dongle),
der CarPlay-Receiver laeuft dort mit Zertifikats-Authentifizierung; der
QEMU-Gast liefert nur das HMI. Die echte HU hat ihren eigenen Apple-Auth-Chip
(I2C 0x10, /dev/i2c-0; am Fahrzeug nicht gemessen); Headunit-USB, Audio,
Mikrofon, Telefonie, echter OMX-/Display-Pfad, Zugang und unsere Firmware
130.026.001 sind nicht belegt.
Fuer uns ist das ein Referenzaufbau fuer einen Virtual-HMI-Teststand
(HMI/Fokus/Input/Overlay), kein CarPlay-Nachweis. Befund, Grenzen und
Arbeitsplan:
[ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md](docs/ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md).
Der zugehoerige CarPlay-Empfaenger-Quellcode `entrynav-ccap` wurde
nachgeliefert und geprueft. Der Bericht trennt den Laptop-Empfaenger mit
Software-Zertifikat von der echten HU mit Apple-Chip; der Testweg nutzt den
Chip nicht. Der einzige klar neue HU-Baustein ist ein EntryNav1-HMI-Plugin,
das fuer 010_006_019 gebaut ist und auf 130_026.001 ABI-Fehler hat:
[ENTRYNAV-CCAP-REVIEW-2026-12-27.md](reports/ENTRYNAV-CCAP-REVIEW-2026-12-27.md).

## CarPlay-Installer (27.12.2026, Version 0.9.1)

**Version 0.9.1 (27.12.2026):** Die gewaehlte Option C ist mit klarer Fuehrung
im Installer umgesetzt. Der HUTR-Schritt fuehrt durch drei Kontrollpunkte:
Read Coding Data in E-SYS, HUTR 00 -> 01 in der lokalen NCD setzen, dann in
E-SYS Edit NCD/Edit FDL -> Save (Bootloader `00001ABA`, falls gefragt) ->
Re-Scan -> Code NCD -> erneuter Re-Scan und ausdrueckliche Bestaetigung
"I saved and coded it in E-SYS". Der Schritt springt nicht mehr automatisch
weiter, nur weil die lokale Datei HUTR 01 zeigt. Der Installer startet das
Radio erst im Schritt "Install CarPlay" neu; ein frueher manueller Neustart
entfaellt. Im HUTR-Schritt stehen:

- **Open the step-by-step guide**: neue Hilfe
  [docs/ESYS-HUTR-GUIDE-EN.md](docs/ESYS-HUTR-GUIDE-EN.md) mit E-SYS-Ziel
  F020, Menuewegen, Save/Code NCD, Bootloader, Troubleshooting und
  Werkstattauftrag.
- **E-SYS manual (PDF)**: Link auf das oeffentliche E-SYS-Handbuch V22.06.
- **Copy workshop request**: kopiert den fertigen Werkstattauftrag
  (HUTR-Byte, CAFD, Bootloader, Adapter-IDs, DLT-3490-Pruefung).
- **Ein-/Zwei-Port-Fuehrung:** Der Umschalter "Only one Ethernet port?" ist
  jetzt in OBD2-, HUTR-, Netzwerk- und Details-Ansicht. Im Ein-Port-Modus
  wird das OBD2-Kabel abgezogen und derselbe Port fuer den Adapter genutzt
  (manueller Neustart auf Aufforderung). Im Zwei-Port-Modus bleibt das
  OBD2/ENET-Kabel verbunden (169.254.x.x), der Adapter nutzt den zweiten Port
  (OBD2-Reset moeglich). Der Schritt "Unplug the OBD2 cable" erscheint nur im
  Ein-Port-Modus.

Release Notes:
[docs/INSTALLER-0.9.1-RELEASE-NOTES-EN.md](docs/INSTALLER-0.9.1-RELEASE-NOTES-EN.md).

**Version 0.9.0** liefert die neue gefuehrte Oberflaeche (eine einzelne
HTML-Datei mit 3D-F31-Szene, Schrittfolge, Details, Hilfe und Log) und
verdrahtet den HUTR-/E-Sys-Baustein vollstaendig:

- **Neue UI:** Schritte kommen aus echten Backend-Signalen (`state.obd`,
  `state.hutr`, `state.flic`, `state.network`, `state.hu`, `state.access`,
  `state.install`, `state.test`, `state.steps`). Wo es keinen Sensor gibt
  (Ladegeraet, OBD abziehen, Armlehne, USB-Stick, iDrive-Menue), bestaetigt
  der Nutzer ausdruecklich; die UI behauptet dort keine Automatik. Die alten
  `placeholder`-Felder und die "Placeholder"-Anzeige sind entfernt.
- **HUTR:** `hutr_scan`, `hutr_prepare` und `hutr_restore` finden eine lokale
  CAFD-`00000DED`-NCD, zeigen Pfad, HUTR, Kandidaten und Hashes, sichern vor
  der Aenderung und setzen `0x30040B` von `00` auf `01`. E-Sys signiert und
  schreibt weiterhin (Save, Code NCD, Bootloader `00001ABA`, Reboot, DLT
  3490). Der Installer schreibt bei HUTR nichts auf die Headunit.
- **Ohne E-Sys:** Der HUTR-Schritt bietet den USB-Stick-/FLIC-Fallback an.
  Die E-Sys-Automatisierung ist noch nicht eingebaut; die belegte
  Entscheidungsvorlage mit Optionen und Testplan steht in
  [docs/ESYS-AUTOMATION-OPTIONS-2026-12-27.md](docs/ESYS-AUTOMATION-OPTIONS-2026-12-27.md).
  Empfehlung dort: Option C (E-Sys/Werkstatt) als sichere Zwischenloesung,
  direkte UDS-Codierung als Entwicklungsziel nach Bench-Gates.
- **Backend/API:** `state["hutr"]`, optionale `path`-Uebergabe an
  `/api/action`, zusaetzliche echte Schritt-Signale in `state["steps"]`.
  Installations-, Zugriffs-, Netzwerk-, OBD2-, FLIC-, Test- und
  Rollback-Verhalten sind unveraendert.
- **Tests:** 79 Installer-, 9 HUTR- und 22 FLIC-Backend-Tests sind gruen;
  Chromium-Tests decken Demo-Installation, HUTR-Scan/Prepare/Restore,
  Kandidatenwarnung, USB-Fallback und die Details-Seite ab. Die HUTR- und
  FLIC-Wege bleiben auf echter Hardware ungetestet.
- **EXE:** `EntryNav1-CarPlay-Installer.exe` ist weiterhin eine einzelne
  Datei. Der 0.9.1-Build nutzt PyInstaller 6.22.3 (one-file, Windows Python
  3.11.9 unter Wine); die Cython-Nativkompilierung aus 0.8.0 wurde in diesem
  Build nicht reproduziert. Details:
  [docs/INSTALLER-0.9.0-RELEASE-NOTES-EN.md](docs/INSTALLER-0.9.0-RELEASE-NOTES-EN.md)
  und [docs/INSTALLER-0.9.1-RELEASE-NOTES-EN.md](docs/INSTALLER-0.9.1-RELEASE-NOTES-EN.md).

Der folgende Abschnitt beschreibt den Stand 0.8.0 und bleibt als Historie
stehen.

## CarPlay-Installer (26.12.2026, Version 0.8.0)

Der Installer ist das Hauptprodukt und liegt unter [`installer/`](installer/).
Das fertige Einzeldatei-Programm heisst `EntryNav1-CarPlay-Installer.exe` und
liegt in `/workspace/AirDrop/EntryNav1-CarPlay-Installer.exe`. Es enthaelt
Oberflaeche, Payload, Windows-OpenSSH, FLIC-Assets und Doku; keine
Python-Installation und keine Nebendateien noetig. Quellen-/Buildinformationen:
[ENTRYNAV-STANDALONE-EXE-2026-12-26.md](docs/ENTRYNAV-STANDALONE-EXE-2026-12-26.md).
Der Quell-ZIP bleibt als Entwicklerpaket unter
`/workspace/AirDrop/EntryNav1-CarPlay-Installer.zip`.

**Version 0.8.0 (26.12.2026):** Die Oberflaeche startet im gefuehrten
Ein-Klick-Modus; Netzwerk und normale Installation laufen automatisch, der
HUTR=0-/FLIC-Fallback wird nach einem fehlgeschlagenen normalen Versuch
automatisch vorbereitet. Die Produktbezeichnung ist fahrzeugunabhaengig
(`EntryNav 1`, `HU_ENTRYNAV`, `ROUTE`), das zuvor fest verdrahtete Softwareprofil
130.026.001 wurde um 130.016.001 erweitert. Keine Hardware-Verifikation; offene
Grenzen und Profildetails: [INSTALLER-0.8.0-RELEASE-NOTES-EN.md](docs/INSTALLER-0.8.0-RELEASE-NOTES-EN.md),
[ENTRYNAV-PROFILES-2026-12-26.md](docs/ENTRYNAV-PROFILES-2026-12-26.md).

**Version 0.7.0 (26.12.2026):** Fuegt den experimentellen HUTR=0-/FLIC-Fallback
fuer Headunits hinzu, die mit HUTR=0-Symptomen booten. Der Softwareweg ist
implementiert und unter qemu auf dem gst-launch/decodebin2-Bench end-to-end
sowie in den Installer-Unit-Tests belegt; **kein Lauf auf echter Hardware**,
kein CarPlay-Bild-/HMI-Ergebnis. Release Notes:
[docs/INSTALLER-0.7.0-RELEASE-NOTES-EN.md](docs/INSTALLER-0.7.0-RELEASE-NOTES-EN.md),
Abschlussplan:
[docs/FLIC-COMPLETION-PLAN-2026-12-26.md](docs/FLIC-COMPLETION-PLAN-2026-12-26.md).

- **Oberflaeche:** lokale Web-App mit den Bereichen Installation, Adapter &
  Netz, Wissen und Protokoll; startet auf `http://127.0.0.1:8765/`. Die
  Oberflaeche ist englisch; eine kurze Anleitung steht in
  [QUICKSTART-EN.md](docs/QUICKSTART-EN.md).
- **Englischer CarPlay-Leitfaden (inkl. HUTR=0):**
  [docs/CARPLAY-GUIDE-EN.md](docs/CARPLAY-GUIDE-EN.md) - vollstaendiger Weg,
  Workshop-Auftrag fuer die Hybrid-Codierung, der experimentelle
  HUTR=0-/FLIC-Fallback (Installer 0.7.0) und offene Hardwarepunkte.
- **HUTR=0 / FLIC-Fallback (experimentell, 0.7.0):** In der Oberflaeche
  "Prepare FLIC USB file" klicken. Der Installer erzeugt ein einzelnes
  `p.mp4` mit seinem eigenen SSH-Public-Key (Standard: W1-`w1-cmd`-Resolver,
  Single-File; kein BMW-Coding, kein OBD2-Reset, kein DLT; der Installer kann
  HUTR weiterhin nicht aendern). Datei in die
  Wurzel eines FAT32-USB-Sticks kopieren und als einziges Medienfile auf dem
  Stick lassen. Im Auto `MEDIA` -> USB-Quelle -> `Directory`/`Folder` oder
  `Music` (nicht `Videos`) -> Eintrag `p` abspielen (die Endung `.mp4` wird
  ausgeblendet). Wiedergabe laufen lassen. Stick stecken lassen und die
  Headunit mindestens 60 Sekunden an lassen; das File kann von selbst neu
  starten, wenn es endet; sonst `p` ein zweites Mal abspielen. Danach Stick
  ziehen, DUB-E100/AX88772B-Adapter plus Ethernet anschliessen, Laptop
  verbinden und "Install CarPlay" klicken; der Installer nutzt den normalen
  SSH-Key-Ablauf (Vorpruefung, Backup, Installation, Test, Rollback).
  **Warnung:** Unter qemu end-to-end (gst-launch/decodebin2-Bench,
  Installer-Bootstrap uid=0, Installer-Schluessel einmal installiert,
  gemockte Root-Stage DONE) und statisch gegen das echte `vmostAuxInUSB`
  verifiziert; der echte vmost-Lauf und die Hardware stehen aus.
  Root/sshd/iptables/PSM/ASIX,
  USB-Trigger, Adapterwechsel und CarPlay-Bild/Ton/Touch sind Hardware-Gates.
  Ein unaufgeloester PLT-Slot kann auf einer echten Unit vor dem Zielaufruf
  abbrechen; `w1-url` und Pre-Warm sind dokumentierte Forschungsoptionen.
  HUTR ist weiterhin ungelesen; erster Lauf am stehenden Fahrzeug mit
  Backup-/Recovery-Plan bzw. auf der Bench.
- **Start:** `Start-F31-CarPlay-Installer.command` doppelklicken (macOS) oder
  `Start-F31-CarPlay-Installer.cmd` (Windows) oder
  `python3 installer/f31_carplay_installer.py` ausfuehren. Demo ohne
  Aenderungen: `python3 installer/f31_carplay_installer.py --demo`.
- **Windows:** ZIP vollstaendig entpacken, `Start-F31-CarPlay-Installer.cmd`
  doppelklicken. Im ZIP sind Python 3.11.9 (portable) und OpenSSH 9.5 fuer
  Windows enthalten; der Netzwerkzugriff fordert Rechte per UAC an.
- **Ablauf:** Ethernet-Interface waehlen, 192.0.2.1/24 setzen, Headunit
  192.0.2.2 pruefen. Sind weder SSH noch DLT offen, startet der Installer
  die Headunit per OBD2/ENET-ECUReset neu und versucht den Boot-Race; im
  Ein-Port-Modus wartet er nach dem Kabelwechsel auf den manuellen Neustart.
  Danach Zugang herstellen (Debug-SSH mit Root-Passwort oder DLT im
  Hybrid-Feldmodus nach Headunit-Neustart mit Installer-Schluessel),
  Vorpruefung, Backup, Upload mit SHA-256, systemd-Dienst, Test, Rollback.
- **OBD2/ENET:** Ein zusaetzliches OBD2-auf-Ethernet-Kabel am Laptop ist
  optional. Der Installer liest damit F101 (Softwarestand) und F028
  (Feld/Debug). Im Normalbetrieb mit zwei Schnittstellen sendet er im
  Hybrid-Weg UDS `11 01` (ECUReset), damit die Headunit ohne Handarbeit neu
  startet. Fuer den OBD2-Pfad braucht der Laptop eine eigene
  Ethernet-Schnittstelle mit Link-Local-Adresse (169.254.x.x); im
  Ein-Port-Modus legt der Installer diese Adresse zusaetzlich auf die
  HU-Schnittstelle. Ein F028-Start bleibt RSA-gesperrt.
- **Nur ein Ethernet-Port:** In "Adapters & Network" oder direkt auf der
  Installationsseite laesst sich der Ein-Port-Modus einschalten. Die
  Oberflaeche zeigt "Single-port mode: 2 steps": (1) OBD2/ENET-Kabel am
  Laptop, optional "Read vehicle (OBD2)" als Pruefung, kein Neustart;
  (2) Ethernet-Kabel auf den mittleren USB-Adapter (DUB-E100/AX88772B)
  umstecken und "Install CarPlay" druecken. Im Ein-Port-Modus sendet der
  Installer keinen OBD2-Reset, sondern wartet auf DLT 3490 und zeigt dann
  "Restart the radio now". Jetzt die Zuendung aus- und wieder einschalten:
  Die Headunit bootet mit dem USB-Adapter und erkennt ihn; das ist dieselbe
  Boot-Bedingung wie beim automatischen OBD2-Reboot im
  Zwei-Schnittstellen-Betrieb. Der Kabelwechsel bleibt dadurch ausserhalb des
  Boot-Fensters. Der Automatismus per OBD2-ECUReset bleibt dem
  Zwei-Schnittstellen-Betrieb vorbehalten.
- **Zugang:** Der Installer versucht den vorhandenen Debug-SSH-Zugang
  (Port 22). Ist nur der Hybrid-Feldmodus mit DLT 3490 offen, nutzt er
  die DLT-Injection in `LayerManagerService`, aber erst im Boot-Race nach
  einem Headunit-Neustart (im Zwei-Schnittstellen-Betrieb automatisch per
  OBD2-ECUReset, im Ein-Port-Modus manuell):
  libc-Leak ueber ein gefaktes `DltContextData`,
  `system()`-Kommando, temporaerer Root-Hash, Debug-SSH,
  Schluesselinstallation, Hash-Wiederherstellung und Neustart der HMI-Unit.
  Auf einem laufenden HMI ist der Overflow unsicher, weil das zweite Display
  dann bereits offen ist. Die Kette ist unter qemu in einem frischen Prozess
  getestet; Boot-Race, Heap-Layout und ein Lauf auf der Headunit stehen aus.
  Details:
  [dlt-injection-2026-12-25.md](docs/dlt-injection-2026-12-25.md). Ein
  Gate-freier F028-Start existiert nicht; der RSA-Verifier wurde geprueft
  und ist nicht forgebar. Der DLT-Weg braucht HUTR=1 (Hybrid, im
  Referenzstand 0x01) und einen erkannten DUB-E100/AX88772B. Fuer HUTR=0
  (bzw. Units mit HUTR=0-Symptomen) gibt es seit 0.7.0 den experimentellen
  FLIC-Fallback ohne DLT, OBD2-Reset und BMW-Coding; ein Hardware-Lauf
  steht aus.
- **Payload:** `en1_carplay` (EntryNav1-HAL, ARM hard-float), Supervisor,
  Cleanup, `entry-carplay.service`; Installation unter
  `/var/local/data/EntryCarPlay`, Startkopie in `/tmp/entry-carplay`.
- **Wissensbasis:** `docs/GESAMTSTAND-2026-12-25.md` plus alle Dokumente unter
  `docs/`, im ZIP unter `wissen/`.
- **Stand (0.7.0):** Demo und Unit-Tests (inklusive FLIC-Backend-Tests) sind
  gruen; der SSH-Transport ist gegen den echten EntryNav1-`sshd`
  (OpenSSH 5.2p1) unter qemu getestet (Hostkey-Pin, Key, Passwort,
  stdin-Skript). Die DLT-Kette ist unter qemu mit den echten
  130.026.001-Binaries bis zur Root-Kommandoausfuehrung getestet; der
  Boot-Race ist unter qemu validiert und auf Hardware offen. Der
  OBD2-ECUReset (`11 01`) ist statisch belegt, aber nicht am Fahrzeug
  getestet. Der HUTR=0-/FLIC-Fallback (0.7.0) ist software-seitig
  implementiert: Der Builder erzeugt ein einzelnes `p.mp4` (Standard
  `w1-cmd`), die Root-Stage setzt den Installer-Schluessel, startet `sshd`,
  laedt ASIX/Edimax und oeffnet TCP 22. Getestet ist er unter qemu auf dem
  gst-launch/decodebin2-Bench end-to-end (Installer-Bootstrap als uid=0,
  Installer-Schluessel einmal installiert, gemockte Root-Stage DONE); der
  `w1-cmd`-Payload ist statisch gegen das echte `vmostAuxInUSB` verifiziert,
  der echte vmost-Lauf und die Hardware stehen aus. Root/sshd/iptables/
  PSM/ASIX, USB-Trigger, Adapterwechsel und CarPlay-Bild/Ton/Touch sind auf
  der Headunit ungetestet.
  Windows ist als Paket mit portabler Laufzeit gebaut und unter
  Wine getestet (Python, Askpass, SSH-Key/Passwort); der echte
  Windows-Lauf mit UAC steht aus. Ein Lauf auf der echten Headunit und
  CarPlay-Bild/Ton/Touch/Knopf sind noch nicht getestet (`HMI-Plugin` nicht
  enthalten).

Rechercheprojekt, Stand **23.12.2026 (abends)**. Besitzerangabe: **F31 LCI 316d (2018)** mit **EntryNav 1** (`HU_ENTRYNAV`, Kartenfamilie **ROUTE**).

> **Generation bestätigt (Besitzerangabe, 20.12.2026): Kartenversion `ROUTE` → EntryNav 1 (`HU_ENTRYNAV`).** Damit gilt die EntryNav-1-Bahn; EntryNav2-/NBT-EVO-Verfahren sind nicht anwendbar und bleiben nur Abgrenzung. Die Kombination F31 316d 2018 + ROUTE ist ungewöhnlich (Serien-Cutover zum F31 316d laut ETK Juli 2017); mögliche Erklärungen: frühere Produktion/2018 zugelassen, getauschte Headunit oder abweichende Angabe. `HWEL`/`SWFL`/I-Step trotzdem read-only dokumentieren. Weitere Details: [Rundenergebnis 20.12.](docs/runde-2026-12-20-ergebnisse.md).

> **Status (25.12.2026):** Der CarPlay-Installer mit Oberflaeche steht in `installer/` (Demo und Unit-Tests gruen). **Eigener F31 per ENET read-only vermessen (22.12.2026):** Headunit SW **130.026.001**, HWEL **000019FA 004.003.003**, BTLD **00001ABA 130.026.001**, FLSL **0000246E 130.026.001**, CAFD **00000DED 003.015.041**, Gateway `203.0.113.108`. F101 passt zur EntryNav-1-Familie; Karte `ROUTE` laut Besitzerangabe. Details: [Runde 16](docs/runde-16-enet-live-2026-12-22.md).

> **Nachtrag 23.12.2026 (spaet):** Der MP4-PoC des Kontakts ist eingetroffen und statisch analysiert: 771 B, Integer-Overflow in qtdemux 0.10.31 (Muster CVE-2024-47537), kein Laufzeittest. Ausserdem sind die SSH-Host-Schluessel in allen EVFS-Staenden identisch (Host-Keys, keine `authorized_keys`, kein Login). [PoC-Analyse](docs/poc-frag-mp4-2026-12-23.md), [SSH-Host-Keys](docs/ssh-host-keys-2026-12-23.md).

![Evidenzkarte EntryNav 1 CarPlay](images/entrynav1-access-map.svg)

*Eigene Übersichtsgrafik aus den unten verlinkten Quellen. Sie ist keine geprüfte Hardware-Zeichnung.*

## Kurzfassung

| Frage | Stand |
|---|---|
| CIC-Projekt (`cic_cpl`) nutzbar? | **Nein.** Nur CIC HIGH (QNX/HmiMain-Plugins). EntryNav 1 ist eine andere Plattform. |
| Aehnliche Software-Projekte fuer EntryNav 1? | **Drei Forschungen:** CarPlay (`SimonRenggli1/entrynav1-carplay`), Android Auto (`Tsherkin/bmw-entrynav-android-auto`) und der Carlinkit-Dongle-Receiver (`mahmoodali-01/entrynav1-carplay`, nur Simulation). Alle nur Offline-Prototypen, **kein Root-/SSH-Weg, kein Installer, nichts zum Installieren**. |
| EntryNav2-/NBT-EVO-Projekte nutzbar? | **Nein.** `HU_ENTRYNAV2`/EntryEvo, NBT oder NBT EVO sind andere Hardware/OS/HMI. Die Maintainer bestätigen das ausdrücklich. |
| Werkseitige CarPlay-Aktivierung? | **Nein.** EntryNav 1 hat keinen CarPlay-Empfänger. FSC-143-, WiFi-Port- und Feature-Installer-Verfahren betreffen **EntryNav2/EntryEvo**. |
| Eigener F31 (ENET read-only, 22.12.2026) | **HU 0x63 F101:** SWFL/BTLD/FLSL/IBAD **130.026.001**, HWEL **000019FA 004.003.003**, CAFD **00000DED 003.015.041**. Gateway `203.0.113.108` (UDP-Discovery 6811, nicht `203.0.113.1`), HSFZ TCP 6801. Spannung 11,44 V -> 14,82 V; DTC HU 111 / GW 36 / DME 1. Details: [Runde 16](docs/runde-16-enet-live-2026-12-22.md). |
| Zugangslead USB-Ethernet (Foren-Volltext) | CarTech 80075 (PDF vom Nutzer): pRoxxxDD sagt, SSH sei „already open in BOLO“; bїшшёяSLO ergänzt: EntryNav-1-Linux unterstütze **nur DUB-E100 oder ASIX AX88772B**, Adapter an den **HU-USB-Port**, dann SSH – vermutlich mit Passwort. Der DES-Hash `[REDACTED-ROOT-HASH]` hat das **verifizierte Klartextpasswort `[REDACTED-ROOT-PASSWORD]`**. **Kein Login-/Erfolgsbericht, keine IP, kein Port, kein Benutzername belegt.** Details: [SSH-Lead](docs/software-und-zugang.md#2-der-ssh-lead-bolo--usb-ethernet-dub-e100-oder-ax8872b). |
| Eigener USB-Ethernet-Test (22.12.2026) | AX88772B (B085X8BJMY) in der Armlehne + LAN -> UGREEN: **kein Link**, keine LED, auch nach iDrive-Neustart; am PC Link (10baseT). USB-Stick im selben Port funktioniert. **DUB-E100 nicht getestet.** UGREEN AX88179B bleibt der ENET-Adapter. Details: [Runde 15](docs/runde-15-usb-und-community-2026-12-22.md). |
| Hardware | Laut Berichten/Statik: **NVIDIA Tegra**, 32-Bit-ARM-Linux/GENIVI, X11/EGL/GLES, NVIDIA OpenMAX H.264, ALSA/JACK, USB-Host; Speichervarianten **1 GB DDRII + 512 MB NAND** vs. **32 GB eMMC** widersprüchlich. **Offizielle UPD07041/44/52-ELFs (66)**: ARMv7-A **Cortex-A9**, EABI5, VFPv3-D16, **Hard-Float**, `/lib/ld-linux.so.3`, max. referenziert GLIBC_2.7; Apple-Plugin (iAP1) mit I²C-Auth-Pfad. |
| UART-/Konsolen-Hinweis (unbestätigt) | Reddit r/CarHacking (8.–12.10.2026): Ein MINI-F56-Besitzer (2016, „Visual Boost“, kein Navi) berichtet von UART (U-Boot `init=/bin/sh`, Login **57.600 Baud**, später „Got shell root password“). **Visual Boost ohne Touch = wahrscheinlich EntryNav 1; der Autor nennt den Touch-Status nicht.** Keine Details/Pinouts/Belege. Details: [UART-Lead](docs/software-und-zugang.md#3d-uart--konsolen-hinweis-aus-einem-mini-f56-thread-unbestätigt-visual-boost-gleichheit-teilweise-gestützt). |
| Alternative Wege | Nicht Teil des Auftrags. Der Weg ist der CarPlay-Installer (oben); MMI-Box und Headunit-Tausch werden hier nicht weiterverfolgt. |

## Nachtrag 2026-12-23: Root-/SSH-Kette aus dem PSdZData-Rootfs

Aus dem 330-GB-PSdZData wurden die echten EntryNav-1-Images entpackt (SWFL 0000225E/225F/2465/2466/246D, BTLD 00001ABA, Staende 010_006_019, 130_016_001, 130_026_001; EVFS-UBI + AFS-UBI). Die Referenz-Rootfs 130_026_001 (nicht die vom Kontakt gemeldete Basis 130_008_003) enthaelt einen eingebauten Debug-Pfad:

- UDS-Routine `0xF028` in `vmostcdcfb` (Tabelle ab 0xA3830, Eintrag F028 bei 0xA3B90 -> Start-Handler 0x2AE14, Status/msgflow 0x2B118, Stop NULL) ruft `/bin/debug_mode_manager` (setuid root, gid 2002) auf. Im Referenz-Gateway-Callback (SWFL 245C) verlangt die Aktivierung zusaetzlich Session 0x60 und Security-Level 0x15 (sonst 0x7E); fuer 130_008.001 fehlen die Vergleichsbytes.
- `debug_mode_manager start` verlinkt `sshd.service`, laedt `asix.ko`/`edimax_asix.ko` und aktiviert das Debug-Firewall-Profil (TCP/22 auf `usbDLink0` und `eth0`).
- udev `96-ethDLink.rules`: DUB-E100 (2001:3c05) oder AX88772B (0b95:772b) -> `usbDLink0`, `startNET.sh` setzt 192.0.2.2.
- Root-Login: `sshd_config` PasswordAuthentication yes, PermitRootLogin Default yes; `/etc/shadow` root-Hash `[REDACTED-ROOT-HASH]` (DES) in 130_016/130_026; Klartext `[REDACTED-ROOT-PASSWORD]` verifiziert (26.12.2026). Der Installer versucht das Passwort automatisch, wenn SSH 22 offen ist. Der alte Stand 010_006_019 hat MD5-crypt mit Klartext `[REDACTED-PASSWORD]`.
- UDS-Requests: Status `31 03 F0 28`, Enable `31 01 F0 28 01`, Disable `31 01 F0 28 00`; HSFZ TCP 6801, Tester 0xF4, HU 0x63.
- Stand 25.12.2026: SecurityAccess/Session-Schutz liegt vorgelagert im MCU-Gateway (Referenz 130_026.001: 0x60/0x15), nicht im Linux-Handler; die Sequenz ist bekannt, aber der 132-Byte-Key ist eine RSA-1024-Signatur und nicht aus dem Seed berechenbar. Gate-frei sind nur Status und Stop. Passende Bytes fuer 130_008.001/130_008.003 fehlen. Klartext des DES-Hashes (GPU-Masken ohne Treffer); Verifikation am Fahrzeug/Bench.
- PSdZData bereinigt (23.12.2026): **330 GB -> 113 GB**; behalten wurden die F-Serien-Ordner F001/F010/F020/F025/F056 und die E60-Dateien, der Rest wurde geloescht. Details: [Bereinigung](docs/psdzdata-bereinigung-2026-12-23.md).

- **Externer Client als Gegenprobe (23.12.):** `bavarian-ssh-client` (ssh.bavarian-aa.uk) ist ein ENET/HSFZ-Client (Rust, `nbtagent`/NBTApps) fuer NBT/NBT EVO, der SSH laut Website bis zum Neustart oeffnet; keine Modell-/EntryNav-1-Zusage, Pakete/Seite unter `references/bavarian-ssh-client-2026-12-23/`; keine Klartext-Credentials im Binary, F028-Bytes darin nicht nachgewiesen.
Werkzeuge: `exploit/verify_chain.py` (statischer Verifizierer, 11/11 PASS), `exploit/entrynav_uds_enet.py` (HSFZ/UDS-Client), `exploit/entrynav1_ssh_exploit.md` (Runbook). Bericht: `/workspace/reports/entrynav1-root-ssh-exploit-2026-12-23.md`. Details: `docs/root-ssh-exploit-2026-12-23.md`.

## Nachtrag 23.12.2026 (abends): eigene ENET-Messung und Abgleich mit dem lokalen Stand

Der eigene F31 wurde am 22.12.2026 per ENET **read-only** vermessen (nur UDS `0x22`/`0x19`, kein F028, kein Schreibbefehl, keine Änderung am Fahrzeug):

- **Headunit 0x63, F101 (23 Eintraege):** HWEL `000019FA 004.003.003`; BTLD `00001ABA 130.026.001`; FLSL `0000246E 130.026.001`; IBAD `0000246A 130.026.001`; CAFD `00000DED 003.015.041`; NAVD `00001DDF ff.03.01`; 17 SWFLs alle `130.026.001` (`0000245C/245D/245E/245B/245F/2460/2461/2462/2250/2251/246D/2465/2466/225E/225F/22C4/268D`).
- **Weg:** OBD2 -> ENET -> UGREEN AX88179B (`en11`, DHCP, Mac `203.0.113.244/16`); Gateway per UDP-Discovery Port 6811: `203.0.113.108`; HSFZ/UDS TCP 6801. Weitere gelesene ECUs: Gateway 0x10 (8 F101-Eintraege), Kombi 0x60 (12), DME 0x12.
- **Spannung (DME, OBD 01 42):** 19:46:56 `2C B0` = 11,44 V; 19:48:35/37/39 je `39 E4` = 14,82 V. Der spontane HU-Neustart bei 11,44 V ist plausibel ein Unterspannungs-Reset (vom Agenten wurde nichts gesendet).
- **DTC read-only (19 02 FF, 19:56):** HU 111 Eintraege (84x 0x50, 25x 0x40, 1x B7F8C6 0x68, 1x E1C448 0x6C), Gateway 36 (33x 0x40, CD0487 0x0C, 801C10/801C11 0x4C), DME 1 (279000 0x68). Keine BMW-DTC-Tabelle im Projekt, keine Deutung.
- **ENET bleibt Diagnose:** kein Shell-/Root-Zugang darueber. Captures: `.local/captures/`; Tools: `scripts/hsfz_probe.py` (OpenNBT, read-only, UDS 0x22/OBD 01), `scripts/enet_dtc_read.py` (nur 19 02 FF).
- **Unsere HU = Referenzstand der Root-Analyse:** Der statisch belegte F028-Pfad (vmostcdcfb -> debug_mode_manager -> sshd/Firewall, Gateway-Gate 0x60/0x15) liegt fuer **130.026.001** vor, also fuer den hier gemessenen Stand. Kein Laufzeittest, kein Enable gesendet. Die Kontakt-HU meldet 130_008_003; deren Gegenstuecke fehlen weiterhin. **25.12.2026:** SecurityAccess ist RSA-1024-signiert (nicht forgebar); Gate-frei nur Status/Stop; 1-Click-Ablauf in `exploit/entrynav1_oneclick.py`.
- **Zusammenfuehrung:** Der separat gefuehrte lokale Arbeitsstand (23.12.2026 07:50) wurde in dieses Repo uebernommen: Runden 14-20, Server-Uebergabe, `hsfz_probe.py`, `enet_dtc_read.py`, sechs ENET-Captures, 48 fehlende Safari-/Reddit-Snapshots und der MP4-Screenshot. Die konsolidierte Gesamtfassung ist die [Wissensbasis ALLES](knowledge/ALLES-2026-12-23.md).

## Laptop-Sync: was im Repo liegt (inkl. Secrets)

Fuer den Abgleich auf den Laptop liegt der komplette Projektstand jetzt im Repo, nicht nur im Workspace:

- **Projektdateien aus dem Workspace:** `references/workspace-airdrop-2026-12-24/` (ALTERE Fassungen von ALLES, Master-Prompt, Laptop-Vorbereitung, Komplettbericht, `carplay-f31-entrynav-2026-12-22.zip`), `reports/archive-2026-12-24/` (die Reports `F31-2018...`, `E61-CIC...`, `psdzdata-2026-12-22`, `entrynav1-root-ssh-exploit-2026-12-23`), `references/psdzdata-2026-12-24/` (Torrent, `scripts/`, `status/`).
- **Secrets:** `secrets/` enthaelt den PSdZData-/Torrent-Zugang (qBittorrent, Mullvad-VPN, Stack-Konfiguration). Details: [secrets/README.md](secrets/README.md).
- **Wiederherstellen:** `bash scripts/restore-secrets.sh --base /workspace --dry-run` zeigt die Ziele, `--force` kopiert (vorhandene Dateien werden als `.bak-<zeitstempel>` gesichert, Rechte 600).
- **Achtung:** Das Repo ist privat; die Torrent-/VPN-Zugangsdaten gehoeren nicht in oeffentliche Issues, Logs oder Screenshots.

## Erste Schritte

- **Einfache Bench-Anleitung (deutsch):** [exploit/entrynav1-bench-anleitung.md](exploit/entrynav1-bench-anleitung.md) - lesen, F028-Status, Enable nur auf der Bench, SSH ueber USB-Ethernet, Rollback. CarPlay-HAL: [carplay-en1/README.md](../carplay-en1/README.md).

1. **IDs sichern, nur lesend:** `HWEL`, `BTLD`, `SWFL`, `CAFD`, I-Step, FA/SVT, Produktionsdatum, Displaygröße und Typenschild/Fotos aufnehmen. `ROUTE` ist bestätigt; Beispiele für EntryNav 1 sind `HWEL 000019FA 004.002.001`, `BTLD 00001ABA 130.020.001`, `SWFL 0000245C 130.020.001` (F30-Bericht, nicht automatisch dein Auto).
2. **Dem USB-Ethernet-SSH-Hinweis nachgehen:** laut Foren-Volltext (PDF des Nutzers) EntryNav-1-Linux nur mit **D-Link DUB-E100** oder **ASIX AX88772B** am HU-USB-Port; dann SSH, Passwort nötig. Kontakt zu `bїшшёяSLO` (IP/Netz, Benutzer, Port, BOLO, Quelle des Hashes) und `pRoxxxDD`; Passwort-Hash `[REDACTED-ROOT-HASH]` klären. Dann auf einer Bench-Unit mit passendem Adapter und Netzwerkmitschnitt prüfen, ob Interface/Port 22 erscheint. Nichts am Alltagsauto schreiben.
3. **UART-/Reddit-Spur parallel klären:** `u/alfiestutoring` fragen, ob seine MINI-F56-„Visual Boost“-Unit wirklich eine EntryNav 1 ist und ob UART-Pinout/Login/Passwort reproduzierbar sind. `u/its-tonyy` und `u/mrblahhh` aus r/CarHacking als weitere Forscher einbeziehen (siehe [Quellen](docs/quellen.md#3b-reddit-r-carhacking-r-hardwarehacking--über-öffentliches-archiv-gelesen)).
4. **Wenn Zugang besteht:** zuerst Dump/Backup, Kernel, libc, Partitionen, Display-/Audio-/USB-/Input-Pfade und Apple-Chip prüfen. Danach die 40 HAL-Funktionen des bestehenden CarPlay-Kerns implementieren und auf dem Bench testen.
5. **Wenn kein Zugang besteht:** Root- und SSH-Weg sowie die Software-Forschung weiterbearbeiten; MMI-Box und Headunit-Tausch sind ausgeschlossen.

## Dokumente

- [Externe EntryNav-Virtual-HMI-Evidenz 27.12.2026](docs/ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md) - QEMU-HMI-Bench-Referenz (F18, 010_006_019): GLES/EGL-Capture, IMC-Mock, ZBE, Overlay/Fokus; kein CarPlay-Hardware-Nachweis, Arbeitsplan
- [Englischer CarPlay-Leitfaden](docs/CARPLAY-GUIDE-EN.md) - HUTR=0, Adapter-Erkennung, Workshop-Weg, experimenteller FLIC-Fallback (Installer 0.7.0) und aktuelle Grenzen; Stand 26.12.2026
- [Installer 0.7.0 Release Notes (englisch)](docs/INSTALLER-0.7.0-RELEASE-NOTES-EN.md) - experimenteller HUTR=0-/FLIC-Fallback, Besitzerablauf, Verifikationsstand und Hardware-Grenzen
- [FLIC-Abschlussplan 26.12.2026](docs/FLIC-COMPLETION-PLAN-2026-12-26.md) - Arbeitspakete W1-W8, Ergebnisse und was Hardware-only bleibt
- [Gesamtstand 24.12.2026](docs/gesamtstand-2026-12-24.md) - konsolidiertes Verstaendnis: Generation/Referenz, Root-/SSH-Kette, USB/ENET, FLIC-/MP4-Befunde, CVE-Liste, offene Punkte, was nicht behauptet wird
- [Xander-Analyse 24.12.2026](docs/xander-sdk33-analyse-2026-12-24.md) - Teardown/VCM, Header, UDS, RCM (verifiziert), HUD 0x82, SWFL-Rollen/Signatur, Widersprueche
- [Sicherheitsbefunde 24.12.2026](docs/sicherheitsbefunde-2026-12-24.md) - Index: PSM-LPE, Debug-Ports, F028, OpenSSH, Medien-Parser, Bibliotheks-CVEs, RCM, Andream
- [Gateway-Gate und SecurityAccess 24.12.2026](docs/gateway-gate-und-securityaccess-2026-12-24.md) - SID-Dispatch, Session-/Level-Tabellen, korrigierte Sequenz `27 15 <4>` / `27 16 <132>`, Gate 0xDDBC0, Seed-/Key-Kette
- [BTLD-Krypto und Shadow 25.12.2026](docs/btld-crypto-und-shadow-2026-12-25.md) - RSA-1024-Signatur (e=3) ueber MD5, fuenf Moduli ab Flash 0xE4900, Shadow-Deltas 0x180000/0x116600, Key nicht aus dem Seed berechenbar
- [Gateway-Bypass 25.12.2026](docs/gateway-bypass-2026-12-25.md) - F028-Status und -Stop ohne Session 0x60/Level 0x15; Start bleibt gegated
- [Gate-freie Routen 25.12.2026](docs/gate-freie-routen-2026-12-25.md) - alle 59 RID-Handler und 42 Gateway-Callbacks: kein Weg zu Debug/SSH ohne Gate; setuid-/PSM-Abkuerzungen
- [1-Click-Anleitung 25.12.2026](docs/1-click-freund-2026-12-25.md) - Bedienung fuer den Freund: `exploit/entrynav1_oneclick.py`, Wrapper, Grenzen
- [FLIC-Exploit 25.12.2026](docs/flic-exploit-2026-12-25.md) - FLIC-OOB-Write bis Code-Ausfuehrung unter qemu-arm-static: GOT-Overwrite (`g_free@got`, `memcpy@got -> system`), PC-Kontrolle `0x41414140`, Kommandoausfuehrung im Media-Prozess (Benutzer = Dienst-Benutzer: mm_MMP=root, auxin=media); Bench `exploit/flx_bench.sh` (`PIPELINE=direct|decodebin2`), Diagnose `exploit/flic_debug.sh`, Generator `exploit/flic_poc.py`; Player-Pfad `decodebin2` mit Blocksize-/Groessen-Bucket kalibriert; Grenzen (ASLR/Hardware, echter Player-Prozess ungemessen)
- [HU-Schwachstellen Internet-Recherche 25.12.2026](docs/hu-schwachstellen-internet-2026-12-25.md) - CVE-/Advisory-Abgleich der HU-Bibliotheken (FLIC, qtdemux, Matroska, TagLib, expat, libxml2, libpng, BusyBox) mit Quellen; kein oeffentlicher EntryNav-1-RCE; Korrektur setuid-BusyBox
- [Wissensbasis ALLES 23.12.2026](knowledge/ALLES-2026-12-23.md) - vollstaendige Zusammenfassung des gesamten technischen Wissensstands: eigene ENET-Live-Messung, Root-/SSH-Kette, F028/Gate, F101-Listen, ENET/HSFZ, USB-Ethernet, Maintenance/UART/Partitionen, Apple-Auth/HAL-Luecken, Updates, offene Punkte, Kommandos und Referenzindex
- [Abgleich lokal <-> GitHub 23.12.2026](docs/abgleich-lokal-remote-2026-12-23.md) - was gegenueber dem Repo neu war, was bytegleich war, welche Korrekturen eingearbeitet wurden
- [PoC-MP4-Analyse 23.12.2026](docs/poc-frag-mp4-2026-12-23.md) - 771-Byte-Datei des Kontakts: trun 16 + 0xFFFFFFF8 = 8 (32 Bit), qtdemux-0.10.31-Heap-Overflow, CVE-2024-47537-Muster; Datei unter `references/poc-mp4-2026-12-23/`
- [SSH-Host-Keys 23.12.2026](docs/ssh-host-keys-2026-12-23.md) - `/etc/ssh/ssh_host_*` in 010_006_019, 130_016_001, 130_026_001 und (laut Kontakt) 130_008_003 bytegleich; keine Autorisierungskeys
- [Runde 16 - eigener ENET-Lesezugriff 22.12.2026](docs/runde-16-enet-live-2026-12-22.md) - F101 der eigenen HU (130.026.001), Gateway, Spannung, DTC; [Runde 15](docs/runde-15-usb-und-community-2026-12-22.md) - USB-Ethernet-Test negativ
- [Runde 14 - Reddit-Thread 22.12.2026](docs/runde-14-reddit-2026-12-22.md) - Kommentare, NW-Agency-Lead; [Runde 17](docs/runde-17-kontakt-mp3-2026-12-22.md) - Kontaktbehauptung MP3-Overflow (unbestaetigt)
- [Runde 18 - Kontakt-Dokumente](docs/runde-18-contact-dokumente-2026-12-23.md) - 35 Dokumente, F101 130_008_003, F028/ssh-Dispatch; [Runde 19](docs/runde-19-bavarian-ssh-client-2026-12-23.md) - bavarian-ssh-client; [Runde 20](docs/runde-20-mp4-poc-hinweis-2026-12-23.md) - MP4-PoC-Hinweis
- [Server-Uebergabe 23.12.2026](docs/00_SERVER-UEBERGABE-2026-12-23.md) - Gesamtstand des lokalen Arbeitsstands; [Uebergabe 22.12.2026](docs/uebergabe-2026-12-22.md); [Open-Source-Repos & Werkzeuge](docs/open-source-repos.md)
- [Kontaktnachricht 23.12.2026 (englisch)](docs/contact-message-2026-12-23.md) - direkt sendbare Nachricht an den Kontakt: Stand der 130_026.001-Kette, fehlende Dateien 28/28a-c/38 und 130_008.003-Bytes, Fragen an ihn und seinen DeepSeek-Agenten (F028/Gate, Root/SSH, USB-Test, Hardware, naechster Test)
- [Laptop- und Auto-Vorbereitung 23.12.2026](docs/laptop-und-auto-vorbereitung-2026-12-23.md) - Schritt-fuer-Schritt: Repo klonen, Tools testen, read-only ENET-Baseline mit F101, was zurueckgeschickt wird, Bench-Regeln fuer F028/USB-Adapter und Abbruchkriterien
- [Master-DeepSeek-Prompt an den Kontakt-Agenten 23.12.2026](docs/contact-deepseek-master-prompt-2026-12-23.md) - grosser englischer Gesamtkatalog: alle Dateien (fehlende 28/28a-c/38, 130_008.003-Bytes, Rohdaten), F028/Gate/Security, Root/SSH/USB-Testprotokolle, Apple-Auth/USB/H.264/Audio/Input, Bench-Fakten, Laptop-/Auto-Vorbereitung und Antwortformat
- [DeepSeek-Prompt an den Kontakt-Agenten 23.12.2026](docs/contact-deepseek-prompt-2026-12-23.md) - englischer Fragen-/Dateikatalog (fehlende 28/28a-c/38, 130_008.003-Bytes, F028-Gate, USB-Testprotokoll, Apple-Auth/HAL, Bench-Fakten)
- [Kontaktunterlagen 23.12.2026](docs/kontakt-2026-12-23-einordnung.md) - Kontakt-HU F101 130_008_003, F028-Tabelle/Stop, vorgelagertes Gateway-Gate 0x60/0x15, Maintenance-Telnet, UPD07032-Analyse; Quellen: `references/contact-2026-12-23/`
- [MP3/TagLib/HMI-Decoder](docs/mp3-taglib-hmi-2026-12-23.md) - Pruefung der Opus-4.8-Hinweise (Referenz 130_026_001): TagLib 1.9.1, Tracker nur im UPD07041, DevIL 1.7.8 als HMI-Bilddecoder-Kandidat
- [Update 22.12.2026](docs/runde-2026-12-22-update.md) - Reddit 1ypowoe: 13 Kommentare, NW-Agency-SSH-Lead (EntryNav 1, bis Neustart), PSdZData-Root-Hinweis (unbestaetigt)
- [Rundenergebnis 20.12.2026](docs/runde-2026-12-20-ergebnisse.md) – Generation, BOLO/V850, UPD07041-Analyse, UART, Portierung, nächste Schritte
- [Nachtrag Runde 2](docs/runde-2026-12-20-nachtrag.md) – Marelli/FCC-Spec EN2, Speicher/UART/Apple-Chip, Reddit-Display, BOLO-Gegenprobe, EntryNav2-Fall
- [Runde 3](docs/runde-3-ergebnisse.md) – Debug-Jobs aus SGBD, Apple-I²C-Adresse 0x10 aus ELF, FCC-Internal-Photos
- [Runde 4](docs/runde-4-ergebnisse.md) – SGBD-Doku archiviert, ACP-Portierbarkeit (cp_acp.c), Community-Stand
- [Runde 5](docs/runde-5-ergebnisse.md) – Teardown-Artikel als Text, Bildgrenzen, ACP-/Bench-Vorbereitung
- [Runde 6](docs/runde-6-ergebnisse.md) – FCC-External-Photos, Wayback-Grenzen, konsolidierter Stand
- [Runde 7](docs/runde-7-build-befund.md) – Build-Target-Abweichungen des EntryNav-1-CarPlay-Mocks
- [Runde 8](docs/runde-8-netzsuche.md) – erneute Netzsuche: keine neuen EntryNav-1-Belege
- [Runde 9](docs/runde-9-volltext.md) – CarTech-80075-Seite-2 im Volltext: zwei USB-Ethernet-Adapter, SSH-Passwort-Hash, Korrekturen
- [Benötigte Hardware](docs/benoetigte-hardware.md) – Auto-Adapter (DUB-E100/AX88772B), Laptop-Adapter, ENET-Einordnung
- [Netzwerk, IP, Login & Adapter](docs/netzwerk-login-recherche.md) – EntryNav-1-Firmware-Fund `160.48.199.99`/`usb0`, CIC-Analogie, Testplan, Hash-Zeitabschätzung, warum alte Adapter
- [Marelli-Vergleich & LIVI/EntryNav2](docs/marelli-vergleich.md) – SMEG+, SMEG+ iV2, Giulia ETM, EntryNav2, LIVI; SoCs, Lockdown, RE-Stand, Übertragbarkeit
- [Export-/Zugriffsliste](docs/export-anfrage.md) – was ich nicht lesen konnte, Prioritäten für PDF-/Bild-Export, P0-Fragen, was bereits vorhanden ist
- [Archivierter Foren-Volltext](references/cartechnology-80075/README.md) – PDF und Textextraktion der vom Nutzer gelieferten Seite 2
- [Kontaktvorlagen](docs/kontaktvorlagen.md) – konkrete, noch nicht versendete Fragen an Foren-/Reddit-Beteiligte
- [Recherche-Methodik & Werkzeugprotokoll](docs/recherche-methodik-und-werkzeugprotokoll.md) – exakte DSH-Tools, Kommandos, Archive, Subagenten-Workflow, Fehlerfallen (auch für andere Themen nutzbar)
- [Hardware & Plattform](docs/hardware.md) – Tegra/ARM, Speicher, Board-/FCC-Hinweise, berichtete Geräte-IDs, Widersprüche
- [Software, Architektur & Zugang](docs/software-und-zugang.md) – GENIVI/OpenMAX/ALSA, was lesend geht, SSH-Lead, UART-/Reddit-Lead, RCM-Exploit, Fehlspur NOR-DebugMode, Dumps
- [Projekte & Vergleich](docs/projekte.md) – EntryNav1-Forschungen, EntryNav2/NBT-EVO-Projekte, warum sie nicht passen
- [Nachrüstlösungen & Abgrenzung](docs/loesungen.md) – MMI-Box, Headunit-Tausch und was bei EntryNav 1 nicht geht
- [Prüfplan & offene Fragen](docs/pruefplan.md) – konkrete Messpunkte, Risiken, Abbruchkriterien
- [Zielbild: einfache Installation](docs/ziel-einfache-installation.md) – was ein nutzerfreundlicher Installer braucht und welche Bausteine fehlen
- [Forschungsprotokoll](docs/forschungsprotokoll.md) – chronologisches Archiv der Suchschritte und Erkenntnisse
- [Quellen, Zitate, Bilder & Abrufprotokoll](docs/quellen.md) – alle URLs, Forenzitate, Datum, Zugriffsstatus
- [Bilder](images/README.md) – eigene Evidenzkarte, Referenzbilder, Links auf Teardown-/FCC-Fotos
- [Skripte](scripts/README.md) – read-only Bestandsaufnahme `entrynav1-inventory.sh` (Bench, nicht auf der Unit getestet), `hsfz_probe.py` (OpenNBT, read-only, am eigenen F31 genutzt) und `enet_dtc_read.py` (nur 19 02 FF)
- [Portierungs-/Fahrzeugrunde 20.12.2026](docs/forschungsplan-2026-12-20-runde.md) – Arbeitsnotiz, Teilfragen und Evidenzprüfung
- `references/` – unveränderte Code-/Doku-Snapshots der GitHub-Projekte (inkl. upstream `entry-carplay`), Issue-Threads, Reddit-Threads via Arctic-Shift-Archiv, BMW-Update-Readmes

## Evidenzstufen in diesem Projekt

- **Doku/Code:** direkt in Repository-Dateien oder veröffentlichten Spezifikationen gelesen.
- **Bericht:** Foren-/Besitzerangabe, technisch plausibel, nicht von uns am Gerät reproduziert.
- **Statik/Hypothese:** aus Vergleichs-Firmware oder Architektur abgeleitet; ausdrücklich keine Live-Messung.
- **Unbestätigt:** Einzelquelle, Widerspruch oder kein Volltextzugriff. Wird nicht als Tatsache behandelt.

## Nicht verwechseln

`EntryNav 1` = `HU_ENTRYNAV` (Magneti Marelli-Umfeld, **ROUTE**) ≠ `EntryNav 2`/`EntryEvo` = `HU_ENTRYNAV2` (Alpine/TI-Umfeld, **WAY**) ≠ `NBT EVO` (Karte **EVO**). Hersteller-Labels `EN1`, `EN2`, `MED` sind **keine** BMW-Familiennamen. Chinesische Treffer zu „小主机“/„EVO 小主机“ meinen fast immer EntryNav2/EntryEvo und sind auf EntryNav 1 nicht übertragbar.

## Verwandtes, getrenntes Projekt

Das funktionierende E61-CIC-CarPlay-Projekt liegt außerhalb dieses Ordners unter [bmw-cic-carplay](../bmw-cic-carplay/). Es belegt den CIC-Weg (USB-Script, HMI-Plugin, `REMOTE_HMI`, MFi-Identität), ist aber kein Beleg für EntryNav 1.

## Nachtrag 2026-12-24: FLIC-PoC und Kontaktbehauptungen

Der Kontakt behauptet (2 Nachrichten, spanisch/englisch): Ein FLIC-File per USB fuehrt im Decoder zu einem OOB-Write, der Media-Prozess stirbt, die HU rebootet (nur DoS); GOT-Redirect/gezielte Writes haetten nur im Emulator funktioniert; auf Hardware verhinderten ASLR + NX + fehlende Gadgets Code-Execution; ueber USB gebe es keinen ASLR-Kanal; Root sei nicht erreicht. Statische Gegenpruefung (Referenz-AFS 130_026_001, keine Hardware):

- `media/lib/gstreamer-0.10/libgstflxdec.so` = **GStreamer 0.10.31**, ungepatcht (CVE-2016-9634/9635/9636/9807), `flx_decode_delta_fli` ohne Bounds-Check; registriert, Typefind `video/x-fli`; `libauxin-player` nutzt `filesrc` + `decodebin2`; geladen ueber `createMediaPlayer` aus `libauxin-generic`.
- Aufrufer: `vmostMMP` (Service `User=root`, `WatchdogSec=30`, `OnFailure=msr-fake-action@`) und `vmostAuxInUSB` (`User=media`). Welcher Pfad ein USB-File oeffnet, ist nicht runtime-getestet.
- "Keine Gadgets" ist falsch: 320 in `libgstflxdec.so`, 9.846 in `vmostMMP`, 19.082 in `vmostAuxInUSB`. `.got` ist writable (kein RELRO), `vmostMMP` ist ET_EXEC (nicht PIE); NX-Merkmal gesetzt; ASLR/NX-Laufzeit nicht gemessen. "Root unmoeglich" ist nicht bewiesen, nur kein PoC bekannt.

Details: [FLIC-Gegenpruefung](docs/flic-dos-pruefung-2026-12-24.md). Kein Test am Fahrzeug.

## Nachtrag 2026-12-24: CVE-Liste der Medien-/Systembibliotheken

Pruefung der Kontaktliste gegen AFS/EVFS 130_026_001 (statisch, keine Hardware; Details: [CVE-Bericht](docs/cve-medien-bibliotheken-2026-12-24.md)):

- **Betroffen:** expat 2.0.1 (CVE-2009-3720, 2015-1283, 2016-0718, 2016-4472, 2019-15903, 2022-40674), flxdec 0.10.31 (2016-9634/35/36), libgstmatroska 0.10.31 (2022-1922), libxml2 2.7.7, libpng 1.2.50 (2015-8126), OpenSSL 1.0.1c (2014-0160, 2014-0224), TagLib 1.9.1 (Code-Muster 2018-11439), libexif 0.6.15/16 (aber ohne ELF-Nutzer).
- **Nicht anwendbar:** libarchive 2.8.4 fuer 2016-1541/4300/4302/8687 - die betroffenen Reader/Funktionen fehlen. Der Root-Agent `kisuswagnt` nutzt libarchive 2.8.4 und Expat (XAR).
- **Korrekturen:** CVE-2016-4302 ist RAR, nicht CAB. `.wpl` geht in totem-pl-parser 2.32.6 an den SMIL-/xine-Parser, nicht an libxml2.
- PwnKit-Fingerprint: `/usr/bin/pkexec` 0.97, FIS-Modus 104755 (setuid), ohne argc<1-Pruefung; kein lokaler oder USB-Weg belegt.

## Nachtrag 2026-12-24: OpenSSH-CVE, Debug-Ports und PSM-LPE

Statische Suche nach einem Weg neben Gateway-Gate und Root-Passwort (Details: [Alternativen-Bericht](docs/alternativen-ssh-cve-und-psm-2026-12-24.md)):

- **OpenSSH 5.2p1:** kein Auth-Bypass, keine Pre-Auth-RCE. Von der Kontaktliste nur CVE-2018-15473 (User-Enum) anwendbar und wertlos; RegreSSHion/Terrapin/J-PAKE/GSSAPI/sftp-`-R`/kbdint nicht anwendbar. "0pen0wn" ist ein Trojaner.
- **Debug-Ports:** 1038 = vmostd (root), 3490 = dlt-daemon, 20000/20002 = HifiTuner-Lab-Server, 65200 = dev-mv2trace; alle unauthentisch, aber erst nach F028 erreichbar.
- **PSM-LPE (neue Nutzer anlegen, unser Favorit):** `psmd` ruft in `CreateNewUser`/`DeleteUser` `system("/bin/adduser -D %s")` bzw. `system("/bin/deluser %s")` mit dem D-Bus-String und ohne Passwort-/Caller-Pruefung auf; `media`/`udsdiag` duerfen den Pfad ansprechen. Aus jeder lokalen Shell dieser Dienste wird root. **Wir wollen diese Luecke nutzen, falls sinnvoll.** Korrektur: `adduser`/`deluser` schreiben `/etc/passwd`, `/etc/shadow`, `/etc/group` (FIS-getrackt, MD5, Mode 100644/100400); `default_action` setzt nur DTC/Signale.
- **`/bin/busybox` setuid root?** Laut FIS Mode 104755 (ebenso `/bin/su`); BusyBox 1.18.4 mit `FEATURE_SUID`, ohne `/etc/busybox.conf`. **Korrektur 25.12.2026:** `busybox sh` ist **kein** Root-Weg; ash/sh/hush sind `_BB_SUID_DROP` und droppen auf ruid/rgid (eigener qemu-Lauf als `nobody`: `uid=65534`). Nur wenige Applets sind `_BB_SUID_REQUIRE` (`crontab`, `dnsd`, `vlock`, `wall`), Ping/Traceroute `_BB_SUID_MAYBE`. PSM bleibt der lokale Root-Pfad; am Geraet zu pruefen (Details: [Internet-Recherche 25.12.2026](docs/hu-schwachstellen-internet-2026-12-25.md)).
- **systemd1 per D-Bus:** systemd 44 ohne PAM/polkit, `system_local.conf` erlaubt `send_path="/org/freedesktop/systemd1"` fuer `media`, `msr`, `lifecycl` (und `send_destination` fuer `udsdiag`) -> `StartUnit` einer root-Unit als zweiter Root-Pfad (statisch, ungetestet).
- `/etc/psm.conf` `password=[REDACTED-PASSWORD]` ist nur der PSM-API-Guard, nicht das Unix-Root-Passwort.

## Nachtrag 2026-12-24: Gateway-Gate und SecurityAccess (245C/245D/245E)

Statische Analyse der Referenz 130_026_001 (Details: [Gateway-Bericht](docs/gateway-gate-und-securityaccess-2026-12-24.md)):

- **Session (SID 0x10):** Tabelle `0x148D18`, Handler `0x14AFE8`; `10 60` -> **`50 60 00 5F 03 E8`**, `10 02` -> `50 02 00 5F 03 E8`, `10 03` -> `50 03 00 32 01 F4`; NRC 0x12/0x13/0x22, Transition `0x14C478`.
- **SecurityAccess (SID 0x27):** Leveltabelle `0x148D48` (3 Versuche, 5000 ms, Seed 8, Key **132 = 0x84**). **Korrigierte Reihenfolge:** `27 15 <4 Byte>` -> `67 15` + 8-Byte-Seed (nur wenn Level noch nicht offen), dann `27 16 <132 Byte Key>` -> `67 16`; Erfolg setzt `0x4005A525` per `0x14A110`; NRC 0x24/0x31/0x35/0x36/0x37.
- **F028-Gate 0xDDBC0:** braucht Sessionbyte 0x60 und Level 0x15; sonst interner Zustand F5 -> `0x4C040` -> **NRC 0x7E**. Antwortbau-Mapping F1->0x12, 2->0x13, 4->0x22, F6->0x33.
- **Seed-/Key-Callbacks geklaert (25.12.2026):** `0x433D8` ist eine Tabelle mit zwei Funktionszeigern; die Callbacks sind **BTLD-Code** (`0x1FFE45` = Flash `0x7FE45`). Die Pruefung `0x6D850` -> `0xC1378` -> `0xC12F8` -> `0xC1A00` ist eine **RSA-1024-Signatur mit e=3** ueber einen 16-Byte-MD5-Digest, kein symmetrischer Keycheck. Die fuenf 1024-Bit-Moduli stehen ab Flash `0xE4900`; der private Schluessel liegt nicht in der Firmware. Der 132-Byte-Key ist daher **nicht aus dem Seed berechenbar**. Details: [BTLD-Krypto](docs/btld-crypto-und-shadow-2026-12-25.md).
- **Gateway-Bypass (25.12.2026):** `31 03 F0 28` (Status) und `31 01 F0 28 00` (Stop, Optionsbyte != 0x01) umgehen das Gate in `0xDDBC0`; `31 01 F0 28 01` bleibt an Session 0x60 + Level 0x15 gebunden. Details: [Gateway-Bypass](docs/gateway-bypass-2026-12-25.md). Kein Laufzeittest, 130_008-Bytes fehlen.

## Nachtrag 2026-12-24: Xander-Repo (VCM, Header, RCM, HUD, SWFL-Rollen)

XanderSDK33 hat sein Repo ausgebaut (Commit `2434a803`, 6 Stars, keine Lizenz; Snapshot `references/xander-sdk33-2026-12-24/`). Neu gegenueber unserem Stand:

- **Teardown:** EntryNav 1 ist zweiteilig - steckbares **NVIDIA-VCM** (`900-60852`, eigener Micron-NAND, Sockel Yamaichi `AK 22 15366 FF`) auf einem Baseboard mit SPC5668GVMG (MOST/HUD-Gateway), APiX2 INAP375T, EPM570, CDCE937, THGBM4G6D1KBAIR, W25Q32, ADV7180, TEF7000HN, SAF7741-Klasse, u-blox, HM11PNL, 2x TLF4277.
- **Header-Messung:** C 2x12, B 2x20, A 1x5; **kein async-UART**. C4b/C5o = ~307,7-kHz-Bus (Bursts alle ~8 s), C6o/C7o = MHz-Bus; B20o = 8,2 V (toetet 1,8-V-Adapter), B20b = GND.
- **UDS live:** `10 03` -> `50 03 00 32 01 F4`, `22 F186` -> `03 81`, `27` -> `7F 27 7F`, `31 03 28` -> `7F 31 13`.
- **RCM:** PMC `0x2 -> 0x7000E450`, `0x10 -> 0x7000E400` (von uns gegen Linux `pmc.c` bestaetigt). `0955:7820` ist T20, T30 = `0955:7030/7130/7330`; T20 kennt das klassische Fusee Gelee nicht.
- **HUD:** MOST FBlock `0x82` (HUD_Terminal) als Zeichenflaeche; unsere HMI enthaelt `CPxyHUD_Terminal` u. a. FBlock-Nummer bleibt Xander-Bericht.
- **Firmware:** Xander-Manifest 21 SWFL; SWE-XMLs sind **signiert (RSA-1024/MD5), nicht verschluesselt**; Rollen 225D/225E/225F/22C4/2465/2466/2467/2468/2469/246D/268D aus den XMLs. Unser F101 hat 17 SWFL, Xanders Unit 21, TedWus non-nav 18.
- **Widerspruch:** Xander sagt Tegra 3 (`TEGRA_R19064A`), unsere Dateien nur Tegra-2-Symbole (`tegra2_init_sku_limits`, `libTegra2Renderer.so`, `tegra3*` = 0); Chip-Markung oder RCM-PID `7820` vs. `7030` entscheidet. USB-Gadget-Config: mahmoodali liest `m`, unser Maintenance-Config `not set` (Produktions-APPKERN 246D ist ZV-komprimiert, offen).

Details: [Xander-Analyse](docs/xander-sdk33-analyse-2026-12-24.md); Sicherheitsbefunde gesammelt: [Sicherheitsindex](docs/sicherheitsbefunde-2026-12-24.md).

## Nachtrag 2026-12-25: SecurityAccess ist RSA-signiert, Gateway-Bypass fuer Status/Stop

- **SecurityAccess nicht forgebar:** Die 132-Byte-Antwort auf `27 15` ist eine **RSA-1024-Signatur mit e=3** ueber einen 16-Byte-MD5-Digest. Kette im BTLD: `0x6D850` -> `0xC1378` -> `0xC12F8` -> `0xC1A00` -> `0xC1860` -> `0xC19BC`. Fuenf 1024-Bit-Moduli ab Flash `0xE4900` (Stride 0x8C), jeweils e=3; keine gemeinsamen Faktoren, keine kleinen Faktoren, kein privater Schluessel in der Firmware. Details: [BTLD-Krypto](docs/btld-crypto-und-shadow-2026-12-25.md).
- **Shadow-Deltas:** `0x1FFE45`/`0x1FFB94`/`0x1FB3BB` -> Delta `0x180000` (Code, z. B. Flash `0x7FE45`); die RSA-Tabellen `0x1FAF00` etc. -> Delta `0x116600` (Flash `0xE4900`). Die pauschale Basis `0x1C0000` ist damit praezisiert.
- **Gateway-Bypass:** `0xDDBC0` prueft Session 0x60 + Level 0x15 nur bei Subfunktion 1, Laenge 4, Optionsbyte 0x01. `31 03 F0 28` (Status) und `31 01 F0 28 00` (Stop) laufen gate-frei durch; `31 01 F0 28 01` bleibt gegated. Details: [Gateway-Bypass](docs/gateway-bypass-2026-12-25.md). Kein Gate-freier Weg zu Debug/SSH in allen 59 RID-Handlern und 42 Gateway-Callbacks: [Gate-freie Routen](docs/gate-freie-routen-2026-12-25.md).
- **1-Click-Werkzeug:** `exploit/entrynav1_oneclick.py` (plus `start_oneclick.sh`, `Start-OneClick.command`, `start_oneclick.bat`) macht Discovery -> F101 -> Status -> optional `10 60`/`27 15`/`27 16`/`31 01 F0 28 01`. Ohne Key-Datei laeuft nur der Leseteil. Anleitung: [1-Click](docs/1-click-freund-2026-12-25.md).
- **Weiter offen:** FLIC-Trigger bei 0:00, `/bin/busybox` setuid im Feld, 130_008.003-Bytes, Laufzeittest. Das Root-Passwort ist geklaert (siehe oben).
