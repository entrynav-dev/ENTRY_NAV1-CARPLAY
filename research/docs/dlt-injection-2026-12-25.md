# DLT-Injection in LayerManagerService - Root-Kette (25.12.2026)

Unter qemu mit den echten 130.026.001-Binaries ist die Kette bis zur
Root-Kommandoausfuehrung belegt. Der Installer 0.6.3 nutzt sie im
Hybrid-Feldmodus, aber nur im Boot-Race-Fenster nach einem Headunit-
Neustart. Auf einem laufenden HMI ist der 0x1001-Overflow nicht sicher,
weil das zweite Display dort bereits geoeffnet ist. **Auf der Headunit ist
die Kette nicht getestet; Boot-Timing, Heap-Layout, ASLR-NUL-Fallback,
Debug-Manager und HMI-Neustart sind dort offen.** Die fruehere Annahme, ein Stacktrace-Leak mit
`printStackTrace` sei noetig, ist ueberholt: Der Stacktrace endet in
`exit(-1)` und toetet den DLT-Receiver-Thread. Die aktuelle Kette ist
nicht-destruktiv und braucht keinen Stacktrace.

## 1. Erreichbarkeit und Schwachstelle

- `dlt-daemon 2.9.0` lauscht im Hybrid-Feldmodus auf TCP 3490, ohne
  Authentisierung. Der Daemon reicht Service-IDs ausserhalb des
  Control-Bereichs als DLT-Injection an lokale Kontexte weiter.
- `LayerManagerService` (Unit `LayerManager.service`, laeuft als root)
  registriert APID `LMSA`, CTID `LMSC` und Callbacks fuer die
  Injections-IDs `0x1000..0x1004`.
- `0x1001` erreicht `NvOverlayWindowSystem::diagnosticTrap` in
  `libTegra2Renderer.so` (um `0xa0e4`). Dort allokiert
  `new uint32_t[2048]` ein 8192-Byte-Array; die whitespace-getrennten
  Zahlen werden mit `strtoul` ohne Laengenpruefung hineingeschrieben.
  Jedes weitere Token ist ein 32-Bit-Write hinter dem Array.
- Unmittelbar hinter dem Array liegt das zweite X11-`Display` (`0x948`-Byte-
  Chunk). In qemu: Array `0x3dd004a0`, Display `0x3dd024a8`, also
  `dpy = arr + 0x2008`. Der Parser ueberschreibt die Chunk-Header-Worte
  mit `[0x2008, 0x94d]`, damit die Heap-Metadaten gueltig bleiben.
- `-XSendEvent` verwendet `dpy->wire_vec[12]` bei `dpy+0x2f0` als
  Wire-Callback. Der Callback wird mit `r0=dpy`, `r1=Event*`, `r2=sp`
  aufgerufen. Nach dem Wire-Callback kann `XSendEvent` einen Flusher aus
  `dpy+0x7c` mit `r0=dpy` aufrufen.

## 2. Root-Kette

### 2.1 Warmup

Eine harmlose 0x1001-Injection mit `0 0 0 ` legt das 8192-Byte-Array an.
Der anschliessende Renderer-Wake oeffnet das zweite Display. Die naechste
0x1001-Injection gibt das alte Array frei, bekommt denselben Chunk wieder
und kann dessen Nachbar, das Display, ueberschreiben. Der Installer wartet
nach dem Warmup 1,0 s.

### 2.2 libc-Leak ueber gefaktes DltContextData

Die Leak-Injection ueberschreibt `dpy+0..0x817` mit einem gefakten
`DltContextData`:

