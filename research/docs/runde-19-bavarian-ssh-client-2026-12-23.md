# Runde 19 - ssh.bavarian-aa.uk / bavarian-ssh-client (23.12.2026)

Vom Kontakt geschickte URL: **https://ssh.bavarian-aa.uk**.

## Was die Seite sagt

- Titel: `bavarian-ssh-client`. Freie Software, "as is". "It only opens SSH until reboot, nothing is persisted." "This is free software! Selling it, or bundling it with anything sold, is not permitted. If you paid for it, you were scammed."
- Bedienung: "Connect car via ENET cable, you might need to disconnect from wifi/other networks if it can't find the car." Buttons: **Enable SSH**, **Install** (nbtapp-Agent), **Pair** (Telefon), Felder Car IP / SSH IP (leer = automatisch suchen).
- Version/Changelog 0.2.3: Android app, Install/Pair-Fixes, Agent-Start wenn nicht laufend. 0.2.0: Install/Agent/Pair. 0.1.0: initial.
- Kontakt: [email-redacted]. NBTApps: https://www.nbtapps.com/download/ (Android-App/Agent; "installiert und aktualisiert Apps auf der Head Unit", offenbar NBT(Apps)).
- Downloads + SHA-256 (laut Website):
  - Windows: 737c5f0dbcf48831fd4230d90b894ee3df8a7d69e8a62553393a92e8a7880369
  - Android: b621bc40bce572adb7354973964cdc6596bed48f949d274650780dcfd7bf2c47
  - macOS: bbf622cd8a216f461c0a92d7bf9fb2edbe178dba9ae404c95cc8763de5e881f1
  - Linux: e2ab32a76f4d217d395b8468adff6c08f5673da752ecbf7b2f38f7a469e9c311

## Was wir geladen/geprueft haben

- macOS-Zip: `references/bavarian-ssh-client-2026-12-23/bavarian-ssh-client-macos.zip` (2.966.715 Bytes), SHA-256 **stimmte** mit Website.
- Enthaelt `bavarian-ssh-client.app` (Mach-O arm64, ad-hoc signiert, Identifier `uk.bavarian-aa.ssh-client`).
- **Nicht ausgefuehrt.**
- Strings: `/nbtctl info`, `/nbtctl pair`, `hu-omap`, "NBTApps Agent", "hu-omap, then press Install again" -> deutet stark auf **NBT/OMAP (NBT Evo / iDrive 5/6)**, nicht auf EntryNav 1. Keine Modellliste auf der Seite. "hu-omap" ist die NBT-Evo-Plattformbezeichnung; hinzu kommt `nbtctl`, `nbtapp`.
- **Unklar, ob EntryNav 1 (HU_ENTRYNAV) unterstuetzt ist.** Vor Nutzung klaeren (Kontakt/Entwickler fragen) oder nur mit Bereitschaft testen.
- Snapshots: `references/bavarian-ssh-client-2026-12-23/page.html` (SHA-256 1470da8b...e179), `nbtapps-download.html` (16d5c911...b96c).

## Einschaetzung

- Falls es EntryNav1 koennte: koennte es den SSH-Port per ENET oeffnen (bis Reboot) und NBTApps installieren - aber wahrscheinlich NBT-Evo-only. Nicht auf unserer HU getestet.
- Der Kontakt hat es geschickt - vielleicht nutzt er es auf seiner 130.008-Unit (unwahrscheinlich, wenn hu-omap-only) oder als generisches Tool. Nachfragen.
