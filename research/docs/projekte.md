# Projekte & Vergleich

Stand **20.12.2026**. Alle Repos sind unveränderte Snapshot-Kopien unter [`references/`](../references/) (Datum/Commit siehe unten und [`references/README.md`](../references/README.md)). Nichts davon wurde auf einem EntryNav 1 installiert oder von uns am Gerät getestet.

## Überblick

| Projekt | Ziel-Headunit | Was es tatsächlich ist | Für F31/EntryNav 1? |
|---|---|---|---|
| [`SimonRenggli1/entrynav1-carplay`](../references/SimonRenggli1-entrynav1-carplay/) | **EntryNav 1** (`HU_ENTRYNAV`, Magneti Marelli) | Forschung + Offline-Prototyp: CarPlay-Kern als 32-Bit-ARM-Linux gemockt; **40 HAL-Funktionen nur als Mock**; ausdrücklich „Nothing here runs on a head unit, and nothing here should be installed on one.“ | **Nur als Code-/Recherchebasis.** Kein Installer, kein Root, kein Betrieb. |
| [`Tsherkin/bmw-entrynav-android-auto`](../references/Tsherkin-bmw-entrynav-android-auto/) | **EntryNav 1** | Unabhängige Forschung zu **Android Auto** auf erster Generation, Offline-Prototypen; vergleicht Firmware, untersucht Grafik/Video/Audio/USB/Input; **kein funktionierender Retrofit, kein Installer, kein SSH-/Root-Weg**. | **Referenz** für Plattform- und HAL-Fragen; kein CarPlay, nichts installierbar. |
| [`deathwalker80/entry-carplay`](../references/web-snapshots/deathwalker80-entry-carplay-README.md) | **EntryNav2 / EntryEvo** (`HU_ENTRYNAV2`) | Wired CarPlay über den eigenen USB-Port und Apple-Chip der Unit, ohne FSC/WLAN; Port von `nbt_carplay` auf Linux; Beta, auf einer/mehreren EntryNav2-Umgebungen. | **Nein.** Code-Kern (GPL) als Vorlage nutzbar, Hardwarelayer nicht. |
| [`oguzkarcan/EntryNav2-CarPlay`](../references/web-snapshots/oguzkarcan-EntryNav2-CarPlay-README.md) | **EntryNav2 / EntryEvo** | CarPlay über USB oder Wireless in EntryNav2; SSH/Root nötig. | **Nein.** Der Maintainer lehnt EntryNav1 in [Issue 15](../references/web-snapshots/issue-15-entrynav1-out-of-scope.md) ausdrücklich ab: andere Hardware, OS, HMI-Stack; „a port is not feasible and is out of scope“. |
| [`Jiraiya43/EntryNav2-Android-Auto`](https://github.com/Jiraiya43/EntryNav2-Android-Auto) | EntryNav2 | Android Auto auf EntryNav2 (Wireless/USB). | Nein. |
| [`deathwalker80/entry-plus`](../references/web-snapshots/entry-plus-README.md) | EntryNav2 / EntryEvo | Windows-Installer/Manager für EntryNav2-Android-Auto + CarPlay. | **Nein.** Readme: „It is for EntryNav2 / EntryEvo only (Linux). NBT EVO units (QNX) are refused … First-generation EntryNav units are refused too: Jiraiya43's programs do not run on them.“ |
| [`bw0711/nbt-evo-wired-carplay`](../references/web-snapshots/bw0711-nbt-evo-wired-carplay-README.md) | **NBT Evo ID6** | Wired USB CarPlay über den eingebauten CarPlay-Empfänger; getestet auf `NBTevo_N18032I`, ein Fahrzeug. | **Nein.** Braucht NBT-Evo-Empfänger/Architektur. |
| [`dommett/bmw-cic-carplay`](https://github.com/dommett/bmw-cic-carplay) / [`wdijahah/bmw-cic-mmi`](https://github.com/wdijahah/bmw-cic-mmi) | **CIC HIGH** (E-Serie und F-Serie mit CIC) | Native CarPlay per USB-Installer, QNX-Plugin/`REMOTE_HMI`, HmiMain. (E61-Projekt in diesem Workspace ist separat.) | **Nein.** EntryNav 1 ist kein CIC; weder QNX-Plugin noch `copie_scr.sh`-Mechanismus bekannt. |
| [`JayJay3071/nbt-android-auto`](https://github.com/JayJay3071/nbt-android-auto) | NBT / NBT EVO / teils EntryNav2 | Android-Auto-Forschung/Tooling; EntryNav1-Issues #68/#90 sind offene Forschungsfragen, **kein Support**. | **Nein.** Nur Issue-Diskussionen als Quellen nutzen. |

## Warum es für andere Units, aber nicht für EntryNav 1 funktioniert

Die Existenz der Projekte folgt drei Voraussetzungen:

1. **Zugang:** CIC hat einen unabsichtlichen/offenen Ausführungspfad (USB-Script/HmiMain-Plugin); NBT EVO und EntryNav2 haben Community-/Tool-Wege (SSH/Root über ENET, teils Lizenz-/Toolchain) und EntryNav2-Projekte setzen Root-SSH ausdrücklich voraus. NBT-Evo/EntryNav2-Projekte müssen nur einen bereits laufenden CarPlay-Empfänger ansprechen oder eine bekannte Linux-Plattform mit Root bedienen.
2. **CarPlay-Hardware:** NBT EVO und EntryNav2 (je nach Ausstattung) haben einen werkseitigen CarPlay-Empfänger/Chip. EntryNav 1 hat keinen. Dort müsste ein eigener Empfänger (Protokollkern) plus die komplette Plattformanbindung gebaut werden.
3. **Community/Zeit:** EntryNav2-/NBT-EVO-Projekte sind seit November 2026 öffentlich, haben mehrere Beitragende und tausende Tests/Fahrzeugberichte. Die EntryNav-1-Forschungen sind erst seit 9.12. (Tsherkin) bzw. 18.12.2026 (Simon Renggli) öffentlich, mit Offline-Mocks. Das ist kein Endzustand, aber der aktuelle Stand.

EntryNav 1 ist also nicht wegen „zu alt“ ausgeschlossen, sondern weil **Hardwarezugang, eingebauter Empfänger und Community-Arbeit** zusammentreffen müssten. Der SSH-Lead (BOLO/DUB-E100) ist der erste mögliche Zugang; sollte er sich bestätigen, könnte der CarPlay-Kern von `entry-carplay` – bereits für 32-Bit-ARM gebaut – als Basis dienen.

## Details der EntryNav-1-Forschung

### SimonRenggli1/entrynav1-carplay

- Commit-Snapshot: `65d494a736a34c15d68a7163cd90b93fb477a883`, 18.12.2026.
- Ziele: CarPlay auf EntryNav 1 mit Originaldisplay, USB-Port, Apple-Authentifizierungs-Chip.
- Status: Recherche und Offline-Prototyp. Der Mock implementiert 40 Hardwarefunktionen um den unveränderten Upstream-Kern; Build als 32-Bit-ARM-Linux-Programm.
- Grenze: kein Senden an ein Headunit, kein Start einer Anwendung, keine akzeptierte Rechte-/Fokusübergabe.
- Roadmap-Gate G1: kein sicherer Weg, Code auf dem EntryNav1 laufen zu lassen; UART/Recovery unbekannt. Der Maintainer will (laut Dokumenten) keinen Secure-Boot-Bypass als Basis.
- Relevante Dateien offline: [README](../references/SimonRenggli1-entrynav1-carplay/README.md), [HARDWARE](../references/SimonRenggli1-entrynav1-carplay/HARDWARE.md), [RESEARCH](../references/SimonRenggli1-entrynav1-carplay/RESEARCH.md), [ROADMAP](../references/SimonRenggli1-entrynav1-carplay/ROADMAP.md), [TESTING](../references/SimonRenggli1-entrynav1-carplay/TESTING.md).
- Neues Issue [#1](https://github.com/SimonRenggli1/entrynav1-carplay/issues/1) (19.12.2026, Snapshot [hier](../references/web-snapshots/issue-1-hardware-identification.md)): Nur read-only-Diagnosedaten von einem F30 (HWEL `000019FA`, `RL_EntryNav_Nav_I16293A`, ROUTE 2025, 8.8-Zoll retrofitted); keine Lösung.

### Tsherkin/bmw-entrynav-android-auto

- Commit-Snapshot: `64bf0cf25234ee77a965b7f7810b86a3f4ac2832`, 9.12.2026.
- Unabhängige Arbeit; ausdrücklich nicht von TurboCode/NBT-AAD abgeleitet; Ziel F36.
- Belegt: read-only ENET/HSFZ/E-Sys-Kommunikation und FA/SVT/NCD-Inventar.
- Analysiert Vergleichs-Firmware (nicht den exakten Dump der Unit): Linux/GENIVI, ARMv7, X11/EGL/GLES, OpenMAX, ALSA/JACK, USB, Input.
- Offline: synthetische Peer-/Media-Tests in QEMU, PCM-/Video-Puffer, `i420_pack`, Audio-Resampling.
- Fehlt: Root, Start einer App, echte Hardwareintegration, Telefon-Interoperabilität. Kein CarPlay.
- Offline relevant: [README](../references/Tsherkin-bmw-entrynav-android-auto/README.md), [Architektur](../references/Tsherkin-bmw-entrynav-android-auto/docs/architecture.md), [Firmware-Recherche](../references/Tsherkin-bmw-entrynav-android-auto/docs/firmware-research.md), [Fortschritt](../references/Tsherkin-bmw-entrynav-android-auto/docs/progress.md), [ENET/HSFZ](../references/Tsherkin-bmw-entrynav-android-auto/docs/enet-hsfz.md), [Test/Recovery](../references/Tsherkin-bmw-entrynav-android-auto/docs/testing-recovery.md).

## Nützliche Zitate

- `entrynav1-carplay`: *„There is no known safe way to run code on an EntryNav1 yet.“* und *„Nothing here runs on a head unit, and nothing here should be installed on one.“*
- `EntryNav2-CarPlay #15`: Antwort des Maintainers: *„First-generation HU_ENTRYNAV (EntryNav1 / Magneti Marelli) uses completely different hardware, OS, and HMI internals, so a port is not feasible and is out of scope for this repository.“*
- `entry-plus`: *„First-generation EntryNav units are refused too: Jiraiya43's programs do not run on them.“*
- `bw0711/nbt-evo-wired-carplay`: arbeitet nur auf NBT Evo ID6; getestet auf `NBTevo_N18032I` in einem Fahrzeug; kein EntryNav-1-Support.

## Offene Beiträge / Zusammenarbeit

- `SimonRenggli1/entrynav1-carplay` nimmt read-only-Hardware-IDs entgegen; der Maintainer will Gate G1 lösen. Ein Bench-Dump/Zugang wäre der wertvollste Beitrag.
- `Tsherkin` dokumentiert eine unabhängige Android-Auto-Forschung; CarPlay-Unterstützung ist nicht erklärtes Ziel.
- `pRoxxxDD` (CarTechnology) hat den BOLO/DUB-E100-Kommentar geschrieben – dort nachfragen, nicht blind kaufen.
- Andere Projekte (EntryNav2/NBT EVO) sind Referenz, aber ausdrücklich Out-of-Scope; keine Patches/Binaries von dort auf EntryNav 1 kopieren.
