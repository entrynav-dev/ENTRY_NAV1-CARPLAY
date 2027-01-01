# W1 FLIC-Core: Argumentkontrolle, Resolver und Kommando-Ausfuehrung (2026-12-26)

Status: **kein Hardware-Test, kein Commit/Push.**  Alle Aussagen sind
statisch am ELF oder unter `qemu-arm-static 7.2.22` belegt.  Der Abschluss-
Hinweis "W1 abgeschlossen" gilt fuer den Software-Stand; die HU-Laufzeit bleibt
ein eigener Gate.

## 1. Ergebnis in einem Satz

Die Luecke zwischen dem experimentellen Resolver und einem determinierten
Kommando ist unter qemu geschlossen: Der FLIC-Payload schreibt ein frei
gewaehltes Shell-Kommando in feste Hauptspeicher-Adressen, ein Fixed-Pointer-
Gadget liefert diesen Zeiger als `r0`, und der Dynamic-Resolver ruft
`__libc_system` ohne Libc-/Heap-/Plugin-Basis auf.  Fuer `vmostAuxInUSB` ist
dieser Aufbau statisch verifiziert und als `w1-cmd` verdrahtet; ein Lauf des
echten Media-Daemons unter qemu/Hardware steht aus.

## 2. Was unter qemu verifiziert ist (gst-launch-Bench)

Getestet mit `gst-launch-hf` (130_026_001-Benchbinary) aus
`exploit/flx_bench.sh selftest`.  Der Payload nutzt keine Frame-, Plugin- oder
Libc-Basis.  Stattdessen:

1. `height=0` (bestehendes absolutes Schreibprimitive) schreibt:
   - das Kommando an `0x170a8` (4 Byte `.jcr` + Beginn `.dynamic`; nur
     `DT_NEEDED`/Init-Eintraege vor `DT_HASH` werden ueberschrieben),
   - Fake-`DT_STRTAB`/`DT_SYMTAB`/`DT_JMPREL`/`DT_VERSYM`-Tabellen in die
     Seitenreserve nach `.bss`,
   - `g_get_tmp_dir@got` -> `0xa688` (Gadget: `ldr r0,[pc,#0x20]; ldr r3,[r0];
     ...; popeq {r3,pc}` mit Literal `0x170a8`, liefert `r0=0x170a8`),
   - `g_file_test@got` -> PLT0 (`0x9fec`).
2. Beim naechsten State-Change (EOS/PLAYING->PAUSED) baut `bus_sync_handler`
   `access_name = g_strconcat(g_get_tmp_dir(), "/gst-launch/", state, NULL)`.
   `g_get_tmp_dir()` liefert jetzt `0x170a8` = unser Kommando; wegen des
   angehaengten `/gst-launch/...` endet das Kommando mit `;#`.
3. `g_file_test(access_name, ...)` wird per GOT auf PLT0 umgeleitet; der
   Resolver loest den Fake-Namen `__libc_system` in libc 2.15 auf und ruft
   `system(access_name)`.  Das Kommando findet die FLIC-Datei unter `/media`
   (im Test `/tmp/w1/media`), `dd`-t das angehaengte Bootstrap-Script an den
   Offset und fuehrt es aus.

Belege:

- `exploit/flic_stock/evidence/w1_selfcontained_command_direct.txt`:
  Payload `p.mp4` (2225 Byte, Kommando 124 Zeichen, Script im letzten Frame)
  unter `filesrc blocksize=128 ! flxdec ! fakesink`.
  Marker: `W1_BOOTSTRAP_OK uid=0 file=/tmp/w1/media/p.mp4`.
  Danach erwartete `ld.so`-Assertion (Prozess stirbt nach dem Kommando).
- `exploit/flic_stock/evidence/w1_selfcontained_decodebin2_full.txt` +
  `.log`: identischer Aufbau mit 200 Pre-Frames durch
  `filesrc ! decodebin2 ! fakesink` (Spieler-Naeherung), Marker geschrieben,
  EOS erreicht.
