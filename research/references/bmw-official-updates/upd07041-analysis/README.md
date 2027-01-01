# Analyse BMW UPD07041 / UPD07044 / UPD07052 (EntryNav 1, HU_ENTRYNAV)

Stand: **2026-12-20**, Download ~**02:28 UTC**, Analyse/Report **02:28–02:32 UTC**. Nur statische Analyse; nichts aus den Paketen wurde ausgeführt, auf Hardware geschrieben oder geflasht. Die `.bin`-Dateien wurden unverändert gespeichert; Archivinhalte nur im RAM entpackt, ausgewählte Textdateien unten extrahiert.

## 1. Quellen, Download, Hashes

Direkter Abruf von `static.bmw.com` funktionierte aus der Shell am 20.12.2026 (IPv4, HTTP/1.1):
`curl -4 --http1.1 -fsSL --retry 3 --retry-delay 2 -m 240 -o <ZIEL> <URL>`

| Paket | URL | Bytes | SHA-256 | HTTP Last-Modified |
|---|---|---:|---|---|
| UPD07041 | https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/UPD07041.bin | 2.775.040 | `6669a51c8b75cb50d42256cf23735f11f8bafbd115a991d7116cf19b95a2a693` | 2023-06-04 08:36:16 GMT |
| UPD07044 | https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/UPD07044.bin | 11.100.160 | `15e2d46690b498992d7d0b2cbdec63a5ef6744345459f2dc0a44254e2175468a` | 2023-06-04 08:36:18 GMT |
| UPD07052 | https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/UPD07052.bin | 9.164.800 | `a1469047115a455a18d19bbfc04a7ac538f24f24f173efb83afb770b157c915f` | 2023-06-04 08:36:20 GMT |

HTTP 200, `Content-Type: application/octet-stream`; ETag/Header siehe `download-metadata.txt`, Prüfsummen siehe `SHA256SUMS.txt`.

## 2. Paketaufbau und Ziel-ECU

Alle drei sind GNU-tar-Container mit einer XML-Manifestdatei (`SWIP_*.xml`) und mehreren SWUP-Dateien (`.bin`), die ihrerseits tar-Container mit `beschreibungstabelle.sgbm` und `.tar.gz`-Payloads sind. **In allen drei XMLs steht `targetECU=99`, und jeder SWUP trägt `<ECU address="99" name="EntryNav"/>`.**

| Paket | XML-Beschreibung / Datum | SWUP-ID, Version → Payload |
|---|---|---|
| UPD07041 | `Software Update 10/2018`, 2018-10-11, `CreatedBy="MM"` | `00001E44` 110.005.011 → `multimedia_0315_payload.tar.gz`; `00001E45` 110.005.030 → `connectivity_0315_payload.tar.gz`; `0000244D` 110.005.011 → `ceconn_0315_payload.tar.gz`; `00002450` 130.017.032 → `hmi-license_0315_payload.tar.gz`; `00002452` 110.005.010 → `boot_conf-kisu.tar.gz` + `post_inst.scr` |
| UPD07044 | `Software Update 12/2018`, 2018-12-12 | `00001E44` 130.008.020 → `multimedia_1115_payload.tar.gz`; `00001E44` 130.009.020 → `multimedia_0316_0716_payload.tar.gz`; `00001E45` 130.025.041 → `connectivity_0715_1118_payload.tar.gz`; `0000244D` 130.008.020 → `ceconn_1115_payload.tar.gz`; `00002450` 130.025.041 → `hmi-license_0715_1118_payload.tar.gz` |
| UPD07052 | `Software Update 03/2019`, 2019-03-18 | `00001E45` 130.027.051 → `connectivity_0319_payload.tar.gz`; `00002450` 130.027.051 → `hmi-license_0319_payload.tar.gz` |

Original-XMLs: `manifests/UPD0704x__SWIP_*.xml`; vollständige Member-Listen mit Rechten/Größen/Symlinks: `manifests/UPD0704x_files.txt`.

**Einordnung:** Funktionell Multimedia-/Telefon-Updates, technisch aber **SWIP/SWUP-Anwendungsupdates auf der Headunit ECU `EntryNav`** (nicht bloß Zubehör-Firmware). Kein Paket enthält Kern-, Bootloader-, libc- oder Rootfs-Dateien (Dateinamen-Scan auf `vmlinux`, `zImage`, `uImage`, `u-boot`, `libc.so`, `libc-2.`, `ld-linux`, `ld-musl`, `.ko`, `.dtb`, `.img`, `fstab`, `bootloader`, `initramfs`, `system.img`, `rootfs`, `swupdate`: **keine Treffer** in Payload-Membern). Vorhanden sind Anwendungen/Bibliotheken unter `/opt/media`, `/opt/conn`, `/opt/ceconn`, `/opt/hmi`, FIS-Integritätsdatenbanken, systemd-Units und `post_inst.scr` mit Pfaden unter `/aufs/kisu/install_area/`.

