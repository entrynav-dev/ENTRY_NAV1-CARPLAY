# Windows-Fassung des CarPlay-Installers - 25.12.2026

Der Installer ist jetzt auch als Windows-Paket gebaut. Das ZIP
`F31-CarPlay-Installer.zip` ist eine gemeinsame Fassung fuer macOS, Linux und
Windows 10/11 x64; es enthaelt zusaetzlich eine portable Python-Laufzeit und
einen Windows-OpenSSH-Client.

## 1. Start unter Windows

1. ZIP vollstaendig entpacken, nicht im ZIP-Fenster starten.
   Hinweis: Windows-`tar` (bsdtar) scheitert bei diesem ZIP an fehlenden
   Verzeichniseintraegen. Der Explorer ("Alle extrahieren") und PowerShell
   `Expand-Archive` funktionieren. Das ZIP wird in einer kuenftigen Fassung
   mit Verzeichniseintraegen gebaut.
2. `Start-F31-CarPlay-Installer.cmd` doppelklicken.
3. Der Installer oeffnet die lokale Oberflaeche im Browser.
4. Beim ersten Netzwerkbefehl ("Netz verbinden") fragt Windows per UAC nach
   Administratorrechten. Wenn das nicht angeboten wird, die CMD per
   Rechtsklick "Als Administrator ausfuehren" starten.
5. Danach wie unter macOS/Linux: Adapter waehlen, Netz pruefen, Installation.

Die CMD nutzt zuerst `python\python.exe` aus dem Paket, dann `py -3`, dann
`python`. Im Auslieferungs-ZIP ist die portable Laufzeit enthalten; eine
Python-Installation oder OpenSSH-Installation ist nicht noetig.

## 2. Was im Windows-Paket steckt

| Teil | Herkunft / Version | SHA-256 |
|---|---|---|
| `python/` | Python 3.11.9 embeddable, x64 | ZIP `009d6bf7e3b2ddca3d784fa09f90fe54336d5b60f0e0f305c37f400bf83cfd3b` |
| `windows/openssh/` | Win32-OpenSSH 9.5.0.0p1, x64 | ZIP `bd48fe985d400402c278c485db20e6a82bc4c7f7d8e0ef5a81128f523096530c` |
| `windows/askpass.exe` | projektlokal, aus `askpass.c` | Quellcode liegt bei |

Aus der Python-Embeddable-Distribution werden `python.exe`, die DLLs und die
Standardbibliothek (`python311.zip`) mitgeliefert. `python311._pth` enthaelt
`python311.zip`, `.` und `..`, damit das Startskript und `core.py` importiert
werden koennen. Es werden keine zusaetzlichen Python-Pakete benoetigt.

Vom OpenSSH-ZIP werden nur `ssh.exe`, `ssh-keygen.exe`, `libcrypto.dll` sowie
die Lizenztexte ausgeliefert. Die enthaltenen Strings belegen
`diffie-hellman-group14-sha1`, `ssh-rsa`, `aes128-cbc`, `hmac-sha1`,
`SSH_ASKPASS` und `SSH_ASKPASS_REQUIRE`. Damit kann der Windows-Client mit dem
alten EntryNav1-`sshd` (OpenSSH 5.2p1) sprechen.

## 3. Netzwerkkonfiguration unter Windows

- Die Oberflaeche liest die Adapter ueber PowerShell:
  `Get-NetAdapter` und `Get-NetIPAddress`.
- WLAN, Bluetooth, VPN und virtuelle Adapter werden als Nicht-Ethernet
  erkannt; der physische Ethernet-/USB-Adapter ist waehlbar.
- "Netz verbinden" fuegt die Adresse `192.0.2.1/24` zusaetzlich hinzu:
  `New-NetIPAddress -PolicyStore ActiveStore`. Die vorhandene Adapter-
  konfiguration und die Default-Route bleiben unveraendert. Es wird kein
  Default-Gateway gesetzt.
- Falls `ActiveStore` nicht akzeptiert wird, wird die Adresse persistent
  gesetzt; "Netz trennen" entfernt sie aus ActiveStore und PersistentStore.
- Der Ein-Port-Modus setzt im selben PowerShell-Lauf zusaetzlich
  `203.0.113.253/16` (`F31_ALIAS_ADDED`). Wird der Modus erst nach dem
  Verbinden aktiviert, folgt ein separater UAC-Lauf. Die Ruecknahme entfernt
  beide Adressen. Im Ein-Port-Modus sendet der Installer keinen OBD2-Reset;
  er wartet auf DLT 3490 und fordert zum manuellen Headunit-Neustart auf
  ("Restart the radio now", Zuendung aus/ein). Dieser Neustart bootet die
  Headunit mit dem USB-Adapter, damit das Auto ihn erkennt. Die Oberflaeche ist
  englisch. Die Unit-Tests pruefen die erzeugten PowerShell-Texte, nicht den
  echten Windows-Netzwerkstack.
- Die PowerShell-Skripte werden in `%USERPROFILE%\.f31-carplay-installer\tmp`
  abgelegt und nach der Ausfuehrung geloescht. Ist der Prozess nicht
  erhoeht, startet PowerShell die Arbeit ueber
  `Start-Process -Verb RunAs` (UAC) und liest das Ergebnis aus einer
  temporaeren Datei.