- `exploit/flic_stock/evidence/w1_embedded_cmd_decodebin2.txt`: kurzes
  Kommando `id>/tmp/w1_simple_marker;#` ueber denselben Pfad.
- `exploit/flic_stock/evidence/w1_baseline_selftest.txt`: bestehender
  `flx_bench.sh selftest` 3/3 PASS (crash/got/rce).
- `exploit/flic_stock/evidence/w1_existing_run_tests.txt`: bestehendes
  `exploit/flic_stock/run_tests.sh` rc=0 (inkl. W4-Tests) nach den
  Aenderungen.

Wichtig fuer den Trailer: Das Bootstrap-Script darf **nicht** hinter dem
letzten FLX-Frame stehen.  `gst_flxdec_chain` bleibt sonst in der
PLAYING-Schleife an unbekannten Bytes haengen (`avail` wird nicht kleiner),
bevor EOS und damit der State-Change-Trigger erreicht werden.  Das Script muss
in den letzten `FLX_FRAME_TYPE`-Chunk eingebettet werden: dessen
`FlxFrameChunk.size` wird um die Scriptlaenge erhoeht; `flx_decode_chunks`
ignoriert die Bytes hinter den deklarierten Sub-Chunks.  Funktionierendes
Beispiel: `exploit/flic_stock/tests/build_cmd_payload.py`
(`embed_trailer_in_last_frame`), Kommando-Skip = urspruengliche Payload-Laenge.

## 3. vmostAuxInUSB: Payload-Interface und statische Verifikation

Ziel-Call-Site (flic-argsite, bestaetigt): `g_uri_unescape_string@plt`
(`0xb3bf8`, GOT `0x1973ac`, Reloc-Index `n=101`) im Aufruf `0xca1bc` in
`CSimAuxiliaryInput::buildCurrentPlayingDirectoryPath`, `r0 = getURL().c_str()`.
Der Aufruf laeuft bei jedem `playTrack` fuer MSD (Typ 3).  Nach dem
FLIC-Schreiben fuehrt EOS ueber `MMOnFinishedPlayingTrack` (`0xbe8e8`) zu
`getNextEntry` + `reportNewTrackInfo` + `playTrack(next)`; bei einer
Ein-Track-Playlist liefert `CPlaylist::getNextEntry(..., wrap=true)` wieder
Index 0, also einen zweiten `playTrack`-Durchlauf mit demselben Track.

Drei Payload-Varianten wurden gebaut und mit
`tests/verify_vmost_payload.py` gegen die echten Writes (Generator
`--dump-writes`) und das `vmostAuxInUSB`-ELF geprueft:

### 3.1 Default `w1-cmd` (Single-File, Kommando im Payload)

```
python3 exploit/flic_stock/flic_stock.py --out payload.flx --pre-frames 300 resolver \
  --main extract/afs_root/1410191851/app_fs/media/bin/vmostAuxInUSB \
  --arm-symbol g_uri_unescape_string --symbol __libc_system \
  --cmd '<Kommando>' --cmd-addr 0x197020 \
  --arg-symbol _ZNKSs5c_strEv --arg-gadget 0xb4d84
```

- Kein Frame-/Plugin-/Libc-Basisargument.
- Gadget `0xb4d84` liefert `r0 = 0x197020` (einziger passender
  Fixed-Pointer-Return-Gadget in `vmostAuxInUSB`; identisches Muster wie
  `0xa688` in gst-launch).
- Kommando wird ab `0x197020` geschrieben; es darf `DT_HASH` bei `0x19715c`
  nicht erreichen (max. 315 Zeichen + NUL).  Damit werden nur
  `DT_NEEDED`-/Init-Eintraege vor `DT_HASH` ueberschrieben, die der Loader
  nach dem Start nicht mehr braucht.
