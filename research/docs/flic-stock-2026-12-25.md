# FLIC auf Stock: Auslieferung, ASLR und Root-Aktion (25.12.2026)

## Einordnung (Nachtrag Lead, 26.12.2026)

Der Stock-Primaerkandidat ist inzwischen der Hybrid-Boot-Race (DLT 3490 im
Hybrid-Feldmodus, Boot-Race in LayerManagerService).  Der FLIC-Weg bleibt
Fallback fuer den Fall HUTR=0 (kein Hybrid-Feldmodus/kein DLT-Zugang) oder
wenn der Boot-Race nicht reproduzierbar ist.

Restaufwand fuer den FLIC-Fallback:

- 1 Bench-Session fuer H0/H1: Index-/Abspieltrigger einer `.mp4`-benannten
  FLIC-Datei und Bestaetigung des absoluten Main-GOT-Writes auf der HU.
- 1-2 Tage, falls ASLR aktiv ist: deterministische Main-Call-Site mit
  angreiferkontrolliertem String (Kandidaten in Abschnitt 2.3) oder ein Leak;
  davor ist die Root-Kette nur mit Known-Layout/ASLR-aus nutzbar.
- 0,5 Tag fuer die echte PSM-/sshd-/iptables-Verifikation auf der Bench
  (aktuell nur mit Mocks/qemu getestet).

Kein Fahrzeug, keine Hardware.  Alle Aussagen unten sind statisch an AFS/EVFS
130_026_001 oder unter `qemu-arm-static 7.2.22` belegt; Shell-Aktionen sind
mit Mocks getestet.  Artefakte: [`exploit/flic_stock/`](../exploit/flic_stock/README.md).

## 0. Ergebnis

- **Kein fertiger Stock-Root-PoC.**  Es gibt einen neuen, unter qemu belegten
  ASLR-unabhaengigen Schreibprimitive (`height=0`-FLIC schreibt an feste
  Adressen der non-PIE Hauptbinaries), einen daraus gebauten Kontrollfluss-
  Hijack auf feste PLT-Stubs und einen experimentellen Dynamic-Resolver, der
  libc `system` ohne Libc-Basis aufloest.  Der letzte Schritt zu einem
  zuverlaessigen Kommando mit angreiferkontrolliertem Argument fehlt.
- Die Root-Kette (Bootstrap -> PSM `CreateNewUser` -> Root-Stage mit
  Recovery-Key, `sshd`, iptables Port 22) ist als Skript gebaut und mit
  gemockten Root-Kommandos unter qemu getestet, nicht auf der HU.
- Der bekannte kalibrierte Plugin-GOT-Weg (`memcpy@got -> system`) ist
  weiterhin nur ein Known-Layout-PoC; er bleibt nutzbar, falls ASLR auf der HU
  aus ist oder die Basen gemessen werden koennen.

## 1. Trigger und Auslieferung auf Stock

### 1.1 Welcher Dienst oeffnet die USB-Datei?

| Unit | Binary | User | Rolle |
|---|---|---|---|
| `mm_auxin_usb12.service`, `mm_auxin_usb13.service` | `/opt/media/bin/vmostAuxInUSB -i 12/13` | `media` (gid 2017) | USB-Massenspeicher/MTP/Apple, Mount-Pfade unter `/media/...` |
| `mm_MMP.service` | `/opt/media/bin/vmostMMP` | `root` | CD/DVD-Pfad, per `mm_MMP.path` auf `/dev/cddev` gestartet |

Belege: `vmostAuxInUSB` enthaelt die Strings `CMsdDevice`, `CMtpDevice`,
`CAppleDevice`, `for root of USB - multiple partitions`, `/media/`,
`/media/(.+)/.+`; `libauxin-mcm` besitzt
`CMultimediaContentManager::scanMSDDirectoryRecursively(std::string)`.
`vmostMMP` ist dagegen um `/media/cddev`, `CDPLUG`, `insertAudioCD`,
`insertMP3CD` und `extractDataCDMetadata` herum gebaut.  `mm_MMP.path` hat
`PathChanged=/dev/cddev`.  Ein USB-Stick landet daher bei `vmostAuxInUSB`
(UID `media`), nicht bei `vmostMMP` (UID root).

### 1.2 Wird die Datei automatisch dekodiert?

- Die Indexierung (`libauxin-mcm`) nutzt TagLib/Tracker/ceconn und fuer Cover
  Art eine `tagreadbin`-Pipeline.  Dort wird der FLIC-Decoder nicht geladen.
