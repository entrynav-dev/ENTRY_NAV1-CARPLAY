# 26er EVFS-Bootstrap - Abschlussbericht (2026-12-30)

Fahrzeug: eigener F31 LCI 316d, HU_ENTRYNAV, SW 130.026.001, 23 SVK-Eintraege.
Arbeitsstand: 2026-12-30 02:23 CET. CarPlay ist **nicht installiert**; das
Fahrzeug wurde auf den stabilen Root-/SSH-Zustand gebracht, das Display ist
wieder an.

## 1. Ergebnis

- Der EVFS-Bootstrap wurde am 26er erfolgreich geflasht: F15A akzeptiert,
  EVFS geloescht, 7.403 Bloecke (30.223.318 B) in 1.546,8 s uebertragen,
  CheckMemory `71 01 02 02 01` wie erwartet, Reset.
- Finalisierung erfolgreich: `/var/opt/firewall/switch = 04 86`,
  Stock-`debug_mode_manager-3.9.0` (`85d94a...`) wiederhergestellt,
  Reboot, Root-SSH mit OpenSSH 5.2, Status `debug`, Zustand `final`.
- **Display/Backlight war nach dem Flash aus.** Ursache war residualer
  Flash-/Kommunikationszustand: `flash mode` und insbesondere
  CommunicationControl (`28 01 01`, Rx an/Tx aus) wurden durch den Raw-Flash
  gesetzt und nicht zurueckgenommen. Die HMI lief und rendert die
  iDrive-Oberflaeche nachweislich korrekt (LayerManager- und X-Screenshots),
  blieb aber in `m_eStatusPowerMode=0`; Panel/Backlight blieben aus.
- Nach `flash mode off`, `comm normal` (`28 00`), `DTC on` (`85 01`) und
  Rueckkehr in die Default-Session war das Display sofort wieder an
  (vom Nutzer bestaetigt).
- Der Flasher fuehrt diese Nachbereinigung jetzt automatisch nach dem Reset
  aus (`post_flash_cleanup`). Fuer den bereits geflashten 26er wurde sie
  manuell ueber `scripts/entrynav1_debug_ssh.py --cleanup-modes` ausgefuehrt.
- CarPlay: **nicht installiert**, kein systemd-Dienst, keine Dateien unter
  `/var/local/data/EntryCarPlay`, kein iPhone-Test. Der ACP-Crash des alten
  Payloads wurde analysiert und durch einen NEON-freien Rebuild behoben;
  die sichtbare Videoausgabe braucht weiterhin die HMI-/Layer-Anbindung.

## 2. Flash-Ablauf

| Zeit (CET) | Ereignis |
|---|---|
| 00:48-01:05 | Read-only-Baseline: Gateway `203.0.113.108`, HU `203.0.113.14`, 23 SVK, BTLD `00001ABA`, EVFS `SWFL_00002465_130_026_001`; Spannung 11,78-11,86 V, Motor aus |
| 01:07 | Motor lief, 14,90-14,96 V, ca. 925 U/min; neue GitHub-Pushes `e183c40` und `a81f8a4` geprueft |
| 01:08:19 | Flash gestartet: Spannungs-Gate OK, F15A auto `20 01 08 8a 04 d2 01 00 00 10 00 00 00`, L3-Auth, Preconditions, `10 02` akzeptiert |
| 01:35 | F15A `6E F1 5A`, Erase `71 01 FF00 00`, 7.403 Bloecke in 1.546,8 s, Descriptor, CheckMemory `71 01 02 02 01`, Reset |
| 01:37-01:38 | Boot-SSH nach 61 s auf `203.0.113.60`; Binary `0ed3d47b...` (Patch), Switch `77 02` |
| 01:39-01:41 | Finalize: Switch `04 86`, Stock-Binary `85d94a...`, Reboot, SSH auf `203.0.113.42` nach 78,5 s, Status `debug`, Zustand `final` |
| 01:42-02:20 | CarPlay-Gates und Display-Fehlersuche (Details unten); HU mehrfach neu gestartet, letzte IP `203.0.113.93` |
| 02:20:34 | Residualmodi bereinigt: `flash mode off`, `comm normal 68 00`, `DTC on c5 01`, Energy/Operating Mode `00`; Display kam unmittelbar zurueck |
| 02:21 | Abschluss-Check: `final`, Switch `0486`, Stock-Binary, HMI aktiv, `entry-carplay.service` unbekannt, kein `/var/local/data/EntryCarPlay` |

## 3. Korrekturen am Paket

1. **BTLD-Vergleichsbug:** `lstrip("0X")` machte aus `00001ABA` -> `1ABA`;
   Stage 0 brach ab. Fix: numerischer Vergleich.
2. **Korrupte SWFL:** Das gelieferte `bd7346cf...` hatte einen ungueltigen
   LZMA-Stream (EOPM + nachtraeglicher Header-Rewrite). Ersatz:
   `2e575f98...`, Known-Size-LZMA1 via liblzma/LZMA1EXT, UBI `4ca5737b...`
   identisch, SWE-Descriptor identisch, Streaming-Roundtrip OK, 631 B Padding.
   `bd7346cf...` ist im Flasher gesperrt.
