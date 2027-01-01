# Runde 18 - Kontakt-Dokumente (23.12.2026)

## Herkunft/Umfang

- Ordner `references/contact-2026-12-23/`, 35 Markdown-Dateien, 300.499 Bytes, spanisch/englisch, Datierungen Sep-Okt 2026 (Research-Stand des Kontakts).
- Vom Nutzer am 23.12. uebergeben (Kontakt hat sie geschickt).
- **Wichtig:** Die Dokumente beschreiben die **Unit des Kontakts mit installiertem 130.008.\*** (BTLD 00001ABA 130.8.1, FLSL 0000246E 130.8.3, SWFL 00002466 130.8.3). Ihre **Referenzfirmware** (aus PSdZData 4.49.20) ist **130.026.001** - das ist **unser** live gemessener Stand. Die F028/SSH-Kette ist also fuer unsere HU die richtige Referenz; dem Kontakt fehlen die Dateien seiner 130.008-Branch.
- Nicht enthalten: die in den Docs verwiesenen `28/28a`-Dateien, `captures/`, `scripts/` (nur die 35 md). Fuer deren Nachvollzug braucht es die Originalumgebung des Kontakts/Servers.

## Inhalt (Kurzindex)

| Datei | Inhalt |
|---|---|
| 01_identification | Identifikation/evidence, label/photos, pinout-Vorbedingungen |
| 02_enet_recon | ENET-Recon-Anleitung, Filter, IP-Zuordnung, read-only-Minimum |
| 03_product_direction | Architektur-Richtung (Linux/GENIVI + iDrive OEM, native Binaries, CarPlay), Hypothesen |
| 04_hsfz_protocol_research | HSFZ-Frames/Transport, UDP 6811->7811, TCP 6801/6811; Validierung am Lear-Gateway |
| 05_vcm_ecu_list_research | VCM/ECU-Liste DID 0x3F07 |
| 06_ecu_0x63_system_name | 0x63 Systemname F197 -> NRC 0x31 |
| 07_ecu_0x63_odx_identifier | F19E ASAM/ODX ID -> negativ |
| 08_ecu_0x63_serial_number | F18C Serial Read (0001273231), 0x63 bestaetigt |
| 09_ecu_0x63_serial_correlation | Seriennummer-Korrelation |
| 10_fast_track_master | Master-Plan: Identifikation -> Wartung/Debug -> Linux -> Dump -> native Binary; 8 Tracks |
| 11_pcap_deep_analysis | PCAP-Analyse: keine spontanen Dienste, keine versteckten Endpunkte |
| 12_entrynav_linux_genivi_research | Linux/GENIVI-Bestaetigung (BMW 2014), kein QNX |
| 13_read_current_svk_plan | ReadCurrentSVK (F101) Plan/Ausfuehrung/23 Records |
| 14_upd07032_offline_extraction | UPD07032: SWIP-Manifest, Layering, ABI, Launcher/startup, Endpunkte |
| 15_programming_data_acquisition | PSdZData-Beschaffung, Versionen, Identifier |
| 16_reverse_engineering_toolchain | REA/Ghidra/binutils-Setup, Relocation-Limits |
| 17_ssh_and_apple_plugin_assessment | TCP22 zu (HU); Apple-Plugin/USB Analyse |
| 18_a4a_and_multimedia_pipeline | A4A = Android-Branch (nicht Apple); X11/Phonon/GStreamer/OpenMAX-X11 |
| 19_media_loaders_and_graphics_boundaries | Media-Loader/Module, WAL/EGL/GLES, IPC/DBus |
| 20_linux_access_routes_comparison | Vergleich ENET/USB/UART/bench; 22/23/3490 RST; HSFZ/UDS funktioniert |
| 21_usb_boot_recovery_reconstruction | UPD07032 full entry: earlystarter, systemd units, postinst; `Startusbrecovery`; historische Branch |
| 22_firmware_sources_and_access_gate | Firmware-Quellen; welche Dateien wir brauchen |
| 23_psdz_torrent_assessment | PSdZData 4.49.20 vs 4.61.20 Metadaten; 4.49.20 118 GB, 4.61.20 mehr |
| 24_nbt_reference_payloads_and_entrynav_boundary | NBT_SSH.BIN (QNX: pfctl off, sshd 31) nicht auf ARM-Linux uebertragbar; LP2022 unbekannt |
| 25_psdz_download_integrity_and_security_review | 4.49.20: 118 GB, Defender clean, 41 JAR clean; CAFD 00000DED 003.015.028 dabei |
| 26_psdz_entrynav_payload_recovery | 84 Member = 2.73 GiB extrahiert; KIS 20.778 Records; FLSL 130.026.001 -> Linux Bootloader/Maintenance, QB, Installer |
| 26a_psdz_kis_static_metadata | KIS-Namen zu 23 IDs; HU_ENTRYNAV Base; ODX |
| 26b_entrynav_maintenance_services | Maintenance-Initramfs: systemd, Telnet, sshd.service ohne Binary, ifdeb + udev |
| 26c_entrynav_normal_ssh_and_startup | Normal-EVFS: sshd/keys/PAM vorhanden; fw-debug-mode.service/debug_mode_manager; field schliesst SSH |
| 26d_entrynav_debug_activation_code | F028-Debug-Aktivierungskette in 130.026.001 |
| 27_initial_access_chain_status | Fazit: kein Zugang auf 130.008; F028-Kette fuer 130.026.001 rekonstruiert; fehlende Gegenstuecke |
| 27a_f028_linux_dispatch_and_permissions | F028 = RID von SID 0x31, VMOST -> CCDCFBStub -> Dispatcher; Callbacks Start/Results |
| 27b_f101_exact_version_correlation | F101 23 Records aus PCAP validiert; KIS exakt; nur CAFD-Payload identisch |
| 27c_entrynav_network_exposure | ENET-Exposure: Gateway 203.0.113.104, HU-Endpunkt 203.0.113.131/MAC b8:24:...; Ports zu |
| 27d_entrynav_mcu_f028_dispatch_gate | MCU/Gateway-Dispatch-Gate fuer F028; Feldvergleich 0x60/0x15; offene Kette |

