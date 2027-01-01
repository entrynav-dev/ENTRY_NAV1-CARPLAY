# Kontaktvorlagen (nicht versendet)

> **Aktualisierung 20.12.2026 (Volltext-Thread gelesen):** Die wichtigsten Fragen sind jetzt: (1) Was heißt „BOLO“ bei pRoxxxDD und gibt es einen konkreten Ablauf? (2) Hat bї oder jemand anderes eine erfolgreiche SSH-Anmeldung mit DUB-E100/AX88772B erreicht – mit welcher IP/Maske, Benutzer, Port und welchem Befehl? (3) Woher stammt der DES-Hash `[REDACTED-ROOT-HASH]`, für welchen Benutzer, und ist das Klartextpasswort bekannt? (4) Welche EntryNav-1-HWEL/SWFL? Nur öffentliche/technische Angaben erfragen, keine Passwörter/Dumps/Keys.
>
> **Kurz-PN an bї:** „Thanks for the EntryNav1 USB-Ethernet info (DUB-E100 / AX88772B, HU USB, SSH, DES hash). Before I buy: did you or anyone actually connect? What IP/subnet, username and port? What exactly does pRoxxxDD mean by BOLO, and where did the hash come from? Any SW/HW ID for the unit? No passwords or dumps needed.“
>
> **Kurz-PN an pRoxxxDD:** „You wrote SSH is already open in BOLO on entrynav1 and DUB-E100 is needed. What is BOLO here, is there a command/tool step, and which HW/SW did you see it on? bї also mentions AX88772B and a DES password hash — do you know which password/user and whether anyone got a shell? Thanks.“


Kurz, ohne Zugangsdaten, ohne Aufforderung zu Rechtsverstößen/Umgehung von Schutzmaßnahmen. Bitte nur öffentliche Erkenntnisse erbitten; keine VIN, keine Schlüssel/Passwörter, keine urheberrechtlich geschützten Dumps veröffentlichen. Ein Link auf ein öffentliches Issue/Forum ist besser als private Daten.

## 1. An `pRoxxxDD` (CarTechnology-Thread 80075 / PN)

> Hi — I saw your reply about entrynav1: “It's already open in BOLO, but like in CIC, you need DUB-E100.” I'm researching EntryNav 1 (the first-generation Magneti Marelli/Tegra unit with ROUTE maps), not EntryNav2.
>
> Could you clarify what “BOLO” means in that context? Is it the V850 Bolo firmware/version, or something else? Does EntryNav1 have that component? Also, if you know: which HWEL/SWFL did you test, which USB port on the unit, which DUB-E100 revision, and is the state persistent across reboots? I'm not asking for keys or dumps — just enough public detail to tell whether this is real or a mix-up with CIC/NBT-EVO terminology. Thanks.

## 2. An `u/alfiestutoring` (r/CarHacking 1x0q2k1 / r/MINI 1x094vg)

> Hi — thanks for your posts about the 2016 F56 Visual Boost unit. I'm researching exactly the first-gen EntryNav (Magneti Marelli/Tegra, ROUTE) for a project, and your UART result is the only lead I've found besides a vague “BOLO/DUB-E100” remark.
>
> Would you be willing to share (a) whether your Visual Boost unit has a touchscreen or not, (b) which UART pins/pads you connected to and which levels (TTL vs RS-232), (c) whether it was a stock board header or an internal pad, and (d) a short boot log if you have one? I'm not asking for the password or any proprietary file. A note on whether the `init=/bin/sh` route or the 57600-baud login worked — and what type of shell it was — would really help separate it from the secondary MCU debug UART described in the EN2 FCC spec. Thanks.

## 3. An `u/its-tonyy` (r/CarHacking 1ycdyte)

> Hi — I read your EntryNav1 reverse-engineering thread. I'm not asking for any proprietary/copyrighted dump or BMW keys. Would you be willing to share which high-level findings are reproducible with a bench unit: whether you ever got a shell/login and which interface (UART, USB, other), your unit's HWEL/SWFL, and which open-source projects you found useful? Also, what exactly is blocked by the BMW key at the flashing stage? A short public description is enough — no credentials or firmware files.

## 4. An `u/mrblahhh` (alternativ)

> Hi — in the EntryNav1 thread (r/CarHacking 1ycdyte) you mentioned having program changes ready but no BMW secret key to flash them. Could you say at a high level which part is signed/verified (update package vs. flashing routine) and whether you ever saw a legitimate update, recovery or debug-facility path documented? I'm not asking for keys or binaries; I want to know which route is blocked and which is worth investigating. Thanks.

**Hinweis:** Eine erste Antwort von `pRoxxxDD` auf die BOLO-Frage würde die höchste Unsicherheit im ganzen Projekt reduzieren. Ein `u/alfiestutoring`-Foto/Label des Visual-Boost-Displays und der Touchstatus würde die UART-Relevanz klären. Beides ist nicht durch weitere Suchanfragen ersetzbar.
