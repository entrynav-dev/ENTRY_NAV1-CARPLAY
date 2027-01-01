# Runde 9 – CarTechnology-Thread 80075, Seite 2, im Volltext (PDF vom Nutzer)

Stand **20.12.2026**; **Nachtrag 26.12.2026:** Der Hash `[REDACTED-ROOT-HASH]` ist geknackt/verifiziert; das Klartextpasswort ist `[REDACTED-ROOT-PASSWORD]`. Die damaligen Aussagen "nicht geknackt" sind historisch. Siehe [ROOT-CREDENTIAL-2026-12-26.md](ROOT-CREDENTIAL-2026-12-26.md).
Stand **20.12.2026**. Der Nutzer stellte die PDF-Seite aus seinem Download bereit. Archiv: [`references/cartechnology-80075/`](../references/cartechnology-80075/README.md) (PDF + Textextraktion + SHA-256).

## Was der Volltext gegenüber den Suchindex-Snippets ändert

- **Korrektur:** Der Satz „On both CIC and CIC-MID units, you can connect directly to the Ethernet pins on the Quadlock…“ stammt von **`claw` (#15)**, nicht von `pRoxxxDD`. pRoxxxDD antwortete: „It's not about eth pins, it's about system setup. In entrynav1 Linux btw.“
- **Neue konkrete Behauptung von `bїшшёяSLO` (#17):** „Linux in Entrynav1 has support for a specific USB to Ethernet adapter. But only these two: **D-Link DUB-E100 / ASIX AX88772B**. You connect it to the **HU USB port**. Then you can connect to SSH. But probably still need the password.“
- **Passwort:** bїшшёяSLO kennt das Passwort nicht (#19) und postet (#20): „DES crypt hash of the password is **`[REDACTED-ROOT-HASH]`** But I dont have a good enough GPU to solve this in a short time“.
- **Zeitkorrektur:** pRoxxxDDs BOLO-/DUB-E100-Antwort ist #13 vom **15.12.2026, 16:14**; die Frage #12 vom 15.12. 11:25. Frühere Index-Angabe „16.12. 16:14“ war datumstechnisch falsch.
- **BOLO** bleibt unklar; die V850-Assoziation ist nur eine Hypothese. Die neuen Posts zeigen aber, dass EntryNav 1 als Linux verstanden wird und ein zweiter Foren-Teilnehmer die USB-Ethernet-Unterstützung und einen Passwort-Hash nennt.

## Was weiterhin fehlt

- Kein Beitrag berichtet einen **erfolgreichen SSH-Login**. Keine **IP-Adresse**, kein **Port**, kein **Benutzername**, keine **Netzwerkkonfiguration**; kein Skript/Tool. „already open in BOLO“ bleibt ungeklärt.
- Der Hash `[REDACTED-ROOT-HASH]` ist DES-crypt (Salt `/i`, 13 Zeichen). Stand der lokalen Hashcat-Prüfung (hashcat 8.1.0, Apple M1 Pro, Mode 1500): Top-10-Mio-Listen Pwdb/Xato, RockYou (14,3 Mio), Best66-Regeln darauf, Web2-Wörterbuch, domänenspezifische Varianten, 7-/8-stellige Ziffernmasken, 6 Kleinbuchstaben → **kein Treffer**; hashes.com „0 found“. Die 8-Hex-Maske lief ohne Treffer durch; die langsamen Masken 6 Kleinbuchstaben+Ziffern und 7 Kleinbuchstaben wurden abgebrochen. **Der Hash ist nicht geknackt.** Keine Aussage, dass ein Crack das SSH-Passwort ist; bї nennt ihn nur „the password“.

## Praktische Einordnung

- Der Thread liefert die bislang **beste Spur**: Adapter (DUB-E100 oder AX88772B) an die **serienmäßige HU-USB-Buchse**, Ethernet-Seite zum Laptop; SSH-Passwort nötig. Das ist eine Forenbehauptung, kein verifizierter Login.
- Benötigte Hardware für einen Test: **DUB-E100** (Original) oder **Adapter mit ASIX AX88772B**; auf Laptop-Seite RJ45 oder USB-C→Ethernet. Kein ENET-Kabel für diesen Pfad; ENET bleibt Diagnose.
- Nächste Fragen an `bїшшёяSLO` (falls erreichbar): IP/Subnetz, Benutzername, Port, wie geprüft, woher Hash, was heißt „BOLO“. An `pRoxxxDD`: was ist BOLO, gilt „already open“ für welche HWEL/SWFL?
- **Nicht** am Alltagsauto Passwörter durchprobieren oder Schreibzugriffe versuchen; zuerst Passwort und Erreichbarkeit auf einer Bench klären.
