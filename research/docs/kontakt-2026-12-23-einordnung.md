# Kontaktunterlagen 23.12.2026: Einordnung und Korrekturen

Quelle: 37 Dateien des Kontakts (Spanisch), archiviert unter `references/contact-2026-12-23/`. Keine Datei wurde veraendert; die Texte sind externe Angaben, keine eigene Messung.

## Was neu ist

1. **Die HU des Kontakts (nicht der eigene F31)** meldet F101-Stand **130_008_003**, nicht 130_026_001. Die F101-Antwort der HU (23 Registry-Eintraege) nennt u. a.:
   - HWEL 000019F8 04.02.01
   - FLSL 0000246E 130.08.03, BTLD 00001ABA 130.08.01
   - SWFL 0000245C/D/E 130.08.01; SWFL 0000246D/2465/2466 130.08.03
   - IBAD 0000246A 130.08.03, CAFD 00000DED 03.15.28
   Die lokal extrahierten EVFS/AFS-Binaries stammen aus **130_026_001** (Referenz); die Kontakt-HU meldet **130_008_003**. Fuer 130_008_003 fehlen die Bytes. Aussagen aus 130_026 sind damit Referenzbefunde, keine Messung der HU.
2. **F028 ist ein RID von RoutineControl 0x31**, kein DID. Der Dispatcher `0x16DD0` in `vmostcdcfb` sucht den RID in einer 16-Byte-Tabelle ab `0xA3830`; Eintrag F028 liegt bei `0xA3B90` (Datei-Offset 605072), LE-Worte: `F028`, Start `0x2AE14`, Results/Status `0x2B118`, Stop `0`. Der Stop-Callback ist NULL und wird vom Dispatcher abgelehnt; `debug_mode_manager stop` laeuft ueber den Start-Handler mit Aktivierungswert 0.
3. **Vorgelagerter MCU-Gate:** Im internen HU-Gateway (SWFL 0000245C, Referenz 130_026.001) prueft der F028-Callback vor der Weiterleitung zwei Zustandsbytes: Session `0x60`, Security-Level `0x15`; sonst `0x7E`. Die frueher formulierte Luecke "kein SecurityAccess im Handler" ist damit kein Freibrief: der Schutz sitzt vorgelagert im Gateway/Maincontroller (SWFL 245C/245D/245E), nicht im Linux-Handler. Fuer die Kontakt-HU fehlen die passenden 130_008.001-Bytes.
4. **Maintenance-Initramfs (FLSL 0000246E, Referenz)** hat Telnet (BusyBox telnetd) mit `maintenance.target`, `ifdeb` = 192.0.2.2/24 via DUB-E100/AX88772B; `startGW.sh` nutzt `ifgw`. Kein sshd-Binary in diesem Initramfs. Alles Referenz, nicht die installierte 130_008.
5. **Normales EVFS (130_026.001)** hat sshd (OpenSSH 5.2p1), `sshd.service` in `multi-user.target.wants`, `fw-debug-mode.service` startet `debug_mode_manager automatic`, Firewall debug akzeptiert Port 22 auf `usbDLink0` und `eth0`. udev `usbDLink0` -> `startNET.sh` -> `remote-login.target` (Target-Datei fehlt). `sshd_config`: PasswordAuthentication yes, UsePAM yes, PermitRootLogin nicht explizit gesetzt.

## Bereits eingearbeitet

- `docs/root-ssh-exploit-2026-12-23.md`, `README.md`, `exploit/entrynav1_ssh_exploit.md` und `reports/root-ssh-exploit-2026-12-23.md`: Tabelle ab `0xA3830`, Eintrag `0xA3B90`; die lokal analysierten Bytes sind 130_026.001, die Kontakt-HU meldet 130_008.003; vorgelagertes Gateway-Gate 0x60/0x15 und Stop NULL ergaenzt. Der eigene F31 wurde am 22.12.2026 per ENET read-only gemessen: 130.026.001, HWEL 000019FA 004.003.003 (Runde 16).
- `docs/software-und-zugang.md`, `docs/quellen.md`, `docs/forschungsprotokoll.md`, `docs/hardware.md` und `references/README.md`: Kontakt- und Bavarian-Client-Befunde samt Einordnung eingetragen.
- `docs/mp3-taglib-hmi-2026-12-23.md` bleibt gueltig fuer die Referenz 130_026.001; die Versionsangaben (TagLib 1.9.1, DevIL 1.7.8) sind nicht fuer 130_008.003 gemessen.

## Quellen

- `references/contact-2026-12-23/27b_f101_exact_version_correlation.md` (F101, Versionen, 130_008-Luecke)
- `references/contact-2026-12-23/27a_f028_linux_dispatch_and_permissions.md`, `27d_entrynav_mcu_f028_dispatch_gate.md` (F028, Gate, Stop)
- `references/contact-2026-12-23/26c_entrynav_normal_ssh_and_startup.md`, `26b_entrynav_maintenance_services.md` (SSH, Firewall, Maintenance)
