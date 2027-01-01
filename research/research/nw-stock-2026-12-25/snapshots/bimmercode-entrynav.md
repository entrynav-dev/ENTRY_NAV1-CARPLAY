# BimmerCode / E-Sys auf HU_ENTRYNAV - Auszuege

## Community-Guide (BimmerCode Expert Mode)

URL: https://gizliozellikacma.com/en/coding-auto-steering-heat-bmw-all-g-series-bimmercode-expert-mode-guide (16.11.2022; Abruf 25.12.2026)

> "For Esys: HU_MGU or HU_NBT2 or HU_EntryNav -> Right Click -> Read Coding Data --> Edit FDL"
>
> "For BimmerCode: HeadUnit-> Expert Mode"

Der Guide zeigt, dass BimmerCode-Expert-Mode und E-Sys-FDL auf HU_EntryNav verwendet werden koennen. Er nennt als Funktion `AKT_Auto_Lenkrad` (Lenkradheizung), nicht Hybrid/Debug/System_Adjustment.

## Bimmerpost-/Forum-Beispiele fuer HU_ENTRYNAV-FDL

- F30-Thread "Guide to Upgrade 6.5 to 8.8 Screen HU_ENTRYNAV", Seite 59: https://f30.bimmerpost.com/forums/showthread.php?t=1213730&page=59
  - Diskussion um `HU_ENTRYNAV > 3000 HMI > DISPLAY_SIZE_RESOLUTION`, `3001 EXBOX > DISPLAY_VARIANTE`, 3005/3006 usw.
  - Kein Hybrid-/Debug-/SSH-Parameter in den oeffentlichen Beispielen.
- BabyBMW-Thread (Suchindex): "Coded the following using bimmercode HU_ENTRYNAV> 3000 HMI > DISPLAY_SIZE_RESOLUTION = 8.8". Kein Hybrid/Debug.

## Bewertung

- Oeffentlich belegt: BimmerCode/E-Sys koennen HU_ENTRYNAV-CAFD-Funktionen (FDL) bearbeiten.
- Oeffentlich **nicht** belegt: eine Funktion/Option fuer Coding-Gruppe 4, `System_Adjustment`, Hybrid-Feldmodus, Debug oder BOLO.
- `System_Adjustment` ist eine separate NCD-/Coding-Gruppe; sie ist kein in oeffentlichen HU_ENTRYNAV-FDL-Listen benannter Parameter. Die Hybrid-Flagge (Byte 0x0B) ist in 130_010/130_016/130_026 = 0x01; `get_coding_flags` liefert nur 1 (Hybrid) oder 0 (Feld), nie Debug.
- Ein BimmerCode-/E-Sys-Test, der die Gruppe 4 direkt setzt, ist ohne CAFD-Namen nicht anleitbar; ein oeffentlicher Erfolgsbericht fehlt.
