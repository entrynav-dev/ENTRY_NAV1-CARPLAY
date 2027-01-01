# Runde 4 – SGBD-Doku archiviert, Apple-ACP-Portierbarkeit, Community-Update

Stand **20.12.2026**. Fortsetzung von [`runde-3-ergebnisse.md`](runde-3-ergebnisse.md).

## 1. EdiabasX-SGBD-Seite verifiziert und archiviert

Die öffentliche [EdiabasX-Referenz zu `entrynav.prg`](https://emdzej.github.io/ediabasx-docs-sgbd/sgbd/entrynav/) wurde als HTML gesichert: [`references/ediabasx/entrynav-sgbd-doc.html`](../references/ediabasx/entrynav-sgbd-doc.html) (948.664 Bytes, SHA-256 `27df3cefb4088861e37344f2f11af2d9b9f75303d68c2962ab18140559113919`), Kurzbeschreibung in [`references/ediabasx/README.md`](../references/ediabasx/README.md). Es ist eine **generierte Doku**, kein PRG, kein ausführbarer Code.

Bestätigt: Jobliste (105 Jobs, 335 Tabellen, „Entry HeadUnit mit und ohne NAV“, Diagnoseadresse 63, Revision 24.000, Package 1.57); `_STATUS_LINUX_DEBUG_FACILITIES_ACTIVATION` (ohne Argument, Status unsigned char + Text); `_STEUERN_LINUX_DEBUG_FACILITIES_ACTIVATION` mit `ARG_LINUX_DEBUG_FACILITIES_ACTIVATION`: `0x00` AUS, `0x01` EIN, `0xFF` undefiniert. **Keine UDS-SID/RID-/SecurityAccess-Angabe** und keine Request-Bytes im Dokument. Weitere dokumentierte Jobs (z. B. `_STEUERN_MASTER_RESET_START` für FADO/Tegra, `_STEUERN_ESOC_RESET`, `_STEUERN_TRACE_DLT`, `_STEUERN_GPIO_CONFIGURATION` für ESoC-Boot/GPIO-Modi, `_STEUERN_CODING_MM_FACTORY`) sind keine SSH-/Shell-Aktivierung. `_STEUERN_MASTER_RESET_START` startet Reset-Prozeduren auf FADO und Tegra (kein Codezugriff). Der konkrete Request des Debug-Status-Jobs bleibt offen; passende PRG-Version nötig.

**Nächster Schritt:** Auf einer Bench mit Tool32/EDIABAS und dem zum SW-Stand passenden `entrynav.prg` nur den argumentlosen Status-Job ausführen und `_REQUEST`/`_RESPONSE` dokumentieren. Keine geratenen Frames; EntryNav2-Routinen (`A0B0/A0FC/A0FD`) nicht übertragen (siehe Runde 3).

## 2. Apple-Authentifizierung: Upstream-`cp_acp.c` passt zum nun belegten EntryNav-1-Pfad

- **EntryNav 1:** [`docs/apple-auth-aus-elf.md`](apple-auth-aus-elf.md) belegt in `libBMWiAP` (UPD07041/44): `/dev/i2c-0` aus `DRM_DEVICE`, Adresse **0x10** hartcodiert; `I2C_SLAVE=0x703`/`I2C_RDWR=0x707` über Linux i2c-dev; HID-Teil `/dev/hidraw%d`.
- **Upstream `entry-carplay`/`cp_acp.c`:** Der bereits vorhandene, generische Apple-Auth-Code nutzt `I2C_SLAVE`, `I2C_RDWR`, Default **`/dev/i2c-0`, 7-Bit `0x10`**, liest Version + Zertifikat + erzeugt Signaturen. Header-Kommentar nennt Chipversionen `0x03` = ACP 2.0B (Protokoll 2.0, RSA-1024/SHA-1, typ. Zertifikat 908 B), `0x05` = 2.0C, `0x07` = 3.0; `--i2c-probe` liest nur. Quelle: `references/upstream-entry-carplay/src/cp_acp.c`.
- **Folgerung:** Die Apple-Authentifizierung ist für die Portierung **voraussichtlich kein neuer HAL-Block**: Der Kern kann denselben I²C-Transport und -Adresswert nutzen, den die EntryNav-1-Firmware selbst verwendet; zu prüfen sind Zugriffsrechte auf `/dev/i2c-0`, Chipversion/Protokoll, Timing und Koexistenz mit dem iAP1-Dienst. **Nur statisch belegt, nicht auf der EntryNav-1-Hardware getestet.**
- **Weiterer HAL-Punkt:** `cp_usb_linux.c` nutzt Linux usbfs (/dev/bus/usb); EntryNav 1 ist Linux (wahrscheinlich kernel 3.x, usbfs) mit 3 USB-Host-Controllern. Das ist plausibel nutzbar, aber ohne Dump/Gerätetests nicht gesichert. USB1 ist laut FCC-Spec der Kunden-Serviceport (Basis).

## 3. Community-/GitHub-Stand (Abruf 20.12.2026, ~03:45–03:55 UTC)

- `SimonRenggli1/entrynav1-carplay`: unverändert `65d494a…`, 0 Sterne, 0 Forks, Issue #1 offen/0 Kommentare.
- `Tsherkin/bmw-entrynav-android-auto`: unverändert `64bf0cf…`, 9 Sterne, 1 Fork; PR #1 (CI only) offen.
- `deathwalker80/entry-plus`: letzter Push **18.12.2026 17:47 UTC**, 9 Sterne, 0 Forks, 0 Issues; keine EntryNav1-Unterstützung.
- `deathwalker80/entry-carplay`: letzter Push **18.12.2026 20:19 UTC**, 8 Sterne, 1 Fork; Issues #1/#2 (PRs zu Sound/Reverse Cam) geschlossen, **#3 offen („No directions in HUD“, 19.12.2026)** – EntryNav2-Thema, kein EntryNav1-Fortschritt.
- Keine neue EntryNav-1-Root-/Installer-Meldung.

## 4. Unverändert offen

Zielauto-Generation (ROUTE/WAY/EVO), reproduzierbarer Root-/SSH-Weg, vollständiger Dump + Restore, nicht-kryptographische Hardwarefakten am realen Board (Chipversion, USB/Rollen, HMI/Fokus), Installer. Der nächste externe Schritt bleibt die Frage an `pRoxxxDD`/`u/alfiestutoring`/`u/its-tonyy` sowie der Generationstest am Auto.
