# ENTRY_NAV1-CARPLAY Issue #1: zwei Audio-Routing-Bypaesse (2026-12-31)

Quelle: https://github.com/entrynav-dev/ENTRY_NAV1-CARPLAY/issues/1
Titel: "Audio routing: two bypasses for the vMOST FBlock-register gap"
Autor: XanderSDK33, eroeffnet am 31.12.2026. Stand: Issue-Text + ein Kommentar
(`sshisnotproblem`, Frage nach Alpine/Continental) gelesen; keine eigenen
Messungen, kein Kontakt, kein Kommentar abgesetzt.

## Kontext laut Issue

- Gleicher Build wie unsere Referenz: Anzeige "110", `ev_fs` hash-identisch zu
  130.026.001. Audio-Oberflaeche oeffnet dasselbe ALSA-PCM `dev_a4a`; CarPlay-
  Video laeuft, Audio bleibt stumm.
- Ursache laut Autor: vMOST-Controller-Protokoll unverifiziert und
  `vmostFblockRegister` nicht verdrahtet.
- These: `vmostFblockRegister` verlange einen Dispatcher-Init-Handshake in der
  Boot-Reihenfolge; ein spaeter, out-of-order aufgerufener Prozess scheitere.
  Das sei eine State-Machine-Barriere, keine Krypto-Barriere. (Nicht belegt.)

## Route 1: BT-A2DP-Loopback (Andream-MMI-Muster)

- Auf der HU einen lokalen BlueZ-A2DP-Source starten, mit dem OEM-BT-Radio
  paaren. Das OEM-BT-Stack routet die Quelle wie ein externes Telefon ueber den
  bereits funktionierenden BMW-Audiopfad; kein vMOST-Dispatcher-Aufruf noetig.
- Pro: bewiesener OEM-Pfad Ende-zu-Ende; sicherer Fallback.
- Contra: doppelter Codec (PCM -> SBC -> PCM), ~50-150 ms Zusatzlatenz, mono;
  konkurriert mit dem Telefon des Nutzers um den BT-Source-Platz.
- Einordnung des Autors: auf externen Boxen (Andream MMI) erprobt; eine
  Shipping-Route, keine Forschungsroute. Nicht von uns verifiziert.
- Fuer unsere Abnahmekriterien (gute Qualitaet, niedrige Latenz) klar nur
  Fallback, nicht Zielweg.

## Route 2: D-Bus-"register source"-Methode des Audio-Managers

- Ein Live-DLT-Trace auf "110" (Hybrid-Trace, Flag `TRACE=1` per E-Sys CAFD)
  zeige laut Autor, dass der Audio-Manager eine D-Bus-Schnittstelle annonciert,
  die BMW-Navi selbst zum Registrieren von TTS-/Systemklaengen nutzt.
- Vorschlag: Methodennamen und Signatur aus der laufenden HU isolieren und mit
  dem AA-Stream aufrufen; kein doppelter Codec, keine BT-Latenz.
- Voraussetzungen laut Autor: zuerst Root/SSH, dann gdb am Audio-Manager, dann
  kurzer Live-Mitschnitt des OEM-Navi bei einem Routenstart.
- Von uns bisher nicht belegt: Unsere Extraktion zeigt fuer AudioProcess die
  DSI-Schnittstelle `AudioManagement.DMMAudioManagement` mit
  `requestRequestFocus`/`requestMakeAudible`/`requestReleaseFocus`
  (NavEntryController/Connectivity/TunerApp; siehe REPORT3). Eine zusaetzliche
  D-Bus-Fokus-Schnittstelle wurde im Extrakt nicht gefunden; die Behauptung
  bleibt eine gute Live-Forschungshypothese und ist zu verifizieren.

## Offene Fragen aus dem Issue

- Hat jemand Route 1 oder Route 2 bereits ausprobiert?
- Ein Paketmitschnitt der Audio-Manager-D-Bus-Aktivitaet beim Booten waere
  hilfreich; der Autor bietet einen Draft-PR fuer Route 1 an.
- Kommentar `sshisnotproblem` fragt nach Alpine/Continental-Units; dazu keine
  Antwort im Thread.

## Relevanz fuer unseren Stand (REPORT2-4)

- Die Beschreibung "Audio bleibt stumm trotz funktionierendem `dev_a4a`"
  deckt sich mit unserem Befund: PCM erreicht `J_a4a`, aber AudioProcess fuehrt
  A4A nicht als fokussierte Quelle und die Ampel-/Volume-Bindung fehlt.
- Route 2 ist konzeptionell der richtige Hebel (AudioProcess-Fokus/Connection);
  ob D-Bus oder DSI ist offen. Ein Live-Mitschnitt der Audio-Manager-Kommunikation
  beim Start einer OEM-Navi-Route waere auch fuer die noch fehlende
  DSI-Transportbelegung (REPORT3) wertvoll.
- Route 1 ist als Fallback dokumentiert, erfuellt aber unsere Qualitaets- und
  Latenz-Abnahme nicht und loest das Fokusproblem nicht auf dem digitalen A4A-Pfad.
