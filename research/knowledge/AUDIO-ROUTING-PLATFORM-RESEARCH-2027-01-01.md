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
  mehreren Instanzen; `vmostAuxInUSB -i 12` registriert `24.0C` (HMI
  "KuZu") und `-i 13` `24.0D` (HMI "SIA"). Die EntryNav2-Funktion `0xCE5
  RequestConnection` fehlt auf EntryNav1; dort werden `0x101`/`0x102`/
  `0x103` verwendet. Das Protokoll ist verwandt, aber nicht 1:1 kopierbar.
- **EntryNav2 als Live-Benchmark:** Auf einem FSC-losen EntryNav2 genuegten
  eine eigene AuxIn-Quelle `24.70` und der CM-Grant fuer `0x315`/`0x31A`,
  um Ton ueber die OEM-Lautsprecher zu hoeren und den Lautstaerkeknopf zu
  benutzen; ein DSI-/AudioProcess-Fokus ist im verwendeten
  Source-/Audio-Helfer nicht enthalten ([Issue #13, Kommentar
  7750928066](https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/13#issuecomment-7750928066),
  [v0.4.0-Bericht](https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/13#issuecomment-7769110225);
  [deathwalker80/entry-carplay](https://github.com/deathwalker80/entry-carplay)
  nutzt denselben Weg). Das ist ein starkes, aber kein EntryNav1-Live-Beweis.
- **A4A-Zuordnung korrigiert:** Die HMI-Verbindungen `0x0088`/`0x008C`/
  `0x008D` gehoeren zu RSE_USB, nicht zu A4A. Die echten A4A-IDs sind
  `0x0100` (A4A_1_Ent_MultiMedia), `0x0110`, `0x0103`, `0x0106`, `0x0109`
  und `0x0119`; die Radio-Verbindungen sind `0x0124` bis `0x012D`.
  Live-Builds mit `0x0088` ff. ergaben sofort Error 7; `0x0100` wird
  dagegen angenommen und etwa 11 s verarbeitet.
- **Live-Beleg der Ursache:** Der CM-Build `0x0100` scheitert am Allocate an
  `24.0C`. DLT: `ubSourceNr = 3 (A4A_1_Ent_MultiMedia) - sender = 256`,
  danach `error: Allocate received before device ready`. Der CM endet mit
  Error `0x20`/Info `0xC3`, Tabelle unveraendert. Die AuxIn-Quelle prueft
  `hasDevice`/`isReady` und fuer Quelle 3 zusaetzlich den Geraetetyp
  (Apple oder AndroidA4A). Das iPhone im CarPlay-Modus (USB-Konfiguration
  5) wird nicht als Apple erkannt; USB-Stick/MTP fallen am A4A-Gate durch;
  D-Bus-Injektion ist nicht vorgesehen. Ein Android-Geraet im AOAP-Modus
  waere die einzige physische Alternative, loest CarPlay aber nicht.
- **EntryNav1-spezifische Stock-Kette:** Auf CM-Allocate sendet
  `vmostAuxInUSB` selbst F4.01.103 CreateConnection und uebernimmt den
  Kanal-Stream aus dem F4-ResultAck in die CM-Antwort. Erst bei
  CM-SourceActivity (`0x103`) folgt F4.01.107 PhysicalAllocateEvo fuer
  Quelle 30. Der CM ruft letzteres nicht selbst auf. Ein Ersatz fuer
  `24.0C` muss daher die F4.01.103/Evo-Kette nachbilden; Dummy-Kanaele
  `01 02` waeren nur ein Grant-Diagnosebehelf, kein vollstaendiger
  Audiopfad. Die Bytefolge ist inzwischen bytegenau belegt: Der F4-ResultAck
  ist `[Handle 0x243C][A][B][roher Kanal-Stream]` (kein Laengenbyte); die
  CM-Antwort ist `[03][B][roher Kanal-Stream]`. F4 CreateConnection wird
  einmal gesendet; SourceActivity fuehrt zu CM-Processing, F4 Evo/Dealloc
  und erst danach zum CM-Result; DeAllocate zu F4.01.104 RemoveConnection.
  Oeffentliche Doku zu F4.01.103 liess sich nicht finden; die Spezifikation
  stammt aus dem EntryNav1-Binary.
- **Was live bereits steht:** F4 `PhysicalAllocateEvo` mit korrektem
  Big-Endian-Payload und F4 `PhysicalDeallocate` funktionieren;
  AudioRoutingManager und JACK verbinden `J_a4aP.out_000/001` mit
  `system:playback_2/1`, sobald der HMI-Plugin-Client aktiv ist. Der
  bisherige manuelle Evo-Pfad war also nur die halbe Kette. Nach externer
  Evidenz ist ein DSI-Fokus erst zu untersuchen, wenn nach vollstaendiger
  AuxIn-/F4-Kette und CM-Grant Ton oder Lautstaerke fehlen.
- **Stand der Ersatzquelle:** Die F4.01.103/Evo-/Remove-Kette ist in
  `automotive/jobs/2026-12-30_f31-car26-bootstrap/tools/auxin24c/`
  implementiert; Host-Protokoll- und Zustandsmaschinentests laufen, das
  ARM-Binary ist gebaut. Ein Orchestrator mit Sicherheits-Timer und
  Rueckfall-Cleanup ist vorbereitet. Nach der Nutzeranforderung "teste
  jetzt ohne Auto, ich gebe dann das Go" gab es keine HU-Zugriffe.
- **Naechste Schritte:** Mit ausdruecklicher Freigabe ein kurzer Live-Test:
  Stock-24.0C stoppen, Ersatz starten, CM-Build 0x0100, echte F4-Kanaele,
  SourceActivity, Evo, JACK, Ton und Lautstaerkeknopf; danach vollstaendiger
  Rueckbau. Parallel bleibt der PCM-Nachweis (nicht-invasives Tee) offen.
  Die CIC-/Bluetooth-Fallbacks sind fuer diesen Weg nicht erforderlich.

## Quellen

- [oguzkarcan/EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay)
- [Issue #13: OEM speaker audio without FSC](https://github.com/oguzkarcan/EntryNav2-CarPlay/issues/13)
- [EntryNav2-CarPlay v0.4.0 Release Notes](https://github.com/oguzkarcan/EntryNav2-CarPlay/releases/tag/v0.4.0)
- [EntryNav2-CarPlay audio_route.hpp](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/include/carplay/platform/audio_route.hpp)
- [EntryNav2-CarPlay carplay_audio_source.hpp](https://github.com/oguzkarcan/EntryNav2-CarPlay/blob/main/include/carplay/platform/carplay_audio_source.hpp)
- [deathwalker80/entry-carplay README](https://github.com/deathwalker80/entry-carplay)
- [salihsavuran/EntryNav-Research: vmostAuxInUSB AOAP/MirrorLink symbols](https://github.com/salihsavuran/EntryNav-Research/blob/main/firmware-research/aoap-symbols-vmostauxinusb.md)
- [JayJay3071/nbt-android-auto Issue #68: wired CarPlay on first-generation HU_ENTRYNAV](https://github.com/JayJay3071/nbt-android-auto/issues/68)
- [CallMeLewis/AA-EntryNav: A4A media source notes](https://github.com/CallMeLewis/AA-EntryNav/blob/main/docs/aa-media-source-re.md)
- [CallMeLewis/AA-EntryNav audio_route.hpp](https://github.com/CallMeLewis/AA-EntryNav/blob/main/platform/audio_route.hpp)
- [JayJay3071/nbt-android-auto AA-AUDIO-PLAN.md](https://github.com/JayJay3071/nbt-android-auto/blob/main/docs/AA-AUDIO-PLAN.md)
- [SirNumb/entrynav1-android-auto](https://github.com/SirNumb/entrynav1-android-auto)
  (EntryNav1-Android-Auto; ALSA-Ausgabe auf realer HU laut README nicht
  bestaetigt)
- [thecarplay.de: CIC CarPlay Nachruestung F25/F26](https://thecarplay.de/apple-carplay-android-auto-im-bmw-x3-f25-x4-f26-mit-cic-nachruesten)
- [thecarplay.de: CIC CarPlay/Android Auto Handbuch (PDF)](https://thecarplay.de/wp-content/uploads/2025/09/BMW-CIC-Carplay-Android-Auto-Benutzerhandbuch.pdf)
- [ENAV1-CARPLAY Issue #1 (Audio-Routing-Vorschlaege)](https://github.com/entrynav-dev/ENTRY_NAV1-CARPLAY/issues/1)
