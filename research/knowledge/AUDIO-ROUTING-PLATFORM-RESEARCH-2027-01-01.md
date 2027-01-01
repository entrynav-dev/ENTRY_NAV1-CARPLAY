# Audio-Routing Recherche 2027-01-01: CIC, EntryNav2, NBT, BlueZ

Frage: Wie leiten CIC und EntryNav2 CarPlay-Audio an die Fahrzeuglautsprecher,
und welcher Weg ist auf dem EntryNav1 (HU_ENTRYNAV, SW 130.026.001) nutzbar?
Stand: 2027-01-01. Externe Quellen sind mit Datum/Repository verlinkt;
unsere eigenen Live-Befunde sind davon getrennt.

## 1. CIC

- CIC (Car Information Computer, aeltere iDrive-Generation) hat keinen
  nativen CarPlay-Support. Nachruestloesungen sind eigene CarPlay-Boxen.
- Diese Boxen schleifen den Ton extern ein: Der CarPlay-Kabelbaum hat ein
  **AUX-Kabel**, das zur Audio-Uebertragung an das Fahrzeug geht; die
  Hersteller nennen alternativ den **Bluetooth-Telefonausgang** als zweiten
  Weg. Quelle: [thecarplay.de, Einbauanleitung F25/F26 CIC](https://thecarplay.de/apple-carplay-android-auto-im-bmw-x3-f25-x4-f26-mit-cic-nachruesten)
  ("Am CarPlay-Kabelbaum befindet sich ein AUX-Kabel. Dieses wird fuer die
  Audiouebertragung des CarPlay-Moduls verwendet"). Ein CIC-CarPlay-Box-
  Handbuch beschreibt "Zwei Moeglichkeiten zur Tonuebertragung zum
  Autoradio optional: AUX-Ausgang und Bluetooth-Telefonausgang"
  ([PDF](https://thecarplay.de/wp-content/uploads/2025/09/BMW-CIC-Carplay-Android-Auto-Benutzerhandbuch.pdf)).
- Ein Community-Bericht beschreibt denselben Aufbau: Die Box sitzt zwischen
  Headunit und Display und gibt den Ton ueber AUX am Kabelbaum aus
  ([M3-Forum, AUX/Quadlock-Verkabelung](https://www.m3post.com/forums/showthread.php?t=1768394)).
- Fuer unser Fahrzeug bedeutet das: Der CIC-Weg ist **kein Software-Weg**,
  sondern zusaetzliche Box plus AUX-/Bluetooth-Hardware. Das passt nicht zum
  Projektrahmen (keine MMI-Box, kein Headunit-Tausch) und hilft fuer die
  vorhandene EntryNav1-Hardware nicht direkt. Er zeigt aber, warum
  Aftermarket-Loesungen mit AUX/BT arbeiten: Sie muessen die native
  vMOST-/Verstaerker-Anbindung nicht loesen.

## 2. EntryNav2 (HU_ENTRYNAV2)

Referenzprojekt: [oguzkarcan/EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay)
(GPL-3.0; Stand 2027-01-01). Es zeigt den softwarebasierten vMOST-Weg.

- **Audioquelle:** eigene AuxiliaryInput-Instanz, FBlock `0x24`, Instanz
  `0x70`, registriert per `vmostFblockRegister` (Quellen:
  [`carplay_audio_source.hpp`](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/include/carplay/platform/carplay_audio_source.hpp),
  [`audio_source_helper.hpp`](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/include/carplay/platform/audio_source_helper.hpp)).
- **Fahrzeugabfrage:** Der ConnectionMaster (`FBlock 0x03`, Instanz `0x00`)
  fragt die Quelle mit `0xCE5 RequestConnection`; Antwort ist
  `ResultAck [handle][requester][1]`. Danach folgen `0x101` Allocate,
  `0x102` DeAllocate, `0x103` SourceActivity. Die Kanaele werden ueber den
  Audio-Stream-Manager (`FBlock 0xF3`, Instanz `0x08`) mit `0x200`/`0x201`
  geholt. Dessen Antworten kommen nur bei registriertem Shadow an.
- **Routen:** `0x315` fuer CarPlay-Medien -> ALSA `entertainment`; `0x31A`
  fuer Ansagen -> `carplay_alt`; fuer Siri wird `0x319` versucht.
  Bauen/Entfernen ueber ConnectionMaster `0x053`
  BuildHighSyncConnection / `0x054` RemoveHighSyncConnection, Payload
  `[handle u16 BE][route u16 BE]`.
- **Live-Bestaetigung:** In
  [Issue #13](https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/13)
  wurde ein Speaker-Test auf einem FSC-losen EntryNav2 (Software
  `201705111141`) zuerst gehoert: sechs Toene, `0x315` granted, 0 underruns.
  Spaeter wurde das als Menueoption "Car speakers" in
  [v0.4.0](https://github.com/oguzkarcan/EntryNav2-CarPlay/releases/tag/v0.4.0)
  ausgeliefert. Ein Tester berichtet Musik (`0x315`), Siri/Navigation
  (`0x31A`) und Telefonate ohne FSC lautschaltbar, inklusive
  Lautstaerkeknopf. Der Ersteller weist darauf hin, dass Musik/Calls/Siri
  zum Release-Zeitpunkt noch nicht in allen Fahrzeugen getestet waren.
- **Wichtig:** `0x315`/`0x31A` und `0x24.0x70` sind EntryNav2-spezifisch.
  Auf EntryNav1 sind die AuxiliaryInput-Instanzen und Connection-IDs andere.

## 3. NBT (Original NBT, nicht EntryNav2)

- Die NBT-AAD-Doku beschreibt denselben ConnectionMaster-Mechanismus auf
  dem original NBT: FBlock `0x03` extern unter Geraeteadresse `0x100E`;
  Build/Remove `0x053`/`0x054`; Status/Verbindungstabelle `0xC03` mit
  `[00 00]` + `[connection u16][state u8]` je Eintrag. Ein Browser-Sound
  (`0xb8`) wurde per `BuildHighSyncConnection` gebaut und hoerbar gemacht
  ([JayJay3071/nbt-android-auto, AA-AUDIO-PLAN.md](https://github.com/JayJay3071/nbt-android-auto/blob/main/docs/AA-AUDIO-PLAN.md),
  Stand 2026-11-18).
- Die HMI (`HmiMain3D`) haelt dort eine `EAudioSource`-Tabelle mit
  Connection-IDs; Beispiele fuer Hauptquellen: Radio `0x01`, AUX `0xbb`,
  Bluetooth-Audio `0xc7`. Die Tabelle wird von
  `CHmiAudioSink::getConnIDForAudioSource` gelesen.
- Die Doku belegt, dass die ConnectionMaster-Syntax auch ausserhalb von
  EntryNav2 existiert und auf einer aelteren MOST-Headunit funktioniert.

## 4. BlueZ-/A2DP-Loopback (Issue #1, Route 1)

Der Vorschlag aus
[Issue #1](https://github.com/entrynav-dev/ENTRY_NAV1-CARPLAY/issues/1):
lokaler BlueZ-A2DP-Source auf der HU, der sich mit dem OEM-BT-Radio paart.
Auf unserem EntryNav1 nicht machbar:

- Kein `bluetoothd`, kein `bluetoothctl`/`hciconfig`/`hcitool`/`hciattach`,
  keine `/etc/bluetooth`-Konfiguration, kein `bluetooth.service`; live kein
  `/sys/class/bluetooth`.
- Nur `libbluetooth.so.3.11.4` und GStreamer-Reste (`libgstbluetooth.so` mit
  `avdtpsink`/`sbcenc`); `avdtpsink` braucht `org.bluez.MediaTransport` und
  einen HCI-Controller.
- Der echte OEM-BT-Stack ist Harman WiCoME/SCP auf derselben HU (der
  `scp`-Prozess mit `A2DP_SOURCE`/`A2DP_SINK`, onboard-CSR-BT). Die HU ist
  damit selbst das OEM-Radio; ein Selbst-Pairing ist ausgeschlossen.
- Fazit: Ohne zusaetzliche Hardware (z.B. separater A2DP-Sink) ist dieser
  Weg nicht umsetzbar. Als Fallback gestrichen.

## 5. Uebertrag auf EntryNav1

- Der EntryNav1 hat denselben ConnectionMaster (`FBlock 0x03`, Instanz
  `0x00`) mit `0x053`/`0x054` und der Tabellenabfrage `0x0C03`; unser
  Read-only-Test liefert `0x0084`/`0x0085`.
- Der EntryNav1 hat ebenfalls einen AuxiliaryInput-FBlock `0x24` mit
  mehreren Instanzen; `vmostAuxInUSB` registriert `24.0C` (HMI "KuZu") und
  `24.0D` (HMI "SIA"). Die EntryNav2-Funktion `0xCE5 RequestConnection`
  fehlt dort; EntryNav1 nutzt `0x101`/`0x102`/`0x103`. Das Protokoll ist
  also verwandt, aber nicht 1:1 kopierbar.
- Die HMI-Tabelle auf EntryNav1 ordnet EAudioSource 30 (A4A-Medien) den
  Connection-IDs `0x0088`/`0x008C`/`0x008D` zu. Ein Live-Build mit diesen
  IDs wurde vom ConnectionMaster jedoch mit `ErrorAck 0x07` abgelehnt
  (Details in der Audio-Test-Notiz). Die genaue Voraussetzung ist offen.
- F4-`PhysicalAllocateEvo` an den AudioRoutingManager funktioniert mit
  Big-Endian-Payload und fuehrt (nach Aktivierung des JACK-Clients) zu
  JACK-Verbindungen `J_a4aP.out_000 -> system:playback_2` und
  `out_001 -> system:playback_1`. Trotzdem war kein Ton zu hoeren; ob die
  fehlende HighSync-Route, fehlendes PCM oder eine weitere
  A4A-/AudioProcess-Voraussetzung die Ursache ist, wird gerade untersucht.
- **Naechste Schritte:** ConnectionMaster-Fehler 7/Info `02 e8 20` und
  A4A-/LUM-/AudioService-Voraussetzungen klaeren; SourceActivity auf
  `24.0D` pruefen; PCM-Fluss nicht-invasiv verifizieren; erst danach die
  CIC-/Bluetooth-Fallbacks als nicht anwendbar stehen lassen.

## Quellen

- [oguzkarcan/EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay)
- [Issue #13: OEM speaker audio without FSC](https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/13)
- [EntryNav2-CarPlay v0.4.0 Release Notes](https://github.com/oguzkarcan/EntryNav2-CarPlay/releases/tag/v0.4.0)
- [EntryNav2-CarPlay audio_route.hpp](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/include/carplay/platform/audio_route.hpp)
- [EntryNav2-CarPlay carplay_audio_source.hpp](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/include/carplay/platform/carplay_audio_source.hpp)
- [deathwalker80/entry-carplay README](https://github.com/deathwalker80/entry-carplay)
- [CallMeLewis/AA-EntryNav audio_route.hpp](https://github.com/CallMeLewis/AA-EntryNav/blob/main/platform/audio_route.hpp)
- [JayJay3071/nbt-android-auto AA-AUDIO-PLAN.md](https://github.com/JayJay3071/nbt-android-auto/blob/main/docs/AA-AUDIO-PLAN.md)
- [SirNumb/entrynav1-android-auto](https://github.com/SirNumb/entrynav1-android-auto)
  (EntryNav1-Android-Auto; ALSA-Ausgabe auf realer HU laut README nicht
  bestaetigt)
- [thecarplay.de: CIC CarPlay Nachruestung F25/F26](https://thecarplay.de/apple-carplay-android-auto-im-bmw-x3-f25-x4-f26-mit-cic-nachruesten)
- [thecarplay.de: CIC CarPlay/Android Auto Handbuch (PDF)](https://thecarplay.de/wp-content/uploads/2025/09/BMW-CIC-Carplay-Android-Auto-Benutzerhandbuch.pdf)
- [ENAV1-CARPLAY Issue #1 (Audio-Routing-Vorschlaege)](https://github.com/entrynav-dev/ENTRY_NAV1-CARPLAY/issues/1)
