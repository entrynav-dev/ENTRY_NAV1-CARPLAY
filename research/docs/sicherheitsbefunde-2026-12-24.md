# Sicherheitsbefunde EntryNav 1: konsolidierter Index (24.12.2026)

Alle Befunde sind **statisch** an den Referenz-Extrakten 130_026_001 (EVFS 2465,
AFS 2466, APPKERN 246D, FLSL 246E, AFS-Appdirs) erhoben. Keine Hardware, kein
Test am Fahrzeug, kein Root-PoC. Details stehen in den verlinkten Berichten;
dieses Dokument doppelt sie nicht, es ordnet sie nach Wirkung und Voraussetzung.

## 1. Befund-Tabelle

| # | Befund | Komponente | Wirkung | Voraussetzung | Detail |
|---|---|---|---|---|---|
| S1 | **NEUE NUTZER ANLEGEN (PSM-LPE, unser Favorit)**: `CreateNewUser`/`DeleteUser` bauen `system("/bin/adduser -D %s")`/`system("/bin/deluser %s")` mit dem D-Bus-String, ohne Passwort- oder Caller-Pruefung | `psmd` (Wind River PSM, User=root), D-Bus `com.windriver.PSM`, Pfad `/com/windriver/PSM` | Root-Befehl aus jeder lokalen Shell der erlaubten Dienste | Code als `media`/`udsdiag`/`nav`/`navi`/`hmi`/`hbcom`/`hifituner`/`msr` (Policy `system_local.conf`, `send_path="/com/windriver/PSM"`) | [Alternativen](alternativen-ssh-cve-und-psm-2026-12-24.md) Abschnitt 3 |
| S2 | **Debug-Ports unauthentisch**: 1038 vmostd (root), 3490 dlt-daemon, 20000/20002 HifiTuner, 65200 Trace | Firewall-Profil `fw-debug-mode-v4` | Log-Inject/Control, teils als root | erst **nach F028** erreichbar | ebd. Abschnitt 2 |
| S3 | **F028-Kette**: RoutineControl startet `debug_mode_manager` (setuid root), dieser startet sshd, ASIX-Treiber und Debug-Firewall | `vmostcdcfb` + Gateway 245C | Zugang zu SSH/Firewall | Gateway-Gate Session 0x60 + Security-Level 0x15 | [Root-/SSH-Kette](root-ssh-exploit-2026-12-23.md) |
| S4 | **Root-Hash** `[REDACTED-ROOT-HASH]` (DES, 13 Zeichen) in 130_016/130_026 | `/etc/shadow` | SSH-Root-Login bei Klartext | Hash nicht geknackt; 010_006_019 hatte MD5 mit Klartext `[REDACTED-PASSWORD]` | ebd. |
| S5 | **OpenSSH 5.2p1**: kein Auth-Bypass, keine Pre-Auth-RCE | `sshd` | nur User-Enum (CVE-2018-15473, wertlos) und DoS-CVEs | Login bleibt Passwort | [Alternativen](alternativen-ssh-cve-und-psm-2026-12-24.md) Abschnitt 1 |
| S6 | **Medien-Parser**: FLIC-OOB in flxdec 0.10.31 (CVE-2016-9634/35/36), qtdemux-Overflow (CVE-2024-47537-Muster) | GStreamer-0.10-Plugins | DoS belegt; Code-Exec nur statisch denkbar | Datei per USB an den Media-Pfad | [FLIC](flic-dos-pruefung-2026-12-24.md), [MP4-PoC](poc-frag-mp4-2026-12-23.md) |
| S7 | **Bibliotheks-CVEs**: expat 2.0.1, libxml2 2.7.7, libpng 1.2.50, OpenSSL 1.0.1c, TagLib 1.9.1, libexif, Matroska | AFS/EVFS | Bibliotheks-Ebene, Pfad nicht belegt | jeweiliger Parser-Pfad | [CVE-Bericht](cve-medien-bibliotheken-2026-12-24.md) |
| S8 | **PwnKit-Fingerprint**: `/usr/bin/pkexec` 0.97, setuid, ohne argc<1-Pruefung | polkit | LPE, wenn auslösbar | kein lokaler/USB-Weg belegt | ebd. |
| S9 | **RCM/Fusee Gelee** (CVE-2018-6242): BootROM-Bug vor Secure Boot | Tegra BootROM | Codeausfuehrung mit physikalischem USB-Zugang | USB0 am VCM, RCM-Strap/PID | [Xander-Analyse](xander-sdk33-analyse-2026-12-24.md) Abschnitt 4 |
| S10 | **Andream-Box**: Root ohne Passwort, Firmware unsigniert (nur MD5/CRC32) | Fremdgeraet SPHE8388 | voller Root auf der Box, Reflash moeglich | 3,3-V-UART an ttyS0 oder U-Boot | [Xander-Analyse](xander-sdk33-analyse-2026-12-24.md) Abschnitt 7 |
| S11 | **earlystarter/`kmem`** (Hypothese): Tabelle nennt `/dev/mem` 0640 Gruppe `kmem`; udev setzt gleiche Rechte; Gruppe enthaelt `browser`; Maintenance-Config ohne `STRICT_DEVMEM` | EVFS `earlystarter`, udev-Regel | Kernel-Speicherzugriff denkbar | Browser-Dienst laeuft? udev aktiv? Produktions-Config? nicht geprueft | [Xander-Analyse](xander-sdk33-analyse-2026-12-24.md) Abschnitt 7 |
| S12 | **`/bin/busybox` setuid root** laut FIS (Mode 104755; `/bin/su` ebenso), BusyBox 1.18.4 mit `FEATURE_SUID`/`FEATURE_SUID_CONFIG`; `/etc/busybox.conf` fehlt, `/etc/passwd` liegt in derselben mode-Gruppe | EVFS `/bin/busybox` | **Wenn im Feld aktiv: trivialer Root via `busybox sh`/`su`**, ohne PSM und ohne F028 | im Feld zu pruefen (FIS-Modus ist Soll, kein Laufzeitnachweis) | dieses Dokument, Abschnitt 5 |
| S13 | **systemd1 per D-Bus ohne polkit**: systemd 44 (ohne PAM/polkit) nimmt `StartUnit` an; `system_local.conf` erlaubt `send_path="/org/freedesktop/systemd1"` fuer `media` (Z. 33), `msr` (Z. 11), `lifecycl` (Z. 175) und `send_destination` fuer `udsdiag` (Z. 94) | systemd PID1 (root) | Start beliebiger root-Units -> Root-Pfad | Code als einer dieser vier Benutzer | dieses Dokument, Abschnitt 5 |

