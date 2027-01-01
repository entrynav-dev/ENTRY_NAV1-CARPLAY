# Reddit: BMW EntryNav 1 CarPlay

- Subreddit: r/hardwarehacking
- Author: u/MastodonParty9065 (Nutzeraccount)
- Created: 2026-12-20 20:59:27 UTC (21:59 MEZ)
- Duration: 11h alt beim Abruf
- URL: https://www.reddit.com/r/hardwarehacking/comments/1ypowoe/bmw_entrynav_1_carplay/
- Share-Link: https://www.reddit.com/r/hardwarehacking/s/3GqdgD7stQ
- Archivabruf: 2026-12-21 09:20 MEZ, Playwright/Chromium (DOM), Reddit-.json blockiert (403). Roh-HTML SHA-256 `44321cb0a9e708247c2650344f72c3917e5c93e4e18683d8b9ceb64c7e5e2e58`.
- JSON: [1ypowoe-post-comments.json](1ypowoe-post-comments.json)

## Beitrag

I have a 2018 BMW 3 series with HU_ENTRYNAV (EntryNav 1, ROUTE maps) and want to get CarPlay running. Research is done (Tegra, Linux, ARMv7 hard-float, I2C Apple auth at 0x10, offline HAL mock), but I am stuck on access.

What I need:

A working way to run code or get root/SSH. ENET only gives diagnostics, all TCP ports closed. Is the DUB-E100 / AX88772B USB-Ethernet lead real? What is BOLO?

Plaintext for the DES hash [REDACTED-ROOT-HASH].

SID/RID and SecurityAccess for the entrynav.prg Linux debug facility jobs.

A full flash dump, partition layout or working recovery.

Board photos or boot log: Apple auth chip, UART pads, Tegra RCM strap.

Any thing is appreciated . Thanks a lot

## Kommentare (13, Stand 22.12.2026 14:57 MEZ)

- **NIDGE11** (2026-12-20 23:23 UTC, score 1): 2018 sei spaet fuer EntryNav/ROUTE; ein OG-EntryNav duerfte den MFi-I2C-Chip nicht haben (mit Datei trotzdem machbar); SSH-Zugang sei nicht dokumentiert; empfiehlt PSdZData fuer Binary-Research und QEMU statt am Auto.
- **MastodonParty9065** (2026-12-20 23:54 UTC, score 1, Antwort): habe das Auto noch nicht benutzt; jemand sage, er habe das System komplett reverse engineered und wolle die Dateien geben; man werde sehen.
- **NIDGE11** (2026-12-20 23:56 UTC, score 1, Antwort): "Lmk how you get on I am interested".
- **Cosmic_Raymond** (2026-12-20 21:45 UTC, score 1): "Is carplay even available on them as an option?"
- **MastodonParty9065** (2026-12-20 23:11 UTC, score 1, Antwort): Nein, nicht als Option; Apple-MFi sei eingebaut, aber keine WLAN-Antenne; deshalb muessen alle Ports/UART-Zugaenge selbst gefunden werden.
- **Cosmic_Raymond** (2026-12-21 09:18 UTC, score 1, Antwort auf NIDGE11): fragt nach QEMU-Tricks fuer die Emulation solcher Automotive-Systeme.
- **NIDGE11** (2026-12-21 11:05 UTC, score 1, Antwort): nichts ueber eine Google-Suche hinaus, sorry.
- **OwnedDiesel** (2026-12-22 05:06 UTC, score 1): fragt, ob ein Link zu einem SSH-Port-Aktivierungsprodukt (nw-agency.de, "ssh port access activation for EntryNav also") vielversprechend oder fake sei.
- **MastodonParty9065** (2026-12-22 06:59 UTC, score 1, Antwort): man koenne es nicht sicher sagen, vermutet aber, dass der Anbieter nur EntryNav 2 meint (aehnliche Architektur wie NBT EVO, dafuer Open-Source-Repos); man koenne eine E-Mail schreiben und nach EntryNav 1 fragen; bei Bestaetigung waere es sinnvoll.
- **OwnedDiesel** (2026-12-22 12:48 UTC, score 1, Antwort): habe eine Nachricht geschrieben; der Anbieter habe gesagt, SSH auf EntryNav 1 funktioniere, sei aber "open until restart only"; sein Tool erlaube unbegrenzte Versuche. OwnedDiesel haelt das fuer vielversprechend und vermutet, der Anbieter habe die Root-Credentials (die dafuer noetig seien).
- **MastodonParty9065** (2026-12-22 13:04 UTC, score 1, Antwort): wisse inzwischen, wie man vermutlich an Root-Credentials kommt; man brauche die "pdsz data" (PSdZData) und koenne sich damit Zugang verschaffen, wisse aber nicht genau wie; er hole heute Beispiele von jemandem, der es getestet habe.
- **OwnedDiesel** (2026-12-22 13:25 UTC, score 1, Antwort): bittet um Ergebnisse; der Emulator laufe gerade mit UI-Anpassungen fuer CarPlay und lade schon ein eigenes Testvideo.
- **MastodonParty9065** (2026-12-22 13:36 UTC, score 1, Antwort): bittet um per DM zugesandte Dateien; werde "everything" vermutlich open sourcen, sobald fertig.