## 3. Inhalte im Detail

### UPD07041
- **media:** `vmostAuxInUSB`, `vmostMMP`, Tracker-0.9.19-Bibliotheken (`libtracker-{sparql,client,miner,extract}`), TagLib 1.14 (`libtag.so.1.14.0`, `libtag_c`), `libextract-mp3.so`.
- **conn:** `conn/WiCoME/subsystem/libphoneservice.so`, `libdsiservice.so`, `libdmlservice.so`; Label `WL_EntryNav_Conn_17505A`.
- **ceconn:** `ceconn`, Plugins `libApple_plugin.so.0.0.1` (206.732 B, SHA-256 `1a0f0000711c404b71f5faf8df860b9579b59fcb41d473ca8d2404ff69f04f6e`), `libBMWiAP.so.0.0.1` (601.196 B, `a7169bd55c5aaf492419b4841719442eda57c41752f633802747b5e70475913e`), `libAndroid_plugin`, `libMtp_plugin`, `libMassStorage_plugin`, `libDummy_plugin`; Add-ons `libcodingdataproxy`, `libglueaddoninterface`.
- **hmi-license:** nur `hmi/data/ro/license.txt` (814.237 B).
- **boot_conf-kisu:** `bin/earlystarter`, `lib/systemd/system/load-cddriver.service`, `lib/systemd/system/bootwart-vmost-signal.service`, `lib/systemd/scripts/wait_start_bootwart.sh`, `fisdb/15034A.xml`; `post_inst.scr`.

### UPD07044 (deutlich erweitert)
- **media:** zwei Payload-Varianten (`multimedia_1115`, `multimedia_0316_0716`), u. a. `vmostAuxInUSB`, `vmostMMP`, neu `bullet`, `bullet-test`, `bullet-diagnosis` sowie `libbullet-{common,core,accessor}.so.{H_0.9.9,I_1.0.1}`, `libauxin-generic*`.
- **conn:** sehr großes `conn/Connectivity/Connectivity` (18.421.220 B), `conn/Connectivity/ConnStarter` (1.139.116 B), XML-Dateien (u. a. `bin_cert.xml`, `das_*.xml`, `dpas_*.xml`); NEEDED u. a. `libsys_qnxcomm.so`, `libQtCore.so.4`, `libEGL.so`, `libGLESv2.so`, `libimp_sys_most_base_entrynav.so.11`, `libasound.so.2`.
- **ceconn:** wieder `libApple_plugin.so.0.0.1` (206.748 B, SHA-256 `40bc8a17773fa7bcf12c10dfee0f0bb1704895925a1f0cb2197fd837f38a4ecb`, verändert gegenüber 07041) und `libBMWiAP.so.0.0.1` (601.196 B, SHA-256 `f01a2b1de28576b9705cf8901e6f8f890dfdc553144798083832745903d62d5d`), übrige Plugins wie 07041 (Mtp 123.892 B).
- **hmi-license:** `hmi-license_0715_1118_payload.tar.gz`.
- `custom.conf` und `platform.conf` sind zwischen 07041 und 07044 byte-identisch (`diff` leer für beide); vollständige Textdateien in `conf/`.

### UPD07052
- Nur **connectivity_0319** (u. a. `conn/Connectivity/Connectivity`, `ConnStarter`, XMLs) und **hmi-license_0319**. **Kein `libApple_plugin`, kein `libBMWiAP`, kein ceconn-Payload in UPD07052.** Die 7 ELF-Objekte stecken ausschließlich im Connectivity-Payload.
- Damit ist geklärt: **alle drei** Pakete adressieren `EntryNav`; UPD07052 ist ein reines Connectivity-/Lizenz-Update, kein Apple-Plugin-Update.

## 4. ELF-/ABI-Befund (alle 66 ELF-Objekte der drei Pakete)

Vollständige Tabelle: `upd-elf-analysis.csv`; Zusammenfassung: `upd-elf-summary.txt`.

