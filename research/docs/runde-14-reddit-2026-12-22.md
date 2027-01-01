# Runde 14 – Reddit-Thread 22.12.2026

Stand: **22.12.2026**, ca. 16:50 (Europe/Berlin). Quellen sind Reddit-Kommentare; nichts wurde am Fahrzeug getestet.

## Thread

- **r/hardwarehacking:** [BMW EntryNav 1 CarPlay](https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/) – **14 Kommentare** (vollständig geladen).
- **Crosspost r/CarHacking:** [BMW EntryNav 1 CarPlay](https://www.reddit.com/r/CarHacking/comments/1ypoxf6/bmw_entrynav_1_carplay/) – **0 Kommentare**.
- Vollständiges Alt-Reddit-Layout gespeichert: `references/safari-crawl/reddit-1ypowoe-old-2026-12-22.{ax.txt,text.txt,meta.json}`. Die neue Ansicht (`reddit-1ypowoe-hardwarehacking-2026-12-22.*`) ist nach dem Aufklappen der Zweige nur noch eine Einzelzweig-Ansicht – **die Alt-Reddit-Datei ist der vollständige Stand**.
- Weitere geprüfte Threads (22.12.): `1x0q2k1` (9 Kommentare), `1ycdyte` (10), `1yj6161` (2), `1x094vg` (6), `1ycdz28` (1), `1yihnux`/`1yjzzaa` (0/2). Gespeichert unter `references/safari-crawl/*-old-2026-12-22.*`.
- DMs: its-tonyy hat auf WhatsApp verwiesen; mrblahhh schrieb „I don't think there is a solution for entrynav yet“; moreply11 und _Blikje_Cola_ – noch keine Antwort. Kein Posten/Beantworten durch mich; Nummer in den Chat-Snapshots redigiert.

## Neue Kommentare im eigenen Thread

| Autor | Zeit (relativ) | Kern | Link |
|---|---|---|---|
| OwnedDiesel | ~2 h | Hat **NW Agency** gefragt. Der Händler habe gesagt: **SSH auf EntryNav 1 funktioniere, sei aber nur bis zum Neustart offen**; „his tool would work for unlimited tries“ – also mehrfach neu öffnen. | [Kommentar](https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/19ui9w7djm1cw/) |
| OwnedDiesel | ~2 h | Hat angeblich einen **Emulator** mit UI-Anpassungen für CarPlay und eigenem Testvideo laufen. Keine Dateien/URLs geliefert. | [Kommentar](https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/19uibkfheukx1/) |
| ClassicLawReader | ~1 h, edited | „**DES crypt hash of the password is `[REDACTED-ROOT-HASH]`** … **Username is root. I got this from psdzdata for entrynav1.** SSH is already open on Entrynav1, but you can only access it thru the **HU USB port** with one of only these two USB-Ethernet adapters: **D-Link DUB-E100 or ASIX AX88772B**.“ Nennt Hashcat-Zeiten „50 days+“ bzw. GPU-Server „2–4 hours and $400“. | [Kommentar](https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/19uie1wkfxkyq/) |
| NIDGE11 | 1–2 Tage | Empfiehlt, **PSdZData** für Binärforschung zu besorgen und **eher in QEMU als am Auto zu testen**. Hält 2018 für spät für OG-EntryNav; MFI-I2C-Chip sei evtl. nicht bestückt (nicht belegt). | [Kommentar](https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/19ufhs5xilye8/) |
| OwnedDiesel | 10 h | Fragt, ob ein Produkt bei **nw-agency.de** „für EntryNav“ auch SSH könne; verlinkt die NBT-Evo-Variante. | [Kommentar](https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/19uhpbfy9woyt/) |

**Zusätzlich bei `u/alfiestutoring` (nicht neu, aber in der früheren Kopie fehlend):** Edit im Kommentar [`peu8gm4`](https://www.reddit.com/r/CarHacking/comments/1x0q2k1/hacking_2016_f56_mini_head_unit/peu8gm4/): „it definitely seems to run **Linux with NVIDIA Tegra 2**“ und „it references EntryNav“. Das ist der erste ausdrückliche Tegra-2-Hinweis; weiterhin ein Forenbericht, kein Foto/Log. Er hat auf deinen neuen Kommentar im Thread **nicht geantwortet**.

## Verifizierbarer Nebenbefund: NW Agency nennt EntryNav ausdrücklich

Die Live-Seite [„SSH-Port Öffnung für NBT, NBT Evo, EntryNav & EntryEvo – Tool inkl. Anleitung“](https://nw-agency.de/products/aktivierung-ssh-port-fur-headunit-bmw-nbt-evo) (22.12.2026, Safari) nennt:

- **40 € inkl. MwSt.**, „1:1-Anleitung inkl. Tool“, **fahrzeugspezifischer Zugangscode**, VIN erforderlich, Lieferung per E-Mail; „Reversibel“.
- **„Headunit NBT, NBT Evo ID4, NBT Evo ID5 / ID6, EntryNav oder EntryEvo“**; **EntryNav steht getrennt neben EntryEvo**.
- Keine Aussage auf der Seite zur Laufzeit („bis Neustart“), keinen Zugangsdaten und keinen Beleg, dass das Tool an einer EntryNav-1 bereits lief. Die Laufzeit-Aussage stammt nur von OwnedDiesel als Händlerzitat.
- Das ist damit der **erste konkrete kommerzielle Anbieter, der EntryNav (nicht nur EntryEvo) im Wortlaut aufführt** – noch unbewiesen.

## Bewertung der neuen Kommentare

- **ClassicLawReader ist kein unabhängiger neuer Beleg.** Der Text gibt exakt den bekannten Forenstand wieder (Hash, root, zwei Adapter, SSH über HU-USB). Er nennt zwar PSdZData als Quelle, zeigt aber keine Datei, keinen Befehl und keinen Test. Konto ist laut Profil 5 Jahre alt, hat 1 Post-Karma und 0 Kommentar-Karma; sichtbar ist nur dieser Kommentar. Bis auf Weiteres: **unbestätigte Wiederholung**, kein neuer Nachweis.
- **Die Hashcat-Zahlen sind ungeprüft** und passen nicht zu unseren Messungen. Mit Apple M1 Pro (~17,3 MH/s, DESC-crypt) waren z. B. 8 Kleinbuchstaben in ~3,4 h abgedeckt, 8 Kleinbuchstaben+Ziffern ~45 h; getestete Listen/Masken fanden keinen Treffer. Ein 2–4-h-GPU-Leihserver für 400 $ wäre mehr als das Zehnfache üblicher Preise. Hashcat-Miete jetzt nicht sinnvoll, solange kein Zeichenraum bekannt ist. Der Hash bleibt **ungeknackt**.
- **PSdZData-Spur:** Damit ist PSdZData jetzt von zwei Quellen (alfiestutoring, ClassicLawReader) als Fundort des Hashes genannt. Das passt zu alfiestutorings Aussage, der Hash sei „from Psdzdata“. Alle von uns geladenen offiziellen **UPD07041/44/52** enthalten nach früherer Suche den Hash nicht; sie sind nur App-/Middleware, keine komplette PSdZData/SWFL. Ob eine vollständige PSdZData den Hash bzw. weitere Rootfs-Dateien enthält, ist **nicht geprüft**.
- **NIDGE11s MFI-Aussage** (kein I2C-Chip) widerspricht unserer Firmware-Evidenz nicht direkt: iAP-Funktionen deuten auf einen Apple-Auth-Pfad, beweisen aber keinen bestückten Chip. Bleibt offen.

## Was das für „Emulator statt Auto“ bedeutet

- NIDGE11 meint QEMU/Offline-Verifikation. OwnedDiesel sagt, er habe einen Emulator laufen (angeblich EntryNav-1-UI mit CarPlay-Anpassungen). **Dateien/URLs hat er nicht gezeigt.**
- Es gibt **keinen öffentlichen Online-Emulator für die EntryNav-1-HU** im Sinne eines Hosted Service. Was existiert, ist QEMU (lokal) plus Kernel/firmware/rootfs, die man erst aus der Unit bekommen muss. Unsere UPD07041/44/52 sind **nicht bootfähig** (kein Kernel, keine Rootfs, kein Bootloader); unser EntryNav1-CarPlay-Mock testet nur Protokoll/HAL, keine echte HU.
- **QEMU ist deshalb die richtige Plattform für Schreibproben, sobald wir ein Image/Dump haben**, aber **kein Ersatz für** bїs Adaptertest oder den ersten Zugang. Ein Online-Emulator wäre zudem kein Beweis für die echte SSH/Login-Kette.
- Wenn OwnedDiesel seine Emulator-Dateien teilt oder its-tonyy das „komplett reverse-engineerte System“ schickt: **erst in QEMU** öffnen, nichts davon direkt am Auto flashen.

## Nächste Schritte (Stand 22.12.2026)

1. **Adaptertest am Auto (10 min, keine Schreibzugriffe):** Adapter (DUB-E100 oder AX88772B) in die HU-USB-Buchse, RJ45 mit Laptop/UGREEN-Adapter verbinden, Zündung an; Laptop-Adapter manuell `160.48.199.98/198.51.100.128` (Gateway `160.48.199.99`). Danach `ping -c 3 160.48.199.99`; wenn Link: `nc -vz -w 3 160.48.199.99 22` und ggf. `ssh -o PreferredAuthentications=none -o PubkeyAuthentication=no root@160.48.199.99` (nur Verbindung prüfen, keine Passwortserien). Vorher mit `ifconfig` prüfen, ob das Interface „active“ ist; parallel `sudo tcpdump -ni <if> 'arp or icmp or (tcp port 22)'`. Ergebnisse/Fehler bitte hierher.
2. **Vor einem Kauf bei NW Agency (40 €) gezielt fragen:** (a) „Unterstützt das Tool ausdrücklich **HU_ENTRYNAV (EntryNav 1), F31 2018, ROUTE, ohne EntryEvo**?“ (b) „Bleibt SSH nach Neustart offen oder nur bis zum Neustart?“ (c) „Welche IP/Port/Benutzer/Passwort?“ (d) „Braucht es ENET oder den DUB-E100/AX88772B?“ (e) „Rückerstattung, falls keine Verbindung zustande kommt?“ Nicht die VIN herausgeben, bevor diese Antworten da sind. OwnedDiesel nach dem Screenshot des Händlerchats fragen.
3. **WhatsApp von its-tonyy lesen und antworten:** Er sagt, er habe das System fast vollständig reversed; ihn nach **Dateien/Image, UART/SSH-Stand und der genauen Testerfahrung** fragen. Wenn er Dateien schickt: Hash/Partitionen/Emulator-Setup prüfen, in QEMU testen. Keine eigenen Dateien/Dumps ohne Not herausgeben.
4. **OwnedDiesel um Emulator-Dateien/Anleitung bitten und erbitten**, was er genau betreibt; ebenso nach dem Händlerchat fragen. Er hat bereits gesagt, dass er den Test-Emulator laufen hat.
5. **Nicht tun:** 400-$-GPU-Miete, Flashversuche, unbekannte Tools am Auto, VIN vor Kompatibilitätsbestätigung an Dritte, oder einen Emulator als Ersatz für den Zugangsweg halten.

## Offen

- Ob ClassicLawReader selbst getestet hat oder nur das Forum wiedergibt.
- Ob NW Agency „EntryNav“ tatsächlich EntryNav 1 meint und ob das Tool an einem 2018er F31 ROUTE funktioniert.
- Ob sein Tool Zugangsdaten enthält oder Klartext/SSH-Authentifizierung nötig ist.
- Ob OwnedDiesel/its-tonyy echte Emulator-/Dump-Dateien liefern.
- Ob der Hash in voller PSdZData liegt und sich mit einem anderen Zeichenraum knacken lässt.