| Offset | Wert | Bedeutung |
|---|---|---|
| `0x000` | `0x34260` | `handle = &strlen@got` (aufgeloester libc-Zeiger) |
| `0x068` | `0x34700` | Sicherer Schreibpuffer fuer Xlib |
| `0x06c` | `0x34700` | `bufptr` |
| `0x070` | `0x34800` | `bufend` |
| `0x07c` | `0x108f0` | Flusher `dlt_user_log_write_finish@plt` |
| `0x094` | `1` | `_XFlush` steigt sicher aus |
| `0x2f0` | `0x108c0` | Wire-Slot `getenv@plt` |
| `0x4c4` | `0` | Lock-Info null |
| `0x4d0` | `0` | Lock-Funktionen null |
| `0x804` | `0` | `DltContextData.size` |
| `0x808` | `1` | `log_level = DLT_LOG_FATAL` |
| `0x80c` | `0` | Trace-Status |
| `0x810` | `0` | `args_num` |
| `0x814` | `0` | Kontextbeschreibung |

Ablauf:

1. `XLockDisplay` sieht die genullten Lock-Felder und kehrt zurueck.
2. `XSendEvent` ruft `getenv(dpy)`. Die ersten Bytes von `dpy` sind
   `60 42 03 00` (Bytes des Handle-Zeigers); getenv findet keine Variable
   und liefert 0. XSendEvent schreibt daher keinen Request und setzt
   `r4` nicht auf den Stack.
3. XSendEvent ruft den Flusher `dlt_user_log_write_finish(dpy)`.
4. `dlt_user_log_write_finish` liest `handle` aus `dpy+0`. Es prueft
   `handle != 0` und `handle->contextID[0] != 0` (Byte an `handle`).
   Es liest `handle->mcnt` (Byte an `handle+8`), erhoeht es und kopiert
   die Bytes an `handle` bis zum ersten NUL in die 4-Byte-CTID
   (`dlt_set_id` in libdlt 2.9.0).
5. Der Logframe mit APID `LMSA`, unbekannter CTID, msin `0x11` und leerem
   Payload wird vom Daemon an alle Clients weitergeleitet. Ein Listener
   liest die vier CTID-Bytes als libc-Zeiger.

Mit `handle = &strlen@got` ist der Zeiger die aufgeloeste libc-Adresse von
`strlen`. Im Referenz-libc 2.15 hat `strlen` den Offset `0x758d0` und
`system` den Offset `0x37f98`:

```
libc_base = leaked_strlen - 0x758d0
system    = libc_base + 0x37f98
```

Im qemu mit den echten Binaries:

```
CTID           = d0 98 d4 3f  (0x3fd498d0 = strlen)
libc_base      = 0x3fcd4000
system         = 0x3fd0bf98
```

Der `mcnt`-Schreibzugriff erhoeht das niedrigste Byte des GOT-Slots bei
`handle+8`, hier `dlt_register_context@got` (`0x34268`). Die Funktion wird
nur beim Service-Start in `Log::Log()` aufgerufen; danach ist der Eintrag
unkritisch. Der `strlen`-GOT-Eintrag selbst bleibt unveraendert.

### 2.3 NUL-Bytes im CTID-Fallback

`dlt_set_id` kopiert bis zum ersten NUL und fuellt den Rest der CTID mit
Nullen. Enthaelt ein libc-Zeiger ein NUL-Byte, ist der Leak unvollstaendig.
Der Installer probiert deshalb der Reihe nach mehrere aufgeloeste
libc-GOT-Slots. Alle haben unterschiedliche niedrige 12 Bit und werden
nur akzeptiert, wenn das Leak vollstaendig, die unteren 12 Bit
offset-konsistent und die libc-Basis seitenaligned ist.

| Symbol | GOT-Slot | libc-Offset | `handle+8` (mcnt-Nachbar) |
|---|---|---|---|
| `strlen` | `0x34260` | `0x758d0` | `dlt_register_context` |
| `signal` | `0x341c4` | `0x2a108` | `__gmon_start__` |
| `opendir` | `0x3419c` | `0x9245c` | `__throw_bad_cast` |
| `strtol` | `0x3428c` | `0x30870` | `dlt_unregister_app` |
| `strncpy` | `0x341e0` | `0x75c10` | `__cxa_rethrow` |

