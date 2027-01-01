# Gesamtstand F31 CarPlay / EntryNav 1 - 25.12.2026

Dieses Dokument ist der Einstieg in das gesamte Projekt. Die Wissensbasis im
Installer bindet zusaetzlich alle Einzeldokumente unter `docs/` ein.

> **Nachtrag 26.12.2026 - Installer 0.7.0, experimenteller HUTR=0-/FLIC-Fallback:**
> Der Installer kann jetzt selbst eine FLIC-USB-Datei mit seinem SSH-Public-Key
> bauen, den Root-Stage/sshd/ASIX-Pfad anstossen und danach ueber den normalen
> SSH-Key-Weg installieren. Der Softwareschritt ist unter qemu auf dem
> gst-launch/decodebin2-Bench und mit gemocktem Root-Stage belegt; der echte
> `vmostAuxInUSB`-Lauf und jede Hardware-Pruefung fehlen weiterhin. Kein
> CarPlay-Bild-/HMI-Ergebnis, kein Hardware-Erfolg. Details:
> [Release Notes 0.7.0](INSTALLER-0.7.0-RELEASE-NOTES-EN.md),
> [HUTR=0-Leitfaden](CARPLAY-GUIDE-EN.md) und
> [FLIC-Abschlussplan](FLIC-COMPLETION-PLAN-2026-12-26.md).

## 1. Auftrag und aktuelles Ergebnis

Ziel ist ein benutzbares Programm mit Oberflaeche, das auf dem eigenen BMW F31
(2018, 316d, EntryNav 1, `HU_ENTRYNAV`, Karte ROUTE, SW 130.026.001) CarPlay
installiert. Voraussetzung sind die zwei Adapter:

- Auto-Seite: DUB-E100 (`2001:3c05`) oder AX88772B (`0b95:772b`) an der
  USB-Datenbuchse der Headunit.
- Laptop-Seite: Ethernet-Adapter.
- Optional fuer Diagnose und automatischen Neustart: OBD2-auf-Ethernet-Kabel
  mit eigener Laptop-Schnittstelle (169.254.x.x).

Das Hauptprodukt liegt in `installer/`. Es kann bereits:

- die zwei Adapter und den Laptop erkennen, 192.0.2.1/24 setzen und die
  Headunit unter 192.0.2.2 auf SSH 22, DLT 3490, 3804 und 3806 pruefen;
- sich per SSH als `root` verbinden (Debug-Modus), ein Installer-Schluesselpaar
  erzeugen und den oeffentlichen Schluessel in `/root/.ssh/authorized_keys`
  installieren; alternativ das Root-Passwort ueber einen SSH-ASKPASS-Weg nutzen;
- im Hybrid-Feldmodus (nur DLT 3490 offen) nach einem Headunit-Neustart im
  Boot-Race-Fenster den Root-Zugang per DLT-Injection herstellen: libc-Leak,
  temporaerer Root-Hash, Debug-SSH, Installer-Schluessel,
  Hash-Wiederherstellung und Neustart von `LayerManager.service`;
- optional ueber OBD2/ENET F101/F028 lesen und im Zwei-Schnittstellen-Betrieb
  die Headunit per UDS `11 01` neu starten; sind weder SSH noch DLT offen,
  versucht der Installer einen Stock-Boot-Race ohne vorherige
  Portbestaetigung;
- fuer Laptops mit nur einem Ethernet-Port einen Ein-Port-Modus: OBD2-Kabel
  zuerst am selben Port, dann Kabel auf den mittleren USB-Adapter umstecken
  und installieren; der Installer legt dafuer `192.0.2.1/24` und
  `203.0.113.253/16` auf dieselbe Schnittstelle und wartet auf den
  manuellen Headunit-Neustart;
- Firmware, Pfade, ALSA-PCMs, GStreamer, vMOST, /tmp-Ausfuehrbarkeit, freien
  Platz und Schreibrechte vorpruefen;
- ein tar-Backup der vorhandenen CarPlay-Dateien remote und lokal anlegen;
- die EntryNav1-HAL, den Supervisor, das Cleanup-Skript und die systemd-Unit
  hochladen und per SHA-256 verifizieren;
- den Dienst `entry-carplay.service` einrichten, starten, testen und
  zurueckrollen;
- die vollstaendige Wissensbasis mit Markdown-Anzeige, Suche und Dokumentliste
  im Browser darstellen.

Status: Die Oberflaeche und der Demo-Ablauf sind automatisiert geprueft. Die
EntryNav1-HAL ist unter qemu gestartet und die Kette bis zur
Kommandoausfuehrung ist im Media-Stack (FLIC) offline reproduziert. Zusaetzlich
ist der DLT-Weg unter qemu mit den echten 130.026.001-Binaries in einem
frischen Prozess bis zur Root-Kommandoausfuehrung reproduziert; fuer ein
laufendes HMI ist der DLT-Overflow nicht sicher, der Installer nutzt deshalb
den Boot-Race nach einem Neustart. **Auf einer echten Headunit wurde weder
die HAL noch der Installer ausgefuehrt.** Das Installationsziel ist deshalb
als "ungetestet auf Hardware" markiert. Der OBD2-ECUReset (`11 01`) ist
statisch belegt, aber nicht am Fahrzeug getestet. Der RSA-Verifier fuer
F028 wurde geprueft und ist nicht forgebar; ohne Hybrid-Feldmodus (HUTR=1)
und erkannten USB-Adapter bleibt der experimentelle FLIC-Fallback (Installer
0.7.0; Software/qemu belegt, Hardware offen).

## 2. Fahrzeug und Ausgangslage

| Punkt | Wert |
|---|---|
| Fahrzeug | BMW F31 LCI 316d, 2018 |
| Headunit | EntryNav 1, `HU_ENTRYNAV`, Magneti Marelli, NVIDIA Tegra 3, Linux/GENIVI, ARMv7-A hard-float |
| Karte | ROUTE |
| Headunit-SW | 130.026.001 |
| HWEL | 000019FA 004.003.003 |
| BTLD | 00001ABA 130.026.001 |
| FLSL | 0000246E 130.026.001 |
| CAFD | 00000DED 003.015.041 |
| Root-Hash | `[REDACTED-ROOT-HASH]` (DES-crypt, Salt `/i`) in 130_016 und 130_026; alter 010-Stand hatte MD5-crypt mit Klartext `[REDACTED-PASSWORD]` |
| SSH-Hostschluessel | in `references/ssh-host-keys-2026-12-23/`; alle bekannten EVFS-Staende gleich |
| Headunit-USB-Ethernet | `usbDLink0`, HU 192.0.2.2, Laptop 192.0.2.1/24 laut `startNET.sh` |
| Gateway (ENET) | 203.0.113.108; HSFZ/UDS TCP 6801; Diagnoseadresse HU 0x63 |

ENET-Read-only funktioniert (Gateway finden, F101, F028-Status, DTC). Das
ist kein Root-Zugang. Die Details stehen in
[runde-16-enet-live-2026-12-22.md](runde-16-enet-live-2026-12-22.md) und
[gateway-gate-und-securityaccess-2026-12-24.md](gateway-gate-und-securityaccess-2026-12-24.md).

