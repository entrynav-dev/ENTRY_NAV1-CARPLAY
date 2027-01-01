# Runde 6 – FCC-External-Photos, Wayback-Grenzen, Konsolidierung

Stand **20.12.2026**. Fortsetzung von [`runde-5-ergebnisse.md`](runde-5-ergebnisse.md).

## 1. FCC-External-Photos RX2EN2 (Doc-ID 2678196) geborgen

- 6-seitiges PDF (852 KB, SHA-256 `ab7eaf14bc45d876991435f65ee2a6bd5f3e64c12db89b803110e0697de91c36`) via Wayback-Snapshot: `https://web.archive.org/web/20250110040502id_/https://fcc.report/FCC-ID/RX2EN2/2678196.pdf`. Lokal: [`references/fcc/photos/RX2EN2_External-Photos_2678196.pdf`](../references/fcc/photos/RX2EN2_External-Photos_2678196.pdf); Details im [Fotodoku-Nachtrag](../references/fcc/photos/README.md).
- **Sichtbar:** Rück-/Gehäuselabel „MAGNETI MARELLI“, „ENTRY NAV USA 5.1.1“, „MAGNETI MARELLI 129/14/EMC“, „EC 00056“, „Headunit MAGNET_1408“, Datum **18/11/2014**; geschlossenes Stahlgehäuse mit Lüfter, Kühlrippen, vielen farbcodierten FAKRA-Buchsen, großem schwarzen Mehrfachstecker; **kein USB-A-Port an der Rückseite** erkennbar (Kunden-USB via Fahrzeugkabel/Quadlock). Es handelt sich um ein **US-EntryNav-Muster von 2014**, nicht um die EU-2018-Unit des Projektfahrzeugs; keine Aussage zu Tegra/Apple-Chip/Debug.
- Kein Logic-Core unter Shield, keine Schematics; Block diagram/Schematics/Operational description sind bei der FCC „Metadata only“ (nicht öffentlich). CDX: außer Internal 2678197 + External 2678196 waren User-Manual/Label/BOM/Spec-PDF nicht archiviert (Test-Report 2678200 hätte einen Snapshot, wurde nicht benötigt). Damit ist diese Dokumentenquelle für Root/HAL weitgehend ausgeschöpft.

## 2. Konsolidierter Stand

- **Fahrzeug:** Kartenversion noch unbekannt; für 2018er F31 316d ist EntryNav 2/NBT EVO wahrscheinlicher als EntryNav 1.
- **Zugang:** kein belegter Root-/SSH-Weg. BOLO/V850 in EntryNav-1-Updates nicht auffindbar; UART-Reddit unabgefedert; Debug-Status-Job braucht die passende PRG-Version und Tool32.
- **Hardware/ABI:** UPD07041/44/52 (ECU EntryNav) 66 ELF, ARMv7-A Cortex-A9, EABI5, VFPv3-D16 Hard-Float, `/lib/ld-linux.so.3`; 1 GB DDRII, 512 MB SLC NAND + optional 16 GB MTFC16GEK (NAV) laut FCC-Spec; Apple-Auth-Chip in Basis-Tabelle; `libBMWiAP` nutzt `/dev/i2c-0` mit 7-Bit `0x10`; Upstream `cp_acp.c` passt zum selben Default.
- **Installationsweg:** kein EntryNav-1-Installer; EntryNav2/Entry-Nav2-Community-Weg nur mit Root-SSH. MMI-Box bleibt die einzige sofortige Lösung.
- **Bilder/Quellen:** FCC internal+external photos liegen lokal, EET-Artikel als Text; die chinesischen Artikelbilder bleiben nicht abrufbar.