Alle fuenf Slots waren in qemu zum Leak-Zeitpunkt aufgeloest. Die
zusaetzlich geprueften Slots `memmove` (`0x342fc`), `close` (`0x342c8`),
`getsockname` (`0x34194`) und `unsetenv` (`0x34188`) waren dort noch nicht
aufgeloest und zeigen auf den PLT-Resolver `0x1078c`; sie werden nicht
verwendet. Die Nachbarn der fuenf Kandidaten sind Start- oder Fehlerpfade.
Ein `signal`-Leak veraendert `__gmon_start__@got`; `opendir` veraendert
`__throw_bad_cast@got`; `strtol` veraendert `dlt_unregister_app@got`;
`strncpy` veraendert `__cxa_rethrow@got`. Nach dem Start sind die
Nachbarn im normalen Betrieb nicht benutzt.

Getestet wurde in qemu:

- Ein unaufgeloester GOT-Slot als Handle lieferte einen verkuerzten
  CTID-Frame, der Dienst lebte weiter.
- Ein kuenstlicher Handle mit Bytes `41 42 00 44` lieferte CTID
  `41 42 00 00`; der Dienst und normales DLT-Logging liefen weiter.
- Der Fallback-Mechanismus ist im Installer implementiert und durch
  Unit-Tests mit einem abgeschnittenen CTID-Frame abgedeckt. Auf Hardware
  wurde er noch nicht ausgeloest.

### 2.4 System-Kommando

Die System-Injection setzt:

- das Kommando ASCII-kodiert an `dpy+0`, maximal 103 Byte plus NUL,
- `dpy+0x2f0 = system`,
- `dpy+0x7c = 0` (kein Flusher),
- `dpy+0x4c4 = 0`, `dpy+0x4d0 = 0`,
- `dpy+0x068/0x6c/0x70` auf den Scratch-Puffer,
- `dpy+0x94 = 1`.

XSendEvent ruft dann `system(dpy)` als Wire-Callback. Der Rueckgabewert
ist 0, wenn das Kommando erfolgreich war. Bei einem Fehler schreibt Xlib
den 44-Byte-Request in den Scratch-Puffer; die Safe-Felder verhindern
einen Absturz. Im qemu lief:

```
/usr/bin/id > /tmp/f31_uid 2>&1; echo STAGE2_OK > /tmp/f31_stage2
```

als `uid=0 euid=0 gid=0`. Der Dienst und GDB lebten weiter; ein zweiter
Leak und eine weitere Injection danach waren erfolgreich.

### 2.5 Wiederholung durch normale Renderer-Wakes

Nach dem Leak steht in `dpy` noch der Leak-Zustand: `wire=getenv`,
`flusher=finish`. Jeder normale XSendEvent mit Event-Typ 12 ruft dann
`getenv` und anschliessend `finish` auf (ein weiterer Fake-Logframe und
ein weiterer `mcnt`-Inkrement). Nach der System-Injection steht
`wire=system`; jeder normale Wake wuerde das Kommando erneut ausfuehren.
Deshalb:

- Die Installer-Kommandos sind mit einem zufaelligen `mkdir`-Guard
  geschuetzt: `mkdir /tmp/<2 Zeichen>&&...`. Nur der erste Aufruf loest
  die Aktion aus; weitere Aufrufe brechen bei `mkdir` ab.
- Der Shadow-Befehl hat exakt 103 Byte:
  `PATH=/bin;mkdir /tmp/<g>&&cp /etc/shadow /tmp/f&&sed -i
  '/^root:/s/:[^:]*:/:ZqcUj1iyd7Zrs:/' /etc/shadow`.
- Der Debug-Befehl ist `PATH=/bin;mkdir /tmp/<g>&&/bin/debug_mode_manager
  start`.
- Shadow- und Debug-Guard werden getrennt und zufaellig gewaehlt.
- Nach dem Debug-Befehl sendet der Installer eine Quiet-Injection mit
  `wire=getenv`, `flusher=0`, leerem Display-Anfang. Damit loesen weitere
  Wakes weder Kommandos noch Fake-Logs aus, bis die HMI-Unit neu startet.

### 2.6 Vorbedingung: zweites Display noch geschlossen