## 3. Adapter und Netz

- Der Auto-Adapter muss laut Forenhinweisen vom Typ DUB-E100 oder AX88772B sein;
  er haengt an der USB-Datenbuchse der Headunit, nicht am OBD-/ENET-Port.
- Der Laptop bekommt eine feste IP 192.0.2.1/24. Ein Default-Router wird
  nicht gesetzt, damit WLAN und Internet unberuehrt bleiben.
- Der Installer bevorzugt echte `en*`-Ethernet-Interfaces, zeigt aber alle
  Interfaces an. WLAN wird nicht als CarPlay-Interface konfiguriert.
- Der fruehere Test mit einem AX88772B in der Armlehne ergab keinen Link; ein
  USB-Stick im selben Port funktionierte. Das ist ein Hardwarebefund und kein
  Beleg gegen den Adaptertyp generell. Siehe
  [00_SERVER-UEBERGABE-2026-12-23.md](00_SERVER-UEBERGABE-2026-12-23.md).

## 4. Zugangswege - belegter Stand

### 4.1 Debug-SSH (Port 22) - derzeitiger Schreibweg des Installers

- Im Debug-Modus startet `sshd` (OpenSSH 5.2p1) und die Debug-Firewall oeffnet
  22, 1038, 3490, 20000/20002, 65200 auf `usbDLink0` und `eth0`.
- `sshd_config`: `PasswordAuthentication yes`, `UsePAM yes`,
  `PermitRootLogin` Default. Alle Nicht-root-Konten sind gesperrt.
- Der Installer erzeugt ein RSA-2048-Schluesselpaar, pinnt den bekannten
  Hostschluessel (`StrictHostKeyChecking=yes`), nutzt Legacy-KEX
  `diffie-hellman-group14-sha1` und `ssh-rsa` und kopiert den oeffentlichen
  Schluessel nach `/root/.ssh/authorized_keys` (dafuer wird `/home` kurz
  remountet, weil `/root` ein Symlink auf `/home/root` ist).
- Ist der Schluessel nicht installierbar, bleibt der Root-Passwort-Login als
  Fallback; das Passwort bleibt nur im Speicher des laufenden Programms.
- Der private Schluessel liegt lokal unter
  `~/.f31-carplay-installer/ssh/id_rsa` (Modus 0600).

Der Debug-Modus ist im Feld normalerweise aus. Ein gate-freier UDS-Weg, ihn
einzuschalten, ist nicht belegt: F028-Start (`31 01 F0 28 01`) ist im Gateway
an Session 0x60 und Security-Level 0x15 gebunden. Gate-frei sind nur Status
und Stop. Ein Bypass ueber Optionsbyte oder Subfunktion 3 startet debug nicht.
Siehe [gateway-bypass-2026-12-25.md](gateway-bypass-2026-12-25.md) und
[gate-freie-routen-2026-12-25.md](gate-freie-routen-2026-12-25.md).
Warum der sshd-Link im Image im Feldmodus trotzdem aus ist und welche Werte
in `/var/opt/firewall/switch` gelten, steht in
[SSH-FREIGABE-ABGLEICH-2026-12-27.md](SSH-FREIGABE-ABGLEICH-2026-12-27.md).

### 4.2 Hybrid-Feldmodus und DLT 3490

- `debug_mode_manager` liest im automatischen Modus `/var/opt/firewall/switch`
  und bei Feldzustand die Coding-Gruppe 4, Offset 0x0B. Wert 1 bedeutet
  Hybrid-Feldmodus: `firewall-field-hyb.service`, ASIX-/Edimax-Module und
  Ports 3490, 3804, 3806 auf `usbDLink0`. SSH bleibt aus.
- Der Wert heisst in den Scripts HUTR/HURT (`System_Adjustment`, Offset
  0x0B, Positivwert 0x01). In der Referenz 130.026.001 ist er 0x01, ebenso in
  `/coding/default`, `/coding/MMFactory`, 130_016.001 und 010_006.019. Bei 1
  laden ASIX-/Edimax-Module und die Hybrid-Firewall; 0 ergibt reines
  Feldprofil. Die konkrete Fahrzeug-HU ist nicht gelesen; F101 liefert den
  Wert nicht, Laufzeiterkennung ist der Porttest auf 3490.
- UDS-Schreibwege fuer MMFactory-Coding (`2E 40 21 01/00`) und F028-Start
  verlangen beide Session 0x60 + SecurityLevel 0x15. Es gibt keinen
  gate-freien Coding- oder Debug-Schalter; die uebrigen DIDs schreiben nur
  RAM. Details zu HUTR und den Gates: `research/` und die Agenten-Auswertung
  vom 25.12.2026 (Adressen `0xAB10`, `0x14AD18`, `0xDDCB8`).
- `debug_mode_manager start` schreibt den Debug-Key
  (`617*(rand()%105)+541`; 541 allein gilt als Feld) nach
  `/var/opt/firewall/switch` (0600, `/var` ist persistent). `automatic`
  liest ihn beim Boot und aktiviert Debug erneut. Debug bleibt also ueber
  einen Headunit-Neustart erhalten. F028-Start ist der einzige UDS-Aufruf von
  `debug_mode_manager start`; Debug oeffnet SSH 22, DLT 3490 und die
  Debug-Ports.
- `dlt-daemon` 2.9.0 laeuft als `logging` (UID 2009), ist ohne Authentisierung
  erreichbar und beantwortet Control-Anfragen (GET_DEFAULT_LOG_LEVEL,
  GET_LOG_INFO). Das ist unter qemu mit der echten ARM-Binary belegt.
- **Kein Codeexec durch CVE-2020-36244:** Die als CVE-2020-36244 bekannte
  Ringbuffer-Ueberlaufstelle wird ueber den TCP-Pfad nicht erreicht. Der
  TCP-Handler verarbeitet nur Control-Nachrichten; der verwundbare Push kommt
  aus lokalen FIFO-Nachrichten oder internen Antworten. Zusaetzlich ist die
  Schrittweite 500000 Byte, waehrend eine DLT-Nachricht auf 65535 Byte
  begrenzt ist. Ein oeffentlicher PoC existiert nicht.
- Weitere DLT-CVEs (CVE-2020-29394, CVE-2022-39836/39837, CVE-2022-31291,
  CVE-2022-36321) betreffen Datei- oder Config-Parser. Ein OOB-Read bei zu
  kurzem GET_LOG_INFO ist ein DoS-/Info-Leak-Kandidat, kein Root.
- Der Installer erkennt 3490. Weil das zweite Display auf einem laufenden
  HMI bereits offen ist, verlangt er einen Headunit-Neustart und injiziert
  erst nach dem frischen LayerManager-Start (Boot-Race) in DLT 3490.