- **66 ELF32**, Little-Endian, `EM_ARM`, **EABI5**, `e_flags=0x05000002` (EF_ARM_EABI_VER5 + EF_ARM_HASENTRY, keine Float-Bits im ELF-Header). 47 `ET_DYN`, 19 `ET_EXEC`.
- **`.ARM.attributes` aller 66:** `Tag_CPU_name` = `Cortex-A9` (DYN) bzw. `7-A` (EXEC); `Tag_CPU_arch=10` → **ARMv7-A**; `Tag_FP_arch=4` → **VFPv3-D16**; **`Tag_ABI_VFP_args=1` → Hard-Float (VFP-Register)**; `Tag_ABI_HardFP_use=3`. **Tag 12 (Advanced SIMD/NEON) fehlt in allen 66** → keine NEON-Anforderung belegt.
- Alle 19 Executables: `PT_INTERP` = **`/lib/ld-linux.so.3`**.
- **Korrektur zur ersten mündlichen Meldung:** VFPv3-D16 (nicht VFPv3) und **kein NEON/Advanced-SIMD-Tag**; die frühere Annahme „NEON=4“ war eine Fehlzuordnung von Tag 18 (`Tag_ABI_PCS_wchar_t=4`).
- Compiler-Comment (wo vorhanden): `GCC: (crosstool-NG 1.16.0) 4.5.3 20110406 (prerelease)`.
- **Referenzierte GLIBC-Symbolversionen:** UPD07041 alle 22 ELF nur `GLIBC_2.4`. UPD07044: 36 ELF nur `GLIBC_2.4`, `conn/Connectivity/Connectivity` zusätzlich `GLIBC_2.7` (also `{4,7}`). UPD07052: 6 ELF nur `GLIBC_2.4`, Connectivity `{4,7}`. Keine höhere GLIBC-Version als 2.7 in den Paketen referenziert (Symbolbedarf, keine Aussage über die installierte libc-Version).
- **GLIBCXX:** Referenzen bis `GLIBCXX_3.4.14` in UPD07041/44 (nicht in jedem ELF); UPD07052: keine GLIBCXX-Strings. Keine DT_RPATH/DT_RUNPATH-Werte extrahiert.
- Typische NEEDED: `libc.so.6`, `libm.so.6`, `libstdc++.so.6`, `libgcc_s.so.1`, `libpthread.so.0`, `librt.so.1`, `libz.so.1`, `libusb-0.1.so.4`, Boost 1.43 (`libboost_system.so.1.43.0`, `libboost_signals.so.1.43.0`), `libvmost*.so.1`, `libglib-2.0.so.0`, `libdlt.so.2`, `libdbus-1.so.3`, `libicu*.so.46`, `libsystemd-daemon.so.0`, `libtag.so.1`.
- `libApple_plugin` NEEDED: `libBMWiAP.so.0`, `libusb-0.1.so.4`, `libboost_system.so.1.43.0`, `libstdc++.so.6`, `libm.so.6`, `libc.so.6`, `libgcc_s.so.1`.
- `libBMWiAP` NEEDED: `libvmostcpp.so.1`, `libvmost.so.1`, `libvmostclient.so.1`, `libglib-2.0.so.0`, `libdlt.so.2`, `librt.so.1`, `libpthread.so.0`, `libz.so.1`, `libboost_system.so.1.43.0`, `libstdc++.so.6`, `libm.so.6`, `libc.so.6`, `libgcc_s.so.1`.

## 5. Apple-Bibliotheken und CarPlay-Abgrenzung

- `libApple_plugin` exportiert `CEConnPlugins::C_ApplePlugin`, Lingo-Klassen `CAsyncGeneneralLingo`, `CAsyncExtendedInterfaceLingo`, `CAsynciPodOutLingo`, `CAsyncDigitalAudioLingo`, `CAsyncSimpleRemoteLingo`, `CAsyncDisplayRemoteLingo`, `CAsyncStorageLingo`, A4A-/TUI-Funktionen (`TUISetButtonState`, `TUISetRotaryState`, `TUISetScreenInfo`, `TUIGetCertificate`), iPod-/Playlist-/Artwork-/Audio-Funktionen.
- `libBMWiAP` enthält Klassen `CiAP*`, Strings `libiap_lingo_*`, `/dev/hidraw%d`; Gerätemodell-Tabellen für iPhone/iPod/iPad. Das ist **iPod Accessory Protocol (iAP, iAP1-Lingo)** für Musik, Metadaten, Artwork und Remote-UI.
- **Keine** `CarPlay`/`carplay`, `AirPlay`, `FairPlay`, `Widevine`, `H.264`, `libavcodec`-Strings in irgendeinem dekomprimierten Payload aller drei Pakete; **keine** eigenständigen `iAP2`, `iAP1`, `MFi`, `MFA`-Strings (Standalone-Regex). Rohe `MFi`-Substring-Treffer in `Connectivity` sind Teile von `DEMFileHandlerThread`/`DEMFile...` und kein MFi-Hinweis. `Apple`-Rohtreffer umfassen Config-Schlüssel, Plugin-Namen und Gerätemodell-Tabellen.
- `custom.conf` (07041/07044 identisch) u. a.: `APPLE=YES`, `APPLE_PATH=/opt/ceconn/lib/ceconn/plugins/libApple_plugin.so`, `KDZ_PORT_PATH=/devices/platform/tegra-ehci.0/usb1`, `SIA_PORT_PATH=/devices/platform/tegra-ehci.2/usb2`, `CECONN_SERVICE_NAME=com.magnetimarelli.EntryNav.CEConn`, `PSM_SERVICE=com.windriver.PSM`, `DRM_DEVICE=/dev/i2c-0`, `AUDIO_OUT=/dev/snd/pcmC0D1p`, `COMMAND_CHANNEL=hidraw`, `DTC_APPLE_DRM_CODE=0xB7F8DA`. **Kein CarPlay-/Empfänger-Stack; iAP2-Unterstützung aus diesen Strings nicht belegt.** `/dev/i2c-0` oder `hidraw` sind kein Nachweis eines Apple-Authentifizierungs-Chips.
- `vmostAuxInUSB` (07041/07044) benötigt `libauxin-apple.so.1.6`; das ist eine Aux-In-/Apple-Erkennungsbibliothek, kein CarPlay-Beleg.