- Der Player-Pfad liegt in `libauxin-player.so.0.0.1`: Strings `filesrc`,
  `decodebin2`, `appsink`, `msd_src`, `msd_decoder`, `msd_vsink`,
  `gst_pipeline_new`.  `decodebin2` waehlt anhand Typfind/Caps; das Plugin
  `libgstflxdec.so` ist mit `typefind video/x-fli` und Rank `GST_RANK_PRIMARY`
  registriert.  `gst_flxdec_chain` wird also erst beim Start der
  Wiedergabe-Pipeline erreicht.
- Der einzige automatische Pfad waere das Wiederaufnehmen eines
  Last-User-Mode-Eintrags (`restoreLumPlaylist`); beim ersten Mal gibt es
  keinen solchen Eintrag.  **Erwartung: Der Nutzer muss die Datei im
  Medienbrowser/iDrive auswaehlen und abspielen.**  Auf Hardware zu
  verifizieren; eine Automatik ist nicht belegt.

### 1.3 Dateiname, Endung, Pipeline

- Typfind erkennt FLIC am Inhalt (`0xAF12`), nicht an der Endung.  Mit einem
  `.mp4`-Dateinamen kann die Datei den Video-Filter des Indexers passieren und
  trotzdem als `video/x-fli` erkannt werden.  Der MIME-Katalog in
  `libauxin-mcm` enthaelt `video/mpeg`, `video/mp4`, `video/msvideo`,
  `video/x-msvideo`, `video/x-ms-asf`, `video/3gpp`, `video/ogg`,
  `video/x-theora+ogg`; `video/x-fli` fehlt dort.  `libbullet-core` kennt als
  Videoendungen `mp4`, `mpeg`, `mpg`; `.fli`/`.flc` sind nicht dabei.
  `libgstpbutils` kennt FLI/FLX/FLC, wird aber nicht vom Indexer benutzt.
- Empfehlung: FLIC-Inhalt als **`p.mp4`** (alternativ `.mpg`, `.mpeg`, `.m4v`
  auf der Bench probieren).  Der Indexer/TagLib wird die Metadaten nicht
  verstehen; ob die Datei trotzdem gelistet wird, ist der wichtigste offene
  Hardware-Punkt.
- Player-Pipeline: `filesrc ! decodebin2 ! ...`; Bench-Ersatz:
  `filesrc location=... ! decodebin2 ! fakesink` (bzw. direkt
  `filesrc blocksize=128 ! flxdec ! fakesink`).  Bei default-blocksize 4096
  muss die Datei groesser als 4096 Byte sein, damit nach dem Header ein
  weiterer Chain-Aufruf kommt; sonst wird der Frame nicht erreicht.  Die
  Bench-Payloads mit `--pre-frames 300` (6762 Byte) belegen das.

### 1.4 Logs und Marker

- `vmostAuxInUSB` linkt `libdlt` und ruft `registerDltContext`; im
  Hybrid-Feldmodus ist TCP 3490 offen.  GStreamer-Debug ist ueber
  `GST_DEBUG`/`AUXIN_GST_LOGGING_LEVEL` steuerbar.  Erwartete Logs: DLT-App-ID
  des AuxIn-Dienstes, GStreamer-Warnungen/Errors bei Caps/Decode; ein
  Heap-OOB-Crash erzeugt einen `SIGSEGV`-Eintrag im Dienst-Journal/System.
- Fuer die Root-Aktion sind Datei-Marker unter `/tmp` vorgesehen:
  `/tmp/flic_stock_bootstrap.log`, `/tmp/flic_stock_psm.log`,
  `/tmp/flic_stock_root_done`, `/tmp/flic_stock_root.log`.

## 2. Adressen, ASLR und Heap-Layout

### 2.1 Was qemu belegt und was nicht

- `qemu-arm-static 7.2.22` bildet Gastadressen deterministisch ab; der
  Baseline-Selftest (3/3 PASS) und die Kalibrierung
  (`FRAME_BASE=0x3ef03b10`, `PLUGIN_BASE=0x3f817000`,
  `LIBC_BASE=0x3f9ba000`) sind reproduzierbar.
- Der bisherige PoC (`flic_poc.py`) schreibt `memcpy@got` der
  `libgstflxdec.so` und braucht Frame-, Plugin- und Libc-Basis.  Unter echter
  ASLR sind diese Basen unabhaengig randomisiert; ohne Leak ist der Weg nicht
  uebertragbar.
