# HU-Schwachstellen: Internet-Recherche (25.12.2026)

Anlass: Der Kontakt behauptete, es gebe oeffentliche PoCs/Exploits fuer die
EntryNav-1-Headunit und lieferte CVE-Listen. Dieses Dokument prueft die
Internet-Lage zu den lokal markierten Bibliotheken, GStreamer-Parametern und
EntryNav-1-PoCs. Es ist reine Quellensichtung (Abrufe 25.12.2026); keine
Hardware, kein Fahrzeug, keine Laufzeittests. Lokaler Stand und lokale Belege
stammen aus `cve-medien-bibliotheken-2026-12-24.md`,
`flic-exploit-2026-12-25.md`, `poc-frag-mp4-2026-12-23.md` und
`flic-dos-pruefung-2026-12-24.md`. "Lokal" heisst: Referenz-Extrakt
AFS/EVFS 130_026_001, GStreamer 0.10.31, TagLib 1.9.1, expat 2.0.1,
libxml2 2.7.7, libpng 1.2.50, BusyBox 1.18.4.

## 1. Ergebnis

- **Ein oeffentlicher fertiger RCE fuer die EntryNav-1-HU wurde nicht
  gefunden.** Es gibt keinen EntryNav-1-spezifischen Exploit/PoC in den
  gesuchten Quellen; die vorhandenen EntryNav-1-Repos sind Hardware- und
  Methodenrecherche, ausdruecklich ohne lauffaehigen Exploit.
- **Belegt ist FLIC (CVE-2016-9634/9635/9636):** Der Code in 0.10.31 hat
  dieselbe Luecke wie der in SA-2016-0002 beschriebene Decoder; die Kette
  ist lokal unter qemu bis zur Codeausfuehrung reproduziert. Der einzige
  oeffentliche Exploit (Blog-Beitrag) zielt auf GStreamer 1.8.3/Fedora 24, nicht
  auf 0.10.31.
- **Nur Code-Muster, ohne Laufzeitbeleg, sind:** qtdemux 0.10.31
  (CVE-2024-47537-Muster), Matroska-LZO/FLAC/Xiph-Muster (2026er Advisories),
  TagLib 1.9.1 (CVE-2018-11439), expat/libxml2/libpng in 0.10.x/System-Sysroot.
- **Widerlegt ist die Annahme "setuid-BusyBox = trivial `busybox sh` root".**
  ash/sh/hush droppen auf ruid/rgid; nur wenige Applets sind
  `_BB_SUID_REQUIRE` und verlangen Root-Rechte. Details unten.
- **Nicht belegt ist die Community-Behauptung, KeenLab habe eine Root-Shell
  auf EntryNav beschrieben.** Im oeffentlichen Black-Hat-Paper erscheint
  `HU_ENTRYNAV` nur in der Tabelle der getesteten Fahrzeuge; alle Angriffsketten
  und CVEs (u. a. CVE-2018-9322) gelten dem HU_NBT-System.

## 2. Bewertungstabelle

Legende lokal: "ja" = Version/Code-Muster im Extrakt vorhanden; "nein" =
nicht anwendbar; "unklar" = nicht belegt. PoC-Spalte: "ja (qemu)" nur wo
lokal ausgefuehrt, sonst "nein/statisch". CVSS-Werte aus NVD, sofern dort
vorhanden.