Der globale Display-Slot (`libLayer+0x29a68`) ist zu Prozessbeginn 0. Erst
`wakeUpRendererThread` oeffnet ihn mit `XOpenDisplay`; der erste normale
HMI-Commit oder CreateShader kann das vor jedem Angriff erledigen. Bei
geoeffnetem Display schreibt der 0x1001-Overflow in den naechsten
Heap-Chunk statt in das Display. Im qemu-Preopen-Test starb der Dienst
an dieser Stelle, ohne Leak. Ein In-Process-Pfad, der den Slot wieder auf
0 setzt oder das Display sauber schliesst, ist nicht bekannt.

Deshalb gilt: Der 0x1001-Overflow darf nur laufen, wenn der Installer den
frischen LayerManager-Start beobachtet und mit einem bestaetigten Warmup
das Display selbst geoeffnet hat. Ein Neustart der Headunit ist Pflicht.
Die frueheren qemu-Erfolge mit `prepare()` liefen in einem Prozess, in dem
das Display noch nie geoeffnet worden war; sie belegen nicht die Kette auf
einem laufenden HMI.

## 3. Installer-Ablauf (0.6.3)

`AccessManager._dlt_bootstrap` laeuft nur, wenn DLT 3490 offen und SSH 22
zu ist:

1. Headunit neu starten: Der Installer versucht zuerst einen
   OBD2/ENET-ECUReset (`11 01`) auf dem Gateway. Kommt kein `51 01`, weist
   er auf den manuellen Neustart hin. Dann wartet er bis zu 300 s darauf,
   dass Port 3490 schliesst (nach 15 s notfalls mit erneutem Hinweis auf
   Handarbeit), und verbindet sich nach dem Neustart sofort mit beiden
   DLT-Sockets (bis zu 180 s). Ein separater Porttest vor dem
   Verbindungsaufbau entfaellt, damit keine Startlogs verloren gehen.
2. Auf die Startmeldung `Initialization complete success` der APID `LMSA`
   warten (25 s). Fehlt sie, ist das Display-Fenster verpasst; der
   Installer bricht ohne Overflow ab. `Startup complete. EnterMainloop`
   wird bewusst nicht als Trigger akzeptiert, weil es zu spaet kommt.
3. Benignen Warmup `0 0 0 0 0 12345 ` wiederholt senden, bis der
   0x1001-Handler seine Logzeile `Data Content :0 0 0 0 0 12345`
   bestaetigt (8 s). Erst dieser Warmup oeffnet das Display und legt die
   Array-Adjazenz an. Ohne Bestaetigung bricht der Installer vor dem
   0x2008-Overflow ab.
4. Leak mit Fallback-Kandidaten.
5. Shadow-Befehl senden: Sicherung nach `/tmp/f`, temporaerer Root-Hash
   (`[REDACTED-DLT-TEMP-PASSWORD]` / DES-Hash `ZqcUj1iyd7Zrs`). Der Guard verhindert
   Mehrfachausfuehrung.
6. Debug-Befehl senden: `/bin/debug_mode_manager start` (sshd/Firewall).
   Danach Quiet-Injection.
7. Auf Port 22 warten, mit dem temporaeren Hash per SSH als root anmelden.
8. Installer-Schluessel (RSA 2048) in `/root/.ssh/authorized_keys`
   installieren und Key-Login pruefen.
9. `/etc/shadow` aus `/tmp/f` wiederherstellen, Sicherung und Guard-
   Verzeichnisse entfernen.
10. `LayerManager.service` per SSH neu starten. Der neue Prozess verwirft
   den ueberschriebenen zweiten Display-Block; SSH, Debug-Modus und
   Installer-Schluessel bleiben erhalten. Scheitert der Neustart, bleibt
   der Root-Zugang bestehen; der Installer protokolliert einen Hinweis.

Die Befehle werden vor dem Debug-Start gesendet, weil der Debug-Start die
Firewall umstellen kann. Danach wird keine DLT-Verbindung mehr benoetigt.
Ein Abbruch in Schritt 1 bis 3 sendet keinen Overflow; der Nutzer kann die
Installation nach einem weiteren Headunit-Neustart wiederholen.