- **Nachtrag 25.12.2026 (spaeter):** Der TCP-Pfad ist nicht auf Control-Nachrichten
  beschraenkt. Service-IDs >= 0xFFF werden als DLT-Injection an lokale Kontexte
  zugestellt. Der Root-Prozess `LayerManagerService` (APID `LMSA`, CTID `LMSC`)
  empfaengt `0x1000..0x1004`; `0x1001` schreibt unbegrenzt in ein 2048-Eintraege-
  Array und ueberschreibt das folgende X11-`Display` (`wire_vec`-Slot). In qemu
  wurde damit Kontrollflusskontrolle (SIGSEGV bei `0xdeadbeee`) belegt.
  Inzwischen ist die Kette unter qemu vollstaendig: Ein gefaktes
  `DltContextData` mit `handle = &strlen@got` laesst
  `dlt_user_log_write_finish` den libc-Zeiger als CTID loggen; daraus folgen
  libc-Basis und `system()`. Der Wire-Slot wird auf `system()` gesetzt, das
  Kommando steht am Display-Anfang. Ein Root-Kommando lief im qemu, der
  Dienst und weitere DLT-Injections blieben intakt. Ein qemu-Preopen-Test
  zeigte: Ist das zweite Display schon offen, trifft der 0x1001-Overflow
  einen anderen Heap-Chunk und der Dienst stirbt. Der Installer nutzt den
  Weg im Hybrid-Feldmodus deshalb nur im Boot-Race nach einem Neustart.
  Auf Hardware sind Kette und Boot-Timing nicht getestet. Details:
  [dlt-injection-2026-12-25.md](dlt-injection-2026-12-25.md).

Die Quellen zu dieser Analyse stehen in Abschnitt 10. Die Aussagen sind an
den vorliegenden 130.026.001-Binaries statisch und unter qemu geprueft, nicht
auf der Headunit.

### 4.3 Weitere offene Ports im Hybrid-/Feldprofil

Im Hybrid-Profil sind zusaetzlich diese TCP-Ports nicht interfacegebunden:
59524, 36682, 47925, 43100 (conn-static-input), 41984, 39370, 56366, 38707,
40440, 46329, 52668, 38559 (navigation-input), 48925 (speech-input), 3804
(UDP/TCP, HiQNet) und 3806. Analyse vom 25.12.2026:

- Die 13 High-Ports sind **dynamische MoCCA-DSI-over-TCP-Ports**; der Code
  bindet mit Port 0 (`bind(addr, 0)`) und fragt den zugewiesenen Port ab.
  Die Firewall-Zahlen sind der Stand eines Referenzboots. Keine
  Authentisierungspruefung in den DSI-Bibliotheken gefunden; welche Methoden
  erreichbar sind, ist nicht enumeriert. `HBSpeech.service` laeuft als root.
  Das ist offen und braucht eine Live-Messung (`ss -lntp`).
- 3804 und 3806 gehoeren zu `eq_tool.service` (`User=audio`,
  `/opt/system/bin/EQ_tool-1.0.3`), nicht zu dmsserver. 3804 ist HiQNet;
  3806 ist ein EQ-Download-Listener (`system("zip -r /tmp/eqdata.zip
  /usr/share/eqdata")` mit konstantem String, kein RCE). Ein Schreibzweig
  ist nicht ausgeschlossen, aber nicht belegt.
- Es gibt derzeit **keinen belegten Root-/Codeexec-Weg** ueber diese Ports.

Details: [highports-und-eq-2026-12-25.md](highports-und-eq-2026-12-25.md).

### 4.4 ENET/F028 und SecurityAccess

- F028-Start braucht Session 0x60 und Security-Level 0x15.
- Der Key fuer `27 16` ist eine RSA-1024-Signatur mit e = 3 ueber einen
  16-Byte-MD5-Digest; der private Schluessel ist nicht in der Firmware.
- Fuenf oeffentliche Moduli sind bekannt; sie sind nicht faktorisierbar und
  teilen keine Faktoren. Ein symmetrischer oder aus dem Seed ableitbarer Key
  existiert nicht.
- **Verifier vollstaendig geprueft (26.12.2026):** rohe RSA-1024 mit e=3,
  Ergebnis-Count exakt 4, Vergleich aller 16 Digest-Bytes; kein PKCS#1-
  Padding und keine e=3-Luecke. Hash: `MD5(request4 || 00 00 1A BA || seed8)`.
  Level 0x15 nutzt Selector 5/Modul 3 (BTLD `0xC12F8`), der 4-Byte-Wert ist
  die BTLD-ID `00001ABA`. Der Perfect-Cube-Fall hat etwa 2^-85
  Wahrscheinlichkeit; Replay braucht einen gueltigen Response. Die Signatur
  ist ohne privaten Schluessel nicht forgebar
  (`research/f028-crypto/README.md`).
- F028-Status und Debug-Stop sind gate-frei; F021 PersistencyClear und 0209
  sind weitere UDS-Handler, aber keine belegten Debug-/SSH-Schalter.
- Der fruehere 1-Click-Ablauf (`F31-CarPlay-Crack.py`) bleibt als
  Diagnosewerkzeug fuer ENET vorhanden. Er installiert kein CarPlay.
- Nach einem F028-Start oeffnet die Debug-Firewall 1038 (vmostd, root),
  20000/20002 (HifiTuner) und 65200. vmostd ist eine unauthentische Root-RPC,
  aber ohne direkten exec-/Dateischreibpfad (nur feste IOCTLs, Plugins und
  App-Konfiguration nur beim Start). Die HifiTuner-Lab-Listener starten nur
  auf Abruf. Auch dort ist bisher kein direkter Root-Weg belegt.

Details: [btld-crypto-und-shadow-2026-12-25.md](btld-crypto-und-shadow-2026-12-25.md),
[gateway-bypass-2026-12-25.md](gateway-bypass-2026-12-25.md).

### 4.5 Medienweg (FLIC, CVE-2016-9634/9635/9636)

- GStreamer 0.10.31 in der Referenz-AFS enthaelt die verwundbare
  `flx_decode_delta_fli`-Stelle. Unter qemu-arm-static ist die Kette
  OOB-Write -> GOT-Overwrite (`memcpy@got` -> `system`) -> Kommandoausfuehrung
  im Media-Prozess reproduziert.
- Der Media-Dienst `mm_MMP.service` laeuft laut Unit als `root`;
  `mm_auxin_usb13.service` als `media`. Welcher Dienst eine USB-Datei
  tatsaechlich oeffnet, ist nicht auf Hardware gemessen. ASLR und Heap-Layout
  auf der HU sind unbekannt.
- Der Generator liegt in `exploit/flic_poc.py`, der Bench in
  `exploit/flx_bench.sh`, die Doku in
  [flic-exploit-2026-12-25.md](flic-exploit-2026-12-25.md).
- Neuer Stand 26.12.2026 (unter qemu, nicht auf Hardware): `height=0`
  schreibt absolut in die feste non-PIE Main-GOT; `g_free@got -> abort@plt`
  beendet den Media-Pfad direkt und ueber `decodebin2`. Ein dynamischer
  Resolver-Trick fand `__libc_system` ohne Libc-Basis, das
  Aufrufargument ist aber noch nicht angreiferkontrolliert. Offen sind
  zudem der USB-Media-Trigger/Indexierung einer `.mp4`-benannten FLIC-Datei,
  der ASLR-Status der HU und die echte PSM-/sshd-/iptables-Kette. Kein
  fertiger Stock-Root-PoC; Restaufwand 1 Bench-Session plus 1-2 Tage bei
  aktivem ASLR. Details:
  [flic-stock-2026-12-25.md](flic-stock-2026-12-25.md).