3. **F15A:** automatisch aus dem F101-Header (13 Bytes, `body[4:17]`).
   Am 26er `20 01 08 8a 04 d2 01 00 00 10 00 00 00`; im E-Sys-Trace
   entspricht der F101-Header exakt dem gesendeten F15A-Record.
4. **Spannungs-Gate:** zwei DME-Messungen (OBD 01 42), Abbruch unter 13,0 V.
   Am 26er bei 11,80 V nachweislich vor jeder Session-Aenderung gestoppt.
5. **Post-Flash-Cleanup:** automatisch nach dem Reset; verhindert den
   residualen Flash-/CommControl-Zustand, der HMI/Display dunkel laesst.
6. **NEON-freier Payload:** Der Original-Payload crashte bei ACP mit
   `undefined instruction` (`vmov.i32 q8`, PC `0xa8c34`) auf Cortex-A9 ohne
   NEON. `make MCPU=cortex_a9-neon` (Zig: NEON deaktivieren) baut
   `en1_carplay` ohne NEON; ACP funktioniert danach.
7. **Display-Pipeline:** `width/height/framerate` in den H.264-Caps ergaenzt
   und `fdsrc blocksize` von 1 MB auf 4 KB reduziert; der Testclip laeuft
   damit bis EOS durch. Die physische Sichtbarkeit scheiterte an der
   fehlenden HMI-/Layer-Anbindung (CarPlay-HMI-Plugin nicht im Payload).

## 4. CarPlay-Testergebnisse (ohne Installation)

- `scan`: kein Apple-Geraet (kein iPhone angeschlossen).
- `i2c`: Apple-Chip auf `/dev/i2c-0` `0x10` antwortet (Version bei erstem
  Lauf `03 01 02 00`; nach ACP-Lauf `f6 da e2 d1`).
- `acp` mit altem Payload: `Illegal instruction (core dumped)`.
- `acp` mit NEON-freiem Rebuild: Version `0x03` (2.0B), Protokoll 2.0,
  Zertifikat 908 Bytes, Exit 0.
- Displayclip: Pipeline technisch OK bis EOS; kein Bild auf der HU sichtbar
  (auch nicht mit gestoppter HMI oder mit `nv_omx_videosink`). Der
  LayerManager- und X-Screenshot zeigen die normale iDrive-Oberflaeche.
  Das HMI-Plugin (`EntryCarPlayDW`) bzw. die Layer-Freigabe fehlt.
- Audio, Mikrofon, Touch, Knob und iPhone-Video: nicht getestet.

## 5. Aktueller Fahrzeugzustand

- Root-SSH auf `203.0.113.93` (IP aendert sich bei jedem Boot), Gateway
  `203.0.113.108`; Debug-Status `01`; DLT 3490 offen.
- `/var/opt/firewall/switch = 04 86`; `/bin/debug_mode_manager-3.9.0`
  Stock `85d94a...`, Modus `4750`, `debug_mode_manager status = debug`.
- Display und Backlight sind an (vom Nutzer bestaetigt).
- Kein CarPlay-Dienst, keine CarPlay-Dateien unter `/var/local/data`.
- Der EVFS-Inhalt ist stock bis auf den Debug-Bootstrap; die gepatchte
  EVFS-SWFL bleibt geflasht, das Binary ist wieder das Stock-Binary.
- `entry-carplay.service` ist nicht vorhanden. Der lokale /tmp-Teststand
  ist fluechtig.

## 6. Naechster sicherer Weg (CarPlay)

1. Zuerst HMI-/Layer-Anbindung klaeren: Das Payload hat kein
   `EntryCarPlayDW`-Plugin; Video bleibt sonst unsichtbar. Alternativ auf
   Bench/Referenzgeraet testen, nicht am 26er mit blinden Sinks.
2. Auf dem 26er nichts weiter testen, solange das Display stabil ist.
   Ein erneuter EVFS-Flash ist nicht noetig; der stabile Zustand steht.
3. Fuer einen spaeteren CarPlay-Test zunaechst `scan` mit angeschlossenem,
   entsperrtem iPhone; danach ACP, dann Display/Video/Audio/Touch.
4. Installer-Payload im Repo ist auf den NEON-freien Build
   (`1a48c6c0...`, Manifest 0.1.1) umgestellt; vor einer Service-
   Installation erst die HMI-/Display-Gates loesen.

## 7. Wiederherstellung / Notfall

- Stock-Recovery (nur mit Lader, `--assume-btld` optional bei fehlendem F101):
  `entrynav1_flash_evfs_patch.py --image firmware/stock/swfl_00002465.bin.130_026_001 --expect-sha256 6ed24c... --yes-really-flash`
- Residualmodi jederzeit manuell:
  `python3 scripts/entrynav1_debug_ssh.py --gateway 203.0.113.108 --local-ip 203.0.113.109 --cleanup-modes`
- Falls das Display nach einem Flash dunkel bleibt: nicht an HMI/PWM
  experimentieren, zuerst diese Cleanup-Sequenz ausfuehren.

