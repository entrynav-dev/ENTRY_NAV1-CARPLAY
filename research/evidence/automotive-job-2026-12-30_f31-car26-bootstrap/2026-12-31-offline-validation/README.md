# Offline-Abschluss 2026-12-31

Finale Artefakte/Hashes:
- bin/libnvomx.so: 879bcc399db0676fc543a716e17009f4deac6470827a50f977714562a0c92b35
- bin/h264sb: 651da229abc346699988da7201eeb352c87190f0fa9e3a21559db37ec0a61de7
- entrynav_carplayd_entrynav.alloc4m.maxfps: 0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553
- tools/vmost_bridge: d89a737011047233e46db431d68b99d38650724e8148ebceb035f9253981b11b

Belege:
- h264sb-Hosttests: 9/9 Gruppen (h264sb-host/)
- Shim-Hosttests: Input/Output-Dedupe, Flush-Generation, Flush-Race (new-generation input survives) (shim-host/)
- QEMU normal: 60/60 Frames, alle Hashes identisch (qemu-normal/)
- QEMU Flush/Mid-GOP: ein Helfer, 24/24 Inputs, 10 Outputs, Mid-GOP nach Flush, IDR-Hash identisch (qemu-flush/)
- maxFPS-Parser in QEMU: 15/20/25/30/60 akzeptiert; 10/14/61 abgelehnt (maxfps/)
- Audio-Bridge-Hosttests: 26/26 (audio-bridge/)
- Audioqualitaet: siehe audio-quality/REPORT.md (16-Bit-LPCM; 48-kHz-Quelle wuerde linear und ohne Antialias/Dither auf 44,1 kHz umgerechnet; tatsaechliche Quellrate live zu erfassen)
- Artefakt-/Restrisiko-Review: analysis/artifact-REPORT2.md (P0-Flush-Race gefunden, danach behoben und mit flush-race getestet)
- Audio-Fokus: analysis/audio-route-REPORT3.md (kein offline belegter Live-Trigger; DSI-Methoden 2/4/3 und Kandidaten 90/3, Transport/Serialisierung offen)

Nicht live validiert: neues Decoderpaar in der HU, iPhone-AU-Zuschnitt, Artefakte, Latenz, maxFPS-Wirkung, Session-Resets, Audio-Ton/Evo, Lautstaerke/Fokus.

Offene technische Punkte:
- AudioProcess-/HMI-A4A-Fokus fuer Lautstaerkebindung ist nicht implementiert; DSI-Transport, Service-IDs, Serialisierung und ConnectionIdTable-Eintrag sind unbelegt. Die HMI-Plugin-Schnittstelle bietet keinen Audiozugang. Die direkte Evo-Bridge ist ein physischer Diagnosepfad.
- Automatischer Neustart des Helfers bei unerwartetem Prozessende fehlt (SIGPIPE-Flushpfad ist abgesichert).
- CIC Stale-AU-Drop/Latest-Wins nicht implementiert (Messdaten noetig).