- Dieser Weg braucht eine Datei auf einem USB-Medium, nicht die zwei
  Ethernet-Adapter; er ist deshalb nicht der Hauptpfad des Installers.

### 4.6 Lokale Rechteausweitung

- FIS-Soll im Rootfs: `/usr/bin/pkexec` Mode 104755, Version 0.97
  (PwnKit, CVE-2021-4034); `/bin/busybox` Mode 104755; `/bin/su`,
  `/bin/debug_mode_manager-3.9.0`, `/bin/SetMMFactoryCoding`, `/usr/bin/msr`.
- PwnKit ist ab lokalem Codeexec als `logging` oder einem anderen
  unprivilegierten Benutzer mit hoher Wahrscheinlichkeit ein Root-Weg;
  Voraussetzung ist lokale Ausfuehrung. Der Test unter qemu-user war nicht
  aussagekraeftig (setuid/execve-Verhalten). Fuer `busybox sh` gilt: ash/sh/hush
  droppen auf ruid/rgid; nur wenige Applets sind `_BB_SUID_REQUIRE`.
- PSM-LPE: D-Bus `com.windriver.PSM` ruft in `CreateNewUser`/`DeleteUser`
  `system("/bin/adduser -D %s")` ohne Aufruferpruefung; erreichbar fuer
  bestimmte Benutzer. Braucht ebenfalls lokalen Codeexec.
- `/bin/busybox cxx` usw. wurden nicht als generischer Root-Pfad belegt.

### 4.7 Root-Passwort

- Der DES-Hash `[REDACTED-ROOT-HASH]` wird seit 25.12.2026 mit einer GPU-Maske
  (`-1 ?l?u?d`, 7 Zeichen) getestet; sie lief 100 % durch und blieb ohne
  Treffer (Ende 25.12.2026, 20:17). Fruehere rockyou-/Regel-/
  8-Zeichen-Masken und hashes.com-Suchen blieben ohne Treffer.
- Sobald ein Klartext gefunden ist, kann der Installer ihn optional
  automatisch probieren; bis dahin fragt die Oberflaeche das Root-Passwort
  nur dann ab, wenn SSH 22 offen ist.

### 4.8 OBD2/ENET: ECUReset und Stock-Boot-Race

- Ein optionales OBD2-auf-Ethernet-Kabel am Laptop erreicht das Gateway
  ueber UDP 6811 (Discovery) und HSFZ auf TCP 6801. F101 und F028-Status
  sind gate-frei; F028-Start bleibt an 0x60/0x15 gebunden. Der Installer
  liest F101/F028 und kann die HU per UDS `11 01` (ECUReset) neu starten.
- SID 0x11 hat im HU-Gateway 245C einen eigenen Handler ohne Session- oder
  Security-Pruefung (Record `0x148C28` -> Handler `0x14C7F8`); `11 01`
  liefert `51 01`. Im EntryNav-SGBD ist das `STEUERGERAETE_RESET`. Statisch
  belegt, am Fahrzeug nicht getestet; offen ist, ob die gesamte HU
  (Tegra/Linux) oder nur der Gateway-/MCU-Teil neu startet.
- Der Installer nutzt den Reset fuer den Hybrid-Boot-Race (automatischer
  Neustart statt Handarbeit) und fuer den Stock-Versuch, wenn zunaechst
  weder SSH noch DLT offen sind. Der Stock-Versuch wartet direkt auf DLT
  3490 und den frischen LayerManager-Start; er kann nur greifen, wenn die
  HU im Hybrid-Feldmodus bootet (HUTR=1) und der USB-Adapter im Boot erkannt
  wird. Andere gate-freie Handler (F028-Status/-Stop, F021, 0209) liefern
  keinen Schreib-/Exec-Pfad.