## 2. Was das fuer den Zugang bedeutet

- **Kein Pre-Auth-Weg bekannt.** ENET/HSFZ ist reine Diagnose (UDS); am
  Fahrzeug waren 22/23/3490 refused (Runde 16). Die Debug-Ports oeffnen erst
  mit F028, und F028 haengt am Gateway-Gate 0x60/0x15.
- **Der kuendeste Kette ist S1 (neue Nutzer anlegen)**: `psmd` laeuft als root,
  nimmt `CreateNewUser`/`DeleteUser` ohne Passwort und ohne Caller-Pruefung an
  und baut daraus `system("/bin/adduser -D %s")`. **Wir wollen diese Luecke
  nutzen, falls sinnvoll** - sie ist der praktikabelste Weg von einer lokalen
  Shell als `media`/`udsdiag`/`nav`/`hmi` zu root und braucht kein Passwort.
  Sie schreibt allerdings `/etc/passwd`, `/etc/shadow` und `/etc/group`, die
  FIS-getrackt sind (MD5, kein Auto-Restore, nur DTC) - das ist der Preis.
- **Erst S12 klaeren**: Ist `/bin/busybox` im Feld wirklich setuid root (FIS
  Mode 104755), ist der Root-Zugriff trivial (`busybox sh`) und S1 nur noch
  Reserve. Bis dahin bleibt S1 der Favorit.
- **RCM (S9) ist der einzige Weg, der Secure Boot umgeht** - aber er braucht
  physischen Zugang zum VCM (Chip-Markung, Pinout, USB0) und ist ungetestet.
  Tegra-2-Caveat beachten (siehe Xander-Analyse Abschnitt 4).
- **Andream (S10) ist nicht EntryNav**: ein eigenes Geraet, nicht auf MOST,
  kein HUD-Weg; fuer den HU-Root irrelevant, aber ein lehrbares Beispiel
  (root-frei, unsignierte MD5-Firmware).

## 3. Reihenfolge fuer eine Bench

