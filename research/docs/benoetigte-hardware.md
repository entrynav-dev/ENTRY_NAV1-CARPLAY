# Benötigte Hardware für den USB-Ethernet-SSH-Test (EntryNav 1)

Stand 20.12.2026, Quelle: CarTech-80075-Seite-2-Volltext (`bїшшёяSLO` #17). Forenangabe, nicht am Fahrzeug verifiziert.

| Zweck | Produktanforderung | Vorhanden? |
|---|---|---|
| **Auto-Seite (Pflicht)** | **D-Link DUB-E100** (Original) **oder** USB-LAN-Adapter mit **ASIX AX88772B** (10/100 Mbit, USB-A). Laut Forenpost werden **nur diese zwei** vom EntryNav-1-Linux unterstützt. | nein – besorgen |
| **Laptop-Seite** | Ethernet-Buchse. Der vom Nutzer verlinkte **UGREEN USB-C auf Gigabit Ethernet** (Amazon B07M8GSLQB, ca. 10 €) ist dafür geeignet, **nicht** für die Auto-Seite (Gigabit-Chip, nicht AX88772B). | Link geprüft: Laptop-tauglich |
| **Verbindung** | Normales RJ45/Ethernet-Patchkabel (Cat5e reicht), zwischen DUB-E100/AX88772B und Laptop-Adapter. | ggf. besorgen |
| **ENET-OBD-Kabel** | Für den **SSH-/USB-Ethernet-Weg nicht nötig**. Es bleibt nützlich für read-only Diagnose (HWEL/SWFL/FA/SVT) und ggf. den Debug-Status-Job. | vorhanden |
| Passwort | DES-Hash `[REDACTED-ROOT-HASH]`; Klartext **verifiziert**: `[REDACTED-ROOT-PASSWORD]` (root). Der Installer nutzt es automatisch. | geklaert |

**Verkabelung:** Auto-USB-Datenbuchse (F31: Mittelarmlehne) → [DUB-E100 oder AX88772B-Adapter] → RJ45-Patchkabel → [UGREEN USB-C→Ethernet] → Laptop-USB-C.

**Offen:** IP/Subnetz, Benutzername, Port, BOLO-Bedeutung und Passwort. Vor dem Kauf präzise bei `bїшшёяSLO` nachfragen; ohne diese Angaben ist der Adapterkauf ein Experiment. Keine Passwortversuche am Fahrzeug.

## Amazon-Produktabgleich (20.12.2026)

| ASIN | Listing (geprüft) | Rolle |
|---|---|---|
| B085X89HXW | Usangreen „Asix AX88772B … USB to RJ45 Ethernet LAN Adapter 10M 100M (Type C to RJ45)“, 100 Mbit, **USB-C-Stecker auf RJ45** | Chipsatz passt, **Anschluss passt nicht direkt** an die USB-A-Buchse der HU. Nur mit USB-A→USB-C-Adapter sinnvoll; nicht erste Wahl. |
| B085X8BJMY | ASIX AX88772B USB to RJ45 LAN Ethernet Adapter 100 Mbps, USB-A-Ausführung (Listing-Titel „USB A … USB-Stecker auf RJ45“; Variante prüfen) | **Erste Wahl Auto-Seite** (Chipsatz passt, USB-A-Stecker). |
| B0863YJB8W | Usangreen „Asix AX88772B AX88772 USB to RJ45 LAN Converter 100 Mbps“, auf amazon.de ca. **19,58 €**, lieferbar | Alternative USB-A-Variante mit AX88772B (beim Bestellen „USB to RJ45“ wählen, nicht Micro-USB/Type-C). |
| B07M8GSLQB | UGREEN USB-C→Gigabit Ethernet, ca. **10,44 €** | **Laptop-Seite** (nicht Auto-Seite). |

Zur Klarstellung: Der Auto-USB-Port ist USB-A; die Typ-C-Variante B085X89HXW passt mechanisch nicht direkt. Ein passiver USB-A-auf-USB-C-Adapter kann USB-2.0-Geräte wie dieses weiterleiten, ist aber ein zusätzliches unbekanntes Teil; die USB-A-Variante ist sauberer. Keiner dieser Adapter ist am Zielgerät getestet.