**Stock-Versuch ohne anfangs offene Ports (0.6.3):** Sind weder SSH noch
DLT offen, sendet `acquire_stock_attempt` ebenfalls `11 01`, wartet aber
nicht auf ein Port-Schliessen, sondern direkt auf DLT 3490 und den
frischen LayerManager-Start. Ab dort gelten dieselben Schritte 2 bis 10.
Voraussetzung: die HU bootet im Hybrid-Feldmodus (HUTR=1) und der
USB-Adapter wird im Boot erkannt. Der Versuch schafft keinen zusaetzlichen
Zugang; er automatisiert nur den Neustart. Details:
[obd2-enet-und-stock-2026-12-26.md](obd2-enet-und-stock-2026-12-26.md).

Im **Ein-Port-Modus** (0.6.3) liegen OBD2 und HU nacheinander auf derselben
Laptop-Schnittstelle: `192.0.2.1/24` plus Alias `203.0.113.253/16`.
Schritt 1 ist das optionale Lesen ueber OBD2/ENET. Dann wird das Ethernet-Kabel
vor der Installation auf den mittleren USB-Adapter umgesteckt. Der Installer
sendet in diesem Modus keinen OBD2-Reset, sondern pollt DLT 3490 und fordert
zum manuellen Neustart der Headunit auf. Ist der Port schon offen, wartet er
zuerst auf das Schliessen. Der Neustart bootet die Headunit mit dem
angeschlossenen USB-Adapter und ist damit die gleiche Boot-Bedingung wie beim
automatischen OBD2-Reboot im Zwei-Schnittstellen-Betrieb. Erst danach wird die
Boot-Race-Kette fortgesetzt; ohne frischen Startlog kein Overflow.

## 4. Was unter qemu belegt ist

- Kontrollfluss ueber `wire_vec[12]` (SIGSEGV bei `0xdeadbeee`).
- libc-Leak mit `handle=&strlen@got`: CTID `d0 98 d4 3f`; libc
  `0x3fcd4000`, `system` `0x3fd0bf98`.
- `system()`-Kommando als root, Service und GDB lebten weiter.
- Das echte Installer-Modul `installer/dlt.py` lief in einem frischen
  qemu-Prozess end-to-end: `prepare()`, `leak()`, `run_system()` mit
  `id > /tmp/f31_uid 2>&1; echo INTEGRATION_OK > /tmp/f31_marker`, danach
  `quiet()`. Die Marker zeigten `uid=0 euid=0 gid=0` und `INTEGRATION_OK`;
  nach `quiet()` loeste ein weiterer 0x1000-Probe keinen Flusher und keinen
  Fake-Frame mehr aus. Service und GDB lebten weiter. Das war der Zustand
  mit noch nie geoeffnetem Display, nicht die Boot-Race-Sequenz.
- **Preopen-Gegenprobe:** Wird vor dem Warmup ein normaler 0x1001-Wake
  injiziert oder ist das Display aus einem anderen Grund schon offen, liegt
  das Array nicht vor dem Display. Der Leak-Payload loeste im qemu-Test
  einen SIGSEGV im Dienst aus; es kam kein Leak an. Deshalb akzeptiert der
  Installer nur den Boot-Race mit gesehenem Startlog und Warmup-Ack.
- **Boot-Race in qemu (validiert):** Der Client war vor dem QEMU-Start
  verbunden; `wait_for_startup()` erkannte den echten Startlog
  `X11WindowSystem | Initialization complete success :0` nach 0.723 s.
  `race_warmup()` erhielt die echte Handlerzeile
  `NvOverlayWindowSystem | Got a diagnostic trap with length 16 Data
  Content :0 0 0 0 0 12345 ` (16 = Laenge der Warmup-Daten) 4,24 ms nach
  dem Startlog; danach liefen `leak()` (strlen, libc `0x3fcd4000`,
  system `0x3fd0bf98`), `run_system()` und `quiet()` durch. Die Marker
  zeigten `uid=0 euid=0 gid=0` und `BOOTRACE_OK`; Dienst und GDB lebten.
  Die finale Datei `installer/dlt.py` (sha256
  `10e94e2ae92c012ef2bbcdbf462b81dcf06ec18b504abe3d8c0477f614fb8ae0`)
  enthielt den `_startup_seen`-Guard; sie wurde mit diesem Lauf bestaetigt.
  **Gegenprobe:** Verbindet sich der Client erst nach dem Start, liefert
  `wait_for_startup()` nach 2,5 s `False`; der Test rief `race_warmup()`
  und `leak()` nicht auf, es gab keinen OOB, Dienst und GDB lebten.
  Ein Warmup-Ack ist genau einmal aufgetreten; der Ablauf ist unter qemu
  belegt. Hardware-Logfolge und Boot-Timing sind weiter ungemessen.