- Kernel-Cmdline aus `extract/kernel_130_026_001.img`:
  `mtdparts=... ubi.mtd=2 root=ubi0:ev_fs ... quiet console=ttyS0,57600n8
  systemd.unit=start.target loglevel=3 user_debug=31`.  Kein `nokaslr`, kein
  `norandmaps`.  Im EVFS gibt es keine `sysctl`-Datei, die
  `randomize_va_space` abschaltet.  Linux 3.1.10 default waere
  `randomize_va_space=2`; der IKCFG-Block im zImage ist defekt (Header
  `1f 8b 08 60 ...`; eine Reparatur auf FLG=0 fuehrte zu `invalid distance
  code`), daher ist die Kernel-Config nicht auslesbar.  **ASLR-Status der HU
  bleibt ungemessen; nicht als "aus" annehmen.**

### 2.2 Neues Primitive: `height = 0` -> absolute Writes

In `gstflxdec.c` gilt `flxdec->size = width * height`; Frame- und Delta-Puffer
werden mit `g_malloc(flxdec->size)` angelegt.  Mit `height=0` ist `size=0`,
`g_malloc(0)` liefert NULL (in der EVFS-GLib: `g_malloc` testet `r3==0` und
springt auf die Null-Rueckgabe).  Die vulnerablen Schreiber rechnen dann:

```text
dest = NULL + width * (start_line + line) + skips
```

Das ist eine **absolute 32-Bit-Adresse**.  Die beiden `memcpy`-Aufrufe des
FLIC-Deltapfads haben Laenge 0 und clobbern nichts; `flx_colorspace_convert`
bricht mit einer `g_return_if_fail`-Kritik ab, laeuft aber weiter.  Damit
lassen sich beliebige feste Adressen der non-PIE Hauptbinaries beschreiben
(GOT, `.dynamic`, `.data`, `.bss`), ohne Heap-, Plugin- oder Libc-Basis zu
kennen.  `height=0` ist im Decoder nicht verboten; die Caps `width=0,height=0`
fuehren nur zu einer Kritik/Negotiation-Fehlermeldung, nicht zum Abbruch der
Chain-Funktion (qemu belegt).

Belegte qemu-Tests:

| Test | Payload | Ergebnis |
|---|---|---|
| `abs-write` | `g_free@got` (gst-launch, `0x171f8`) = `0x41414141` | `SIGSEGV` bei `0x41414140` |
| `hijack` direkt | `g_free@got -> abort@plt` (`0xa048`) | `SIGABRT`, rc 134 |
| `hijack` decodebin2 | wie oben, 300 Warmup-Frames (6762 Byte) | `SIGABRT`, rc 134 |

Logs: [`baseline_selftest`](../exploit/flic_stock/evidence/baseline_selftest.txt),
[`abs_write_got_segv`](../exploit/flic_stock/evidence/abs_write_got_segv.txt),
[`hijack_abort_direct`](../exploit/flic_stock/evidence/hijack_abort_direct.txt),
[`hijack_abort_decodebin2`](../exploit/flic_stock/evidence/hijack_abort_decodebin2.txt).

Damit ist unter qemu ein ASLR-unabhaengiger **Kontrollfluss-Hijack auf feste
Main-Codeadressen** belegt, nicht aber ein Shell-Kommando unter ASLR.

### 2.3 Experimentell: Dynamic-Resolver -> `system` ohne Libc-Basis

Die Hauptbinaries haben kein GNU_RELRO/BIND_NOW; `.dynamic`, `.got`, `.data`
und `.bss` sind beschreibbar.  Der ARM-PLT-Resolver berechnet den
Relocation-Index aus dem GOT-Slot (`n = (GOT_slot - DT_PLTGOT - 12) / 4`) und
ruft `_dl_fixup`.  `_dl_fixup` liest `DT_JMPREL`, `DT_SYMTAB`, `DT_STRTAB`
und `DT_VERSYM` aus `.dynamic`.  Mit dem absoluten Write lassen sich:

1. eine Kopie/Anlage von `Elf32_Sym`, `Elf32_Rel` (Typ 22 = R_ARM_JUMP_SLOT),
   Stringtabelle und Versym-Tabelle in die Seiten-Reserve nach `.bss`
   schreiben,
2. die `.dynamic`-Zeiger auf diese Tabellen umbiegen,
3. einen GOT-Slot auf den PLT0-Stub zuruecknehmen.