| CVE / Advisory | Komponente, Version | Fehlertyp (CVSS) | lokal | Code-Execution belegt | Quelle |
|---|---|---|---|---|---|
| CVE-2016-9634 | GStreamer 0.10.31 `libgstflxdec.so`, `flx_decode_delta_fli` | Heap-OOB-Write (9.8) | ja; SA-2016-0002 nennt 0.10.31 nicht, Code-Muster identisch | **ja (qemu)**: GOT-Write, `memcpy@got` -> `system`; `flic-exploit-2026-12-25.md` | [SA-2016-0002](https://gstreamer.freedesktop.org/security/sa-2016-0002.html), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-9634) |
| CVE-2016-9635 | wie oben, Skip-Zaehler | Heap-OOB-Write (9.8) | ja (gleiche Funktion, statisch) | nein (kein separater Lauf) | [SA-2016-0002](https://gstreamer.freedesktop.org/security/sa-2016-0002.html), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-9635) |
| CVE-2016-9636 | wie oben, Write-Zaehler | Heap-OOB-Write (9.8) | ja (gleiche Funktion, statisch) | nein (kein separater Lauf) | [SA-2016-0002](https://gstreamer.freedesktop.org/security/sa-2016-0002.html), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-9636) |
| CVE-2016-9807 | wie oben, Chunk-Parser | OOB-Read/Crash (5.5) | ja (Code) | nein | [SA-2016-0002](https://gstreamer.freedesktop.org/security/sa-2016-0002.html), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-9807) |
| CVE-2024-47537 | GStreamer qtdemux 0.10.31 `libgstisomp4.so` | Integer-Overflow, Heap-OOB-Write (9.8) | Code-Muster: `n_samples + samples_count` in `guint32` ohne Overflow-Check; Advisory nennt < 1.24.10, 0.10.31 nicht | nein; nur statischer PoC (`poc-frag-mp4-2026-12-23.md`) | [SA-2024-0005](https://gstreamer.freedesktop.org/security/sa-2024-0005.html), [GHSL-2024-094](https://securitylab.github.com/advisories/GHSL-2024-094_Gstreamer/), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2024-47537) |
| CVE-2022-1922 | GStreamer Matroska 0.10.31, `gst_matroska_decompress_data` | Heap-Overwrite (7.8) | ja; SA-2022-0002 nennt 0.10.x ausdruecklich | nein, nicht getestet | [SA-2022-0002](https://gstreamer.freedesktop.org/security/sa-2022-0002.html), [Patch](https://gitlab.freedesktop.org/gstreamer/gstreamer/-/commit/ad6012159acf18c6b5c0f4edf037e8c9a2dbc966.patch) |
| CVE-2022-1923, -1924, -1925 | wie oben (zlib/bz2/lzo/Headerstrip) | Heap-Overwrite, je 7.8 | ja; SA nennt 0.10.x | nein | [SA-2022-0002](https://gstreamer.freedesktop.org/security/sa-2022-0002.html) |
| CVE-2021-3497 | GStreamer Matroska 0.10.31 | Use-after-free | ja; SA-2021-0002 nennt `0.10.x > 0.10.8` | nein | [SA-2021-0002](https://gstreamer.freedesktop.org/security/sa-2021-0002.html) |
| CVE-2021-3498 | GStreamer Matroska 0.10.31 | Heap-Korruption | unklar; SA-2021-0003 nennt nur 1.x <= 1.18.3 | nein | [SA-2021-0003](https://gstreamer.freedesktop.org/security/sa-2021-0003.html) |
| CVE-2022-1921 | GStreamer AVI-Demuxer 0.10.31 | Heap-Overflow | ja; SA-2022-0001 nennt 0.10.x | nein | [SA-2022-0001](https://gstreamer.freedesktop.org/security/sa-2022-0001.html) |
| CVE-2022-2122 | GStreamer qtdemux 0.10.31, `qtdemux_inflate` | Heap-Overwrite | ja; SA-2022-0003 nennt 0.10.x | nein | [SA-2022-0003](https://gstreamer.freedesktop.org/security/sa-2022-0003.html) |
| CVE-2022-1920 | GStreamer Matroska 0.10.31, `add_wvpk_header` | Heap-Overwrite | ja; SA-2022-0004 nennt 0.10.x | nein | [SA-2022-0004](https://gstreamer.freedesktop.org/security/sa-2022-0004.html) |
| CVE-2026-39043 | GStreamer Matroska bz2 | Heap-Overflow | unklar; SA-2026-0022 nennt < 1.28.2; alter bz2-Loop mit `avail_out += 4000` | nein | [SA-2026-0022](https://gstreamer.freedesktop.org/security/sa-2026-0022.html) |
| SA-2026-0065 (keine CVE) | GStreamer Matroska, vendored LZO1X `lzo.c` | Integer-Overflow, Heap-Overflow | Code-Muster: `get_len` akkumuliert `int cnt` ohne Grenze (ca. 8,4 Mio. Nullbytes); Advisory nennt < 1.28.5 | nein | [SA-2026-0065](https://gstreamer.freedesktop.org/security/sa-2026-0065.html) |
| CVE-2026-17072 | GStreamer Matroska FLAC-CodecPrivate | OOB-Read | Code-Muster: `while (off < size)` liest `pdata[off+1..3]` ohne `off+4`-Pruefung; Advisory nennt < 1.28.6 | nein | [SA-2026-0073](https://gstreamer.freedesktop.org/security/sa-2026-0073.html) |
| SA-2026-0089 (keine CVE) | GStreamer Matroska Xiph-CodecPrivate | Integer-Overflow, OOB-Read | Code-Muster: Laengenakkumulation in `guint`/`int`; Advisory nennt < 1.28.8 | nein | [SA-2026-0089](https://gstreamer.freedesktop.org/security/sa-2026-0089.html) |
| CVE-2026-5056 | GStreamer qtdemux `cmpd/cpat/uncC` | Integer-Overflow, OOB-Zugriff | **nein**: Atome in 0.10.31 nicht vorhanden; SA-2026-0016 nennt < 1.28.2 | nein | [SA-2026-0016](https://gstreamer.freedesktop.org/security/sa-2026-0016.html) |
| CVE-2018-11439 | TagLib 1.9.1 `libtag.so.1.14.0`, `Ogg::FLAC::File::scan` | Heap-OOB-Read/Info-Leak (6.5) | ja Code-Muster: fehlende Mindestlaengenpruefung wie in 1.11.1; Fix 2c4ae87 fehlt | nein; Read/DoS, kein RCE-PoC | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2018-11439), [GHSA](https://github.com/advisories/GHSA-vc2q-4cj5-hv85), [Fix](https://github.com/taglib/taglib/commit/2c4ae870ec086f2ddd21a47861a3709c36faac45) |
| CVE-2015-1283 | expat 2.0.1 `libexpat.so.1.5.2` | Integer-Overflow in `XML_GetBuffer` | ja (Fix 2.1.1) | nein | [expat Changes](https://raw.githubusercontent.com/libexpat/libexpat/R_2_2_0/expat/Changes), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2015-1283) |
| CVE-2016-0718 | expat 2.0.1 | Buffer-Overflow (9.8) | ja (Fix 2.2.0) | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-0718) |
| CVE-2016-4472 | expat 2.0.1 | Overflow (8.1) | ja (Fix 2.2.0) | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-4472) |
| CVE-2016-5300 | expat 2.0.1 | schwache Hash-Initialisierung, CPU-DoS (7.5) | ja (Fix 2.2.0) | nur DoS | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-5300) |
| CVE-2016-9063 | expat 2.0.1 | Integer-Overflow beim Parsen | ja (Fix 2.2.1) | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-9063) |
| CVE-2019-15903 | expat 2.0.1 | Heap-OOB-Read (7.5) | ja (Fix 2.2.8) | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2019-15903) |
| CVE-2022-40674 | expat 2.0.1 | Use-after-free in `doContent` | ja (Fix 2.4.9) | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2022-40674) |
| CVE-2011-3919, -2012-5134, -2015-8317, -2016-1834, -1838, -1839 | libxml2 2.7.7 `libxml2.so.2.7.7` | Buffer-Overflows, OOB-Reads, Underflow (5.0-7.8) | ja; Version vor allen genannten Fixes | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-1834), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2012-5134) |
| CVE-2015-8126, -2015-8540, -2016-10087 | libpng 1.2.50 (`libpng12.so.0.50.0`, `libpng.so.3.50.0`) | Buffer-Overflow, Integer-Underflow, NULL-Deref (7.5-8.8) | ja; Version vor den Fixes 1.2.54/56/57 | nein; crafted PNG/APIC ungetestet | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2015-8126), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2015-8540) |
| CVE-2011-2716, -2016-2147, -2016-2148 | BusyBox 1.18.4 `udhcpc` | Command Injection / Heap-Overflows (6.8/7.5/9.8) | **nein**: Applet `udhcpc` fehlt im lokalen Build (`--list` geprueft) | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-2148), [NVD](https://nvd.nist.gov/vuln/detail/CVE-2011-2716) |
| CVE-2016-6301 | BusyBox 1.18.4 `ntpd` | DoS per gefaelschtem NTP-Paket (7.5) | Applet vorhanden; kein ntpd-Dienst/Unit belegt -> unklar | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2016-6301) |
| CVE-2015-9261 | BusyBox 1.18.4 `unzip`, `huft_build` | Pointer-Misuse/Crash (5.5) | Code-Muster + Applet `unzip` vorhanden | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2015-9261) |
| CVE-2017-16544 | BusyBox 1.18.4 `libbb/lineedit.c` | Terminal-Escape via Dateiname (8.8) | Shell/lineedit vorhanden; Trigger unklar | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2017-16544) |
| CVE-2022-48174 | BusyBox 1.18.4 `ash.c` | Stack-Overflow (9.8) | Version betroffen (< 1.35), `ash` vorhanden | nein; Weg unklar | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2022-48174) |
| CVE-2021-42374 | BusyBox 1.18.4 `unlzma` | Heap-OOB-Read (5.3) | Version betroffen, Applet `unlzma` vorhanden | nein | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2021-42374) |
| S12 (kein CVE) | `/bin/busybox` Mode 104755, `FEATURE_SUID` | setuid root ohne `/etc/busybox.conf` | FIS-Modus; Laufzeit im Feld nicht gemessen | **Korrektur:** `sh/ash/hush` droppen auf ruid/rgid; nur `crontab`, `dnsd`, `vlock`, `wall` verlangen Root (`_BB_SUID_REQUIRE`); Ping/Traceroute sind `_BB_SUID_MAYBE` | [BusyBox 1.18.4 Quelle](https://busybox.net/downloads/busybox-1.18.4.tar.bz2), `flic-dos-pruefung-2026-12-24.md` |
| CVE-2018-9322 | BMW HU_NBT-Firmware, Code-Signing | Firmware-Update-Signatur-Bypass, USB/OBD-II -> Root-Shell | EntryNav 1: nicht belegt; NVD-CPE `head_unit_hu_nbt`; KeenLab-Paper beschreibt NBT | kein EntryNav-1-PoC | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2018-9322), [KeenLab-Paper](https://i.blackhat.com/USA-19/Thursday/us-19-Cai-0-Days-And-Mitigations-Roadways-To-Exploit-And-Secure-Connected-BMW-Cars-wp.pdf) |
| CVE-2018-6242 | NVIDIA Tegra BootROM (RCM) | physischer USB im Recovery-Mode, unverified Code | EntryNav 1: Tegra 3 laut Community; RCM nicht versucht | kein EntryNav-1-PoC; generische Tegra-Tools oeffentlich | [NVD](https://nvd.nist.gov/vuln/detail/CVE-2018-6242), [Issue 68](https://github.com/JayJay3071/nbt-android-auto/issues/68) |

## 3. Details und Einordnung

### 3.1 FLIC (CVE-2016-9634/9635/9636)

- SA-2016-0002 (2016-11-23) nennt als Affected Versions
  `gst-plugins-bad 1.10 < 1.10.2` und `1.x <= 1.8.3` (Textfehler im Advisory;
  der Decoder liegt in `gst-plugins-good`). **0.10.31 wird nicht genannt.**
- Der Quelltext von 0.10.31 (`gst/flx/gstflxdec.c`) hat aber genau die
  ungepatchte Stelle: `dest += (flxdec->hdr.width * start_line);` und danach
  unchecked `*dest++` in `flx_decode_delta_fli`; 1.10.2 hat dort den
  `start_line + lines > hdr.height`-Check. Die 1.10.2-Release Notes und der
  Fix-Patch (`bf43f44f...`, `45dcd0b9...` u. a.) nennen CVE-2016-9634/5/6.
- Lokal ist die Kette unter `qemu-arm-static 7.2.22` mit echten
  AFS-130_026_001-Binaries bis `memcpy@got -> system` und Kommandoausfuehrung
  reproduziert (`flic-exploit-2026-12-25.md`). Das ist ein Emulator-Nachweis
  im Media-Prozess, **kein Nachweis auf Hardware**; ASLR/Heap-Layout auf dem
  Geraet sind ungemessen.
- Oeffentlicher PoC: nur der Blog-Beitrag von Chris Evans (21.11.2016) mit
  Ziel Fedora 24 x86_64/GStreamer 1.8.3; der Autor schreibt, andere Versionen
  erforderten Offset-Anpassung. Der Blog verlinkt zwei Dateien (Abruf
  25.12.2026, je 4097 Bytes):
  `fedora_flx_exploit.flac` SHA-256
  `8955cecca2ae1c7776acbe8403489e298aaf36e49a0b948c37e8d2ad5458794d` und
  `crash_delta_fli.flx` SHA-256
  `f56680e8ca1901e8125a606b24b196c5605fd2ca0adb1da03b5e33913004922f`.
  Das ist **kein 0.10.31-/EntryNav-1-PoC**.

### 3.2 Matroska/Matroska-Parser (2021, 2022, 2026)

- SA-2022-0002 nennt `0.10.x` ausdruecklich. Der Patch (Commit ad60121)
  fuehrt `gsize` fuer Groessen, Overflow-Checks und `MAX_DECOMPRESS_SIZE`
  (120 MB) ein; 0.10.31 rechnet in `guint new_size` und addiert `+4000`
  ohne Overflow- und Ausgabegroessen-Pruefung in den zlib-, bz2-, LZO- und
  Headerstrip-Zweigen. Der Patch-Beschreibungstext nennt die Integer-Overflows
  in `matroska-read-common.c` und den zu grossen `avail_out`-Wert.
- Die 2021er/2022er Advisories 0001, 0002, 0004 nennen 0.10.x; SA-2021-0003
  nennt nur 1.x. Ungeprueft bleibt, ob die konkreten Trigger der 2022er-CVEs
  in 0.10.31 zu Crash/Write fuehren.
- Die **2026er Advisories** (SA-2026-0016, 0022, 0065, 0073, 0089) listen nur
  1.28.x-Fixversionen; 0.10.31 wird nicht ausdruecklich genannt. Zwei
  Code-Muster sind in 0.10.31 aber vorhanden:
  - `gst/matroska/lzo.c` `get_len`: `int cnt; while (!(x = get_byte(c))) cnt += 255;`
    ohne Overflow-Grenze; SA-2026-0065 beschreibt genau "accumulates run
    lengths ... into a signed 32-bit integer" mit ca. 8,4 Mio. Nullbytes.
  - `gst/matroska/matroska-demux.c` `gst_matroska_demux_push_flac_codec_priv_data`:
    Schleife `while (off < stream->codec_priv_size)` liest
    `GST_READ_UINT8(pdata + off + 1..3)` ohne `off + 4`-Schutz; SA-2026-0073
    beschreibt eine FLAC-CodecPrivate-Schleife mit fehlender Pruefung
    gegen die Puffergroesse (der Code ist nicht identisch zur modernen
    Datei `matroska-ids.c`).
  - `push_xiph_codec_priv_data` akkumuliert Paketlaengen in `guint *length`
    und `guint last` aus einer byteweisen Schleife; ein Wrap ist denkbar.
  - **CVE-2026-5056 nicht anwendbar:** `cmpd`/`cpat`/`uncC` sind in 0.10.31
    nicht vorhanden (SA-2026-0016 betrifft MOV/MP4 mit uncompressed video
    in neueren Versionen).
- SA-2026-0065 nennt als Bezug CVE-2014-4610 (LZO1X-Overflow im
  Linux-Kernel) und als Impact "merely opening or previewing" ueber
  playbin/decodebin; das ist fuer den Player-Pfad (`decodebin2`) relevant,
  aber ungetestet.

### 3.3 qtdemux (CVE-2024-47537)

- SA-2024-0005/GHSL-2024-094 beschreiben einen Integer-Overflow im
  Sample-Table-Parser (`g_try_renew (QtDemuxSample, stream->samples,
  stream->n_samples + samples_count)`), gefixt in 1.24.10 mit
  `g_uint_checked_add`; Impact: OOB-Writes, Crash oder potenziell
  Codeausfuehrung.
- 0.10.31 hat dieselbe ungeschuetzte Addition an `gst/isomp4/qtdemux.c:2215`,
  und der statische PoC (`poc-frag-mp4-2026-12-23.md`) zeigt die
  32-Bit-Wrap-Rechnung (16 + 0xFFFFFFF8 = 8). **Nicht ausgefuehrt**;
  Erreichbarkeit ueber USB-Scan ist nicht gemessen.
- Hinweis: Der frueher vermutete "frag"-Atomname existiert nicht; gemeint
  ist das `moof`/`traf`/`trun`-Fragment.

### 3.4 TagLib 1.9.1 (CVE-2018-11439)

- NVD nennt TagLib **1.11.1** (`Ogg::FLAC::File::scan` in
  `oggflacfile.cpp`), Heap-OOB-Read/Info-Leak, CVSS 3.1 6.5. Fix-Commit
  `2c4ae87` ergaenzt `metadataHeader.size() < 13`, Magic- und
  Versionspruefung.
- 1.9.1 (SONAME `libtag.so.1.14.0`) hat dieselbe fehlende Mindestlaengenpruefung
  vor `[5]`/`mid`; die Version ist aelter als der Fix. **Der CVE-Text nennt
  1.9.1 nicht**; die Zuordnung ist ein Code-Muster, kein Herstellerbeleg.
- Erreichbarkeit: TagLib wird von `libbullet-core`, `libbullet-accessor`,
  `libauxin-mcm`, `libmtp-utils`, `libMediaRecorder` und `libgsttaglib`
  gelinkt. `FileRef`-Dispatch: `.oga` probiert `Ogg::FLAC::File`; `.ogg`
  geht an Vorbis. Ob der Player/HMI eine `libtag`-Datei mit `.oga` oeffnet,
  ist ungetestet.
- Oeffentlicher PoC: Full-Disclosure-Post 49, 28.05.2018 (nur ASAN-Crash in
  `file_scan` unter 1.11.1; Anhang `poc_zip.bin`, 244 B, entpackt
  `file_scan`, 100 B, SHA-256
  `17597542a3a03138eba2493b86eaa10bae26a7175b422cf9a3acb17fa99316f8`).
  Kein RCE-PoC.

### 3.5 expat 2.0.1 und libxml2 2.7.7

- expat 2.0.1 ist vor allen genannten Fixes (2.1.1, 2.2.0, 2.2.1, 2.2.8,
  2.4.9) und damit laut Upstream-Changes/NVD betroffen. NVD nennt teils
  RedHat-/Firefox-Produkte statt `libexpat`; die Upstream-Changes und der
  CVE-Text ("Expat") sind die Primaerquelle.
- Nutzer im Extrakt: `libarchive.so.2.8.4` (`NEEDED` u. a. `libexpat.so.1`;
  nur XAR-Reader nutzt expat), `libOfficeViewer.so`, `libfontconfig`,
  `libneon`, `libpolkit-backend-1`/`-agent-1` und
  `libpkexec-action-lookup.so`. Ob eine USB-Datei einen dieser Pfade
  erreicht (z. B. XAR ueber den Root-Update-Agenten `kisuswagnt`), ist
  offen.
- libxml2 2.7.7 ist vor den Fixes 2.7.8/2.9.3/2.9.4. Nutzer sind u. a.
  XSPF (`totem-pl-parser`), `CXMLParser` (`libauxin-generic`) und viele
  GStreamer-Plugins (`DT_NEEDED libxml2.so.2`; tatsaechliche Nutzung nicht
  je Plugin geprueft). Die frueher angenommene WPL-/SMIL-Zuordnung ist
  widerlegt: WPL geht an totem 2.32.6 SMIL mit xine-eigenem Parser, nicht an
  libxml2 (`cve-medien-bibliotheken-2026-12-24.md`).

### 3.6 libpng 1.2.50

- NVD: CVE-2015-8126 (`png_set_PLTE`/`png_get_PLTE`, 7.5), CVE-2015-8540
  (`png_check_keyword`, Unterlauf, 8.8), CVE-2016-10087 (`png_set_text_2`,
  NULL-Deref, 7.5). Alle betreffen 1.2.x vor 1.2.54/56/57.
- Nutzer: DevCtrlBrowser, WebKit, libOfficeViewer, libcairo, GStreamer-png,
  pixbufloader-png; ausserdem DevIL im HMI-Cover-Art-Pfad (laut lokalem
  Doc). Ein EntryNav-2-naher Laborbericht (unten) zeigt, dass ein PNG als
  MP3-Cover den HMI-Decoder erreichen kann; auf EntryNav 1 ist das weder
  belegt noch getestet.

### 3.7 BusyBox 1.18.4 und die setuid-Annahme (S12)

- Die FIS-Modi `104755` fuer `/bin/busybox` und `/bin/su` sind Soll/STATUS aus
  dem Extrakt, kein Laufzeitnachweis.
- **Korrektur:** Die Annahme, setuid-BusyBox ergebe trivial per
  `busybox sh` Root, ist falsch. In der Quelle 1.18.4 (`libbb/appletlib.c`,
  `include/applets.src.h`) sind `ash`/`sh` und `hush` als `_BB_SUID_DROP`
  markiert; `check_suid` ruft fuer DROP `xsetgid(rgid); xsetuid(ruid)`.
  Eigener Lauf unter qemu mit setuid-Kopie als `nobody`: `busybox sh` endet
  mit uid/gid 65534; `busybox ping` mit SUID-Wrapper lief (MAYBE), ohne
  Wrapper "permission denied"; `crontab` als Nicht-Root scheitert
  ("you must be root" bzw. ohne SUID "must be suid to work properly").
- `_BB_SUID_REQUIRE`-Applets in 1.18.4: `crontab`, `dnsd`, `ipcrm`, `ipcs`,
  `login`, `passwd`, `su`, `vlock`, `wall`. Lokal als Applets vorhanden:
  `crontab`, `dnsd`, `vlock`, `wall` (`su` ist ein separates Binary,
  `login`/`passwd` sind keine Applets). `_BB_SUID_MAYBE`: `ping`, `ping6`,
  `traceroute`, `traceroute6`, `mount`, `findfs` (lokal Ping/Traceroute
  vorhanden). Ein Root-Bypass ueber diese Applets ist nicht bekannt.
- **Nicht anwendbar:** die `udhcpc`-CVEs (CVE-2011-2716, CVE-2016-2147,
  CVE-2016-2148), weil das Applet im lokalen Build fehlt. `gzip`/`gunzip`
  sind ebenfalls nicht als Applet gelistet; `unzip` und `unlzma` sind da.
- `ntpd`-CVE-2016-6301: Applet vorhanden, aber keine ntpd-Unit/Dienst
  gefunden; Erreichbarkeit offen. ash-/lineedit-/huft_build-CVEs haben
  Versionsmuster, aber keinen belegten Remote-Weg in der HU.
- `/bin/su` ist ein separates ELF (PAM, `libpam.so.0`, `/etc/pam.d/su`,
  Root-Hash in `/etc/shadow` vorhanden); kein Bypass bekannt.

### 3.8 Oeffentliche EntryNav-1-Lage

- `https://github.com/SimonRenggli1/entrynav1-carplay` (Dez. 2026):
  README "Nothing here runs on a head unit ... There is no known safe way to
  run code on an EntryNav1 yet."; RESEARCH.md: "Nobody has reported a shell,
  a filesystem dump or a board teardown of an EntryNav1. The one root path
  proposed is a bootrom exploit".
- `https://github.com/Tsherkin/bmw-entrynav-android-auto`: "Research
  prototype - not a working retrofit ... Unproven."
- `https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering`:
  Hardware (Tegra 3, eMMC, MOST-Gateway); RCM/Fusee-Gelee als Kandidat
  genannt, nicht versucht; kein Exploit-Code.
- Issue 68 (`nbt-android-auto`): voller TCP-Scan ueber ENET ohne offene
  Ports; kein ssh/telnet/http; kein Shell-Zugang. Kommentar vom 24.12.2026
  nennt RCM/Fusee-Gelee als naechsten Kandidaten.
- Die Behauptung im selben Issue, das KeenLab-Paper dokumentiere eine
  Root-Shell auf EntryNav, ist im Paper nicht belegt: `HU_ENTRYNAV`
  (MV-130.006.007) erscheint nur in Tabelle 5 "Vulnerable BMW Models";
  Abschnitt 3 ff. beschreiben ausschliesslich den NBT-Head-Unit-Aufbau
  (HU-Intel/QNX + HU-Jacinto), und die CVEs (u. a. CVE-2018-9322) sind bei
  NVD dem HU_NBT zugeordnet.
- EntryNav-2-Laborbericht (`elsi06/entrynav2-zgw-research`, FINDINGS.md):
  betrifft **EntryEvo/EntryNav2** (SWFL 00003BB8/002.176.001), nicht EntryNav 1.
  Crafted PNG als MP3-Cover erreichte den HMI-Decoder in isoliertem QEMU;
  Root-Codeausfuehrung in 5 von 7 Laeufen, zwei frische Boots mit Root-SSH;
  **nicht am Fahrzeug**, mit Ersatz-Kernel/Device-Shims, und das Repo enthaelt
  keine Craft-Dateien/Payloads/Generatoren. Nur als Muster verwertbar.

### 3.9 Kein oeffentlicher fertiger RCE fuer EntryNav 1

- Exploit-DB-CSV (`files_exploits.csv`, Abruf 25.12.2026) hat 0 Zeilen fuer
  alle in der Tabelle genannten CVE-IDs (u. a. CVE-2016-9634/5/6/9807,
  CVE-2024-47537, CVE-2022-1920..1925/2122, CVE-2018-11439, CVE-2016-0718,
  CVE-2018-9322, CVE-2018-6242).
- GitHub-Suche nach den exakten CVE-IDs lieferte keine verwendbaren
  Projekttreffer; die API-Abfrage war leer/unbrauchbar (als Luecke markiert,
  kein Gegenbeweis). Packet-Storm-Suche zu "EntryNav/BMW" ohne relevanten
  Treffer.
- `cvedetails.com` war nicht abrufbar (Cloudflare) und wurde nicht verwendet.

## 4. Offene Punkte / empfohlene naechste Pruefungen (Prioritaet)

1. **Hardware-Baseline FLIC:** ASLR-Status (`randomize_va_space`),
   `/proc/self/maps`, GOT-Adressen und `decodebin2`-Pipeline auf der Bench-HU
   messen; der qemu-Nachweis ist kein Geraetenachweis. Der Player-Pfad
   (`decodebin2`) ist unter qemu inzwischen mit kalibriertem Layout belegt
   (Blocksize-/Groessen-Bucket, siehe `flic-exploit-2026-12-25.md`); auf der
   HU ist weiterhin nur der direkte Pfad statisch bekannt, der echte
   `vmostMMP`/`vmostAuxInUSB`-Prozess ist ungemessen.
2. **qtdemux-PoC ausfuehren:** den statischen `trun`-PoC aus
   `poc-frag-mp4-2026-12-23.md` unter qemu tatsaechlich laufen lassen; danach
   zlib-/cmov-Muster (CVE-2022-2122) pruefen.
3. **Matroska-Demuxer unter qemu:** zlib/bz2/lzo/Headerstrip
   (CVE-2022-1922..1925), LZO1X-Null-Lauf (SA-2026-0065-Muster),
   FLAC-/Xiph-CodecPrivate-Grenzen in 0.10.31; Crash/GDB-Auswertung.
4. **TagLib-Pfad:** `poc_zip.bin` bzw. Ogg-FLAC-Datei mit `.oga` ueber
   `vmostMMP`/`extractTaglibMetadata` testen; Read/DoS vs. RCE klaeren.
5. **expat/libxml2:** XAR in `kisuswagnt` (Root-Update), XSPF/CXMLParser,
   `libOfficeViewer` mit malformed XML unter qemu; Erreichbarkeit ueber
   USB-Medien pruefen.
6. **libpng 1.2.50/DevIL:** crafted PNG/MP3-APIC wie im EntryNav-2-Labor, aber
   auf EntryNav 1 und im echten Player-Pfad; Erreichbarkeit von
   HMI-Cover-Art/`ilLoadImage` pruefen.
7. **BusyBox im Feld:** FIS-Modus vs. Laufzeit (`ls -ln /bin/busybox
   /bin/su`, `/etc/busybox.conf`), `_BB_SUID_MAYBE`-Applets; ash/lineedit/
   unlzma/unzip nur mit belegbarem Eingabevektor.
8. **Kernel/ASLR:** Kernel-Version, `/proc/sys/kernel/randomize_va_space`
   und `/proc/self/maps` auf der Bench-HU messen (lokale Extraktion fehlt/
   Config defekt).
9. **KeenLab/EntryNav:** falls verfuegbar, Original-Slides oder Vortrag auf
   EntryNav-spezifische Details pruefen; das Paper selbst stuetzt die
   Community-Behauptung nicht.

## 5. Quellen (Abruf 25.12.2026)

- GStreamer-Advisories:
  [SA-2016-0002](https://gstreamer.freedesktop.org/security/sa-2016-0002.html),
  [SA-2021-0002](https://gstreamer.freedesktop.org/security/sa-2021-0002.html),
  [SA-2021-0003](https://gstreamer.freedesktop.org/security/sa-2021-0003.html),
  [SA-2022-0001](https://gstreamer.freedesktop.org/security/sa-2022-0001.html),
  [SA-2022-0002](https://gstreamer.freedesktop.org/security/sa-2022-0002.html),
  [SA-2022-0003](https://gstreamer.freedesktop.org/security/sa-2022-0003.html),
  [SA-2022-0004](https://gstreamer.freedesktop.org/security/sa-2022-0004.html),
  [SA-2024-0005](https://gstreamer.freedesktop.org/security/sa-2024-0005.html),
  [SA-2026-0016](https://gstreamer.freedesktop.org/security/sa-2026-0016.html),
  [SA-2026-0022](https://gstreamer.freedesktop.org/security/sa-2026-0022.html),
  [SA-2026-0065](https://gstreamer.freedesktop.org/security/sa-2026-0065.html),
  [SA-2026-0073](https://gstreamer.freedesktop.org/security/sa-2026-0073.html),
  [SA-2026-0089](https://gstreamer.freedesktop.org/security/sa-2026-0089.html)
- GStreamer Release Notes:
  [1.10](https://gstreamer.freedesktop.org/releases/1.10/),
  [1.20](https://gstreamer.freedesktop.org/releases/1.20/)
- GStreamer-Quellen/Patches:
  [gst-plugins-good 0.10.31](https://gstreamer.freedesktop.org/src/gst-plugins-good/gst-plugins-good-0.10.31.tar.bz2),
  [SA-2022-0002-Fix](https://gitlab.freedesktop.org/gstreamer/gstreamer/-/commit/ad6012159acf18c6b5c0f4edf037e8c9a2dbc966.patch),
  [SA-2024-0005-Fix](https://gitlab.freedesktop.org/gstreamer/gstreamer/-/merge_requests/8059.patch)
- [GHSL-2024-094](https://securitylab.github.com/advisories/GHSL-2024-094_Gstreamer/)
- [Chris-Evans-Blog](https://scarybeastsecurity.blogspot.com/2016/11/0day-exploit-advancing-exploitation.html),
  [fedora_flx_exploit.flac](https://security.appspot.com/security/flic/fedora_flx_exploit.flac),
  [crash_delta_fli.flx](https://security.appspot.com/security/flic/crash_delta_fli.flx)
- TagLib:
  [Fix-Commit 2c4ae87](https://github.com/taglib/taglib/commit/2c4ae870ec086f2ddd21a47861a3709c36faac45),
  [GHSA-vc2q-4cj5-hv85](https://github.com/advisories/GHSA-vc2q-4cj5-hv85),
  [Full-Disclosure 2018/05/49](https://seclists.org/fulldisclosure/2018/05/49),
  [PoC-Anhang](https://seclists.org/fulldisclosure/2018/May/att-49/poc_zip.bin)
- expat: [Changes R_2_2_0](https://raw.githubusercontent.com/libexpat/libexpat/R_2_2_0/expat/Changes)
- BusyBox:
  [1.18.4-Tarball](https://busybox.net/downloads/busybox-1.18.4.tar.bz2),
  [appletlib.c](https://raw.githubusercontent.com/mirror/busybox/1_18_4/libbb/appletlib.c),
  [flic-doc mit Applet-Liste](flic-dos-pruefung-2026-12-24.md)
- NVD-Seiten (Struktur `https://nvd.nist.gov/vuln/detail/<CVE>`): CVE-2016-9634,
  -9635, -9636, -9807, CVE-2024-47537, CVE-2022-1920..1925, -2122,
  CVE-2021-3497, -3498, CVE-2026-17072, -2026-39043, -2026-5056,
  CVE-2018-11439, CVE-2015-1283, CVE-2016-0718, -4472, -5300, -9063,
  CVE-2019-15903, CVE-2022-40674, CVE-2011-3919, CVE-2012-5134,
  CVE-2015-8317, CVE-2016-1834, -1838, -1839, CVE-2015-8126, -8540,
  CVE-2016-10087, CVE-2011-2716, CVE-2016-2147, -2148, -6301,
  CVE-2015-9261, CVE-2017-16544, CVE-2022-48174, CVE-2021-42374,
  CVE-2018-9322, CVE-2018-6242
- EntryNav-1-Community:
  [Issue 68](https://github.com/JayJay3071/nbt-android-auto/issues/68),
  [entrynav1-carplay](https://github.com/SimonRenggli1/entrynav1-carplay),
  [RESEARCH.md](https://github.com/SimonRenggli1/entrynav1-carplay/blob/main/RESEARCH.md),
  [Tsherkin](https://github.com/Tsherkin/bmw-entrynav-android-auto),
  [XanderSDK33](https://github.com/XanderSDK33/bmw-entrynav1--entrynav-reverse-engineering)
- EntryNav-2-Labor:
  [FINDINGS.md](https://github.com/elsi06/entrynav2-zgw-research/blob/main/FINDINGS.md)
- KeenLab/BMW:
  [Whitepaper](https://keenlab.tencent.com/en/whitepapers/Experimental_Security_Assessment_of_BMW_Cars_by_KeenLab.pdf),
  [Black-Hat-Paper](https://i.blackhat.com/USA-19/Thursday/us-19-Cai-0-Days-And-Mitigations-Roadways-To-Exploit-And-Secure-Connected-BMW-Cars-wp.pdf)
- Exploit-DB: [CSV](https://gitlab.com/exploit-database/exploitdb/-/raw/main/files_exploits.csv)
- Lokale Belege: `cve-medien-bibliotheken-2026-12-24.md`,
  `flic-exploit-2026-12-25.md`, `poc-frag-mp4-2026-12-23.md`,
  `flic-dos-pruefung-2026-12-24.md`, `evidence/flic-2026-12-25/`

Nicht abrufbar: `cvedetails.com` (Cloudflare). GitHub-Such-API lieferte keine
verwertbare Antwort. Keine Hardware-/Fahrzeugtests.
