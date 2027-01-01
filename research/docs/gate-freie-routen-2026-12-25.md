# Gate-freie Wege zu Debug/SSH/Root? Analyse (25.12.2026)

Statisch, offline. Quellen: `vmostcdcfb` (EVFS 130_026_001, SHA-256
`24432367dea6be03737635d4c9647690c57465a8e39c248e4cc5d9c92f4cb964`),
Gateway-Image 245C/245D/245E (SHA-256
`6de5425a554f72514147bd0de22c8d79272e5e64f9c7f70f92ff1e90bba60bb0`),
Rootfs/FIS-DB `etc/fis/db/00003A.xml`. Keine Hardware, kein Frame gesendet.

## 1. Ergebnis

**Es gibt keinen Handler in `vmostcdcfb` und keinen SID-0x31-Callback im
Gateway 245C, der `debug_mode_manager`, `sshd`, `startNET.sh`, `automatic`
oder die Debug-Firewall ohne das Gate (Session 0x60 + Security 0x15) startet.**
Gate-frei erreichbar sind nur:

| RID | Name | Wirkung | Gate |
|---|---|---|---|
| F028 (Subfunktion 3) | Status | liefert field/debug, kein Enable | frei |
| F028 (Subfunktion 1, Optionsbyte != 0x01) | Stop | field mode, sshd aus | frei |
| F021 | PersistencyClear | `rm -rf` zweier Persistenzpfade | Callback prueft kein 0x60/0x15; Zustellung an Linux nicht voll bewiesen |
| 0209 | WatchdogTriggerStop | `systemctl start StopHeartBeat.service` | kein Gate in vmost; im Gateway nicht in der 42er-Tabelle |

Kein weiterer Handler hat OS-Wirkung; die uebrigen 52 RID-Handler sind
Radio/Navi/BT/USB/HMI-Diagnose ohne `execv`/`system`/`popen`.

## 2. RID-Tabelle in `vmostcdcfb` (VA 0xA3830, 59 Eintraege, Stride 16)

Format: RID:u16, pad:u16, Start:u32, Status:u32, Stop:u32 (LE). Dispatcher
`0x16DD0`: Subfunktion 1 -> Start, 3 -> Status, 2 -> Stop; Stop NULL -> NRC 0x12.

| RID | Name | Start | Status | Was er tut |
|---|---|---|---|---|
| F028 | LinuxDebugFacilitiesActivation | 0x2AE14 | 0x2B118 | fork+execv `/bin/debug_mode_manager` start/stop/status |
| F021 | PersistencyClear | 0x202C4 | - | `rm -rf /var/opt/hbcom/persistence/*`, `rm -rf /var/opt/nav/persistence/early/*` |
| 0209 | SteuernWatchdogTriggerStop | 0x2A948 | - | ruft 0x61088; Payloadwert 0 -> `systemctl start StopHeartBeat.service`, sonst `signal(SIGALRM)+alarm()` |
| 4002 | HddUpdateFileDownload | 0x2A0E8 | - | D-Bus 0x5C334 (NavApp), kein exec |
| F026 | ReadFblocksFadoEsoc | 0x201D4 | - | liest F-Blocks |
| F020 | AccessToServicehistory | 0x262B8 | - | D-Bus/App-Servicehistory |
| 0208 | StatusPia | 0x22B18 | - | PIA-Status |

Korrektur: `0x2A948` ruft **nicht** `/bin/SetMMFactoryCoding`. Die Funktion
`0x2AA80` (mit `execv /bin/SetMMFactoryCoding`) ist separat und keinem
SID-0x31-Handler zugeordnet.

Strings: `0x89B3C /bin/debug_mode_manager`, `0x89B98
/tmp/CDC_IC_DebugStatus.txt`, `0x89BD8 field`, `0x89C00 debug`,
`0x8F5B0 start`, `0x8C9C4 status`, `0x86158 rm -rf /var/opt/hbcom/persistence/*`,
`0x86194 rm -rf /var/opt/nav/persistence/early/*`, `0x9312C systemctl start
StopHeartBeat.service`, `0x89914 /bin/SetMMFactoryCoding`.

