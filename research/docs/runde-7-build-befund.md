# Runde 7 – Build-Target-Befund für `entrynav1-carplay` (statisch)

Stand **20.12.2026**. Keine Hardware, kein Build ausgeführt (Zig in dieser Umgebung nicht installiert). Dies ist ein statischer Abgleich des vorhandenen Mock-Builds mit den primär aus UPD07041/44/52 belegten ELF-Eigenschaften.

## 1. Belegte Ziel-ABI (66 offizielle EntryNav-1-ELFs)

- ELF32 Little-Endian, ARM, **EABI5**, `e_flags=0x05000002`.
- **ARMv7-A**, CPU-Attribut **Cortex-A9** (DYN) bzw. `7-A` (EXEC), **VFPv3-D16**, **Hard-Float** (`Tag_ABI_VFP_args=1`, `Tag_ABI_HardFP_use=3`).
- **Kein Advanced-SIMD/NEON-Tag 12** in irgendeinem der 66 ELFs (→ keine NEON-Anforderung belegt; bedeutet nicht zwingend, dass die CPU kein NEON kann).
- 19 Executables mit Interpreter **`/lib/ld-linux.so.3`** (nicht `/lib/ld-linux-armhf.so.3`).
- Referenzierte GLIBC-Symbolversionen: UPD07041 nur **2.4**; UPD07044/52 zusätzlich **2.7** in `Connectivity`; keine höheren. GLIBCXX bis 3.4.14. Das ist Symbolbedarf, nicht zwingend die installierte glibc-Version.
- Quellen: `references/bmw-official-updates/upd07041-analysis/README.md`, `upd-elf-summary.txt`, `upd-elf-analysis.csv`.

## 2. Ist-Zustand des Mock-Builds (`SimonRenggli1/entrynav1-carplay`, Snapshot `65d494a…`)

- `Makefile:14`: `TARGET ?= arm-linux-gnueabihf.2.15`
- `Makefile:15`: `MCPU ?= cortex_a9-neon`
- `Makefile:16`: `ARM_CC := $(ZIG) cc -target $(TARGET) -mcpu=$(MCPU)`
- `Makefile` konstruiert Linkbefehl `$(ARM_CC) … -ldl -lm -o $@` ohne `--dynamic-linker`.
- `TESTING.md:16–17` dokumentiert den letzten ARM-Build als `ELF 32-bit LSB executable, ARM, EABI5, interpreter /lib/ld-linux-armhf.so.3`; er wurde **nie auf der Zielhardware ausgeführt**.
- `TESTING.md:9–10`: `make test` war am 19.12.2026 auf macOS erfolgreich; `make arm` produzierte das Binary; `make check` und Linux-only-Tests liefen nicht.

## 3. Konkrete Risiken / Abweichungen

1. **Interpreter-Pfad passt wahrscheinlich nicht:** Der mit `arm-linux-gnueabihf.2.15` gebaute Mock trägt `/lib/ld-linux-armhf.so.3`; die offiziellen EntryNav-1-ELFs tragen alle `/lib/ld-linux.so.3`. Falls `/lib/ld-linux-armhf.so.3` auf der Unit fehlt (wahrscheinlich), beendet der Kernel den Start mit „No such file or directory“ (bzw. Exec format error beim dynamischen Linker). Das ist **vor** dem ersten Unit-Test zu beheben. Möglicher Fix: Linkerflag `-Wl,--dynamic-linker=/lib/ld-linux.so.3` (LLD-Äquivalent `--dynamic-linker`), danach mit `readelf -l`/`tools/check_elf.py` prüfen. Ob Zig/LLD das Flag in dieser Form durchreicht, muss der Build auf dem Entwicklungsrechner zeigen.
2. **`-mcpu=cortex_a9-neon` setzt NEON-Unterstützung voraus:** Zwar ist nicht bewiesen, dass die EntryNav-1-CPU kein NEON hat (Cortex-A9 kann NEON optional haben), aber die offiziellen 66 ELFs fordern kein NEON an. Für maximale Kompatibilität sollte der Mock ohne NEON-Feature gebaut werden (z. B. passende `-mcpu`-/`-mattr`-Kombination ohne `+neon`; genaue Zig-Syntax im Build verifizieren) und der `check_elf.py`-Check auf fehlende NEON-Anforderung erweitert werden. Der bisherige Kommentar „Tegra 2 has no NEON“ ist eine Annahme; die Spec nennt **nVIDIA ESoC3**, die Tegra-Generation bleibt unbestätigt.
3. **glibc-Ziel 2.15 statt 2.7:** Die ELF-Symbolversionen der Updatepakete referenzieren höchstens `GLIBC_2.7`; ein Build mit `arm-linux-gnueabihf.2.15` verlangt mindestens 2.15-Symbole (sofern verwendet). Die tatsächliche installierte glibc-Version ist unbekannt. Ein Ziel `…2.7` wäre konservativer; ob Zig diese Zielversion unterstützt, muss auf dem Build-Host geprüft werden. Ein Testbinary mit `GLIBC_2.7`-Ceiling ist jedenfalls näher an den Belegen als der bisherige 2.15-Guess.
4. **Submodul fehlt im ZIP:** `upstream/entry-carplay` ist im GitHub-ZIP leer. Der vollständige Upstream-Code liegt in diesem Projekt unter `references/upstream-entry-carplay/` (Commit `6377228…`); für einen Build muss er als Submodul eingebunden oder hineinkopiert werden. `make deps` würde `git submodule update --init` und `prepare_deps.py` ausführen; Upstream-`deps` (lwIP, Monocypher, Mbed TLS) fehlen im Snapshot und müssen aus dem Upstream-Repo/Netz geladen werden.

## 4. Nicht getan / offen

- Kein Buildversuch (kein `ziglang` installiert: `python3 -m ziglang version` → `No module named ziglang`).
- Keine Ausführung des ARM-Binaries (QEMU/Unit fehlt).
- Kein Patch in den Referenz-Snapshot geschrieben – Snapshots bleiben unverändert. Vorgeschlagene Änderungen oben sind statische Hinweise für die nächste Build-Runde.
- Nach einem Build mit korrigiertem Interpreter: `readelf -l <binary>` (PT_INTERP), `readelf -A`/`.ARM.attributes` (VFPv3-D16, kein NEON-Tag), `readelf -V` (max. GLIBC), danach erst RAM-Test auf einer Bench-EntryNav-1.

## 5. Warum das für das Ziel zählt

Ein Installer kann nur funktionieren, wenn der CarPlay-Kern auf der Ziel-Unit überhaupt startet. Der bisherige ARM-Build wurde nie ausgeführt und zeigt in den statischen Daten zwei Abweichungen (Interpreter-Name, NEON-Flag). Diese sind vor jeder Root-/Dump-Arbeit am Software-Artefakt korrigierbar, ohne die Unit anzufassen.