## Neue Befunde vom 22.12.2026 (Kurzfassung)

- **NW-Agency-SSH-Produkt** (nw-agency.de, ca. 40 EUR, Tool + Anleitung, VIN-basiert): bewirbt SSH-Port-Oeffnung fuer NBT, NBT Evo, EntryNav und EntryEvo. Keine technischen Details auf der Seite. Archiv: references/nw-agency/.
- **OwnedDiesel**, 22.12.2026 12:48 UTC: Anbieter sagt per Nachricht, SSH auf EntryNav 1 funktioniere, sei aber nur bis zum Neustart offen; Tool erlaube unbegrenzte Versuche; vermutet Root-Credentials beim Anbieter. Unverifizierte Drittaussage.
- **MastodonParty9065**, 22.12.2026 13:04 UTC: Root-Credentials angeblich ueber PSdZData ermittelbar ("probably get root credentials ... you need the pdsz data ... don't know how exactly"); Beispiele von einem Tester angekuendigt.
- Nuetzlicher Hinweis von OwnedDiesel: Emulator mit CarPlay-UI-Tweaks und Testvideo laeuft bereits (parallele Community-Aktivitaet).
- Diese Punkte sind Berichte/Absichten, keine belegten Zugaenge. Kein Passwort, keine IP, kein Port, kein Benutzername.

## Einordnung

- Post inhaltlich deckungsgleich mit dem Projektstand (Zugang fehlt, DUB-E100/BOLO/Hash/SID-RID/Dump offen).
- Kommentar von NIDGE11: 2018 + ROUTE ungewoehnlich; MFi-I2C-Chip auf OG-EntryNav fraglich. Zusaetzlicher Hinweis, den Chip/Boardstand read-only zu verifizieren.
- Stand 22.12.2026: zwei neue Spuren, beide unbestaetigt: (a) kommerzielles NW-Agency-Tool (40 EUR, VIN-basiert) wirbt mit SSH-Oeffnung auch fuer EntryNav; OwnedDiesel berichtet, der Anbieter habe SSH auf EntryNav 1 bestaetigt, aber nur bis zum Neustart. (b) MastodonParty9065 will wissen, wie man vermutlich ueber PSdZData an Root-Credentials kommt, und erwartet Beispiele von einem Tester.
- Kein neuer belegter Login, kein Passwort, keine IP, kein Port, keine neuen Firmware-/Hardware-Fakten. Der Thread-Post nennt weiterhin die offenen Punkte; die Dateien-Zusage ("someone ... reverse engineered") ist offen.
