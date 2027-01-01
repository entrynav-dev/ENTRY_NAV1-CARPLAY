# Bavarian SSH Client - Website-/Paketarchiv (23.12.2026)

Quelle: https://ssh.bavarian-aa.uk/ (Kontaktnotiz 23.12.2026 03:40, "Entry Nav 1 (reddit Tony)"; dort als Tool fuer ENET genannt). Kein EntryNav-1-Beleg; keine Modell-/HWEL-/SWFL-Zusage auf der Website.

## Gespeicherte Dateien

| Datei | Groesse | SHA-256 | Hinweis |
|---|---:|---|---|
| `page.html` | 7140 | `1470da8bcd8e9a3098487f29ffe96f5d115c0088e7edcc74c045324a6937e179` | Website-Text; ENET, "It only opens SSH until reboot, nothing is persisted", Version 0.2.3 |
| `SHA256SUMS` | 388 | `10d01ff0c4e3cbe47d550bc2862788446895e1f91a188cd97455a78a2bdbe9ca` | Original-Pruefsummen der vier Client-Pakete |
| `bavarian-ssh-client-linux.zip` | 4838810 | `e2ab32a76f4d217d395b8468adff6c08f5673da752ecbf7b2f38f7a469e9c311` | liest sich mit SHA256SUMS; enthaelt `bavarian-ssh-client` |
| `linux/bavarian-ssh-client` | 10760552 | `0823a588ce321582e843610fee2e9f67ea6ccc28a1e3c486788a42199150490b` | x86-64 ELF, Rust; `russh`, Crate `bavarian-hsfz`, X11-GUI |
| `bavarian-ssh-client-windows.zip` | 3723632 | `737c5f0dbcf48831fd4230d90b894ee3df8a7d69e8a62553393a92e8a7880369` | passt zu SHA256SUMS und Website |
| `bavarian-ssh-client-android.apk` | 13563415 | `b621bc40bce572adb7354973964cdc6596bed48f949d274650780dcfd7bf2c47` | passt zu SHA256SUMS und Website; enthaelt `libbavarian_client_android.so` |
| `bavarian-ssh-client-macos.zip` | 2966715 | `bbf622cd8a216f461c0a92d7bf9fb2edbe178dba9ae404c95cc8763de5e881f1` | passt zu SHA256SUMS und Website |
| `nbtapps-download.html` | 26710 | `16d5c91188d86810e09c2db3441688f17b17413baa4302dca288f2701defb96c` | NBTApps-Downloadseite: Phone-App + `NBTApps Agent` auf der Headunit |

Die vier ZIP/APK-Dateien sind nur abgelegt, nicht installiert oder ausgefuehrt.

## Befunde aus Seite und Binary (statisch)

- **Ziel:** Website und Binary sprechen allgemein von "head unit", ENET-Kabel, NBTApps/`nbtagent`; NBT/NBT EVO ist der Kontext der NBTApps-Doku. **Keine EntryNav-1-Zusage.**
- **Aktivierung:** Seite: "Connect car via ENET cable"; "It only opens SSH until reboot, nothing is persisted." Die Linux-ELF enthaelt `crates/bavarian-hsfz/src/hsfz.rs` und die Bytefolge `31 01 F0 28` nicht; die genaue UDS-Routine ist daraus nicht abgelesen. Keine Passwoerter/Klartext-Credentials in den Strings.
- **Bedeutung fuer dieses Projekt:** Ein ENET/HSFZ-Client, der SSH oeffnet und bis zum Neustart offen haelt, passt zur Referenzkette ENET -> Debugmodus -> sshd; er belegt aber keinen EntryNav-1-Weg und keine der 130_008-Bytes.

## Nachtrag 23.12.2026 (erneute statische Pruefung, Desktop-Linux + Android-Bibliothek)

Neue Belege aus demselben Archiv (keine Ausfuehrung, kein Fahrzeug):

