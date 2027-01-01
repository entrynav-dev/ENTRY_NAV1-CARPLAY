# SSH-Freigabe: Abgleich mit einer externen Aussage (2026-12-27)

Statische Pruefung einer externen Behauptung gegen die Referenz 130_026_001
und den eigenen F31 (130_026.001). Kein Test am Fahrzeug.

## Behauptung

- sshd sei nicht standardmaessig aktiv.
- SSH lasse sich nur ueber die Firewall-Switch-Datei oder
  `debug_mode_manager start` aktivieren.
- beides brauche vorher Root-Zugang ueber Seriell oder Recovery.
- das System kenne keinen kryptografischen Seed/Key, alles sei Datei/Flag.

## Befund

### 1. sshd: Link im Image, im Feldmodus aus

Im Referenz-Rootfs ist
`/lib/systemd/system/multi-user.target.wants/sshd.service` vorhanden. Beim
Boot startet `fw-debug-mode.service` (ebenfalls in `multi-user.target.wants`)
`/bin/debug_mode_manager automatic`. `automatic` liest den Switch und fuehrt
je nach Wert die Debug- oder Feld-Schritte aus; im Feldpfad ruft es
`check_and_set_sshd(false)` auf. Das entfernt den sshd-Link und stoppt sshd
(`set_sshd`, 0xBBC4; Strings "Removing sshd service link", "Stopping sshd
daemon"). Ergebnis: Im Feldmodus ist SSH aus, obwohl der Link im Image liegt.

### 2. Switch-Datei und Werte

`/var/opt/firewall/switch` ist 2 Byte gross (big endian, Verzeichnis 0700,
Datei 0600, `chmod 0x180`). `check_debug_mode` (0xAC20) liest den Wert u16:

| Wert | Rueckgabe | Bedeutung |
|---|---|---|
| `0x021D` (541) | 1 | Feld |
| `617*k + 541`, k >= 1 (z.B. `0x0486` = 1158, Bytes `04 86`) | 0 | Debug |
| alles andere | 1 | Feld |

`debug_mode_manager start` schreibt `617*(rand()%105)+541` und setzt sshd,
asix/edimax und die Debug-Firewall sofort. `automatic` liest den Wert beim
Boot. Ein direktes Schreiben der Datei braucht root und wirkt erst beim
naechsten Boot. Achtung: `0x021D` allein ist ein Feld-Wert, kein Debug-Wert.
Der von `start` erzeugte Randfall `rand()%105 == 0` schreibt genau 541 und
faellt beim naechsten Lesen auf Feld zurueck (ca. 1/105).

### 3. `debug_mode_manager` braucht keinen Root-Login

Laut FIS `etc/fis/db/00003A.xml` hat `/bin/debug_mode_manager-3.9.0` Mode
`104750`, uid 0, gid 2002 (`udsdiag`): setuid root, ausfuehrbar fuer root und
Gruppe `udsdiag`. `vmostcdcfb` laeuft als `udsdiag` und ruft den Manager im
F028-Handler. Fuer den Aufruf ist also ein laufender Prozess als root oder
`udsdiag` noetig, kein Root-Login. Die Switch-Datei direkt zu schreiben
braucht dagegen root.

### 4. Seed/Key: lokal nein, Gateway ja

Im Linux-Handler von F028 ist kein SecurityAccess (0x27) codiert; der
Debug-Manager prueft nur Datei/Flags. Der Gateway 245C prueft vor dem
F028-Start aber Session 0x60 und SecurityAccess-Level 0x15 (Selector 5,
BTLD-Modul 3). Der Selector-5-Schluessel fehlt weiterhin; damit ist
`31 01 F0 28 01` ueber ENET gesperrt. "Kein Seed/Key" gilt nur lokal, nicht
fuer den ENET-Weg. Siehe
[NEW-FINDINGS-2026-12-27.md](NEW-FINDINGS-2026-12-27.md) und
[gateway-gate-und-securityaccess-2026-12-24.md](gateway-gate-und-securityaccess-2026-12-24.md).

### 5. Root-Passwort: vorhanden und verifiziert, aber kein Freischalter

- `[REDACTED-ROOT-PASSWORD]` ergibt mit Salt `/i` exakt `[REDACTED-ROOT-HASH]`
  (`crypt.crypt("[REDACTED-ROOT-PASSWORD]", "/i")`, am 27.12.2026 erneut geprueft).
- Der DES-Hash steht in `/etc/shadow` von 130_016.001 und 130_026.001; das
  eigene F31 laeuft auf 130.026.001. Fuer 130_008.003 (Kontakt-HU) ist der
  Hash nicht gemessen; dort ist das Passwort nicht belegt.
- Das Passwort oeffnet Port 22 nicht. Im Feldmodus ist sshd aus und die
  Firewall zu; es ist ein Login-Mittel, kein Enable-Mittel.
- Seriell: Die Boot-Cmdline setzt `console=ttyS0,57600n8`; das Rootfs hat
  `serial-getty@.service` (`/sbin/getty 57600 %I`) und `console-shell.service`
  (`/sbin/sulogin`). Beim Login auf ttyS0 liefert das Passwort die Root-Shell;
  von dort fuehrt `debug_mode_manager start` zu SSH. UART-Pinout und
  tatsaechlicher Login sind am Geraet noch nicht geprueft.
- Ohne Seriell: Die DLT-Boot-Race (HUTR=1) liefert Root-Kommandoausfuehrung
  und ruft bereits `/bin/debug_mode_manager start` (`build_debug_start_command`
  in `installer/dlt.py`); der FLIC-Fallback (HUTR=0) liefert Root und
  installiert den Schluessel/startet sshd direkt. Beide Wege sind nur unter
  qemu belegt, nicht auf Hardware.

## Einordnung

| Aussage | Bewertung |
|---|---|
| sshd nicht standardmaessig aktiv | richtig fuer den Feldmodus |
| Switch-Datei oder `debug_mode_manager start` | richtig, aber Switch-Wert nicht `0x021D` |
| beides braucht vorher Root | falsch: Manager ist setuid (root/`udsdiag`) |
| kein Seed/Key, rein Datei/Flag | nur lokal richtig; Gateway verlangt Level 0x15 |

Fuer die Wissensbasis neu ist die exakte Switch-Wert-Regel samt
`0x021D`-Feld-Randfall und die Begruendung, warum der sshd-Link im Image
trotzdem keinen offenen Port bedeutet. Sonst keine neue Angriffsflaeche.

## Quellen

- `extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0`
  (130_026.001; SHA-256 `85d94a165fa624a454a3de3e322c904ba3724e4cfca3a977825c4035ba609fc4`;
  130_016.001: `extract/evfs_130_016_001_root/959469346/ev_fs/bin/debug_mode_manager-3.9.0`,
  SHA-256 `b8a70cd18d61389da1b5873d3425a9d2aa85bd164055a6a472daf141a5be6f43`,
  gleiche Funktionsadressen und -groessen; r2: `check_debug_mode` 0xAC20,
  `check_and_write_debug_mode` 0xAF68, `check_and_set_sshd` 0xBE84,
  `set_sshd` 0xBBC4, `main` 0xCCA4)
- `.../etc/fis/db/00003A.xml` (mode 104750, gid 2002 in beiden Staenden)
- `.../lib/systemd/system/fw-debug-mode.service`,
  `.../lib/systemd/system/sshd.service`, `.../multi-user.target.wants/`
- `docs/ROOT-CREDENTIAL-2026-12-26.md`, `installer/core.py`
  (`KNOWN_ROOT_PASSWORD`)
- `docs/NEW-FINDINGS-2026-12-27.md`,
  `docs/gateway-gate-und-securityaccess-2026-12-24.md`,
  `docs/obd2-enet-und-stock-2026-12-26.md`
