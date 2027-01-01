# vmostd 1038 / HifiTuner 20000+20002 - F028 Debug-Ports (25.12.2026)

Statische Analyse an EVFS/AFS 130.026.001; zusaetzlich lokale qemu-arm-Tests mit
`vmostd` und Dummy-Plugins. Kein Fahrzeug, kein Netz gegen fremde Ziele.
Keine Aenderung an `installer/`.

## Ergebnis

- **vmostd TCP 1038 ist eine unauthentische VMOST-RPC-Schnittstelle als root.
  Sie liefert aber keinen belegten Root-Codeexec und kein Dateischreiben.**
  Die einzige Prozessstart-Stelle (`g_spawn_command_line_async` in
  `autostartApplication`) ist an die per `-a/--appsconfig` geladene
  Anwendungskonfiguration gebunden. `vmostd.service` startet ohne `-a`; der
  globale Zeiger `apps_conf_folder` (0x2cb00, BSS) bleibt NULL und
  `autostartInit` kehrt sofort zurueck. Kein Netzwerk-Request setzt diesen
  Zeiger oder den Plugin-Pfad. Plugins werden nur beim Start aus
  `/etc/vmostd.conf` geladen.
- **HifiTuner 20000/20002 sind zwei TCP-Lab-Server (Radio Debug Tool), die
  nur bei aktivem RDTool-Task gestartet werden; ein Lauschen direkt nach dem
  Boot ist nicht belegt.** Sie enthalten keinen Shell-/Prozessstart-Import.
  Wichtig: Je nach HWID/Variante laeuft `HifiTuner_evo.service` als **root**
  (siehe unten), nicht als `hifituner`.
- 65200 (HBTrace, hbcom) war nicht Gegenstand dieser Runde.

## vmostd

### Listener und Start

- `evfs_root/1608752697/ev_fs/lib/systemd/system/vmostd.service`:
  `User=root`, `ExecStart=/usr/bin/vmostd` (keine `-a`-Option),
  `CapabilityBoundingSet=CAP_DAC_OVERRIDE`.
- `vmostd.socket`: `ListenStream=/run/vmost_sockstream`; zusaetzlich oeffnet
  `vmostd` selbst ohne `--notcp` TCP auf `0.0.0.0:1038`.
  Beweis: `vmostd` bei 0x1988c setzt das sockaddr-Portfeld auf `0x0E04`
  (netzwerk-byte-order = 1038), bind bei 0x198a4, listen bei 0x1999c.
  Der Log-String ist `TCP Server socket listening on port %d`.
- UDS-Fallbackpfad `/tmp/vmost_sockstream` ist im Binary vorhanden
  (`IPC: Failed to bind server socket %s ... Trying alternate socket`).
- qemu-Test mit Sysroot und `MostPlugin=dummyplugin` (aus
  `/tmp/vmostd-bench`, nicht im Repo) zeigte im strace:
  `bind(5,{sin_family=AF_INET,sin_port=htons(1038),sin_addr=inet_addr("0.0.0.0")})`
  und `listen(5,128)`, dazu `bind`/`listen` auf `/run/vmost_sockstream`.

### Protokoll (sockstream, verifiziert)

Header 24 Bytes, little endian:

| Offset | Feld | Bedeutung |
|---|---|---|
| 0 | u32 type | Request 0x07 = ioctl; Response 0x0d; 0x05 = MOST-Message (sendMostMsg); 0x08 = NetworkMaster-Status; 0x02 z.B. FBlock-Registrierung |
| 4 | u32 seq | Transaktionsnummer des Clients |
| 8 | u32 client | im Request 0xffffffff |
| 12 | u32 reserved | bei ioctl-Requests 8 (wie libvmostclient) |
| 16 | u32 payload_len | Laenge der nachfolgenden Nutzlast |
| 20 | u32 unused | Client-Zeiger; wird vom Daemon ignoriert/ersetzt |
| 24 | payload | Typ-abhaengig |

ioctl-Request (type 7): `u32 cmd, u32 data_len, data`.
Response (type 0x0d): Header mit `seq` im Feld 4, Request-`seq` im Feld 8;
Payload: `u32 result, u32 data_len, data`.

Alternativ existiert `vmostctl` im Image, das dieselben Frames erzeugt
(Beleg: strace von `vmostctl -l` und `-i` gegen den qemu-Daemon).

