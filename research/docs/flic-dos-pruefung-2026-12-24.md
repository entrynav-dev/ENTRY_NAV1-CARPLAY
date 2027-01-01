# FLIC-PoC und die Behauptungen des Kontakts (24.12.2026)

Anlass: Zwei Nachrichten des Kontakts (spanisch/englisch, gleicher Inhalt) behaupten:
1. Ein FLIC-File per USB crashe die Headunit: Decoder berechne eine Adresse falsch, schreibe out-of-bounds, der Media-Prozess sterbe, die Unit reboote. Ergebnis: nur DoS, kein Root.
2. GOT-Redirect/gezielte Schreibzugriffe haetten nur im Emulator funktioniert; auf Hardware verhinderten ASLR + NX + fehlende Gadgets den Sprung von Crash zu Code-Execution; ueber USB gebe es keinen Kanal gegen ASLR.
3. Root sei von niemandem gezeigt; das sei die Weaponisierungsgrenze.

Nichts davon wird uebernommen; hier die statische Gegenpruefung am Referenz-AFS 130_026_001
(130_008_003-Bytes fehlen weiter). Keine Hardware ausgefuehrt, kein Fahrzeug angefasst.

> **Nachtrag 25.12.2026:** Der offene Punkt "Code-Execution" ist unter qemu-arm-static
> inzwischen reproduziert: OOB-Write -> GOT-Overwrite (`g_free@got`,
> `memcpy@got -> system`) -> Kommandoausfuehrung als root im Media-Prozess.
> Details, Adressen, Evidenz und Grenzen: [FLIC-Exploit 25.12.2026](flic-exploit-2026-12-25.md).
> Auf Hardware ist der Weg weiterhin nicht getestet; ASLR/Heap-Layout dort offen.

## 1. Was am FLIC-Pfad belegt ist

- `extract/afs_root/1410191851/app_fs/media/lib/gstreamer-0.10/libgstflxdec.so`
  - 20.960 Bytes, ARM ELF32 DYN, BuildID `dadd5d0ea15f8164da3cd2d83aae70d8d4e1f162`,
    SHA-256 `5c3b987bb51246e65b47532be0c74edf3e0d19e9657d675b3548318f4a658da1`.
  - GStreamer-Version `0.10.31`; Strings/Funktionen: `flxdec`, `video/x-fli`,
    `flx_decode_delta_fli/flc/brun`, `flx_decode_chunks`, `gstflxdec.c`.
  - Keine Bounds-Check-Meldungen; Disassembly von `flx_decode_delta_fli` entspricht der
    ungepatchten 0.10.31-Quelle: `dest += width * start_line`, danach freie Skip-/RLE-Schreibung
    ohne Vergleich gegen `width*height` oder Puffergroesse.
- Erreichbarkeit: Plugin ist in `media/etc/gstreamer/registry.arm.bin` registriert; Typefind
  kennt `video/x-fli`. `libauxin-player.so.0.0.1` erzeugt `filesrc` + `decodebin2`; `decodebin2`
  waehlt anhand von Typefind und Caps `flxdec`.
- `libauxin-player.so.0.0.1` wird von `createMediaPlayer()` in `libauxin-generic.so.0.0.1`
  geladen (String `libauxin-player.so.0` + `CLoadLibrary`). Aufrufer von `createMediaPlayer()` sind
  `vmostMMP` und `vmostAuxInUSB`.
- `mm_MMP.service`: `ExecStart=/opt/media/bin/vmostMMP`, **`User=root`**, Watchdog 30 s,
  `OnFailure=msr-fake-action@%n.service`. `mm_auxin_usb13.service`/`mm_auxin_usb12.service`:
  `vmostAuxInUSB`, `User=media`.
- Damit ist der FLIC-Decoder in einem **root-faehigen** Media-Prozess erreichbar; ob ein konkretes
  USB-File ueber `vmostMMP` oder `vmostAuxInUSB` laeuft, haengt vom UI-Pfad ab und ist nicht
  runtime-getestet.
- Das ist die CVE-Familie GStreamer SA-2016-0002/CVE-2016-9634/9635/9636/9807 (FLIC decoder,
  Heap-OOB in `flx_decode_delta_fli` etc., gefixt in 1.10.2). 0.10.31 ist ungepatcht; das
  Plugin traegt keine der spaeteren Bounds-Checks.

## 2. DoS-These