## 4. SSH und Passwort unter Windows

- Der SSH-Client ist der gebundelte OpenSSH-9.5-Client.
- `ssh-keygen` erzeugt den Installer-Schluessel in
  `%USERPROFILE%\.f31-carplay-installer\ssh`.
- Der Hostschluessel der Headunit bleibt in `known_hosts` gepinnt
  (`StrictHostKeyChecking=yes`).
- Fuer den einmaligen Root-Passwort-Login startet der SSH-Client
  `windows/askpass.exe`. Diese kleine GUI-Subsystem-Anwendung liest
  `F31_SSH_PASSWORD` aus der Umgebung und schreibt das Passwort nach stdout;
  es erscheint nicht in der Kommandozeile und nicht in Logs.
- `SSH_ASKPASS_REQUIRE=force` ist gesetzt. OpenSSH fuer Windows benoetigt
  diese Einstellung auf Windows 11, damit der Askpass-Helfer benutzt wird.
- Nach erfolgreicher Anmeldung wird der oeffentliche Schluessel in
  `/root/.ssh/authorized_keys` der Headunit installiert. Danach laeuft der
  Zugriff schluesselbasiert.

## 5. Tests und Grenzen

- 70 Unit-Tests (Parser, Windows-JSON, PowerShell-Skripte, SSH-Optionen,
  DLT-Leak/Payload/Guards, Demo, HTTP, Payload) sind gruen.
- Der echte EntryNav1-`sshd` (OpenSSH 5.2p1) wurde unter qemu mit
  Hostkey-Pin, Key-Login, Passwort-Login und stdin-Skript getestet.
- **Wine-Gegenprobe 25.12.2026 (Linux-Container, Wine 8.0, x64):**
  Die Messungen entstanden mit Version 0.2.0; die aktuelle Fassung 0.6.3
  ergaenzt den plattformunabhaengigen DLT-Weg, OBD2/ENET und den
  automatischen ECUReset; die Windows-Paketierung ist unveraendert.
  - die gebundelte `python/python.exe` meldet `Python 3.11.9`;
  - der Demo-Installer laeuft unter Wine (mit PTY) und liefert
    `/api/health` mit Version 0.2.0, `/api/state`, `/` und
    `/api/knowledge`; die CMD startet ueber `cmd /c` und zeigt mit
    `--version` die 0.2.0;
  - `detect_environment` erkennt `Windows`, die gebundelten Pfade fuer
    `ssh.exe`, `ssh-keygen.exe`, `askpass.exe`; `ssh.exe -V` meldet
    `OpenSSH_for_Windows_9.5p1, LibreSSL 3.8.2`;
  - `ssh-keygen.exe` erzeugt unter Wine einen RSA-2048-Schluessel;
  - `windows/askpass.exe` gibt den Wert aus `F31_SSH_PASSWORD` aus;
  - der Windows-`SshClient` unter Wine verbindet sich mit einem
    Linux-OpenSSH-Testserver: Key-Login, Passwort-Login ueber den
    gebundelten Askpass und ein Skript auf stdin funktionieren;
  - ein falscher Hostschluessel wird mit
    `REMOTE HOST IDENTIFICATION HAS CHANGED!` abgelehnt, ein falsches
    Passwort mit `Permission denied`.
- **Nicht getestet:** ein echter Windows-10/11-Rechner mit UAC, realem
  `Get-NetAdapter`/`New-NetIPAddress` und Windows-Firewall. Ebenso ungetestet:
  die Headunit selbst, der Hybrid-DLT-Weg auf der Headunit (unter qemu mit
  den echten 130.026.001-Binaries getestet) und CarPlay-Bild/Ton/Touch.
- Der E2E-Lauf nutzte Linux-OpenSSH 9.2, nicht den EntryNav1-sshd 5.2;
  der alte sshd wurde separat mit dem Linux-SSH-Client geprueft. Die
  Windows-Algorithmuslisten enthalten die benoetigten Legacy-Verfahren
  (`diffie-hellman-group14-sha1`, `ssh-rsa`, `aes128-cbc`, `hmac-sha1`).
- Wine ist keine vollstaendige Windows-Umgebung: die PowerShell-Netzbefehle
  und die UAC-Elevation wurden statisch und per Unit-Test geprueft, nicht
  gegen den echten Windows-Netzwerkstack.
- Windows ARM64 ist nicht enthalten; das Paket ist x64.

## 6. Quellen und Lizenzen

- Python 3.11.9 embeddable:
  https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip
  (PSF License, im ZIP unter `python/LICENSE.txt`).
- Win32-OpenSSH 9.5.0.0p1:
  https://github.com/PowerShell/Win32-OpenSSH/releases/tag/v9.5.0.0p1-Beta
  (BSD License, im ZIP unter `windows/openssh/LICENSE.txt`).
- askpass.exe: eigene Quelle `installer/windows/askpass.c`, Build mit
  `x86_64-w64-mingw32-gcc -O2 -s -mwindows -o askpass.exe askpass.c`.