Der Resolver loest dann den Namen `__libc_system` (glibc-Alias von `system`,
Offset `0x37f98`, Version `GLIBC_PRIVATE`) aus libc auf, schreibt die Adresse
in den GOT-Slot und springt sie an.  Damit ist keine Libc-Basis noetig.

Stand: Im qemu-Test wurde `system` nachweislich aufgerufen; die Shell meldete
`sh: 1: gst-launch.PLAYING_PAUSED: not found` (der Argument-String kam von
einem unaufgeloesten Main-PLT-Aufruf des GStreamer-Hauptthreads), danach
folgte ein `ld.so`-Assert bzw. ein Symbol-Lookup-Fehler eines weiteren
unaufgeloesten Aufrufs.  Der Resolver-Mechanismus ist also belegt, die
**Kontrolle ueber das Argument** und die **Vermeidung konkurrierender
PLT-Aufrufe** sind offen.  `--fill-relocs` fuellt alle GOT-Slots mit gueltigen
Fake-Relokatoren, verhindert den Assert, fuehrt aber zu weiteren
`system`-Aufrufen mit ungeeigneten Argumenten.  Kandidaten fuer einen
definierten Aufruf mit Dateiname/String:

- `g_file_test@got` in `vmostAuxInUSB` (`0x197238`, PLT `0xb379c`) wird in
  `CSimAuxiliaryInput::restoreLumPlaylist` mit `CTrackInfo::getURL()` gerufen;
  ein Dateiname mit Shell-Metazeichen koennte das Argument liefern.  Der Pfad
  muss wie ein gueltiger Track-URL aussehen; LUM-Wiederherstellung oder
  Replug noetig.
- `g_free@got` (`0x197334`) in `decodeLabel`, `onNewPartition`,
  `loadLumDataFromPersistentStorage`; Argumente sind konvertierte Labels oder
  Strings, Timing unklar.
- `strlen@got` (`0x197650`) an `std::string`-Pfaden; Argument kann ein
  Track-/Dateiname sein.

Log: [`resolver_system_calls`](../exploit/flic_stock/evidence/resolver_system_calls.txt).
Der Modus ist als experimentell markiert.

### 2.4 Wenn ASLR auf der HU aus ist

Dann bleibt der kalibrierte Weg nutzbar: Plugin-GOT (`libgstflxdec.so`)
`memcpy@got -> system`, Kommando im Delta-Puffer (max. 126 Byte).  Die
Bootstrap-Kette ist dafuer gebaut: `build_usb_payload.py` erzeugt ein
FLIC-File mit RCE-Kommando und angehaengten Skripten; unter qemu mit den
bekannten Basen lief das bis zur Root-Stage (mit Mocks).  Die Basen muessen
dafuer auf der Bench gemessen werden (Konsolen-/Debug-Zugang oder
wiederholte Beobachtung); auf der Stock-HU ohne Zugang ist das der offene
Punkt.

## 3. Root-Aktion

### 3.1 UID und PSM-LPE

USB -> `vmostAuxInUSB` als `media`.  Aus einer media-Shell fuehrt der
D-Bus-Aufruf an `psmd` (User=root) zu Root:

```text
/bin/dbus-send --system --print-reply --dest=com.windriver.PSM \
  /com/windriver/PSM com.windriver.PSM.CreateNewUser string:";sh /tmp/r;#"
```

`psmd` baut `system("/bin/adduser -D %s")`; der fuehrende `;` laesst
`adduser -D` ohne Argument scheitern (kein neuer Nutzer, keine
`/etc/passwd`-Aenderung), danach laeuft `sh /tmp/r` als root.  Die
DBus-Policy `system_local.conf` erlaubt `user="media"` mindestens
`send_path="/com/windriver/PSM"`.  Wenn der Media-Prozess bereits root ist
(z.B. `vmostMMP`), laeuft die Root-Stage direkt.

### 3.2 Root-Stage

`root_stage.sh` macht bewusst **kein** `debug_mode_manager start`:

- `mount -o remount,rw /home` (nur auf der HU, wenn kein Test-Root gesetzt),
- Recovery-Public-Key in `/home/root/.ssh/authorized_keys` (Modus 700/600),
- `/usr/sbin/sshd` starten, falls kein `sshd` laeuft,
- iptables-ACCEPT-Regel `-i usbDLink0 -p tcp --dport 22` und fuer `eth0`
  einfuegen (kein Firewallprofil-/Switch-Wechsel, DLT 3490 bleibt unberuehrt),