Verifizierter TCP-Test ohne `vmostctl` (Python, kein Auth-Handshake):

```
Request  type=7 seq=0x7a client=0xffffffff reserved=8 len=8 unused=0
         payload: cmd=0, data_len=0
Response type=0x0d seq=0x1f ack=0x7a reserved=8 len=10
         payload: 00000000 02000000 ffff  (result=0, data_len=2, own addr=0xffff)
```

`vmost_client.py` in diesem Ordner ist ein minimaler Client fuer die
read-only ioctls. Getestet gegen den qemu-Daemon: `addr` (cmd 0) -> 0xffff,
`mpr` (cmd 11) -> 0x01, `fblocks` (cmd 9) -> leer, `shadows` (cmd 8) -> leer,
`counts` (cmd 7/6) -> 0/0. Keine Authentisierung, kein Token, keine
Client-Zertifikate.

### ioctl-Kommandos (sIoctl, 0xbd5c)

Der Handler liefert nur Zustand oder setzt feste Flags; er nimmt **keine
Datei-/Kommandoargumente** entgegen.

| cmd | Wirkung |
|---|---|
| 0 | 2 Byte logische Knotenadresse (live 0xffff) |
| 1..5 | 4 Byte interne Konfigurations-/Statusfelder |
| 6 | 4 Byte Anzahl Shadow-FBlocks |
| 7 | 4 Byte Anzahl FBlocks |
| 8 | Liste Shadow-FBlocks (8-Byte-Eintraege) |
| 9 | Liste FBlocks (8-Byte-Eintraege) |
| 10 | 4 Byte weiteres Statusfeld |
| 11 | 1 Byte MPR (holt den Wert aus dem MOST/CMDI-Plugin; live 0x01) |
| 12 | Diagnose-String (`diagnoseDispatcher`) |
| 0x80000001..5 | setzt die Felder cfg+16/0/4/8/12 auf fest -1; kein Request-Datenwert |
| 0x80000006 | `decentralRegistry_refresh()` |
| sonst | Fehler 29 |

(Negative Kommandos 0x8000000x werden in der Switch-Tabelle tatsaechlich
nur mit einem festen Wert -1 beschrieben; das ist kein "Set"-Kommando mit
Angreiferwert.)

### Autostart / Prozessstart / Dateischreiben

- `autostartApplication` (0x101b0): sucht in der konfigurierten Liste nach
  FBlock/Inst, vergleicht `[r1]` und `[r1+1]`; bei Treffer
  `chdir(entry->working_dir)` und `g_spawn_command_line_async(entry->command_line)`.
  Der Zeiger auf den Kommandostring liegt im Konfigurationseintrag (Feld +4),
  nicht in der Netzwerknachricht.
- `readConfig` (0x1047c) liest Key-Files aus dem Ordner, der per
  `-a/--appsconfig` uebergeben wird. Schluessel: `Application`, `FBlocks`,
  `CommandLine`, `WorkingDirectory`. Der einzige Aufrufer von `readConfig` ist
  `autostartInit` (0x109d8); der einzige Aufrufer von `autostartInit` ist
  `dispatcherInit` (0x10f68) beim Start.
- `vmostd.service` hat kein `-a`. `apps_conf_folder` ist BSS (0x2cb00) und wird
  nur in `dispatcherInit` gelesen. Der qemu-strace ohne `-a` zeigte keinen
  `opendir`-Aufruf. Ohne Apps-Konfiguration gibt es keine Eintraege, also
  keinen `g_spawn`-Aufruf.
- Im ganzen Binary gibt es genau einen Aufruf von
  `g_spawn_command_line_async` (0x102f4). Weitere exec-/system-/popen-Importe
  fehlen (`nm -D`).
- Plugin-Laden: `interfacePluginLoad` bei 0xc830, `cmdInterpreterPluginLoad`
  bei 0xc900; beides im Startpfad aus `/etc/vmostd.conf`. Es gibt keinen
  Netzwerkpfad auf `vmostPluginLoad`, `PluginsDir`, `MostPlugin` oder
  `CmdiPlugin`.
- Datei-IO: `open`/`fork`/`write` liegen in `main` (0xc540/0xc4f0/0xc58c) und
  dienen Daemonisierung/PID-Datei. Kein Datei-Open/Write in den
  Socket-Handlern.

### Restrisiken / offen