## 8. Evidenz

- Flash: `logs/stage2-flash-20261230-010819.log`
- Finalize-Check: `logs/stage3-finalize-check-20261230-013446.log`
- Finalize: `logs/stage3-finalize-20261230-013556.log`
- Post-Reboot/Final: `logs/stage6-final-check-20261230-022148.log`,
  `evidence/2026-12-30-final-display-restored.json`
- Cleanup: `logs/flash-cleanup-20261230-022034.log`
- HMI- und X-Screenshot: `evidence/2026-12-30-lm-screen-converted.png`,
  `evidence/2026-12-30-xroot.png`
- ACP (neuer Payload): `logs/stage4-probe-i2c-acp-newpayload-20261230-014850.log`
- Payload-Build: `logs/payload-build-no-neon-clean-20261230-014624.log`
- Bild-/Recovery-Hashes: `logs/valid-image-hashes.log`,
  `logs/rebuild-valid.log`, `logs/stock-recovery-dryrun.log`

## 9. Nachtrag: reduzierte Menüs und Coding-Restore (02:25-02:38)

Nach dem Display-Fix zeigte die HU nur Multimedia, Radio, BMW Services,
Vehicle information und Settings. F101 hatte 22 statt 23 Eintraege:
CAFD `00000DED_003_015_041` fehlte, der EVFS-Eintrag war durch
`TYPE_46_46464646_070_070_070` ersetzt; NCD-Signatur ungueltig; die
Dateien in `/coding` waren die generischen Defaults (aktiver Satz =
Stock-Extrakt). Der EVFS-Flash hatte die fahrzeugspezifische
`/coding`-Ablage und SVK ueberschrieben.

Wiederherstellung aus dem NCD-/CPS-Backup vom 28.12.2026:

1. NCD+CPS per `coding._restore_from_backup` schreiben (alle DIDs 3000..3007,
   Signaturpruefung, CPS, Reset). Ergebnis: F101 23 Eintraege inkl. CAFD,
   NCD-Signatur gueltig, HUTR 00.
2. `/coding`-Dateien aus den NCD-Gruppen rekonstruieren und schreiben:
   3000->HMI, 3001->ExBox, 3002->Audio_System, 3003->Telefon_Telematik_Online,
   3004->System_Adjustment, 3005->APIX_CID; chown coding:coding, 0644, sync, Reboot.
3. Ergebnis: volles Menue (Telefon, Navigation, Kontakte, ConnectedDrive,
   Fahrzeuginfo, Einstellungen) wieder da; Screenshot
   `evidence/2026-12-30-menu-after-coding-files.png`.

Wichtig fuer jeden weiteren EVFS-Flash: Der Roh-Flash ueberschreibt
`/coding` und SVK. Vorher NCD/CPS und `/coding` sichern; nach dem Flash
beides zurueckschreiben. `SetMMFactoryCoding` ist kein Ersatz (es kopiert
generische MMFactory-/Default-Saetze). Der Eintrag fuer SWFL 00002465 ist
in F101 weiterhin der `TYPE_46`-Platzhalter; CAFD und Menue sind wieder
korrekt, die SVK-Reparatur fuer diesen Eintrag bleibt offen (E-Sys/SVK).

Aktueller Zustand: HUTR 00, NCD gueltig, CAFD vorhanden, volles Menue,
Switch 04 86, Stock-Binary, Root-SSH; CarPlay nicht installiert.
IP nach letztem Reboot: 203.0.113.172.

## 10. Nachtrag: Korrektur der Testclip-Evidenz (Display war aus)

Die Aussage in Abschnitt 4, der Testclip sei "nicht sichtbar" gewesen und
die fehlende HMI-/Layer-Anbindung sei die Ursache, ist **nicht belegt**.
Alle Display-/Testclip-Versuche (01:38-02:15) lagen in der Phase, in der
Display und Backlight nach dem Flash aus waren; das Display kam erst um
02:20:34 durch den Cleanup zurueck. Danach gab es keinen Testclip-Lauf mehr.

Belegt ist der GStreamer-Fehler des 01:38-Laufs mit den alten Caps
(`Output caps are unfixed`, `pipeline doesn't want to preroll`). Der
Payload-Exitcode 0 und `304 pictures ... shown` sind kein Sichtbarkeits-
nachweis: Der Payload zaehlt gesendete Frames und beendet sich auch bei
abgebrochenem gst-launch mit 0; das Probe-Skript meldete damals faelschlich
`all passed`, weil es nur den Exitcode pruefte. Das Probe-Skript wertet
jetzt zusaetzlich das GStreamer-stderr aus.

Die physische Sichtbarkeit des Testclips bei funktionierendem Display ist
damit offen. Naechster Test: erneuter 10-Sekunden-Lauf `--show` bei
eingeschaltetem Display (kein iPhone, keine Installation), GStreamer-Log
und X-Fensterliste mitschreiben. Details und QEMU-Grenzen:
`reports/CAR26-TESTCLIP-EVIDENCE-CORRECTION-2026-12-30.md`.