## Kernaussagen (fuer unsere Unit relevant)

- **Linux/GENIVI bestaetigt** (BMW-Quelle; EntryNav 1 = Linux, kein QNX).
- **0x63 = HU** (F101 23 Records, F18C Serial), HSFZ/UDS read-only via Gateway.
- **ENET-Ports an der HU zu**: TCP 22, 23, 3490 -> RST/ACK (1000-Port-Scan). Kein yes/no-Beweis fuer andere Zustaende, aber gemessen.
- **Im 130.026.001-Normal-EVFS existiert ein echter sshd** (Binary, Config, PAM, Host-Keys, systemd-Link). Ein Firewall-/Debug-Manager (`fw-debug-mode.service`, `debug_mode_manager`) kontrolliert Feld-/Debug-Mode; Feldmodus deaktiviert SSH -> passt zum geschlossenen Port.
- **F028-Kette (RID):** SID 0x31 RoutineControl, Dispatch ueber VMOST/CCFB -> `Diag_HandleSidReq` -> Tabelle (16-Byte Records) -> Start/Results-Callbacks -> `debug_mode_manager`. Gateway-Callback (0xDDBC0) prueft Felder gegen 0x60/0x15 (vermutl. Session/Security) und erzeugt Event. **Einige Bindeglieder offen; kein Runtime-Test; Methode nicht aktivieren, ohne Session-/Security-Politik zu kennen.**
- **Maintenance-Initramfs** hat Telnet (systemd wants) und `ifdeb` (USB-Ethernet Debug); `sshd.service` ohne Binary. Installer-Boot **schreibt** Storage/Reboot -> nicht am Auto testen.
- **PSdZData:** 4.49.20 (118 GB) und 4.61.20 beschafft/geprueft; 84 EntryNav-Member 2.73 GiB extrahiert. Entspricht unserer Branch **130.026.001** (Reference), nicht der installierten 130.008 des Kontakts.
- **NBT-Referenzen (NBT_SSH.BIN)** sind QNX/x86 - fuer EntryNav1 ARM/Linux nicht anwendbar.
- **Naechster Schritt laut Docs:** fehlende 130.008-Gegenstuecke bzw. eigene 130.026.001-Laufzeitpruefung; ENET ist die erste Route.

## Nutzen fuer uns

Unsere HU hat **130.026.001** -> der Grossteil der statischen F028/sshd-Analysen passt direkt. Der fehlende Beweis ist die Runtime (Session/Security, Callback-Felder) und die Aktivierung. Die 130.008-Luecken des Kontakts sind fuer uns irrelevant.