- `std::string::c_str@got` (`0x1978b8`) wird auf das Gadget umgebogen;
  `g_uri_unescape_string@got` (`0x1973ac`) auf PLT0 (`0xb3728`) armiert.
- Beim zweiten `playTrack` liefert `c_str()` das Kommando; der armierte
  `g_uri_unescape_string`-Aufruf ruft `system(Kommando)`.
- Statisch verifiziert: Fake-Tabellen, `__libc_system`, Index `n=101`,
  `r_offset`-Update, Kommando am Ziel, Gadget-GOT.  Siehe
  `evidence/w1_vmost_payload_verification.txt` (Modus `fixed`).
- **Risiko:** `c_str` hat 176 Aufrufstellen; nach dem Schreiben liefert jeder
  spaetere `c_str`-Aufruf den Kommandozeiger, auch vor dem Ziel.  Ob der Pfad
  `MMOnFinishedPlayingTrack -> reportNewTrackInfo -> playTrack ->
  buildCurrentPlayingDirectoryPath` vor `0xca1bc` unbeschadet durchlaeuft,
  muss auf der Bench/ qemu-Laufzeit geprueft werden.

### 3.2 `w1-url` (URL-Pfad-Injection, kein c_str-Eingriff)

```
python3 exploit/flic_stock/flic_stock.py --out payload.flx --pre-frames 300 resolver \
  --main extract/afs_root/1410191851/app_fs/media/bin/vmostAuxInUSB \
  --arm-symbol g_uri_unescape_string --symbol __libc_system
```

- Kein `--cmd`, kein `--arg-*`; nur der Resolver fuer
  `g_uri_unescape_string`.  Der Command-String liegt in Verzeichnisnamen des
  USB-Pfads (flic-pathinject/flic-argsite: FAT-tauglicher Baum mit
  `a;sh${IFS}...` und `x.sh`); `c_str` bleibt unveraendert.
- Statisch verifiziert: Modus `pathinject`.
- Vorteil: keine globalen `c_str`-Nebenwirkungen.  Nachteil: Pfad muss als
  roher `/media/...`-Pfad ankommen, `regexMatch("/media/(.+)/.+")` passieren,
  und der Benutzer muss die Datei in der Verzeichnisstruktur finden.

### 3.3 `getter`-Variante (Lead-Vorschlag, statisch mitverifiziert)

```
python3 exploit/flic_stock/flic_stock.py --out payload.flx --pre-frames 300 resolver \
  --main .../vmostAuxInUSB --arm-symbol g_file_test --symbol __libc_system \
  --cmd '<Kommando>' --cmd-addr 0x198b00 \
  --arg-symbol _ZNKSs5c_strEv --arg-gadget 0xb9c68 --arg-ptr-addr 0x1981b8
```

- `getAuxInInstance()` (`0xb9c68`) liefert `[0x1981b8]`; der Payload schreibt
  `0x1981b8 = 0x198b00` (Kommando in der Seitenreserve nach `.bss`).
- `g_file_test`-Pfad ist `restoreLumPlaylist` (Replug/LUM), Trigger-Risiken
  siehe flic-argsite Abschnitt 5.  Statisch verifiziert: Modus `getter`.
- Nicht Default, da `g_uri_unescape_string`/Auto-Advance ohne Replug der
  bessere Trigger ist und `g_file_test` zusaetzliche LUM-Slots braucht.

### 3.4 Verworfene/getestete Alternativen

- `getURL@got -> 0xb9c68` + Fake-`std::string`-Objekt: In
  `buildCurrentPlayingDirectoryPath` wird das Ergebnis von `getURL()` bereits
  bei `0xc9c84`/`0xc9c94` per `std::string`-Copy-Ctor kopiert, bevor es zum
  `c_str`-Aufruf kommt.  Ein 4-Byte-Fake-Objekt reicht daher nicht; es braeuchte
  eine gueltige COW-`_Rep`-Kopfstruktur (Laenge/Kapazitaet/Refcount).  Nicht
  umgesetzt, da `c_str`-Gadget und Pfad-Injection einfacher sind.