- **Der Desktop-Client (Linux-ELF) enthaelt eine Server-Komponente nicht als Klartext-URL**, die Android-Bibliothek `libbavarian_client_android.so` aus dem APK dagegen sehr wohl: `enable_ssh` heisst dort "Enables SSH on the head unit **through the server**, at `ip` (trimmed), or wherever discovery finds the car when it's blank or `None`." Der Server ist ein `ws://`/`wss://`-Endpunkt (Default im Build, Release immer Produktion ueber TLS). `find_head_unit` "asks the car where the head unit is, through the server, then searches". Damit ist die Architektur: **lokaler ENET/HSFZ-Zugriff zum Auto plus ein Online-Server des Anbieters**, ueber den der Enable-/Discovery-Auftrag laeuft. Fuer EntryNav 1 ist weiterhin nichts belegt.
- **Der Client nennt die Plattform `hu-omap`**: die Fehlermeldung zum Agent-Installationspfad lautet "stop the agent, run `rm -rf / ...` on `hu-omap`". Externe Quellen belegen: `hu-omap` ist der HMI-Knoten von **NBT EVO** (QNX, zwei Nodes `hu-jacinto` mit sshd und `hu-omap` mit HMI; siehe [st1ng/nbtevo-carplay-advanced AGENTS.md](https://github.com/st1ng/nbtevo-carplay-advanced/blob/main/AGENTS.md), [NBTFoundry/installer](https://github.com/NBTFoundry/installer), [NBTFoundry head-unit-interfaces](https://github.com/NBTFoundry/manager/blob/main/docs/head-unit-interfaces.md)). Der NBTApps-Agent ist laut [tom-pryor/nbtapps INSTALL.md](https://github.com/tom-pryor/nbtapps/blob/main/headunit/INSTALL.md) fuer **NBT Evo** mit root SSH. Damit ist der Bavarian-Client samt `hu-omap` ein **NBT-EVO-Werkzeug** (iDrive 5/6), kein EntryNav-1-Werkzeug. Weitere PlattformIDs ausser `hu-omap` erscheinen nicht im Stringbestand.
- **Kein EntryNav-1- und kein F028-String**: weder `EntryNav`/`entrynav` noch `F028`/`31 01 F0 28`/`31 03 F0 28` sind in Desktop-ELF oder Android-SO enthalten. Der Client spricht ENET/HSFZ (`crates/bavarian-hsfz/src/hsfz.rs`, Discovery `crates/bavarian-discovery/src/lib.rs`) und SSH; die konkrete Enable-Routine liegt offenbar server-/agentseitig und ist aus dem Client nicht abgelesen.
- **Discovery/Netz**: der Client sucht per Broadcast/Discovery im Auto-Netz; bei fehlender Antwort "trying TCP ..." und Link-Local `203.0.113.1/16`; Meldungen `DIAGADR`, `BMW`, `MAC`, `VIN`, "no VIN or MAC", "not the car's gateway" (Diagnoseadresse nicht mit Gateway verwechseln), "trying that address first" fuer die vom Auto gemeldete Headunit-Adresse. Fuer den Nutzer heisst das: der Client arbeitet ENET-basiert und braucht Erreichbarkeit des Autos; der gemeldete SSH-Port ist typischerweise NICHT die Diagnoseadresse.
- **Keine Klartext-Credentials/Passwoerter** in den geprueften ELFs/der SO; `russh 0.65.1`, `rustls 0.23.46` (TLS), `tokio-tungstenite 0.30.0` (WebSocket), `ureq 3.5.2`, `zbus` (D-Bus) belegt. Version 0.2.3 auf der Website; die Strings im Binary nennen u.a. 0.1.0/0.2.0/0.2.1/0.2.2/0.2.3 als Changelog-/Versionskontext.
- **Konsequenz fuer unser Projekt:** Der Bavarian-Client bleibt ein **externes ENET-Werkzeug** unbekannter Server-Logik fuer NBT/NBT EVO und mindestens `hu-omap`; auf einer EntryNav 1 mit 130_008.003 ist er weder getestet noch belegt. Ein Test auf einer Bench-HU waere nur mit Netzwerkzugang und nach Rueckfrage beim Anbieter sinnvoll; ungepruefter Einsatz auf dem Alltagsauto unterbleibt. Kein Byte der 130_008-Kette wird dadurch belegt.
