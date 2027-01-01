# SGBD `entrynav.prg` - relevante Jobs (Auszug)

Quelle: EdiabasX SGBD-Referenz, https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav (GitHub: https://github.com/emdzej/ediabasx-docs-sgbd, `docs/sgbd/entrynav.md`). Abruf 25.12.2026. Die Doku nennt Jobnamen, Argumente und Ergebnisse; **keine** Request-Bytes, keine SecurityAccess-Stufe, keine Erreichbarkeit.

## _STEUERN_CODING_MM_FACTORY

"Set and restore coding data for MM factory test"

| Argument | Typ | Kommentar |
|---|---|---|
| ARG_CODING | unsigned char | 0x00 restore default values; 0x01 set coding data for MM Factory Test |

Ergebnisse: JOB_STATUS, _REQUEST, _RESPONSE. Kein Hinweis auf Session/SecurityAccess.

## _STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION

"This Job activtes/deactivates the debug facilities"

| Argument | Typ | Kommentar |
|---|---|---|
| ARG_LINUX_DEBUG_FACILITIES_ACTIVATION | unsigned char | TAB_OnOff: 0x00 Off, 0x01 On |

## _STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION

"returns the activation/deactivation status of the debug facilities"; keine Argumente; Ergebnis-Byte + Text.

## Einordnung

- Beide Jobs existieren in der oeffentlichen SGBD-Referenz. Das ist **kein** Beleg fuer eine guenstige Erreichbarkeit ueber ENET oder fuer fehlenden SecurityAccess.
- Die Projektanalyse zeigt fuer den Debug-Start F028 die Bindung an Session 0x60 und Level 0x15; Status/Stop sind gate-frei.
- `_STEUERN_CODING_MM_FACTORY` ist ein Factory-Test-Coding-Job; kein Debug-/SSH-Job. In der Referenz 130_026 sind die `System_Adjustment`-Dateien in default/MMFactory/aktiv identisch; der Job aendert die Hybrid-Flagge dort nicht.
