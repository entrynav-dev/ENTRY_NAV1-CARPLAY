# Nachrüstlösungen und Abgrenzung

Stand **20.12.2026**. Ziel: CarPlay auf dem F31 LCI 316d mit **EntryNav 1**. Es geht hier um praktisch nutzbare Optionen, nicht um eine Anleitung zum Einbau.

## 1. Was bei EntryNav 1 nicht geht

- **Werkseitige CarPlay-Aktivierung per Codierung/FSC:** EntryNav 1 hat keinen CarPlay-Empfänger. Anbieter wie BimmerRoute schreiben: CarPlay gibt es erst ab NBT EVO; NBT (NEXT) und EntryNav (ROUTE) „can never run it“ ([BimmerRoute-Kompatibilitätscheck](https://bimmerroute.com/free-carplay-compatibility-check/)). Das ist eine Anbieter-Aussage, deckt sich aber mit den Projekten und Hardwareanalysen.
- **FSC 143 / CarPlay-Code / Feature Installer / WiFi-Port-Nachrüsten:** Diese Diskussionen und Anleitungen betreffen **EntryNav2/EntryEvo oder NBT EVO**. Einige chinesische Forenthreads zu „小主机“ („kleine Headunit“) meinen ebenfalls EntryNav2/EntryEvo oder NBT-EVO-„EVO小主机“. Sie sind **keine** Lösung für EntryNav 1. Beispiele: [CK-TEC EntryNav2/EntryEvo](https://www.cktec-germany.de/en/apple-carplay-bmw-mini-entrynav2.html), [Bimmerfit EntryNav2](https://www.bimmerfit.de/en/products/entrynav2-entrynav-evo-wlan-carplay-nachruestung) – beide nennen **EntryNav2/EntryEvo**, nicht EntryNav 1. Das `OrangeTool`-Listing nennt für EntryNav nur **„f5c short code generation“**; CarPlay auf EntryNav 1 ist damit nicht belegt und wäre wegen fehlender CarPlay-Hardware auch nicht durch einen bloßen Code zu erwarten.
- **NBT-EVO-/EntryNav2-Softwareprojekte:** ungeeignet; siehe [Projekte](projekte.md).
- **Der NOR-DebugMode-Trick** aus einem CarTechnology-Thread (Bytes `BD 4A C3 A6`, Adressen `0x03EC0100`/`0x03FC0100`) war laut Thread-Korrektur für **Enavevo/EntryEvo**, nicht EntryNav 1. Nicht ausprobieren.

## 2. Praktikabel: MMI-Box für EntryNav 1

Eine Nachrüstbox wird zwischen Headunit/Display/Audio eingeschleift (Details je Hersteller). Sie bringt einen eigenen CarPlay-/Android-Auto-Empfänger mit, nutzt das originale Display und den iDrive-Controller; Umschaltung typischerweise durch langen Druck auf die MENU-Taste. Kein Root, keine Softwareänderung an der Headunit. Das ist der einzige derzeit sofort nutzbare Weg mit vertretbarem Aufwand.

**Belege für Machbarkeit an EntryNav 1:**

- Russischer Besitzer eines F30 von 2013 mit EntryNav: Einbau einer „chinesischen Box“; berichtet wireless CarPlay und Android Auto, Rück-/Frontkamera, USB, HDMI; Umschaltung per langem MENU-Druck; keine Ruckler bemerkt. Der originale Kopf bleibt verbaut. Quelle: [Drive2 „CarPlay и AndroidAuto на Entrynav“](https://www.drive2.ru/l/614693796331918466/) (Bericht).
- [BimmerTech-Blog „Basic BMW Navigation Systems“](https://www.bimmer-tech.net/blog/item/101-basic-bmw-navigation) nennt unter den Headunit-Generationen `ENTRY`, `ENTRYNAV` und beschreibt für Fahrzeuge, die nicht ab Werk CarPlay haben, die CarPlay-MMI-Nachrüstung; im zugehörigen [Retrofit-Artikel](https://www.bimmer-tech.net/blog/item/49-how-to-retrofit-carplay) wird die MMI-Prime-Lösung auch für EntryNav-Besitzer genannt. Das ist Anbieter-Marketing, kein unabhängiger Test – aber es passt zu den Besitzerberichten.
- Foren wie 2Addicts diskutieren für EntryNav-1-Fahrer ebenfalls MMI-Kits (`BimmerTech CarPlay MMI Prime`), weil die Headunit selbst kein CarPlay kann.

**Vor dem Kauf klären (dem Verkäufer die FIN, ein Foto des iDrive-Displays und die Kartenversion ROUTE nennen):**

1. Unterstützt die Box ausdrücklich **EntryNav 1 / HU_ENTRYNAV / ROUTE** (nicht EntryNav2 / WAY / EVO)?
2. Passt sie zu **deinem Display** (Größe/Auflösung, Stecker) und deinem Baujahr? Ein 2018er F31 mit EntryNav 1 ist eine ungewöhnliche Kombination – FIN-Abfrage machen lassen.
3. Passt sie zu deiner **Audioanlage** (HiFi/Harman/aktiv/passiv, MOST, AUX/USB)? Die Audioeinspeisung ist der häufigste Kompromiss.
4. Werden Mikrofon, Lenkradtasten, Rückfahrkamera/PDC, Telefonpriorität unterstützt? Umtausch/Rückgabe bestätigen lassen.
5. Preise und Qualität schwanken; die Bandbreite liegt grob bei rund 250–750 € je nach Anbieter/Ausstattung (kein Angebot von hier).

**Grenzen:** Nachrüstbox bleibt ein zusätzliches Gerät, kein serienmäßiges iDrive. Klang, Mikrofon und Kamera können je nach Fahrzeugausstattung schlechter sein als OEM. Manche Boxen brauchen AUX; das kann bei EntryNav 1 mit bestimmten Audioanlagen anders sein. Einzelne Nutzerberichte ersetzen keinen Test am eigenen Fahrzeug.

## 3. Teurere Alternative: Headunit-Tausch

- Ziel: auf eine **CarPlay-fähige** Generation wechseln: **NBT EVO ID5/ID6** (WLAN-Antenne/Port nötig, FSC/Codierung je nach Aktivierungsweg) oder **EntryNav2 / EntryEvo** (`HU_ENTRYNAV2`, Karten WAY, WLAN-Port/Feature-Installer/SSH nötig). Dann sind die o. g. offenen Projekte bzw. offizielle Aktivierungen nutzbar.
- Aufwand: gebrauchte Headunit, Display (oft 8.8"/10.25"), ggf. Controller/Touch, Adapterkabel, MOST-/Audio-Konfiguration, Codierung/FA-Anpassung, Navigationskarten-FSC, ggf. Komponentenschutz. Das kann leicht vierstellig werden und ist kein reines „Plug and Play“.
- In F31/EntryNav-1-Foren wird oft genau das empfohlen, wenn OEM-CarPlay gewünscht ist. Die russische Quelle [Drive2 „Entrynav 1 Конец“](https://www.drive2.ru/l/724742540766493002/) endete nach erfolgloser Codierung mit Verkauf der EntryNav-1-Unit und Kauf einer anderen Headunit (anekdotisch).

## 4. Entscheidungsmatrix

| Wunsch | MMI-Box für EntryNav 1 | Headunit-Tausch auf NBT EVO/EntryNav2 | Software-Hack auf EntryNav 1 |
|---|---|---|---|
| Sofort nutzbar | **Ja**, wenn Kompatibilität bestätigt | Nein, Bastel-/Codierprojekt | Nein |
| Originaldisplay bleibt | Ja | Nein (meist anderes Display) | Ja |
| OEM-CarPlay-Optik | Nein, eigene Oberfläche | Ja | Ja (falls je fertig) |
| Keine Hardwarekodierung/-eingriffe | Ja (Einbau in Audio/Display-Pfad) | Nein | Nein |
| Root/SSH nötig | Nein | Ja | Ja (ungelöst außer SSH-Lead) |
| Kosten | mittel | hoch | unklar (Forschung) |
| Verfügbarkeit heute | **hoch** | mittel | **null** |

## 5. Was ich dir für dieses Auto empfehlen würde

Wenn CarPlay demnächst funktionieren soll: **MMI-Box mit ausdrücklicher EntryNav-1-/ROUTE-Bestätigung**, vom Händler auf dieses seltsame Baujahr-Konfigurationspaar prüfen lassen. Wenn du Spaß an der Forschung hast und der Community helfen willst: zuerst **BOLO/DUB-E100 klären** und eine Bench-EntryNav-1 besorgen – nicht die eigene Headunit als Versuchskaninchen. Ein Headunit-Tausch ist der saubere OEM-Weg, aber wirtschaftlich nur sinnvoll, wenn du ohnehin ein größeres Display/Navi willst.

## Nachtrag 24.12.2026: Andream-Box (Xanders Appendix A, Fremdgeraet)

Xander hat seine taeglich genutzte Andream-"MMI"-Box (Firmware v1.6.13/v1.6.18)
statisch untersucht: MStar/SigmaStar SPHE8388, BusyBox 1.24 + Qt 5.3.2 + DirectFB
(kein Android), `ISPBOOOT.BIN`/`GEMINI_PACK.BIN` von FAT32-USB, SquashFS 4.0 LZO;
**root ohne Passwort** (`root::0:0`, `ttyS0::respawn:-/bin/sh`), **Firmware
unsigniert** (nur MD5/Partition + CRC32), verstecktes Factory-Menue (PIN
8888/88888888). Sie sitzt zwischen HU und Display (LVDS + iDrive-Signal) und ist
**nicht auf MOST** - CarPlay/AA auf dem Mittendisplay ja, HUD nein. Einordnung:
[Xander-Analyse](xander-sdk33-analyse-2026-12-24.md) Abschnitt 7. Fuer den Kauf
bleiben die Fragen aus Abschnitt 2 dieses Dokuments massgeblich; die Box ist ein
Beispiel, kein gepruefter HUD-Weg.
