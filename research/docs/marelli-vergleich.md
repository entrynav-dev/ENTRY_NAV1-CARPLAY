# Marelli-Geschwister & LIVI/EntryNav2-Referenzen (20.12.2026)

**Kurzfazit:** Kein Marelli-Gerät mit demselben NVIDIA-Tegra-SoC und öffentlich weiterem Root-Fortschritt gefunden. Die am besten dokumentierte Marelli-HU ist **SMEG+** (PSA, PowerPC/VxWorks); sie liefert ein Übertragungs*prinzip* für Update-Lockdown, aber keinen Code für EntryNav 1. EntryNav 2 ist der nächste Verwandte mit öffentlichem SSH/CarPlay, hat aber anderen SoC (TI Jacinto) und bereits Root. LIVI ist ein generischer CarPlay-Stack, kein Marelli-Exploit.

## 1. Wer baute was?

- **BMW EntryNav = Magneti Marelli.** 2010 wurde Harman + Magneti Marelli für BMWs „next generation entry-level infotainment“ auf **NVIDIA-SoC** ausgewählt; Harman fertigte die Asien-, Marelli die Europa-Module ([Harman/Marelli/BMW, 09.07.2010](https://www.theautochannel.com/news/2010/07/09/486331.html), [paultan 30.06.2010](https://paultan.org/2010/06/30/new-idrive-in-development-magneti-marelli-and-harman-to-supply-next-generation-bmw-infotainment-system/)). Die offizielle Marelli-Konformitätserklärung nennt Produkt **ENTRYNAV, Typ EN2**.
- **GENIVI/Linux-Herkunft:** Wind River + Magneti Marelli lieferten 2011 die erste GENIVI-konforme Linux-IVI-Plattform; sie sollte zuerst in den nächsten Entry-/Mid-Level-Systemen der BMW Group erscheinen ([Electronic Specifier/Pressemitteilung](https://www.electronicspecifier.com/industries/automotive/wind-river-collaborates-with-magneti-marelli-in-delivering-first-of-its-kind-genivi-in-vehicle-infotainment-solution-for-automotive-industry/)). NVIDIA kündigte 2011 Tegra-gestützte BMW-iDrive-Systeme von 3er bis MINI an ([NVIDIA, 04.01.2011](https://nvidianews.nvidia.com/news/nvidia-gpus-to-be-the-infotainment-centerpiece-across-bmw-s-next-generation-of-cars)).
- **Alfa Romeo Giulia/Stelvio (2015/16+):** Marelli entwickelte Multimedia/Connect-3D-Nav (8,8″ TFT); GENIVI-Open-Source, Linux, HTML5-HMI ([Marelli-Pressemitteilung, 15.09.2015](https://marelli.com/content/dam/marelli/news/documents/archive-press-room/2015/2015%20Frankfurt%20Motor%20Show%20Magneti%20Marelli%20for%20the%20Alfa%20Romeo%20Giulia%20Quadrifoglio.pdf)).
- **PSA SMEG/SMEG+ (2012–2017):** von Magneti Marelli für Peugeot/Citroën/DS ([vidarrt9/smeg-rce](https://github.com/vidarrt9/smeg-rce), [KRoperUK](https://github.com/KRoperUK/smeg-plus-patches)). Nachfolger SMEG+ iV2 nutzt laut Forenbefund i.MX6/VxWorks 6.9.
- **Nicht Marelli:** FCA Uconnect 8.4AN/RA4 (2014 Jeep) ist Harman, TI OMAP/QNX ([IOActive-Report](https://www.ioactive.com/wp-content/uploads/pdfs/IOActive_Remote_Car_Hacking.pdf)); Uconnect-6.5-Root-Threads (alte v17) belegen keinen Marelli-Hersteller. Nicht als Marelli-Analogie zählen.

## 2. Vergleichstabelle

| Familie | Kundschaft | CPU/SoC | OS/Boot | Lockdown & RE-Stand |
|---|---|---|---|---|
| **EntryNav 1 / EN2** | BMW/MINI, F20/F30/F31 usw. | NVIDIA ESoC3/Tegra (Spec: ARM-v7-Hardfloat, ELF Cortex-A9; genaue Tegra-Generation nicht gesichert; Alternativvariante Tunnel Creek+ConneXt in der Spec) | Linux/GENIVI-artig; `/lib/ld-linux.so.3`, glibc≤2.7 | SWIP/FIS-XML **RSA-SHA256/SHA1**-signiert; Updatepakete nur App/Middleware; **kein öffentlicher Root/SSH**; einziger konkreter Zugang bїs DUB-E100/AX88772B-Hinweis; Hash `[REDACTED-ROOT-HASH]` ungeknackt. |
| **EntryNav 2 / EntryEvo** | BMW/MINI ab ~2016/17 | TI Jacinto 6 (DRA72x) | Linux | Öffentlich Root-SSH über ENET (`203.0.113.1`); CarPlay/HUD-Projekte setzen das voraus. Kein EN1-Rootübertrag. |
| **SMEG+ I (5.x)** | PSA 2012–2017 | Freescale **MPC5121e/e300, PowerPC** | U-Boot + **VxWorks 6.7** | **Am besten aufgearbeitet:** UART/VxWorks-Shell, Symboltabellen, Updater `upgrade.out`, Partitions-/TFS-Dumps, App-Container, C/C++-Patches. Update-Medium wird per RSA-OAEP-`contract.dat` geprüft; der RSA-Privatexponent steckt im Applikationsimage → Patch neu versiegeln mit Public Key möglich (**„re-sealed“ auf Hardware bestätigt**). |
| **SMEG+ iV2 (6.x)** | PSA ab ~2015 | NXP **i.MX6**, Single-Core 800 MHz (Forenbefund) | Standard-U-Boot + **VxWorks 6.9**; Secure Boot laut einem Untersucher **nicht aktiviert** | 2022 Titel „SMEG+IV2 reverse engineering“ (Forum Peugeot): i.MX6, U-Boot, Secure Boot aus; Theorie: eigenes U-Boot/Linux möglich. Kein veröffentlichter fertiger Root/SSH-Exploit bekannt. |
| **Alfa Giulia ETM** | Alfa Romeo 2016+ | NXP **i.MX**-Familie (Forenbefund; nicht am eigenen Gerät) | GENIVI/Linux, HTML5 | GiuliaForums-Thread „Hacking Giulia …“ (2022): ETMv2-Pinout für seriell/JTAG gefunden; **JTAG-Fuse am i.MX blown**; kein öffentlicher Root/SSH-Bericht. Der im selben Thread genannte **MM10JA/MPC5777** ist ein Motorsteuergerät, keine Infotainment-HU. |
| **Marelli ProConnect** (2024) | diverse OEM | MediaTek MT8675 | modern | kommerzielle Cockpit-Plattform; kein Altgeräte-RE, nicht relevant. |

**Quellen Lockdown:** SMEG+: [Hardware](https://github.com/KRoperUK/smeg-plus-patches/blob/main/docs/HARDWARE.md), [Plattform/U-Boot/VxWorks](https://github.com/KRoperUK/smeg-plus-patches/blob/main/docs/PLATFORM.md), [Medien-Contract & Re-Seal](https://github.com/KRoperUK/smeg-plus-patches/blob/main/docs/MEDIA_PROTECTION.md), [Upstream bousqi](https://github.com/bousqi/SMEG_PLUS), [vidarrt9](https://github.com/vidarrt9/smeg-rce). SMEG+ iV2: [Forum Peugeot 129289](https://www.forum-peugeot.com/Forum/threads/smeg-iv2-reverse-engineering.129289/) (Bericht, nicht von uns verifiziert). Giulia: [giuliaforums 56834](https://www.giuliaforums.com/threads/hacking-giulia-some-more-hardcore-reverse-engineering.56834/) (Suchindex-Snippet; Vollseite blockte).

## 3. Was ist übertragbar – und was nicht?

**Nicht übertragbar:** Exploit/Code, Adressen, Keys, U-Boot/VxWorks-Tricks oder i.MX-Fuses. SMEG+ ist PowerPC/VxWorks, SMEG+ iV2/Giulia sind NXP i.MX; EntryNav 1 ist ARM/NVIDIA/Linux. EntryNav 2 ist Root-bereits-vorhanden und TI Jacinto. Kein Marelli-Geschwister mit NVIDIA-Tegra + öffentlichem RE wurde gefunden.

**Übertragbare Prinzipien:**
1. **Update-Pfad zuerst prüfen.** Marelli-SMEG+ hält den entscheidenden RSA-Privatexponent im Firmware-Image; die „Signatur“ ist RSA-OAEP-Entschlüsselung, also mit dem Public Key neu berechenbar. EntryNav-UPD-Pakete sind dagegen XML-`rsa-sha256`/`rsa-sha1`-signiert; ob die installierte HU Updates genauso oder besser prüft, ist ohne Rootfs unbekannt. Nächster sinnvoller Offline-Schritt wäre eine statische Signatur-/Trust-Chain-Analyse der EntryNav-Update- und Start-Code-Pfade, analog zu KRoperUKs `CheckTrustedSource`. Erfolgschance unklar; kein Re-Seal-Rezept von SMEG+ auf EntryNav übertragbar.
2. **Reihenfolge der Prüfungen beachten.** Bei SMEG+ wird `UpgPlugin.out` vom Stick geladen/aufgerufen, *bevor* die Vertragsprüfung läuft; das ist ein lohnender Audit-Punkt (nicht automatisch ausnutzbar). Auch EntryNav-Updatepakete enthalten `earlystarter`, Updater-/Signatur-Metadaten; deren Kontrollfluss ist nur unvollständig sichtbar, weil Kernel/Rootfs/Bootloader fehlen.
3. **Keine Hardware-Fuses als gegeben annehmen.** SMEG+ iV2 wurde mit ausgeschaltetem Secure Boot beschrieben; Giulia i.MX hat gebrannte JTAG-Fuses. EntryNav 1: kein öffentlicher Fusestatus; frühere RCM-CVE-2018-6242-Recherche bleibt Bench-/Risikothema, kein Alltagsauto-Test.

## 4. LIVI und die zwei EntryNav-2-Referenzen

- **[f-io/LIVI](https://github.com/f-io/LIVI):** vollständiger Open-Source-CarPlay/Android-Auto-Host in Rust/Slint (CarPlay Ultra, wired/wireless, AirPlay, MFi-Coprozessor/Cert-Import, läuft auch auf kleinen Linux-Boards). **Kein Marelli-Code, kein Root-Weg.** Portierung auf EntryNav 1 wäre wegen ARMv7-hardfloat/glibc 2.7/Alter/X11/GStreamer ein eigenes Projekt.
- **[oguzkarcan/EntryNav2-CarPlay](https://github.com/oguzkarcan/EntryNav2-CarPlay)** (Reddit 1yihnux): CarPlay für EntryNav2, USB oder Wireless-Dongle, iDrive-Plugin + Daemon; CarPlay-Kern von LIVI (über xcertplay/DiPlay), C++11; **Voraussetzung Root-SSH** auf EntryNav2 (ENET 203.0.113.1). Enthält brauchbare Muster für Installer/Backup/Uninstall und HMI, aber EntryNav2-spezifisch (u. a. `libxsvideo`, OMAP-DRM, MOST).
- **[zukica/entrynav2-hud-screens](https://github.com/zukica/entrynav2-hud-screens)** (Reddit 1yjzzaa): Gear/Drehzahl/Drive-Mode/Blinker aufs HUD, CarPlay-Navigation via MOST; wieder **Root-SSH Voraussetzung**. Nützlicher Code für HMI/MOST, kein EN1-Zugang.
- Reddit 1yihnux: keine Kommentare im Archiv; 1yjzzaa: zwei Kommentare, keine EN1-Lösung.

## 5. Konkrete nächste Schritte

1. **Root-Lücke bleibt der Engpass**, nicht CarPlay-Code. Schnittstelle: `u/alfiestutoring` (PSdZData→UART-Shell-Passwort, aber kein SSH) und `u/its-tonyy` (EntryNav1, fast alles reversed, kein Zugang) per Reddit-DM fragen; `_Blikje_Cola_` hat einen SSH-Hash ohne GPU. Keine DM ohne Go des Nutzers gesendet.
2. **Pen-Test am Auto:** bїs Adapter (DUB-E100/AX88772B) + RJ45 + Laptop; IP-/Login-Kandidaten aus `docs/netzwerk-login-recherche.md`; kein ENET, keine Passwort-/Brute-Force-Serien.
3. **Offline:** Trust-/Update-Code in UPD07041/44/52 und `earlystarter` auf Signaturprüfung, Key-Handling, Plugin-Lade Reihenfolge prüfen (SMEG+-Methode). Parallel beobachten, ob `alfiestutoring` Klartext/Port22 teilt.
4. **Nicht weiterverfolgen:** SMEG-Exploits kopieren, Giulia-i.MX-Fuses, Uconnect-8.4-Harman als Marelli ausgeben, LIVI direkt auf EntryNav1 werfen.

## Nicht geklärt

- Exakte Tegra-Generation (2 vs. 3) und ob das Zielgerät ESoC3 oder Tunnel-Creek-Variante hat.
- Ob EntryNav-1-Updater-Trust-Chain angreifbar ist; Rootfs/Kernel/Bootloader fehlen öffentlich.
- Ob bїs Adapter+SSH-Behauptung je getestet wurde; IP/Port/User unbekannt.
- Ob `alfiestutoring`s UART-Root-Passwort zu `[REDACTED-ROOT-HASH]` passt oder auf SSH übertragbar ist.
- SMEG+ iV2 Secure-Boot-Befund ist ein Forenbericht, nicht von uns verifiziert.

**Sprachen der Runde:** EN, DE, FR, RU, ZH; ca. 10 Kernquellen/Projekte neu ausgewertet.