- **Ein-Port-Modus (0.6.3, englische Oberflaeche):** Fuer Laptops mit einem LAN-Port, zweistufig.
  Schritt 1: Das OBD2/ENET-Kabel steckt am Laptop; F101/F028 koennen optional
  gelesen werden, ohne Neustart. Schritt 2: Das Ethernet-Kabel wird auf den
  mittleren USB-Adapter umgesteckt, erst dann startet die Installation. Der
  Installer setzt zusaetzlich `203.0.113.253/16` auf dieselbe Schnittstelle,
  sendet im Ein-Port-Modus aber keinen OBD2-Reset. Stattdessen wartet er auf
  DLT 3490 und fordert zum manuellen Neustart der Headunit auf ("Restart the
  radio now", Zuendung aus/ein). Die Headunit bootet dann mit dem
  angeschlossenen USB-Adapter; das ist dieselbe Boot-Bedingung wie beim
  automatischen OBD2-Reboot im Zwei-Schnittstellen-Betrieb. So wird der
  Adapter beim Boot erkannt und es gibt keinen Wettlauf beim Kabelwechsel.
  Der Boot-Race braucht weiterhin HUTR=1 und einen erkannten USB-Adapter.

Details: [obd2-enet-und-stock-2026-12-26.md](obd2-enet-und-stock-2026-12-26.md).
Die Rohbelege liegen im Projekt unter `research/obd-reset-2026-12-25/FINDINGS.md`.

## 5. Der Installer

### 5.1 Start

```bash
cd installer
python3 f31_carplay_installer.py            # lokal, Browser oeffnet
python3 f31_carplay_installer.py --demo     # Demo ohne Aenderungen
python3 f31_carplay_installer.py --lan      # LAN, Token-Pflicht
```

Windows: ZIP vollstaendig entpacken und `Start-F31-CarPlay-Installer.cmd`
doppelklicken. Im ZIP liegen Python 3.11.9 (portable) und OpenSSH 9.5 bei;
der Netzwerkzugriff fordert Rechte per UAC an. Details:
[windows-installer-2026-12-25.md](windows-installer-2026-12-25.md).

Der Server bindet standardmaessig nur an `127.0.0.1`. Mit `--lan` gibt es
eine Zufalls-URL mit Token; der Token wird im Browser an die API uebergeben.
Die Oberflaeche hat die Bereiche Installation, Adapter & Netz, Wissen und
Protokoll.

### 5.2 Ablauf "CarPlay installieren"

1. **Netz**: Laptop-Interface auswaehlen, 192.0.2.1/24 setzen (macOS per
   `ifconfig` mit Admin-Dialog, Linux per `ip` mit `pkexec`/root), Headunit
   auf 192.0.2.2 probe. Kein Default-Router; WLAN bleibt. Im Ein-Port-Modus
   kommt auf derselben Schnittstelle 203.0.113.253/16 hinzu; das
   OBD2/ENET-Kabel steckt zuerst am Laptop (optional F101/F028 lesen). Danach
   wird das Ethernet-Kabel auf den mittleren USB-Adapter umgesteckt.
2. **Zugang**: Debug-SSH mit vorhandenem Installer-Schluessel testen. Wenn
   noetig, Root-Passwort abfragen, per SSH_ASKPASS anmelden und den
   Installer-Schluessel dauerhaft in `/root/.ssh/authorized_keys` ablegen.
   Ist SSH zu und DLT 3490 offen, startet der Installer die Headunit im
   Zwei-Schnittstellen-Betrieb per OBD2-ECUReset neu (sonst per Hinweis
   manuell; im Ein-Port-Modus immer manuell) und nutzt die DLT-Injection
   erst im frischen LayerManager-Fenster (libc-Leak, temporaerer Root-Hash,
   Debug-SSH, Schluessel,
   Hash-Wiederherstellung, Neustart von `LayerManager.service`). Ohne
   beobachteten Startlog oder bestaetigten Warmup sendet er keinen Overflow.
   Sind weder SSH noch DLT offen, versucht er im Zwei-Schnittstellen-Betrieb
   zuerst einen OBD2-ECUReset und wartet auf DLT 3490 plus frischen Startlog
   (Stock-Boot-Race). Das braucht HUTR=1 und einen erkannten DUB-E100/AX88772B;
   ohne diese Signale kein Overflow. Im Ein-Port-Modus ist der OBD2-Schritt
   eine optionale Pruefung; das Ethernet-Kabel wird vor dem Start der
   Installation auf den mittleren USB-Adapter umgesteckt. Der Installer sendet
   keinen OBD2-Reset, wartet auf DLT 3490 und fordert dann zum manuellen
   Neustart der Headunit auf (Zuendung aus/ein).
3. **Vorpruefung**: Root, Firmware-Hash von `/usr/bin/vmostcdcfb` (SHA-256
   `24432367...6cb964` entspricht 130.026.001), `/var` und `/etc`
   beschreibbar, `/tmp` ausfuehrbar und mindestens 12 MB frei, systemctl,
   tar, grep, cp, stat, ALSA `dev_a4a[_multimedia]` und `dev_mic`,
   GStreamer `gst-launch-0.10`, vMOST-Socket, ceconn, vorhandene Installation.
4. **Backup**: `/var/local/data/EntryCarPlay`, Unit, Enable-Symlink,
   `/opt/entry-carplay`, HMI-Plugin-Pfad und `/tmp`-Marker werden remote als
   tar gesichert; die tar-Datei wird zusaetzlich nach
   `~/.f31-carplay-installer/backups/<id>/` geladen.
5. **Upload**: vier Dateien werden nach
   `/var/local/data/EntryCarPlay/.f31-stage/` geladen und durch Ruecklesen
   per SHA-256 geprueft. Danach atomar an ihren Zielort kopiert und erneut
   geprueft.
6. **Dienst**: `systemctl daemon-reload`, `enable`, `restart`
   `entry-carplay.service`; danach Status-, Log- und iPhone-Pruefung.
7. **Rollback**: stoppt und deaktiviert den Dienst, entfernt Unit, Payload
   und `/tmp/entry-carplay`, spielt das tar-Backup ein und stellt den
   vorherigen Enable-/Aktiv-Zustand wieder her.

Die Schritte werden in der Oberflaeche einzeln angezeigt. Fehler werden an
der Stelle markiert; das Backup bleibt fuer den Rollback erhalten.
Die Passwort-Eingabe wird weder in `state` noch in Logs oder Dateien
geschrieben.

### 5.3 Payload (EntryNav1)

| ID | Quelle | Ziel | Modus |
|---|---|---|---|
| `entry_carplay` | `payload/en1_carplay` (5,562,808 Byte, SHA-256 `f182c54d...f4e40`) | `/var/local/data/EntryCarPlay/en1_carplay` | 0755 |
| `supervisor` | `payload/entry-carplay-supervisor` | `/var/local/data/EntryCarPlay/entry-carplay-supervisor` | 0755 |
| `cleanup` | `payload/entry-carplay-cleanup` | `/var/local/data/EntryCarPlay/entry-carplay-cleanup` | 0755 |
| `service` | `payload/entry-carplay.service` | `/etc/systemd/system/entry-carplay.service` | 0644 |

`/var` ist mit `noexec` gemountet. Der Supervisor kopiert die Binary beim
Start nach `/tmp/entry-carplay/en1_carplay` und fuehrt sie von dort aus.
`/tmp` ist eine 32-MB-tmpfs. Die Dateien bleiben auf `/var` fuer den
Neustart erhalten.

Die Unit ist mit `WantedBy=multi-user.target` eingerichtet, wartet 60 s
Systemlaufzeit und dann auf ein Apple-USB-Geraet (`idVendor 05ac`). Der
Aufruf des Supervisors:

```sh
en1_carplay --display --touch --knob --oem bmw \
  --alsa-out dev_a4a_multimedia --alsa-mic dev_mic \
  --state /var/local/data/EntryCarPlay/state --ui /tmp/entry-carplay
```

Optionale Steuerdateien in `/var/local/data/EntryCarPlay/`:
`oem`, `screen-coding`, `no-audio`, `alsa-out`, `alsa-mic`, `no-knob`,
`car-audio`, `no-audio`, `acp-bus`, `acp-addr`, `touch-panel`, `off`,
`stop-ceconn`. `--car-audio` ist nicht Standard; es ist der EntryEvo-vMOST-Weg
und auf EntryNav1 nicht verifiziert. `--udev-hold`, udev-Guard und
iptables-Regeln werden nicht verwendet.

**Nicht enthalten:** HMI-Plugin (`EntryCarPlayDW`) und damit kein
iDrive-Menue, kein kontrolliertes Ein-/Ausblenden, keine Rueckfahrkamera-
Prioritaet. Das ist eine bewusste Phase-2-Luecke, kein Teil der
HMI-unabhaengigen Installation. Der Dienst startet automatisch beim
Einstecken des iPhones.

### 5.4 ALSA, Display, Eingabe

- `/etc/asound.conf` definiert `dev_a4a` und `dev_a4a_multimedia` als
  JACK-PCMs sowie `dev_mic`; die EntryEvo-Namen `entertainment`/`mic1`
  existieren nicht.
- `libasound_module_pcm_jack.so` und `libjack.so.0` liegen unter
  `/opt/system/lib`. Hoerbare Ausgabe und Mikrofon sind auf der HU nicht
  gemessen; der erste Hardwaretest sollte zunaechst `no-audio` setzen.
- Display: `/opt/media/bin/gst-launch-0.10`, `nv_omx_h264dec` und
  `nv_gl_eglimagesink` sind im Image vorhanden; der HAL setzt `DISPLAY=:0.0`,
  `GST_PLUGIN_PATH=/opt/media/lib/gstreamer-0.10` und den Registry-Pfad.
  X11/EGL und OMX sind auf der Hardware nicht getestet.
- Touch: evdev `/dev/input/event*` mit Grab waehrend der Session; Achsen und
  Bereiche sind ungemessen.
- Knob: vMOST-Socket `/run/vmost_sockstream`; die Anbindung an den
  iDrive-Controller ist ungetestet.
- `--cid` wird ohne HMI-Plugin nicht gesetzt; die Panel-Tabelle des Treibers
  (800x480) greift.

## 6. Test- und Nachweisstand

| Nachweis | Status |
|---|---|
| Installer-UI, Demo-Ablauf | automatisierter Browser-Test, Screenshots vorhanden |
| Payload-Manifest und SHA-256 | erzeugt und geprueft |
| Python-Syntax, HTML/JS-Syntax | geprueft |
| SSH-Transport (Key/Passwort, Legacy-Optionen) | gegen den echten EntryNav1-`sshd` (OpenSSH 5.2p1) aus dem EVFS unter qemu geprueft: Hostkey-Pin, Key-Login, Passwort-Login via SSH_ASKPASS und stdin-Skript funktionieren (`installer/tests/ssh_old_sshd_check.py`) |
| Remote-Preflight, Backup, Rollback | Code vorhanden; Test gegen echte HU steht aus |
| `en1_carplay` ABI unter EntryNav1-glibc | unter qemu gestartet (`--i2c-probe`), Exit 1 ohne I2C; ABI passt |
| Media-Exploit FLIC | Installer 0.7.0: W1-`w1-cmd` mit Kommandoargument, `g_uri_unescape_string`-Ziel und gemocktem Root-Stage unter qemu/gst-launch belegt; `vmostAuxInUSB` nur statisch, USB-Trigger/ASLR/Hardware offen; `w1-url` als Forschungs-Fallback. Details: [FLIC-Abschlussplan](FLIC-COMPLETION-PLAN-2026-12-26.md) |
| DLT 2.9.0 unter qemu | libc-Leak ueber fake `DltContextData`, `system()`-Kommando als root, Dienst und weitere Injections ueberlebten |
| DLT-Boot-Race | qemu: Client vor Start verbunden -> Startlog erkannt, Warmup-Ack (4,24 ms), Leak/System, Root-Marker; Gegenprobe ohne Startlog: kein OOB, Dienst lebt. Hardwaretest offen. |
| OBD2/ENET + ECUReset + Stock-Boot-Race + Ein-Port-Modus | 70 Unit-Tests (F101/F028, `11 01`, OBD2-Reset, Stock-Ablauf, Ein-Port-Alias, Kabel-Erkennung, manueller Neustart) gruen; F101-Messung am Fahrzeug vorhanden; ECUReset, Stock-Boot-Race und Ein-Port-Ablauf nicht am Fahrzeug getestet |
| Installer auf Headunit | **nicht ausgefuehrt** |
| CarPlay-Bild/Ton/Touch auf Headunit | **nicht ausgefuehrt** |
| Externer EntryNav-Simulator (fremd, 27.12.2026) | QEMU-HMI (F18, 010_006_019) mit GLES/EGL-Capture, IMC-Mock, ZBE, Overlay/Fokus: 3 Runs, 11.236 Frames, 0 Praesentationsfehler, keine Key-Leaks, OEM-Fokus 4-11 ms. Laut Nutzer laeuft CarPlay auf einem Windows-Laptop mit emuliertem Linux; das iPhone steckt direkt per USB am Laptop (kein Dongle); der QEMU-Gast liefert nur das HMI. Laptop-Zertifikat; echter HU-Apple-Chip (I2C 0x10, /dev/i2c-0) nicht gemessen; Headunit-USB, Audio, Zugang oder 130.026.001 nicht belegt. Befund und Plan: [ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md](ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md) |

## 7. Offene Arbeitspakete

1. **Feldzugang und DLT**: Der DLT-Weg ist unter qemu belegt und im Installer
   als Boot-Race eingebaut. Offen sind der Hardwaretest (Boot-Timing,
   Heap-Layout, ASLR-NUL-Fallback, `debug_mode_manager`, Shadow-Wechsel,
   HMI-Neustart), die Live-Pruefung von HUTR an der konkreten HU und die
   Absicherung gegen unerwartete Zustandswechsel im Feld. DSI-/High-Ports
   bleiben zusaetzliche Kandidaten; FLIC ist der experimentelle Fallback fuer
   HUTR=0 und im Installer 0.7.0 software-seitig eingebaut, aber nicht auf
   Hardware erprobt (siehe 4.5 und [FLIC-Abschlussplan](FLIC-COMPLETION-PLAN-2026-12-26.md)).
2. **Root-Passwort**: GPU-Maske weiterlaufen lassen; bei Treffer in den
   Installer als optionalen Auto-Login uebernehmen.
3. **Hardwaretest**: Einheit im Debug-Modus oder mit Root-Passwort an der
   Bench; zuerst `--i2c-probe`, `--touch-probe`, `--input-probe`,
   `--vmost-watch`, Display mit Testclip, dann Session mit `--no-audio`,
   dann Audio.
4. **Zugang im Hybrid-Feldmodus**: Boot-Race auf der echten HU testen
   (USB-Adapter muss vor LayerManager-Start auf DLT 3490 kommen); OBD2-
   ECUReset `11 01` auf Antwort, Neustart und DLT-Fenster messen;
   Stock-Boot-Race mit kaltem Boot testen; Ein-Port-Modus mit
   `203.0.113.253/16`, Kabelwechsel vor der Installation und manuellem
   Headunit-Neustart testen; High-Ports scannen und Prozessen zuordnen;
   Verhalten bei DLT-/LayerManager-Zustandswechseln pruefen.
5. **HMI-Plugin**: EntryNav1-kompatibles Plugin oder HMI-Fokus/Overlay;
   iDrive-Menue, Rueckfahrkamera, Telefon-/Siri-Prioritaet.
   Externer Virtual-HMI-Bench als Referenzaufbau:
   [ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md](ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md).
6. **Audio**: JACK-Routing, `dev_a4a` vs. `dev_a4a_multimedia`, Mikrofon,
   eventuell `--car-audio` auf EntryNav1.
7. **Anzeige**: X11/EGL-Pipeline, Aufloesung, Fokus, Rueckgabe an das
   Stock-HMI, Bild bei laufendem ceconn.
8. **Display-Coding/Touch**: CID/Panel-Tabelle, Achsen, iDrive-Knopf.

## 8. Projektstruktur und Auslieferung

- `installer/f31_carplay_installer.py` - Start, HTTP-Server, Token, Browser.
- `installer/core.py` - Umgebung, Netz, SSH, Vorpruefung, Backup, Upload,
  Dienst, Rollback, Zustandsmaschine.
- `installer/web/index.html` - Oberflaeche und Wissensanzeige.
- `installer/payload/` - Manifest, HAL, Supervisor, Cleanup, Unit,
  SSH-Hostschluessel.
- `installer/tests/` - Unit- und Demo-Tests.
- `installer/build_bundle.py` - erzeugt das ZIP inklusive Wissensbasis.
- `AGENTS.md` - verbindliche Projektregeln.
- `docs/GESAMTSTAND-2026-12-25.md` - dieses Dokument.
- Auslieferung: `AirDrop/F31-CarPlay-Installer.zip`; die Datei wird aus dem
  Quellstand gebaut und enthaelt alle `docs/*.md` als Wissensbasis.

## 9. Dokumentenindex (Auswahl; vollstaendig in der UI)

- [README.md](README.md) - Projektueberblick (im ZIP unter `wissen/README.md`).
- [QUICKSTART-EN.md](QUICKSTART-EN.md) - englische Kurzanleitung fuer die
  zweistufige Ein-Port-Nutzung.
- [ziel-einfache-installation.md](ziel-einfache-installation.md) - Zielbild.
- [gesamtstand-2026-12-24.md](gesamtstand-2026-12-24.md) - vorheriger Gesamtstand.
- [runde-16-enet-live-2026-12-22.md](runde-16-enet-live-2026-12-22.md) - ENET/Live-Messung.
- [runde-18-contact-dokumente-2026-12-23.md](runde-18-contact-dokumente-2026-12-23.md) - Kontaktstand.
- [gateway-gate-und-securityaccess-2026-12-24.md](gateway-gate-und-securityaccess-2026-12-24.md) - F028/SecurityAccess.
- [gateway-bypass-2026-12-25.md](gateway-bypass-2026-12-25.md) - Bypass-Analyse.
- [gate-freie-routen-2026-12-25.md](gate-freie-routen-2026-12-25.md) - UDS-Handler.
- [highports-und-eq-2026-12-25.md](highports-und-eq-2026-12-25.md) - DSI/EQ-Ports.
- [dlt-injection-2026-12-25.md](dlt-injection-2026-12-25.md) - DLT-Injection in LayerManagerService.
- [obd2-enet-und-stock-2026-12-26.md](obd2-enet-und-stock-2026-12-26.md) - OBD2/ENET, ECUReset und Stock-Boot-Race.
- [windows-installer-2026-12-25.md](windows-installer-2026-12-25.md) - Windows-Paket.
- [btld-crypto-und-shadow-2026-12-25.md](btld-crypto-und-shadow-2026-12-25.md) - RSA-1024.
- [flic-exploit-2026-12-25.md](flic-exploit-2026-12-25.md) - Medienweg.
- [flic-stock-2026-12-25.md](flic-stock-2026-12-25.md) - FLIC-Stock-Fallback (aelterer Stand; aktueller Stand im [FLIC-Abschlussplan](FLIC-COMPLETION-PLAN-2026-12-26.md)).
- [hu-schwachstellen-internet-2026-12-25.md](hu-schwachstellen-internet-2026-12-25.md) - CVE-Lage.
- [1-click-freund-2026-12-25.md](1-click-freund-2026-12-25.md) - ENET-Werkzeug.
- [flic-dos-pruefung-2026-12-24.md](flic-dos-pruefung-2026-12-24.md) - BusyBox/setuid.
- [software-und-zugang.md](software-und-zugang.md) - Zugangsuebersicht.
- [benoetigte-hardware.md](benoetigte-hardware.md) - Adapter/Netz.
- [projekte.md](projekte.md) - Projektlandkarte.
- [quellen.md](quellen.md) - Quellen.
- [open-source-repos.md](open-source-repos.md) - Upstream-Repos.
- [forschungsprotokoll.md](forschungsprotokoll.md) - Forschungsverlauf.
- [runde-9-volltext.md](runde-9-volltext.md) - Foren-Volltext/Passwort-Hash.

## 10. Quellen und Einordnungen

- CISA ICSA-21-147-01 (CVE-2020-36244, DLT): https://www.cisa.gov/news-events/ics-advisories/icsa-21-147-01
- NVD CVE-2020-36244: https://nvd.nist.gov/vuln/detail/CVE-2020-36244
- COVESA dlt-daemon Issue 265 / PR 269:
  https://github.com/COVESA/dlt-daemon/issues/265 ,
  https://github.com/COVESA/dlt-daemon/pull/269
- Qualys PwnKit (CVE-2021-4034): https://www.qualys.com/2022/01/25/cve-2021-4034/pwnkit.txt
- GStreamer SA-2016-0002: https://gstreamer.freedesktop.org/security/sa-2016-0002.html
- Upstream EntryNav CarPlay: https://github.com/SimonRenggli1/entrynav1-carplay
- Upstream entry-carplay: https://github.com/deathwalker80/entry-carplay
- Forenthread CarTechnology 80075 (Roh-PDF im Projekt): `references/cartechnology-80075/`

Bewertung der Quellen: CISA/NVD/Qualys sind externe autoritative Angaben;
die DLT- und Gateway-Aussagen wurden zusaetzlich an den vorliegenden
130.026.001-Binaries und unter qemu geprueft. Nicht auf der HU getestet.

## 11. Nachtrag 27.12.2026: Externer EntryNav-Simulator

Ein externer, selbst berichteter Session-Log (F18 HU_ENTRYNAV, Firmware
010_006_019) zeigt den originalen EntryNav-HMI-Stack in QEMU mit
GLES/EGL-Capture, vMOST-IMC-Mock, ZBE-Eingabe, CarPlay-Overlay und
Fokus-Rueckgabe: drei Runs, 11.236 CarPlay-Frames, 0 Praesentationsfehler,
keine Key-Leaks, OEM-Fokus in 4-11 ms zurueck. Laut Nutzer laeuft alles auf
einem Windows-Laptop mit emuliertem Linux: Das iPhone steckt direkt per USB
am Laptop (kein Dongle), der CarPlay-Receiver laeuft dort mit
Zertifikats-Authentifizierung; der QEMU-Gast liefert nur das HMI. Die echte
HU hat ihren eigenen Apple-Auth-Chip (I2C 0x10, /dev/i2c-0; am Fahrzeug nicht
gemessen); Headunit-USB, Audio, Mikrofon, Telefonie, echter OMX-/Display-Pfad,
Zugang/Installation und unsere Firmware 130.026.001 sind nicht belegt. Fuer
unser Projekt ist das ein
Referenzaufbau fuer einen Virtual-HMI-Teststand (HMI/Fokus/Input/Overlay),
kein CarPlay-Nachweis. Befund, Grenzen und Arbeitsplan:
[ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md](ENTRYNAV-VDEV-EVIDENCE-2026-12-27.md).

## 12. Nachtrag 27.12.2026: Freundes-Quellcode entrynav-ccap

Der Kontakt lieferte den Quellcode `entrynav-ccap` nach (71 Textdateien,
34.745 Zeilen; SHA-256 des ZIPs `c278c5c5...`; Ablage und Hashes unter
`references/entrynav-ccap-2026-12-27/`). Host-Tests laufen durch (150
Python-Tests, 4 uebersprungen; C-Parser/Screen/Core/USB-Tests). Es sind
Selbstkonsistenztests mit eigenem Simulator; sie belegen keine echte
iPhone-Interoperabilitaet. Der getestete Empfaenger laeuft auf dem Laptop,
mit Software-MFi-Identitaet oder Mock; der Apple-Chip der HU wird dabei
nicht benutzt. Unser bestehender Payload `installer/payload/en1_carplay`
enthaelt bereits den echten ACP-Pfad (`acp_open`, `acp_probe`, `acp_cert`,
`acp_sign`); der ungetestete C-ACP-Treiber des Freundes ist dafuer kein
neuer Baustein.

Das HMI-Plugin ist die einzige klar neue HU-Faehigkeit (EntryNav1-ABI,
4-Argument-Konstruktor; unser importiertes Upstream-Plugin ist EntryNav2).
Es ist fuer 010_006_019 gebaut, braucht das fehlende Nachbar-Repo
`entrynav-vdev` und hat auf unserem 130_026.001-HMI nachweisbare ABI-Fehler:
304 Byte Objektspeicher gegen Konstruktor-Schreibzugriff bis +324, 27 statt
28 Vtable-Slots und `handleEventWithMap` auf Slot 24 statt 25. Auf 130_026
nicht laden; auch die 010-Annahmen sind ohne 010-HMI-Binary ungeprueft.

Das SSH-Memo behauptet einen DID-3003-Gate fuer F028. Das ist ein
Vier-Byte-Tabellenfehler: Die beschriebene Funktion ist A048, nicht F028.
Der echte F028-Callback ist `0xDDBC0` (130_026) bzw. `0xDE078`
(010_006_018); beide verlangen Session `0x60` und Level `0x15`, wie bisher.
Die alte Callback-Angabe in Abschnitt 1 von
`docs/NEW-FINDINGS-2026-12-27.md` wurde korrigiert. Die Switch-Formel lautet
richtig `617*(rand()%105)+541` (Debug) bzw. `+233` (Feld); die
`%617`-Angaben in `docs/SSH-FREIGABE-ABGLEICH-2026-12-27.md` sind korrigiert.

Vollstaendiger Bericht mit Sicherheits-, Lizenz- und Quellenbefunden:
[ENTRYNAV-CCAP-REVIEW-2026-12-27.md](../reports/ENTRYNAV-CCAP-REVIEW-2026-12-27.md).

## 13. Nachtrag 28.12.2026: Externer EntryNav-v7-Bericht (HFS+/Workqueue, CarPlay-Plan)

Zwei spanische Dokumente einer externen EntryNav-1-Arbeit (Ablage
`references/entrynav-v7-2026-12-27/`, SHA-256 im Archiv) beschreiben die
Workqueue-Proben v1-v7 auf EVFS/AppFS 130.008.003 und den CarPlay-Plan.
Ergebnis: weiterhin kein Root/SSH. v3 und (laut Update-Notiz) v5 bestaetigen
den Workqueue-Helfer aus einem kworker mit `/bin/sh` als root; v7 hat nicht
ausgeloest. Der weisse Bildschirm ist ein HBMost-Servicefehler (HBMost.service
und msr-Kette; harmanmost beendete sich mit SIGABRT im timerServer, Ursache
unbekannt, kein dmesg oder Core), nicht der SysRq-Marker; die HU wurde danach
manuell per 30 Sekunden Tastendruck neu gestartet und kam auf `.150.189`
zurueck. Das Windows-Ethernet-Profil sprang auf Oeffentlich und ignorierte
stillschweigend die Inbound-Regeln fuer Ports 81/8888; korrigiert auf Privat
um 18:59:35. Laut Projektleiter ist jetzt alles ausgesteckt. Die v1-v3-Listener scheiterten daran,
dass im Mount-Namespace des Helpers `/dev/null` fehlt und BusyBox-ash
Hintergrundjobs dorthin umleitet; v4 nutzt `nc` im Vordergrund, blieb aber an
der Feld-Firewall (65200/3490) haengen. Der Projektleiter berichtet von rund
20 Stick-Runden mit Aenderungen/Ruecknahmen, haeufigen Neustarts und ohne
nutzbare Shell; die Neustart-Zeiten schwankten zwischen etwa 8 s, etwa 45 s
und gar keinem Neustart. Ein Neustart allein ist kein Erfolgssignal. Evidenzgrade,
offene Widersprueche und naechste Schritte:
[ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md](../reports/ENTRYNAV-V7-ROOT-SSH-CARPLAY-2026-12-27.md).

Die 16 Text-Updates und das White-Screen-Foto vom 28.12.2026 liegen unter
`references/entrynav-v7-2026-12-28-field-answers/`; Analyse:
[ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md](../reports/ENTRYNAV-V7-FIELD-ANSWERS-2026-12-28.md).
Neu darin: v5-Details (Helper lief, 60-Sekunden-Timeout, SysRq b, USB-Stick
steckte noch, Reboot-Schleife); Feld-Firewall (3806 auf `eth0` erlaubt,
OUTPUT DROP ausser 80, 81 und 3804 UDP, Port 22 nur Debug); der ungeloeste
v1-Widerspruch; HBMost-SIGABRT in `harmanmost`; HBS/HBSHARE und sshd-Hinweise.

Die strukturierte Findings-Datenbasis mit Quellen, Geraeten, Status, Confidence,
offenen Fragen und naechsten Schritten:
[FINDINGS-DB-2026-12-28.md](../knowledge/FINDINGS-DB-2026-12-28.md) (JSON:
`../knowledge/FINDINGS-DB-2026-12-28.json`). Der Snapshot des oeffentlichen Xander-Issues #1
liegt unter `references/github-xander-issue-1-2026-12-28.md`.

**Aktuelle Prioritaet (28.12.2026, Projektleiter):** Zuerst wird das
130.008.003-Fahrzeug komplett fertig gemacht (Zugang, dann CarPlay); der
130.026.001-F31 kommt erst danach. Der Installer bleibt das Endprodukt; fuer
130.008.003 ist der native bzw. portierte CarPlay-Weg das Arbeitspaket.

**Zwei Autos, zwei Varianten (28.12.2026):** 08 ist das 130.008.003-Feldauto
mit HFS+-Workqueue-Root und nativem/portiertem CarPlay; 26 ist der
130.026.001-F31 mit Installer-Pfad (HUTR 01, DLT 3490, SSH). Sticks, Images,
Installer und Adressen werden nicht gekreuzt. Fuer 26 gibt es einen separaten,
read-only-first Stufenplan: [26-LOW-RISK-TESTPLAN-2026-12-28.md](26-LOW-RISK-TESTPLAN-2026-12-28.md).

Fuer unser Projekt relevant: Der 130.026.001-AFS enthaelt bereits
`hfsplus.ko` (3.1.10-WR3.0.2ax_standard, 94.904 Bytes, SHA-256
`f5eab53438769928eeea0c177a067b5944320a991c7ae8a3e017fe992c44ad71`).
Naechstes Arbeitspaket ist die Uebertragung des HFS+-Triggers und des
Workqueue-Helfers auf unseren Kernel: Modul und Symbole vergleichen, Adressen
neu ableiten, auf dem Bench testen und den so gewonnenen Root-Zugang in den
SSH-/Debug-Schritt des Installers einspeisen. Eine MMI-Box und ein
Headunit-Tausch werden nicht in Betracht gezogen; der Fokus bleibt der native
Weg und das Installer-Ziel auf unserem 130.026.001-F31.