## 6. Weitere Beobachtungen

- Paket ist signiert (XML-Signaturen: SWIP `rsa-sha256`, FIS-DBs `rsa-sha1`); das belegt Paketintegrität, **nicht** Secure-Boot-/Root-Fähigkeit.
- FIS-DBs enthalten Zielpfade, Modus/Owner und Hashes (z. B. `/opt/ceconn/lib/ceconn/plugins/libApple_plugin.so.0.0.1`); siehe `conf/UPD0704x__fisdb_*.xml`.
- `tegra-ehci.0/.2` in `custom.conf` belegt Tegra-USB-Controllernamen in der Software, **nicht** Tegra-Generation, eMMC/NAND oder Partitionierung.

## 7. Methode / Reproduktion

1. Download wie oben (2026-12-20 ~02:28 UTC); Hashes mit `shasum -a 256`.
2. `python3 analyze_updates.py . .` (Python-3-Standardbibliothek; liest die drei `.bin`, öffnet tar/tar.gz nur im Speicher, schreibt `manifests/`, `conf/`, `upd-*.txt|csv`). Das Skript lädt nichts nach und führt keine Paketinhalte aus.
3. ELF: eigener Parser für ELF32-Header, Section-Header, `.dynamic` (`DT_NEEDED`, `DT_SONAME`, `DT_RPATH`, `DT_RUNPATH`), `.comment`, `.ARM.attributes` (Tag_File, ULEB128/String-Tags), Symbolversions-Strings (`GLIBC_2.x`, `GLIBCXX_3.4.x`, `CXXABI_1.3.x`).
4. Stringsuche: Byte-Teilstrings bzw. Regex auf dekomprimierten Membern; `MFi`/`MFA`/`iAP1`/`iAP2`/`CarPlay` strict mit Nicht-Alphanumerik-Grenzen.

## 8. Konfidenz und offene Punkte

- **Hoch:** Download/Hashes, tar-/XML-Struktur, Ziel-ECU `EntryNav` in allen drei Paketen, SWUP-/Payload-Zuordnung, ABI-Attribute aller 66 ELF, referenzierte GLIBC-Symbolversionen, Abwesenheit von OS-Markern in Dateinamen, fehlende CarPlay-Strings, Inhalt von `libApple_plugin`/`libBMWiAP` auf Symbolebene.
- **Mittel:** funktionale Rollen aus Namen/Symbolen (media/conn/ceconn); MV/TV/HV-Label-Zuordnung; Verhalten der Bibliotheken ist nicht dynamisch geprüft.
- **Offen:** tatsächlich im Fahrzeug installierter Stand; vollständige Rootfs-/Kernel-/Partitionsstruktur; Boot-/Exploit-/SSH-/Root-Weg; Apple-Authentifizierungs-Chip; Hardware-Verifikation. **Aus diesen Paketen folgt kein Installations-, Root- oder CarPlay-Verfahren für EntryNav 1.**
- **Nicht geprüft:** dynamische Ausführung, Entpacken/Interpretieren der `beschreibungstabelle.sgbm`-Binärformate, Hardware-/FCC-/Dump-Quellen in dieser Runde.

## 9. Dateien in diesem Ordner

- `UPD07041.bin`, `UPD07044.bin`, `UPD07052.bin` (Originale), `SHA256SUMS.txt`, `download-metadata.txt`
- `manifests/` (3 XMLs + 3 Member-Listen), `conf/` (extrahierte XML-/Conf-/Service-/Script-Textdateien), `analyze_updates.py`
- `upd-package-summary.txt`, `upd-elf-summary.txt`, `upd-elf-analysis.csv`, `upd-string-hits.txt`