- Zweiter Leak nach dem Kommando; `dlt_register_context@got` wurde dabei
  jeweils um 1 erhoeht, `strlen@got` blieb unveraendert.
- NUL-Verhalten von `dlt_set_id` und ein verkuerzter CTID-Frame; Dienst
  und DLT-Logging ueberlebten.
- GOT-Aufloesung der fuenf Kandidaten zum Leak-Zeitpunkt.
- Der komplette Installer-Ablauf (SSH, Debug-Manager, Shadow, HMI-Neustart)
  ist **nicht** in qemu getestet; dafuer fehlen systemd/sshd im qemu-
  Gast. Die Einzelbausteine sind Unit-Tests, der SSH-Transport ist separat
  gegen den echten EntryNav1-`sshd` (OpenSSH 5.2p1) getestet.

## 5. Was auf Hardware offen ist

- **Vorbedingung zweites Display:** Auf einem laufenden HMI ist der
  Display-Slot bereits geoeffnet; der 0x1001-Overflow trifft dann einen
  anderen Heap-Chunk. Im qemu-Preopen-Test starb der Dienst. Der Installer
  sendet den Overflow deshalb erst nach Neustart, gesehenem Startlog und
  bestaetigtem Warmup; schlaegt eines davon fehl, sendet er keinen.
- **Boot-Fenster:** Auf Hardware ist ungemessen, ob USB-Ethernet-Adapter und
  DLT 3490 nach einem Neustart frueh genug erreichbar sind, um den
  LMSA-Startlog zu sehen und den Warmup vor dem ersten HMI-Commit
  abzuschliessen. Bei verpasstem Startlog bricht der Installer ohne
  Overflow ab. Die Startlogs sind aus qemu bekannt; die Hardware-Logfolge
  ist nicht gemessen.
- **OBD2-ECUReset:** `11 01` ist statisch im Gateway belegt, aber nicht am
  Fahrzeug getestet. Offen sind Antwort, Abbruch der Verbindung, Dauer bis
  DLT 3490 wieder offen und ob der Reset die ganze HU oder nur den
  Gateway-/MCU-Teil trifft. Ohne `51 01` bleibt der manuelle Neustart.
- **Ein-Port-Modus:** Kabelwechsel vor der Installation und manueller
  Headunit-Neustart sind nicht am Fahrzeug gemessen. Offen ist, ob das
  DLT-Polling den frischen LayerManager-Start zuverlaessig trifft; sonst
  wird kein Overflow gesendet.
- **Startup-Pfad (statisch geklaert):** `Tegra2Renderer::start` (0x5e28)
  erzeugt `NvOverlayWindowSystem` (0x5f8c) und ruft `X11WindowSystem::init`
  (0x15d20) auf. Der Konstruktor registriert die DLT-Callbacks 0x1000..0x1004
  bei 0x9d28..0x9db8, bevor `this+0x124/0x128` gesetzt werden
  (0x9dbc/0x9dd0). Der Startpfad oeffnet den globalen Display-Slot
  (`libLayer+0x29a68`) nicht; `X11WindowSystem::init` oeffnet nur den
  Hauptdisplay `[this+0x6c]`. Der Marker ist der erste synchronisierte
  sichere Punkt; ein Warmup davor ist unsicher, weil Felder und EventLoop
  noch nicht bereit sind.