- `mm_MMP.service` hat `WatchdogSec=30`; `msr-lobby.sh` beschreibt, dass bei ausbleibendem
  Watchdog-Keepalive das System letztlich rebootet ("at least stop the watchdog ping, so the
  system will eventually reboot").
- Ein Heap-OOB-Write ohne Bounds-Checks kann den Media-Prozess toeten; der beschriebene
  Crash->Reboot-Ablauf ist mit der Service-/Watchdog-Konfiguration vereinbar. Am Geraet
  nicht geprueft.

## 3. Gegenpruefung der Behauptungen

| Behauptung | Statische Pruefung | Bewertung |
|---|---|---|
| "keine Gadgets" | ROPgadget: 320 Gadgets in `libgstflxdec.so`, 9.846 in `vmostMMP`, 19.082 in `vmostAuxInUSB` | Als Absolutaussage falsch; entscheidend ist, ob PC/Stack kontrolliert werden koennen, nicht die Gadget-Menge |
| "ASLR + NX blockieren" | GNU_STACK RW (NX-Merkmal) bei den Media-Binaries; `.got` in `libgstflxdec.so` writable, kein GNU_RELRO/BIND_NOW; `vmostMMP` ist ET_EXEC (feste Basis), Plugin/PIE-Bibliotheken sind DYN. Laufende ASLR/NX-Einstellung nicht aus Kernel-Config/`/proc` gemessen; im EVFS keine `sysctl`-Konfig gefunden. | NX ist als ELF-Merkmal gesetzt; ASLR-Status und tatsaechliche Durchsetzung nicht bewiesen. "Blockiert" ist eine Laufzeit-Hypothese, kein statischer Befund |
| "GOT-Redirect nur im Emulator" | GOT ist in `libgstflxdec.so` beschreibbar (kein RELRO), in `vmostMMP` ebenfalls kein GNU_RELRO; ein GOT-Overwrite ist strukturell nicht ausgeschlossen | Emulator-Ergebnis ist eine Beobachtung, keine Eigenschaft des Binaries; ohne Address-Leak/Heap-Layout ist der Weg aber nicht belegt |
| "kein USB-Kanal gegen ASLR" | Kein Ruecklese-/Leak-Kanal im statischen Pfad gefunden; ein Info-Leak in decodierte Frames ist denkbar, aber ohne Bildschirm-/Dateizugriff fuer den Angreifer nicht nutzbar | Plausibel, aber aus dem Image nicht beweisbar; Gegenbeweis waere ein realer Leak- oder Kontrollfluss-Test |
| "Root ist nicht erreicht" | Kein funktionierender Root-PoC bekannt; unsere statische F028-Kette ist separate und nicht live verifiziert | Als "nicht erreicht" richtig; als "geht nicht"/"unmoeglich" nicht bewiesen |

## 4. Einordnung

- Der FLIC-Befund ist ein **echter, statisch belegter Speicherfehler in einem root-faehigen
  Media-Pfad**. Die DoS-Beschreibung ist mit der Service-/Watchdog-Konfiguration vereinbar.
- Die Aussage "Root geht nicht" ist aus dem Kontaktbericht **nicht** bewiesen. "Keine Gadgets"
  ist falsch; fehlende RELRO waere fuer einen GOT-Ansatz eher guenstig; ASLR/NX sind nicht
  gemessen und `vmostMMP` ist nicht PIE.
- Es gibt weiterhin **keinen** belegten Code-Execution- oder Root-Weg. Die entscheidende offene
  Frage ist, ob der FLIC-Overflow in einen kontrollierbaren Funktionszeiger/GOT-Write mit
  bekanntem Ziel gebracht werden kann (Heap-Layout, kein Leak, 32-Bit-Adressraum).
- Naechster sinnvoller Schritt ist ein **Offline-/Bench-Test** unter QEMU oder auf einer
  Ersatz-HU mit einem minimalen FLIC-PoC: crash reproduzieren, Prozess/Service-Verhalten
  beobachten, Heap-Layout und Schreibziel vermessen. Kein Test am Alltagsauto.

Quellen im Projekt:
- `extract/afs_root/1410191851/app_fs/media/lib/gstreamer-0.10/libgstflxdec.so`
- `extract/afs_root/1410191851/app_fs/media/lib/libauxin-player.so.0.0.1`
- `extract/afs_root/1410191851/app_fs/media/lib/libauxin-generic.so.0.0.1`
- `extract/afs_root/1410191851/app_fs/media/bin/vmostMMP`
- `extract/evfs_root/1608752697/ev_fs/lib/systemd/system/mm_MMP.service`
- `extract/evfs_root/1608752697/ev_fs/usr/bin/msr-lobby.sh`
- GStreamer 0.10.31-Quelle `gst/flx/gstflxdec.c` (gegen das Plugin geprueft)