- `g_utf8_validate` mit Titel als Kommando: Titel kommt ohne Tags aus dem
  Dateinamen ohne Pfad; fuer den Pfad-Kommando-Trick fehlen `/`-Zeichen.
  Bleibt Backup (flic-argsite Plan C).
- `g_free@got`: zu viele Aufrufstellen/Argumente; nicht weiterverfolgt.

## 4. Resolver-/Lazy-Binding-Risiko (aus flic-argsite Abschnitt 5)

- `vmostAuxInUSB` `.rel.plt` hat 465 Eintraege (3720 Byte); die
  Seitenreserve nach `.bss` hat nur `0x6c0` Byte.  `--fill-relocs` ist daher
  fuer `vmostAuxInUSB` nicht moeglich.
- Ohne Fill hat nur der armierte Slot einen gueltigen Fake-Relocator.  Jeder
  zwischen FLIC-Schreiben und Zielaufruf **noch nicht aufgeloeste** PLT-Slot
  liest Nullen/andere Bytes als Relocation und endet typischerweise in der
  `ld.so`-Assertion, bevor der Zielaufruf erreicht wird.
- Fuer Default `w1-cmd`/`g_uri_unescape_string`: `buildCurrentPlayingDirectoryPath`
  lief beim ersten `playTrack` vollstaendig vor dem Schreiben; seine Slots sind
  aufgeloest.  Zwischen Schreiben (waehrend Decode) und zweitem `playTrack`
  liegt aber `MMOnFinishedPlayingTrack -> reportNewTrackInfo`; dort koennen
  erstmals genutzte Slots (z.B. `getNextEntry`, `getPrevEntry`, `getTitle`,
  TString-/Setter-Aufrufe) unabhaengig vom `c_str`-Gadget die Assertion
  ausloesen.  Ein Pre-Warm (vorher einen anderen Track kurz abspielen bzw.
  Next/Prev-UI ausloesen) reduziert das Risiko.
- Fuer `w1-url` ohne `c_str`-Gadget bleibt genau dieses Lazy-Binding-Risiko;
  `c_str`-Gadget fuegt die globalen `c_str`-Nebenwirkungen hinzu.  Welches
  Risiko auf der HU kleiner ist, ist die zentrale Bench-Messung.
- Nach `system`-Rueckkehr kann eine weitere unaufgeloeste PLT-Nutzung den
  Prozess per `ld.so`-Assertion beenden (im qemu-Log beobachtet).  Das ist
  unkritisch, solange das Kommando den Bootstrap/Root-Stage synchron abschliesst;
  es darf nicht auf einen spaeteren Prozesszustand angewiesen sein.

## 5. Trigger-/Indexer-Randbedingungen (flic-player)

- Auto-Advance ist belegt: `MMOnFinishedPlayingTrack` ruft bei
  nicht-LUM/MSD `getNextEntry(current, wrap=true)`; Ein-Track-Playlist
  wrappt auf Index 0, also denselben Track.  Voraussetzung: die FLIC-Datei
  erreicht EOS (kein Decoder-Fehler vorher).
- MSD-URL ist ein roher Pfad (`libauxin-mcm`:
  `RetrievePlaylistFromBrowseSync` setzt URL = Verzeichnis + "/" + Dateiname,
  kein Escaping); `file://`/%-Escaping wuerde `restoreLumPlaylist` scheitern
  lassen.
- Titel ohne Tags kommt aus dem Dateinamen (ohne Endung).
- Endungs-Warnung: In `libauxin-mcm` ist `.mp4` in `isSupportedAudioFile`,
  nicht in `isSupportedVideoFile` (Video-Liste enthaelt u.a. WMV, OGV, M2V,
  M4V, FLV, DIVX, MOV, MPA, MP2, MKV, AVI, OGA, OGG).  Die konkrete
  Dateiendung/Indexer-Sektion muss flic-player/installer festlegen; FLIC-
  Inhalt wird von `decodebin2` per Typefind erkannt.