1. S12 zuerst am Geraet pruefen (`ls -ln /bin/busybox /bin/su`, `busybox sh`),
   dann S1 lokal testen: `dbus-send` an `/com/windriver/PSM` mit `userName =
   "x; id"` als `media`-Benutzer, Backup vorher. Ergebnis: root oder nicht.
2. S2 nach F028 nur lesen: Ports 1038/20000/20002 anbinden, Protokoll dumpen.
3. S4 weiter mit gezielten Masken (EntryNav-/Marelli-Muster), keine
   Vollraum-Suche.
4. S6 nur offline/QEMU: Heap-Layout, GOT-Ziele, Info-Leak; kein USB-Test am
   Alltagsauto.
5. S9 erst mit bekanntem VCM-Pinout und RCM-PID; `fusee-launcher-new` mit
   `--skip-smash` bei T20, klassischer Ablauf bei T30.

## 4. Abgrenzung

Nichts in diesem Dokument ist eine Anleitung fuer das Alltagsauto. Die
Befunde sind statische Lesarten unserer eigenen Extraktionen; kein PoC wurde
gegen die HU, das Gateway oder die Andream-Box ausgefuehrt. `0pen0wn` ist ein
Trojaner, kein Exploit (siehe Alternativen-Bericht).

## 5. Neue Nutzer anlegen (S1) - warum wir sie nutzen wollen

**Der Wunsch des Auftraggebers: diese Luecke nutzen, falls sinnvoll. Sie ist
sinnvoll, weil sie ohne Passwort, ohne F028 und ohne Gateway-Gate auskommt.**

- **Weg**: lokale Ausfuehrung als einer der Dienste, die
  `send_path="/com/windriver/PSM"` duerfen (`media`, `udsdiag`, `nav`, `navi`, `hmi`,
  `hbcom`, `hifituner`, `msr`, `pia`, `coding`, `speech`, `lifecycl`,
  `shredder`). Dann `dbus-send --system --print-reply --dest=com.windriver.PSM
  /com/windriver/PSM com.windriver.PSM.CreateNewUser string:"x; <befehl>"`.
  Kein Polkit, keine Authentifizierung im Handler.
- **Wirkung**: `psmd` (User=root) ruft `system("/bin/adduser -D %s")` bzw.
  `system("/bin/deluser %s")`; der String landet ungeprueft in der Shell.
  Root-Befehl in einem Aufruf. `DeleteUser` ist der passende Aufraeum-Pfad.
- **Preis (FIS)**: `/etc/passwd` (Mode 100644, MD5-Hash `PmUVRrfzMhU6O1+RRKPMDQ==`),
  `/etc/shadow` (100400, `QAzmNwCXPqntSbxaXr3lXg==`), `/etc/group` (100644,
  `Bbkxl+pAkJujm3V+3VIU1Q==`) sind FIS-getrackt.
  `FisAction=/usr/sbin/default_action` setzt DTC/Signale, stellt die Dateien aber **nicht**
  automatisch wieder her. `/etc/psm.conf` und `/etc/sudoers` sind nicht
  getrackt. Der fruehere Satz "kein Datei-Write, damit nicht vom FIS-Scan
  betroffen" war falsch.
- **Voraussetzung**: lokaler Foothold als einer dieser Benutzer. Der Media-
  Parser-Weg (S6) ist der naheliegendste Kandidat, liefert aber noch keinen
  Code-Exec. **S12 (busybox setuid) wuerde S1 ueberfluessig machen** - erst
  klaeren.
- **systemd1 als zweiter Root-Pfad (S13)**: systemd 44 ist ohne PAM/polkit
  gebaut; `system_local.conf` erlaubt den Aufruf von
  `/org/freedesktop/systemd1` fuer `media`, `msr`, `lifecycl` und `udsdiag`.
  `StartUnit` auf eine root-Unit ist damit ein zweiter Weg aus derselben
  lokalen Shell. Statisch, ungetestet.
- **Gateway-Gate und SecurityAccess** (S3) sind fuer S1 nicht noetig. Wer
  F028 fuer die Debug-Ports will, braucht die Reihenfolge `10 60`,
  `27 15 <4 Byte>`, `27 16 <132 Byte>`, `31 01 F0 28 01` (Details:
  [Gateway-Gate/SecurityAccess](gateway-gate-und-securityaccess-2026-12-24.md)).