- **HMI-Timing:** `HMI.service` ist `After=LayerManager.service`
  (`Type=dbus`, BusName `org.genivi.layermanagementservice`). Im qemu-Lauf
  wurde der BusName 164,5 ms NACH dem X11-Marker und 3,9 ms VOR
  `Startup complete. EnterMainloop` acquired; die Anfrage laeuft im
  Hauptthread von `initServiceMode`. Die HMI kann systemd-bedingt erst
  nach dem BusName starten, also nicht vor dem Marker. Systemd/HMI-Start
  und eigener Warmup laufen aber parallel: Im qemu kam die Warmup-Antwort
  4,24 ms nach dem Marker, der BusName erst 164 ms danach. Der Warmup
  muss der erste 0x1001-Callback nach dem Marker sein; er oeffnet das
  Display an seinem Ende. Der Leak als zweiter Callback nutzt die dann
  bestehende Array-Adjazenz; der Display-Slot ist zu diesem Zeitpunkt
  schon !=0, was fuer den OOB unerheblich ist, solange die neue
  0x2000-Allokation wie in qemu wieder vor dem Display landet. Ob die HMI
  auf Hardware vor der Warmup-Verarbeitung ein `executeCommand`/
  `createShader` sendet, ist nicht gemessen; das Restfenster ist die
  Zeit vom Marker bis zum Warmup. Ein Leak, der den Slot selbst erst
  oeffnen soll, ist dagegen nicht sicher.
- **Heap-Layout:** Hat der Warmup das Display selbst geoeffnet, muss es
  direkt hinter dem Array liegen. qemu zeigt das; auf der echten HU
  koennen andere Threads/Arenen die Reihenfolge veraendern. Dann kommt kein
  Leak-Frame an; der Installer bricht vor dem System-Kommando ab. Ein
  Fehlschlag kann dennoch den Heap beschaedigen.
- **ASLR-NUL-Fallback:** Die fuenf Kandidaten sind unter qemu ohne
  NUL-Byte; auf Hardware kann der erste Pointer ein NUL enthalten. Der
  Fallback ist implementiert, aber nicht auf Hardware ausgefuehrt.
- **Debug-Manager/Firewall:** `debug_mode_manager start` wurde auf der HU
  nicht getestet. Der Befehl ist der bereits dokumentierte Debug-Pfad.
- **Shadow-Wechsel:** `/etc/shadow` muss beschreibbar und das DES-Hash-
  Verfahren fuer `root` akzeptiert sein. Der urspruengliche Hash wird aus
  `/tmp/f` wiederhergestellt.
- **HMI-Neustart:** Der Neustart von `LayerManager.service` ist der
  vorgesehene Weg, den ueberschriebenen Display-Block zu verwerfen. Das
  Verhalten der HMI waehrend des kurzen Fensters (zweites Display
  ueberschrieben, Guards aktiv) und der Neustart selbst sind auf Hardware
  ungemessen.
- **CarPlay-Installation:** Die DLT-Kette stellt nur den Root-Zugang her.
  CarPlay-Bild/Ton/Touch und das fehlende HMI-Plugin sind weiterhin
  separate offene Punkte.

## 6. Dateien und Belege

- Installer: `installer/dlt.py` (Protokoll, Payloads, Leak, Guards),
  `installer/core.py` (`_dlt_bootstrap`), `installer/tests/test_installer.py`.
- Standalone-PoC (parallel zur Implementierung, im AirDrop):
  `/workspace/AirDrop/f31_entrynav_dlt_poc.py`.
- Die qemu-Rohartefakte (Listener-Frames, GDB-Logs, uid-Marker) lagen
  waehrend der Entwicklung unter `/tmp/dlt-deep/evidence/`; sie sind
  fluechtig. Die wesentlichen Messwerte stehen oben und in den Unit-Tests.
- GOT-/Symboladressen beziehen sich auf
  `extract/evfs_root/1608752697/ev_fs/usr/bin/LayerManagerService`,
  `extract/evfs_root/1608752697/ev_fs/lib/libc-2.15.so` und
  `extract/evfs_root/1608752697/ev_fs/usr/lib/libdlt.so.2.9.0`.