## 3. Gateway-Tabelle 0x4D7E0 (42 Eintraege, Stride 8)

Kein Callback ausser F028 (0xDDBC0) erreicht `/bin/debug_mode_manager` oder
einen Prozessstart. Textsuche im 245C-Image: keine Strings `/bin/`, `/etc/`,
`/var/`, `debug`, `ssh`, `firewall`, `system`.

Callbacks mit Session-/Security-Getter: `0xDDBC0` (F028, 0x60/0x15 nur bei
Subfunktion 1 / Optionsbyte 1), `0xDBDC0` (RID 0x4001, Session == 0x03, kein
Security), `0xDB1A4` (RID 0x1002/0xA020/0x7000, Session == 0x03).

Schreibdienste: SID 0x2E (DID 0x1000) setzt nur RAM-Flags; SID 0x3E/0x85/0x86
nur IO-Control; SID 0x34-0x37 bauen Events/Queue, kein Flash-Schreiben im
Gateway; kein `WriteMemoryByAddress` (SID 0x3D) im Service-Record.

## 4. Rootfs / setuid (FIS-Soll)

| Pfad | Mode | Bemerkung |
|---|---|---|
| `/bin/busybox` | 104755 | BusyBox 1.18.4, `FEATURE_SUID`, `/etc/busybox.conf` fehlt |
| `/bin/su` | 104755 | braucht Root-Passwort |
| `/bin/debug_mode_manager-3.9.0` | 104750 | setuid root, gid 2002; Aufruf nur ueber F028 oder als root |
| `/bin/SetMMFactoryCoding` | 104750 | kein SID-0x31-Handler ruft sie |
| `/usr/bin/pkexec` | 104755 | PwnKit-Fingerprint (0.97) |
| `/usr/bin/msr` | 104750 | uid 2023, nicht root |

- `/etc/shadow` root-Hash `[REDACTED-ROOT-HASH]` (DES) in 130_016/130_026, nicht
  geknackt; alter Stand 010_006_019 hatte MD5-crypt mit Klartext `[REDACTED-PASSWORD]`.
- `sshd_config`: PasswordAuthentication yes, UsePAM yes, PermitRootLogin
  Default; kein `authorized_keys`.
- `/bin/busybox` ist der beste Abkuerzungskandidat, aber nur am Geraet
  belegbar (FIS-Mode ist Soll-Wert).

## 5. Offene Punkte

1. 0x0209: Handler 0x2A948 ruft 0x61088; im Gateway fehlt 0x0209 in der
   42er-Tabelle; die Zweittabelle 0x89E00 (0x0200-0x03FE) zeigt 0x0209 auf
   0x89C7C, Bytes dekompilieren nicht als gueltiger VLE-Code. Nicht als Weg
   gezaehlt.
2. F021: Gateway-Callback prueft kein 0x60/0x15, aber die Weiterleitung an
   Linux (0x12F348 -> 0x4C480 -> Event) und Zustellung an 0x202C4 sind nicht
   vollstaendig bis zur Antwort verfolgt.
3. `/bin/busybox` setuid im Feld: Laufzeitstatus unbekannt.
4. 130_008.003: alle Adressen hier sind 130_026.001.

## 6. Antwort auf die Ausgangsfrage

- Keine UDS-Abkuerzung (ohne Gate) zu `debug_mode_manager start`, `sshd`,
  `startNET.sh`, `automatic` oder Debug-Firewall.
- Gate-frei nutzbar: F028-Status, F028-Stop, F021 (Persistenz loeschen).
- Bester nicht-UDS-Pfad: lokale Shell als Dienst-User -> PSM `CreateNewUser`
  (oder ein anderes lokales LPE; `busybox sh` scheidet aus: ash/sh/hush
  droppen trotz setuid auf ruid/rgid, qemu-Test als `nobody` -> `uid=65534`).