- `ifconfig usbDLink0 192.0.2.2 netmask 255.255.255.0 up` best effort,
- Marker `/tmp/flic_stock_root_done` und Log `/tmp/flic_stock_root.log`.

Warum nicht `debug_mode_manager start`: Es schaltet die Firewall-Links auf
Debug und kann DLT/Firewall-Zustand veraendern; fuer den Installer genuegt
zunaechst Port 22 auf `usbDLink0`.  Falls sshd/iptables so nicht kommen, ist
`debug_mode_manager start` der Fallback (Debug-Profil erlaubt 22 auf
`usbDLink0`/`eth0` und 3490); auf Bench testen, nicht auf dem Alltagsauto.

Der Installer verwendet das Keypair in `~/.f31-carplay-installer/ssh/`
(`installer/core.py::ensure_key` ueberspringt die Generierung, wenn
`id_rsa` und `id_rsa.pub` existieren).  Fuer die Bench:

```bash
mkdir -p ~/.f31-carplay-installer/ssh
cp exploit/flic_stock/recovery/id_rsa exploit/flic_stock/recovery/id_rsa.pub \
   ~/.f31-carplay-installer/ssh/
```

Der oeffentliche Schluessel ist in `root_stage.sh` eingebettet.

### 3.3 Was an der Root-Kette qemu-getestet ist

- `build_usb_payload.py` erzeugt ein 5982-Byte-FLIC mit Bootstrap bei
  Offset 512 und Root-Stage bei Offset 2048.  Unter qemu (Root) extrahiert
  das RCE-Kommando `bootstrap.sh`, dieses extrahiert `root_stage.sh` und
  fuehrt es aus.  Die Logs zeigen `FLIC_STOCK_ROOT_STAGE_BEGIN`,
  `authorized_keys staged`, `sshd pid=`, `iptables port 22 rules inserted`,
  `FLIC_STOCK_ROOT_STAGE_DONE`; die gemockten Kommandos `sshd`, `iptables`,
  `ifconfig` wurden aufgerufen.
- Mit `FLIC_MOCK_UID=65534` nimmt `bootstrap.sh` den PSM-Zweig und setzt den
  exakten Aufruf mit `string:;sh /tmp/r;#` ab (Mock-Log).
- `root_stage.sh` laeuft unter der EVFS-BusyBox-ash in qemu mit Mocks durch.
- **Nicht getestet:** echtes `psmd`/D-Bus, echtet `sshd`, echte
  iptables-Regeln, systemd-Dienste, USB-Media-Index/Abspieltrigger,
  USB-Ethernet-Adapter.

Logs:
[`root_payload_qemu`](../exploit/flic_stock/evidence/root_payload_qemu.txt),
[`media_branch_psm_mock`](../exploit/flic_stock/evidence/media_branch_psm_mock.txt),
[`root_stage_busybox`](../exploit/flic_stock/evidence/root_stage_busybox.txt).

## 4. Hardware-Testplan (nur Bench-HU, 12 V, nicht Alltagsauto)

Vorbedingungen: freigegebene Bench-HU mit 130_026_001, 12-V-Labornetzteil,
USB-Stick (FAT32, ein eindeutiges Video-File), DUB-E100/AX88772B-Adapter,
Laptop mit `recovery/id_rsa`, serieller/Konsolen- oder DLT-Mitschnitt wenn
vorhanden, FIS-/Shadow-Backup.  Kein Test am rollenden Fahrzeug.

1. **Baseline/Messung:** `cat /proc/sys/kernel/randomize_va_space` und
   Prozess-Maps (falls Bench-Zugang) dokumentieren.  Ohne Zugang: vermerken,
   dass ASLR ungemessen ist.  DLT 3490 und SSH 22 vor dem Test pruefen.
2. **H0 - Abspielbarkeit:** `p.mp4` mit harmlosem FLIC/`hijack`-Payload
   (`vmostAuxInUSB`, `g_free -> abort`, 300+ Warmup-Frames, > 4096 Byte) auf
   den Stick.  USB einstecken, Medienbrowser: wird die Datei unter Videos
   gelistet?  Datei abspielen.  Erwartung: Dienst endet per SIGABRT
   (Service-Restart, ggf. Watchdog), Marker/Journal pruefen.  Wenn nicht
   gelistet: `.mpg`, `.mpeg`, `.m4v` und Dateigroesse/Endung variieren;
   parallel Index-/Datenbank-Logs ansehen.