- LUM wird nur bei `Prepare2Stop` auf Platte geflusht; fuer `g_file_test`/
  Replug (`w1-url` Alternative B) muss der Prozess ueber Unplug/Replug
  derselbe bleiben und der RAM-LUM-Zustand gueltig sein.

## 6. Reproduktion

```bash
cd /workspace/carplay-f31-entrynav
./exploit/flic_stock/tests/run_w1_tests.sh
./exploit/flic_stock/run_tests.sh
```

`tests/run_w1_tests.sh` fuehrt aus:

- `exploit/flx_bench.sh selftest` (Baseline, erzeugt gst-launch/registry),
- `tests/build_cmd_payload.py` + qemu direct mit eingebettetem Script,
- einfaches Kommando durch `decodebin2`,
- Generator + `tests/verify_vmost_payload.py` fuer `pathinject`, `getter`,
  `fixed` (Default `w1-cmd`).

Alle Ausgaben liegen unter `exploit/flic_stock/evidence/` (Dateien `w1_*`).

## 7. Was offen bleibt (Hardware-Gate)

1. Laeuft `vmostAuxInUSB` mit dem Default-Payload bis zum zweiten
   `playTrack`/`g_uri_unescape_string`-Aufruf, ohne vorher an einem
   unaufgeloesten PLT-Slot oder an einem frueheren `c_str`-Aufruf zu scheitern?
   -> Bench, DLT-/stderr-/GOT-Beobachtung; ggf. Pre-Warm oder `w1-url`.
2. Wird die FLIC-Datei (Endung je flic-player) im Medienbrowser gelistet und
   spielt sie bis EOS, inklusive Auto-Advance auf denselben Track?
3. Ueberlebt der Prozess das FLIC-Schreiben bis EOS und fuehrt das Kommando
   vollstaendig aus, bevor die `ld.so`-Assertion kommt?  (Kommt die Assertion
   erst nach `system`-Rueckkehr, ist das fuer den synchronen Bootstrap ok.)
4. Ist die Kommando-/Trailer-Einbettung im Last-Frame fuer die Installer-
   Datei korrekt (Skip-Offset, Frame-Size) und liegt sie im Medienpfad, den
   der Installer erzeugt?
5. Kein Hardware-Test; keine Aussage zu ASLR auf der HU, aber der Payload
   benoetigt nur feste Adressen des ET_EXEC `vmostAuxInUSB` (keine
   Heap-/Plugin-/Libc-Basen).  Ein echtes ASLR dieser Hauptbinary (PIE) waere
   ein eigener Blocker; `vmostAuxInUSB` ist ET_EXEC in 130_026_001.

## 8. Geaenderte/neue Dateien in W1

- `exploit/flic_stock/flic_stock.py`: `resolver` um `--cmd`, `--cmd-addr`,
  `--arg-symbol`, `--arg-gadget`, `--arg-ptr-addr`, `--dump-writes` erweitert;
  Einzel-Fake-Relocator schreibt jetzt korrekt `r_offset = got_addr`.
- `exploit/flic_stock/tests/build_cmd_payload.py`: Self-contained Payload-
  Builder inkl. Script-Einbettung in den letzten Frame.
- `exploit/flic_stock/tests/verify_vmost_payload.py`: statischer Verifier.
- `exploit/flic_stock/tests/run_w1_tests.sh`: W1-Testlauf.
- `exploit/flic_stock/evidence/w1_*`: neue Logs.
- `research/flic-core-2026-12-26/REPORT.md`: dieses Dokument.

Nicht von W1 geaendert: `build_usb_payload.py`, `bootstrap.sh`,
`root_stage.sh`, `installer/`, `docs/` (Aenderungen dort stammen von W4/W5
bzw. Lead).
