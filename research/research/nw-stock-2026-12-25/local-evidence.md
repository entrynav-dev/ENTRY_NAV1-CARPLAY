# Lokale Evidenz zu Coding-Gruppe 4, `debug_mode_manager`, `SetMMFactoryCoding`

Stand 25.12.2026. Alle Aussagen statisch aus den 130.026.001-Extrakten; keine Hardware, kein UDS-Frame, kein Laufzeittest. Rohdaten/Binaries bleiben im Projekt, hier nur Befunde und Pfade.

## 1. `debug_mode_manager-3.9.0` (EVFS 130_026_001)

- Pfad: `extract/evfs_root/1608752697/ev_fs/bin/debug_mode_manager-3.9.0`
- SHA-256: `85d94a165fa624a454a3de3e322c904ba3724e4cfca3a977825c4035ba609fc4`
- Symbole u.a.: `get_coding_flags`, `do_field_mode`, `do_debug_mode`, `check_debug_mode`, `check_and_write_debug_mode`, `set_sshd`, `set_rules_*`.
- `get_coding_flags` ruft `CCodeDataMgrReaderInterface::GetValue_HKPCOD` mit `(groupid=4, offset=0x0B, mask=0xFF)`. Danach: `r5 = (value == 1) ? 1 : 0`. Rueckgabe ist also strikt boolean; es gibt keinen Debug-Wert.
- `do_field_mode` ruft `get_coding_flags`; Wert 1 -> Hybrid-Feldprofil, sonst Feldprofil. Kein Pfad von `do_debug_mode` ueber `get_coding_flags` (Debug wird getrennt ueber Switch/`start` gewaehlt).
- Strings: `/var/opt/firewall/switch`, `debug`, `field`, `start`, `stop`, `automatic`, `status`; Service-Links `firewall-field.service`, `firewall-field-hyb.service`, `firewall-debug.service`, `sshd.service`.
- Firewall-Regeln (AFS 130_026): Field mode blockt TCP 22 und droppt 3490; Hybrid erlaubt 3490/3804/3806 auf `usbDLink0`; Debug erlaubt 22 auf `usbDLink0` und `eth0`.
- Debug ist also nicht ueber Coding-Gruppe 4/0x0B auswaehlbar; Coding kann nur Hybrid vs. Feld waehlen (DLT). Die Flagge ist in `coding/System_Adjustment` Byte 0x0B; in 130_010, 130_016 und 130_026 jeweils 0x01 (Hybrid), auch in `default/` und `MMFactory/`.

## 2. `SetMMFactoryCoding` (EVFS 130_026_001)

- Pfad: `extract/evfs_root/1608752697/ev_fs/bin/SetMMFactoryCoding`
- SHA-256: `bda87a3b4243bdb56fcf5d7afb82f1fd05434090314be0678294d362c8d5a3de`
- Mode 104750 (setuid root, gid 2002). Strings: "Trying to copy", "Coding factory values requested", "Coding default values requested", "User allowed to perform the copy request", "User not allowed...", "root", "udsdiag", "DJFC", "Diagnostic Job Factory Coding called with invalid argument number".
- Funktion: kopiert `/coding/MMFactory/` (true) oder `/coding/default/` (false) nach `/coding/`. Es kopiert alle Coding-Dateien, nicht nur eine Flagge. Setuid root; Aufruferpruefung anhand Benutzername (Strings root/udsdiag).
- `vmostcdcfb` enthaelt den String `Diag_SetNbm_steurnCodingMmFactory` sowie die Funktion 0x2AA80 (execv `/bin/SetMMFactoryCoding`). Laut Projektanalyse (`gate-freie-routen`) ist 0x2AA80 keinem SID-0x31-Handler zugeordnet; die RID-Tabelle (59 Eintraege) enthaelt keinen solchen Handler. Ein interner Function-Pointer-Eintrag (0xA17D0-Bereich, ID 0x4021 -> 0x2AA80) ist vorhanden, seine Erreichbarkeit ueber UDS ist nicht belegt.
- Coding-Dateivergleich 130_026 (aktiv vs. default vs. MMFactory):
  - `System_Adjustment`: alle identisch, md5 `6af2a44951f54e6e24f743afe449902c`, Byte 0x0B = 0x01.
  - `Audio_System`: default = aktiv, MMFactory unterschiedlich.
  - `ExBox`: default = aktiv, MMFactory unterschiedlich.
  - `HMI`: default = aktiv, MMFactory unterschiedlich.
  - `Telefon_Telematik_Online`: aktiv/default/MMFactory alle unterschiedlich.
  - `APIX_CID`: alle identisch.
- Damit wuerde der Job in diesem Referenz-Image die Hybrid-Flagge nicht aendern; er ist ein Factory-Test-Coding-Wechsler, kein Debug-/SSH-Schalter. Auf einer realen HU koennen die aktiven Dateien abweichen; das ist offen.

## 3. SGBD-Jobs

- `entrynav.prg` (EdiabasX): `_STEUERN_CODING_MM_FACTORY` Arg 0x00 "restore default values", 0x01 "set coding data for MM Factory Test"; `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` Arg 0x00 Off, 0x01 On.
- Keine Angabe zu Request-Bytes, Session/SecurityAccess oder Erreichbarkeit in der Doku. Der Jobname allein ist kein Beleg, dass er ueber ENET ohne Root nutzbar ist.
- Projektanalyse: F028-Start (`31 01 F0 28 01`) braucht Session 0x60 + Level 0x15; Status/Stop gate-frei. F020 ist Servicehistory, kein Debug.

## 4. Einordnung

- Coding-Gruppe 4/0x0B: **Hybrid-Flagge**, kein Debug-Flag. `get_coding_flags` kennt nur 1/0.
- `SetMMFactoryCoding`: **Coding-Wechsler** (Default/MMFactory), kein Debug/SSH; oeffentliche Erreichbarkeit unbekannt; Testkandidat, kein belegter Stock-Zugang.
- Debug/SSH: nur F028-Start mit 0x15; L5-Key und Root-Passwort fehlen oeffentlich. Community-Stand 25.12.2026: kein Shell.