3. **H1 - Absolute-Write-Bestaetigung:** `hijack` mit `g_file_test@got ->
   abort` oder `g_free -> abort` und 300 Warmup-Frames; pruefen, ob der
   Prozess beim erwarteten Call (z.B. LUM-Restore/Dateioperation) stirbt.
   Das belegt die feste Main-Adresse auf echter Hardware.
4. **H2 - Root-Kette, Known-Layout:** falls ASLR aus oder Basen gemessen:
   `build_usb_payload.py` mit den gemessenen Basen bauen, `p.mp4` auf den
   Stick, abspielen.  Erwartete Marker: `/tmp/flic_stock_bootstrap.log`,
   `/tmp/flic_stock_psm.log`, `/tmp/flic_stock_root_done`; danach
   `ssh -i recovery/id_rsa root@192.0.2.2` und Port 22 pruefen.  Wenn der
   Media-Prozess root ist, entfaellt PSM; Log zeigt UID 0.
5. **H3 - PSM/Resolver (nur falls H1/H2 stabil):** `flic_stock.py resolver`
   mit `--arm-symbol g_file_test` (oder `g_free`) und einem Dateinamen mit
   Shell-Metazeichen; LUM-Restore/Replug ausloesen.  Erwartung: Marker-Datei
   aus dem Dateinamen-Kommando.  Hohes Crash-Risiko; nur Bench, vorher
   Backup.
6. **Aufraeumen:** Recovery-Key aus `authorized_keys` entfernen, iptables-
   Regeln loeschen, `/tmp/flic_stock*` und `/tmp/b`, `/tmp/r` entfernen,
   Dienst neu starten, FIS/Shadow-Backup vergleichen; einen etwaigen
   PSM-Testnutzer `x` per `DeleteUser` entfernen.

## 5. Offene Punkte

1. Wird ein `.mp4`-benannter FLIC-Inhalt vom Medienindexer gelistet und vom
   Player (`decodebin2`) abgespielt?  Hardware.
2. Ist ASLR auf der HU aktiv?  Kernel-Cmdline/config und Runtime sagen es
   nicht; nur Bench-Messung.
3. Findet der Resolver einen deterministischen Main-Call mit
   angreiferkontrolliertem Argument, bevor konkurrierende unaufgeloeste
   PLT-Aufrufe den Prozess brechen?  Kandidaten siehe 2.3; braucht
   LUM-/Track-Timing-Analyse und Bench-Test.
4. Funktionieren `psmd`-D-Bus-Policy und `CreateNewUser` auf der HU wie
   statisch gelesen?  Echtes `psmd`/D-Bus nicht in qemu gelaufen.
5. Funktionieren `sshd`-Start (OpenSSH 5.2p1, Key-/PAM-Konfiguration) und
   iptables-Regeln ohne `debug_mode_manager`?  Hardware; sonst Fallback
   Debug-Manager.
6. Kann der Media-Prozess bei einem Crash den `mm_auxin_usb*`-Watchdog
   (180 s) oder einen Reboot ausloesen?  Dienst-Unit hat
   `OnFailure=msr-fake-action`; auf Bench beobachten, nicht am Alltagsauto.
7. Der bekannte Plugin-GOT-PoC (`flic_poc.py`) bleibt unter ASLR unbrauchbar,
   solange keine Basen geleakt sind; seine 126-Byte-Kommando-Grenze ist fuer
   die Bootstrap-Extraktion ausreichend (104 Zeichen im Build).

## 6. Dateien

- Generator: [`exploit/flic_stock/flic_stock.py`](../../exploit/flic_stock/flic_stock.py)
- USB-Builder: [`exploit/flic_stock/build_usb_payload.py`](../exploit/flic_stock/build_usb_payload.py)
- Bootstrap/Root-Stage: [`bootstrap.sh`](../../exploit/flic_stock/bootstrap.sh),
  [`root_stage.sh`](../../exploit/flic_stock/root_stage.sh)
- Recovery-Key: [`recovery/id_rsa`](../exploit/flic_stock/recovery/id_rsa),
  [`recovery/id_rsa.pub`](../exploit/flic_stock/recovery/id_rsa.pub)
- Testlauf: [`run_tests.sh`](../exploit/flic_stock/run_tests.sh)
- Evidenz: [`evidence/`](../exploit/flic_stock/evidence)
- Kurzuebersicht: [`exploit/flic_stock/README.md`](../exploit/flic_stock/README.md)