- Der Parser vertraut `payload_len` aus dem Header ohne sichtbare Obergrenze
  (`vmostSockStreamDataDemarshalBlocking`); ein grosser Wert kann mindestens
  viel Speicher anfordern. Fuzzing auf Speicherfehler steht aus.
- Ein Client kann ueber Typ 5 MOST-Nachrichten senden und FBlocks
  registrieren; damit sind app-interne FBlock-Callbacks erreichbar. Eine
  konkrete Root-Kette daraus wurde nicht gefunden und ist nicht ausgeschlossen.
- Falls ein anderer Fehler lokales Schreiben in einen Apps-Config-Ordner
  ermoeglicht und `vmostd` mit `-a` gestartet wird, wuerde der Autostart-Pfad
  daraus Root-Codeexec machen. Beides ist im Referenz-Image nicht der Fall
  (`-a` fehlt, keine Config-Dateien).
- Der Live-Start koennte durch ein nicht im Image enthaltenes Override
  abweichen; am Geraet mit `ps`/`ss` pruefen.

## HifiTuner 20000/20002

- `HifiTuner.service`: `User=hifituner`, `ExecStart=/optmmc/HifiTuner/bin/hifituner_srv`,
  Condition `HasNotCRThirdTuner`.
- `HifiTuner_evo.service`: `User=root`, `ExecStart=/optmmc/HifiTuner_evo/bin/hifituner_evo_srv`,
  Condition `HasCRThirdTuner`. Beide Units sind in `entertainment.target.wants`
  verlinkt und schliessen sich ueber die HWVID-Conditions aus. In
  `system/etc/variants.xml` haben 23 Varianten `HasCRThirdTuner=True`, darunter
  12 EntryNAV-Varianten; die Ziel-HU kann also je nach HWVID den root-Evo-Dienst
  starten. Das ist ohne HWVID/Coding der konkreten HU offen.
- Listener-Code in `appdirs/HifiTuner/lib/libHifiTuner.so.18.5.0.0`:
  - `ri_RadioDebugTool::Rdt_SERVE` (0x1f94ec): `socket(AF_INET,SOCK_STREAM)`,
    `htons(20000)` bei 0x1f9618, `bind(0.0.0.0:20000)` bei 0x1f9644,
    `listen(10)` bei 0x1f968c, `accept` bei 0x1f9708. Keine Auth-/Token-Pruefung im Bind-/Accept-Code gefunden (Protokoll nicht live verifiziert).
  - `ServerLabTool` (0x1e0408): `htons(20002)` bei 0x1e04d0,
    `bind(0.0.0.0:20002)` bei 0x1e04fc, `listen(10)` bei 0x1e0530.
    Keine Auth-/Token-Pruefung im Bind-/Accept-Code gefunden (Protokoll nicht live verifiziert).
  - `libHifiTuner_evo.so.18.22.0.0` enthaelt dieselben Funktionen und Ports
    20000/20002.
- Startbedingung: `Rdt_SERVE` wird aus `i2c_Rs232TaskRx` bei 0x1e18b8 im
  Flag-gesteuerten Loop (cfg+0x54) aufgerufen; `ServerLabTool` aus
  `DecodeMsgRx` bei 0x1e2050 nur in einem bestimmten Kommando-Zweig. Ein
  unbedingter Aufruf beim Dienststart ist nicht belegt; die Ports koennen
  daher im Debug-Boot offen sein, muessen aber live (ss/netstat) bestaetigt
  werden.
- Keine Prozessstart-/Shell-Importe in beiden Libraries (`nm -D`: kein
  system/popen/exec/fork). `fopen/open/rename/write` stammen aus der
  Persistence-Komponente (`C_CONF_MEM`, feste Pfade `/home/hifituner/...`).
  Die Lab-Kommandos arbeiten auf Tuner-/HD-Radio-/RDS-Zustand
  (`ri_RadioDebugTool`, `C_I2C_SMART_RADIO`). Ein Dateischreib- oder
  Root-Kommandopfad ueber 20000/20002 ist damit nicht belegt; die
  vollstaendige Kommando-Enumeration des RDT-Protokolls steht aus.
- Firewall: `fw-debug-mode-v4` Zeilen 129-130 erlauben 20000/20002 nur in
  `debug-input-debug` (usbDLink0), nicht in `debug-input-hsfz` (eth0).

## Dateien

- `vmost_client.py` - minimaler read-only VMOST-Client (TCP 1038 oder UDS).
- `README.md` - dieser Bericht.
