# F31 2018 LCI 316d mit EntryNavi – alle realistischen Codier- und Freischalt-Möglichkeiten

Stand: 2026-11-15 · Fahrzeug: BMW F31 2018 LCI 316d (B47, 85 kW) mit **EntryNavi** (Navigation Business, 6,5"-Display, Headunit **EntryNav2 / „EntryEvo"**, Karten „Road Map WAY")
Hinweis: Gilt für F30/F31 LCI mit EntryNav2/EntryEvo. Falls doch 1st-Gen-EntryNav (Karte „ROUTE") verbaut ist, ändert sich der CarPlay-Teil (siehe 2.4).

---

## 0. TL;DR

- **EntryNavi = EntryNav2/EntryEvo.** Damit ist **Apple CarPlay doch möglich** – anders als bei NBT EVO aber **nur kabelgebunden per USB** (remote FSC-Aktivierung, ~240 €). **Kabelloses CarPlay** braucht die WLAN-Hardware: WLAN-Port vorhanden → Antenne + Freischaltung; kein WLAN-Port → Hardware-Umbau des Rechners (~399 € inkl. Antenne, Software, Lifetime-FSC).
- **Android Auto** ist bei F3x nicht offiziell; auf EntryNav2 gibt es Hinweise auf kabelgebundenes AA auf der Alpine-Linux/DRA72x-Basis, aber das ist Bastel-/Anbieterebene – vor Kauf prüfen.
- **Was bei EntryNav gegenüber NBT EVO entfällt:** Video-in-Motion/DVD (kein Laufwerk), Vollbild-CarPlay auf 8,8", BMW Apps (6NR), RTTI (6AM), BMW Live/ConnectedDrive-Spielereien, 8,8"-EVO-Karten.
- **Was trotzdem geht (HU-unabhängig):** FEM_BODY-, KOMBI-, REM-, IHKA-, ICM-, EGS-, ACSM-Codierungen – Start-Stopp-Memory/aus, Digitaltacho, Sportanzeigen (gehen laut Community sogar auf HU_ENTRYNAV), TFL hinten, Abbiegelicht über Nebelscheinwerfer, Ambiente-/Grifflicht, Gurtwarnung, Komfortschließen, Spiegel, Blinkerzyklen usw.
- **Karten-Update:** EntryNav2 nutzt „Road Map WAY"; FSC + USB, ~30 € (Lifetime-Code) bei Drittanbietern, Update dauert ~20–40 min.
- **Codier-Tools:** ENET-Kabel (~20 €) + E-Sys + Launcher PRO/psdzdata, oder BimmerCode/Carly für die Komfort-Ebene. Vorher CAFD/VO sichern, Ladegerät anschließen.
- **Recht:** Komfort-/Anzeige-Codierungen sind unkritisch; Video während der Fahrt ist für den Fahrer §23 StVO-widrig; Licht-Codierungen müssen §49a StVZO erfüllen; Garantie/Gewährleistung und BMW-Update-Verhalten beachten.

---

## 1. Headunit-Realität beim 2018er F31

| Punkt | EntryNav2 / „EntryEvo" (wahrscheinlich bei dir) | 1st-Gen-EntryNav (älter) |
|---|---|---|
| Display | 6,5" (800×480), kein Touch | 6,5" |
| Software | iDrive-5/6-Optik, Alpine Linux auf TI DRA72x | ältere iDrive-4/5-Optik |
| Karten | **Road Map Europe WAY** | Road Map Europe ROUTE |
| CarPlay | **möglich** (USB; wireless nur mit WLAN-HW) | **nicht möglich** |
| Android Auto | technisch auf DRA72x beobachtet (inoffiziell) | nein |
| Upgrade-Pfad | NBT-EVO-Umbau (HU + 8,8" + WLAN) für Vollbild/Wireless/EVO-Karten | nur HU-Tausch |

**Identifikation (2 Minuten):** iDrive → Navigation → Optionen → Navigationssystemversion. Steht dort „**Road Map Europe WAY …**" → EntryNav2. Steht „ROUTE" → 1st Gen. Zusätzlich: Einstellungen → Software-Informationen (Build-String) fotografieren; bei CarPlay-Aktivierung verlangt jeder Anbieter VIN + dieses Foto.

---

## 2. CarPlay / Android Auto / Freischaltungen

### 2.1 CarPlay kabelgebunden (USB) – der günstigste Weg

| Anbieter/Weg | Preis | Voraussetzung | Details |
|---|---|---|---|
| BIMMER-REMOTE „ENTRYNAV2 CarPlay USB Activation" | **~241 €** (regulär 371 €) | EntryNav2 (ENAVEVO), WAY-Navi oder Non-Nav; Windows-Laptop + ENET + Internet | Remote-Aktivierung in ~10 min; **kein WLAN-Port/Antenne nötig**; USB-CarPlay; Fullscreen „wenn Software es unterstützt"; nicht rückzahlbar |
| Lokaler Codierer | ~100–250 € | wie oben | gleiche Leistung, Preis je Region |

Quelle: https://bimmer-remote.com/products/bmw-mini-apple-carplay-activation-for-entrynav2-usb-version

### 2.2 CarPlay kabellos – nur mit WLAN-Hardware

- **WLAN-Port am Rechner vorhanden:** WLAN-Antenne nachrüsten + FSC/Codierung (Anbieter prüft per VIN/HWEL; oft „Antenne + Freischaltung" günstiger).
- **Kein WLAN-Port:** Bimmerfit-Hardwareumbau des Original-Rechners, **399 €** inkl. WLAN-Antenne, Software-Update, Lifetime-FSC für CarPlay + Karten, Funktionskontrolle (Einsendeservice, kein Remote). Quelle: https://www.bimmerfit.de/products/entrynav2-entrynav-evo-wlan-carplay-nachruestung
- Wichtig: Wireless CarPlay braucht zusätzlich 5-GHz-fähiges iPhone; bei 6,5"-Display bleibt es beim kleinen Format.

### 2.3 Android Auto

- Offiziell: BMW bot AA für F3x/EntryNav **nie** an (AA kam 2020 mit iDrive 7/MGU).
- Inoffiziell: Auf EntryNav2 (Alpine Linux, TI DRA72x) gibt es Berichte über **kabelgebundenes USB-AA** und CarPlay mit UART-/Audio-Nebenwirkungen (bimmerfest-Thread „Wired USB CarPlay/AA … dev ttyS0 Bluetooth UART wedge"). Das ist Frickel-/Anbieter-Ebene, kein Serienweg – vor Geldausgabe Kompatibilität schriftlich bestätigen lassen.

### 2.4 Falls doch 1st-Gen-EntryNav (ROUTE)

Dann gibt es **kein** CarPlay per Codierung/FSC. Optionen:
1. **NBT-EVO-Umbau** (HU_NBT2 + 8,8"-Display + WLAN-Antenne + FA/FDL-Codierung + FSC): CarPlay wireless, Vollbild, EVO-Karten, iDrive 6. Kosten je nach Teilemarkt grob 800–1.500 € + Codierung; Umbau kein Remote-Job (VIN-Umschreiben, FA, ggf. Display-Konfiguration).
2. **Android-Screen** (10,25" für F30/EntryNav, ~300–500 €) – eigenes System mit CarPlay/AA, Original-HU bleibt; Audio via AUX.
3. **CarPlay-MMI-Box** für EntryNav (falls verfügbar) – Einbau hinter HU, Original-Optik.

Quellen: f30-forum-Thread „Upgrade EntryEvo ID5 > NBT EVO" (https://www.f30-forum.de/forum/thread/15057-upgrade-entryevo-id5-nbt-evo-hu-display-validierungsweise/ – Thread-ID ggf. korrigieren), bimmerfit-Ratgeber F30-CarPlay.

### 2.5 Navigation/Karten (WAY) und andere FSC-Themen

| Feature | Weg | Kosten (marktüblich) | Voraussetzung |
|---|---|---|---|
| Karte „Road Map Europe WAY" 2025-2/2026 | USB + 20-stelliger VIN-FSC | ~30 € (Lifetime-FSC) | EntryNav2; USB-Stick, 20–40 min |
| CarPlay | FSC/Aktivierung | siehe 2.1/2.2 | EntryNav2 |
| Sprachsteuerung | FSC/SA-abhängig | anbieterabhängig | Mikro/SA 620 |
| BMW Apps/RTTI/BMW Live | nicht für EntryNav | – | nur NBT EVO |
| SLI (Verkehrszeichen) | Hardware + Codierung/FSC | – | KAFAS-Kamera (5AS/5AT/5DF) |
| A2DP/Erweitertes Bluetooth (6NS) | FA 6NS + Codierung; TCB/Combox-abhängig | 0 € DIY / ~50–100 € Codierer | 6NH-Fahrzeuge, TCB vorhanden |
| DAB+ | Hardware-Tuner + Codierung | 300–600 € | Hardware |

### 2.6 Freischaltungen im Detail (FSC/Backend/Preise) – Stand 2026

Marktpreise schwanken; „—" = keine belastbare Zahl. Wichtig: **CarPlay, SLI, 620, BMW Apps sind FSC-/Backend-Themen, keine FDL-Schalter.**

| Feature | Weg | Voraussetzung | Marktübliche Kosten | Risiko/Hinweise |
|---|---|---|---|---|
| CarPlay (EntryNav2/EntryEvo) | Remote-Aktivierung (USB-CarPlay) | EntryNav2, WAY-Navi oder Non-Nav, ENET+Laptop | ~241 € (BIMMER-REMOTE) | ❗kein WLAN nötig; kabelgebunden; nicht rückzahlbar; Händler-Update kann Aktivierung entfernen |
| CarPlay wireless (EntryNav2) | WLAN-HW + Antenne + FSC/Codierung | WLAN-Port am Rechner; sonst Hardware-Umbau | Antenne+FSC je Anbieter; Umbau **399 €** (Bimmerfit, inkl. Antenne/Software/Lifetime-FSC) | „Reine Codierung" reicht nicht, wenn WLAN-HW fehlt |
| CarPlay (NBT EVO, falls Umbau) | FSC (HU-gebunden) + FA 6CP + Codierung | NBT EVO ID5/ID6, 6AK, WLAN-Antenne (~40 €+Einbau) | Händler/Store 0–99 €; Drittanbieter 40–180 € | FSC VIN-/HU-gebunden; I-Step-Update kann Fremd-FSC entfernen |
| CarPlay Vollbild (8,8") | FDL (Fullscreen-Parameter) | CarPlay läuft, ID5/ID6 | 40–60 € oder DIY | Kein FSC; z. B. `CARPLAY_FULLSCREEN`; nach Update ggf. erneut setzen |
| Android Auto (NBT EVO) | inoffizieller Software-Eingriff (gepatchter HU-Stand) | NBT EVO, bestimmter NBTevo-Build, Android 11+/5 GHz | 120–200 € remote | BMW bot es nie an; build-abhängig, Update löscht es, keine Garantie |
| Sprachsteuerung (620) | FSC + FA 620 + Codierung | Mikrofon vorhanden | 100–150 € | Ohne FSC bleibt Menü grau |
| SLI (8TH) | FSC + Codierung | KAFAS High (5AS/5AT/5DF) verbaut | 129–199 € FSC | Ohne Kamera: Hardware 800 €+ – beim 316d unsinnig |
| BMW Apps (6NR) | FSC + FA 6NR + 6AK | NBT/NBT EVO | 80–150 € | Praktisch obsolet seit CarPlay; App-Ökosystem tot |
| RTTI (6AM) | Backend-Freischaltung (ConnectedDrive-Vertrag) | 6AK + ATM/TCB mit SIM | Abo ~50–80 €/Jahr (unsicher) | Ohne ATM/TCB keine Chance |
| Karte EVO (NBT) / WAY (EntryNav2) | FSC pro Release + USB | HU passend, USB ≥32 GB FAT32 | BMW 75–100 €; Drittanbieter 30–60 €; „Lifetime" 80–120 € | „Lifetime" ist Händler-Konstrukt, kein BMW-Produkt; falscher FSC bricht Update ab, HU bleibt heil |
| 6NH → 6NS (A2DP/USB/Office) | FA 6NS + FDL | NBT EVO (BT im HU) | 35–80 € | Kein TCB-/HU-Tausch nötig; bringt A2DP, zweites Telefon, Office |
| Video-in-Motion (NBT EVO) | FDL `SPEEDLOCK_X_KMH_MIN/MAX = 255` | NBT EVO ID4–ID6 | 0–30 € DIY | Kein FSC; §23 StVO; Update setzt zurück |
| DAB+ (654) | Hardware (bei NBT EVO HU-integriert → HU-Tausch) + Codierung | DAB-Antenne | 790–1.290 € Werkstatt | Kein reiner Codier-Job |
| HiFi (676)/Harman Kardon (688) | Hardware + VO-Codierung | Verstärker, LS, ggf. Kabelbaum | 400–900 € Teile + 50–150 € Codierung | Kein FSC |
| Standheizung (536) | Hardware + Codierung | Heizgerät, Pumpe, FB | 1.500–2.500 € | Kein FSC; größter Eingriff |
| DWA (302) | Hardware + Codierung | Sirene, Sensoren, ggf. Kabel | 400–800 € | Kein FSC; Vorverkabelung prüfen |

**Mythos „CarPlay ohne FSC":** Es gibt drei Dinge, die verwechselt werden: (1) BMW-Store/Backend-Aktivierung = regulärer FSC, nur bequem; (2) „ohne FSC" bei Drittanbietern = gepatchter/errechneter FSC bzw. Feature-Installer-Eingriff in die HU – funktioniert, ist aber kein Codierschalter, und ein I-Step-Update kann es entfernen; (3) FDL-Codierung allein = bei CarPlay unmöglich. Wer „CarPlay per Codierung" verkauft, meint (2) oder hat die HU getauscht.

**Wichtig zur Abgrenzung:** Die verbreitete Aussage „EntryNav kann kein CarPlay" gilt für die **1. Generation (ROUTE)**. Beim 2018er F31 steckt in der Regel **EntryNav2/EntryEvo (ENAVEVO, WAY)** – und dafür gibt es die oben genannten CarPlay-Aktivierungen. Erster Check bleibt die Kartenversion (WAY vs. ROUTE).

---

## 3. FDL-Codierungen (E-Sys) – Kategorien

Legende: ✅ = Parameter aus verifizierter Community-Quelle (drive2-Artikel, 2017/2015, F30) · ⚠️ = Funktion üblich, Parameterbezeichnung je I-Stand/CAFD abweichend · „HW" = Hardwarevoraussetzung.

### 3.1 Komfort / Schließen / Fenster / Spiegel

| Funktion | ECU | Parameter / Hinweis | Status |
|---|---|---|---|
| Start-Stopp standardmäßig aus | FEM_BODY (3023 TcMaster2) | `TCM_MSA_DEFAULT_OFF = aktiv` | ✅ |
| Start-Stopp merkt letzten Zustand | FEM_BODY (3023 TcMaster2) | `TCM_MSA_MEMORY = aktiv` | ✅ |
| Fenster schließt weiter bei offener Tür | FEM_BODY (3050 Pw_Client) | `FH_TUERAUF_STOP_MAUT = nicht_aktiv` | ✅ |
| Komfortschließen per Fernbedienung (Fenster/Dach) | FEM_BODY | Funktion `KOMFORTSCHLIESSUNG_FB`/`_PA` aktiv; je I-Stand | ⚠️ |
| Außenspiegel anklappen per FB/bei Verriegelung | FEM_BODY | ASP-Funktion; nur mit elektrisch anklappbaren Spiegeln (HW) | ⚠️ HW |
| Auto-Verriegeln bei Fahrtbeginn | FEM_BODY | Auto-Lock-Funktion; ggf. iDrive-Menü | ⚠️ |
| Begrüßungslicht/Welcome Light | FEM_BODY | `WELCOME_LIGHT`-Funktion | ⚠️ HW (LED) |
| Ambiente-Beleuchtung unabhängig vom Dimmrad | FEM (3070 LciMaster) | `Ambiente_Nachfuehrung = nicht_aktiv` | ✅ |
| Griff-/Türgrifflicht bei Rückwärtsgang | FEM (3070 LciMaster) | `OVT_BEI_RUECKFAHRLICHT = aktiv` | ✅ |
| Radio/Navi aus bei Türöffnung | FEM_BODY (3020) | `TCM_LOGIC_R_OFF_DOOR` | ✅ |
| Blinkerzyklen (Komfortblinker) | FEM_BODY | Blinker-Zyklen-Funktion; je I-Stand | ⚠️ |
| Gurtwarnung deaktivieren | Kombi/ACSM | Gurtwarnung-Parameter; je I-Stand | ⚠️ |
| Türentriegelung (Fahrer/alle) | FEM_BODY | Entriegelungslogik | ⚠️ |

### 3.2 Licht

| Funktion | ECU | Parameter | Status |
|---|---|---|---|
| DRL-Einstellpunkt im iDrive anzeigen | HU (3000 HMI) | `DAYDRIVING_LIGHT = standart` | ✅ |
| Rückleuchten als Tagfahrlicht | REM/REM_01 (3062 LceLampMapping1) | `MAPPING_TAGFAHRL_H_L_OUTPUT = sl_l`, `_H_R_ = sl_r`, `_H2_L_ = sl_2_l`, `_H2_R_ = sl_2_r` | ✅ |
| Kurvenlicht über Nebelscheinwerfer | FEM (3062/3066/3073) | `MAPPING_abbiegel_L/R_output = nsw_l/nsw_r`; `KL_ENABLE_LI/RE = KL_Ein`; `C_BLC_ENA/C_CLC_ENA = F30enable` | ✅ |
| Akustische Verriegelungsquittung | HU (3000) | `Acoustical_lock_confirm = aktiv` (setzt DWA/Hupe voraus) | ✅ |
| Coming/Leaving-Home-Zeiten | FEM_BODY | Zeit-Parameter | ⚠️ |
| Fernlichtassistent (5AC) Einstellungen | FEM/KAFAS | nur mit Kamera (HW) | ⚠️ HW |

### 3.3 Kombi / Anzeigen

| Funktion | ECU | Parameter | Status |
|---|---|---|---|
| Digitale Geschwindigkeit im BC | KOMBI (3000 Anzeige_Konfiguration) | `BC_DIGITAL_V = aktiv` | ✅ |
| Sportanzeigen (Leistung/Drehmoment im iDrive) | **HU_ENTRYNAV** (3000) | `EFF_DYN_SPORT_CID = aktiv`; für Einheiten `EFF_DYN_SPORT_UNIT = aktiv` | ✅ (auf EntryNav bestätigt) |
| M-Performance-Logo im Kombi | KOMBI (3000) | `BMW_LOGO = mpm` | ✅ nur 6WA/6WB |
| Sport-/M-Tacho | KOMBI | nur mit 6WA/6WB (HW) | HW |
| Reifendruck mit Werten | HU/Kombi | nur mit RDC (HW, SA 2VB) | HW |
| Speed Limit Info | HU/Kombi | nur mit KAFAS-Kamera + Codierung/FSC | HW |

### 3.4 iDrive / Headunit (EntryNav2-spezifisch)

| Funktion | ECU | Hinweis | Status |
|---|---|---|---|
| CarPlay | HU | FSC/Aktivierung (siehe 2.1/2.2) – kein FDL | ✅ |
| Sportanzeigen | HU_ENTRYNAV | siehe 3.3 | ✅ |
| Karten-Update WAY | HU | FSC + USB | ✅ |
| Startlogo/Startup-Emblem ändern | HU | `STARTUP_EMBLEM` (NBT-Namen; EntryNav je CAFD) | ⚠️ |
| Gong-Sound (z. B. i8) | HU | `SOUND_SIGNAL_SET = bmw_i` | ⚠️ |
| Lautstärke-Popup | HU | `VOLUME_POPUP_DISPLAY = aktiv` | ⚠️ |
| Video-in-Motion/DVD-frei | – | **entfällt** (kein DVD-Laufwerk) | – |
| Vollbild-CarPlay | – | **entfällt** bei 6,5"-Display | – |
| BMW Live/ConnectedDrive/Online | – | **entfällt** (nur NBT/NBT EVO) | – |
| A2DP/erweitertes Bluetooth | HU + FA 6NS | je TCB/Combox; testen | ⚠️ |

### 3.5 Klima

| Funktion | ECU | Parameter | Status |
|---|---|---|---|
| AUTO schaltet AC nicht ein | IHKA (3002) | `AC_NICHT_EIN_BEI_AUTO = aktiv` | ✅ |
| Umluft-/Klima-Memory | IHKA | je I-Stand | ⚠️ |

### 3.6 Motor / Getriebe

| Funktion | ECU | Parameter | Status |
|---|---|---|---|
| Start-Stopp (siehe 3.1) | FEM_BODY | TCM_MSA_* | ✅ |
| Segeln/Coasting | ICM/EGS/KOMBI/HU | `C_Segeln_vorhanden`, `segeln`, `SEGELN_ENABLE`, `EFF_DYN_SAILING`; **nur Automatik** | ✅ nur AT |
| Sport+ / Fahrerlebnisschalter | ICM/HU | je Ausstattung (2TB/HW) | ⚠️ HW |
| Getriebe-Software (Sport-Automatik) | EGS | Hardware + VO 2TB + Codierung/Flash | HW |

### 3.7 Sonstiges

| Funktion | ECU | Hinweis | Status |
|---|---|---|---|
| X-View-Menü (Kompass/Neigung/Verteilung) | HU | `X_VIEW`, `MOMENTDISTRIBUTION_MENU`, `COMPASS`; **nur xDrive sinnvoll – 316d ist RWD** | ✅ nur xDrive |
| Heckklappen-Funktionen (HKFM) | HKFM | `TASTER_FBD`, `SCH_TOEHKI`, `SCH_FBD`; nur Fahrzeuge mit el. Heckklappe (F10/F25 – beim F31 prüfen) | ✅ HW |
| Radio Weatherband | HU_CIC | `RADIO_WEATHERBAND` (nicht F31-relevant) | ✅ |
| Navi-Autozoom | HU_NBT | `NAVI_AUTOZOOM` (NBT – EntryNav ggf. nicht) | ⚠️ |

---

## 4. Was NICHT rein per Codierung geht (Hardware/FSC) – mit Aufwand und belegten Kosten

Aufwandskala: **A** = nur Codierung (<1 h) · **B** = + Anbauteile (<1 Tag) · **C** = + Steuergerät/FSC/Flash (1–2 Tage) · **D** = Karosserie-/Innenraumeingriff (wirtschaftlich meist unsinnig). Preise nur, wo belegt; sonst „—".

| Feature (SA) | Hardware nötig | Codierung/FSC | Aufwand | Belegte Kosten |
|---|---|---|---|---|
| ACC (5DF) | Ja: Radar, Halter, Kabel, MFA-Tasten (LCI teils nur ICM+Radar, ABS/DSC prüfen – unsicher) | FA 5DF, ICM/DSC/KOMBI/HU; FSC-Bedarf unsicher | D | ~5.000 € (Forumsangabe) |
| Spurhalteassistent (5AS/5AT) | Ja: KAFAS2, Scheibe, ECU, Kabelbaum; 5AT zusätzlich ACC-Radar | FA 5AS/5AT, KAFAS/ICM/HU, FSC | C–D | — |
| Spurwechselwarnung (5AG) | Ja: 2 Heck-Radarsensoren + Kabel; eigenes SA, **nicht** Teil von 5AS | FA 5AG, ICM/HU | C | — |
| Fernlichtassistent (5AC) | Nein, wenn KAFAS2 vorhanden; sonst FLA-Kamera im Spiegel | FA 5AC bzw. FDL | A–B | — |
| Speed Limit Info (8TH) | Ja: KAFAS2 + FSC; laut HowTo nur mit 6WA/6WB + Navi | FA 8TH, FSC | C | — |
| 6WA/6WB Kombi | Ja: Kombi; ab 6WA kein Kabelbaum, ab Basiskombi Kabel + Lichtleiter | FA, Kombi-Codierung, VIN/Diebstahlschutz | B–C | 6WB neu ~2.500 $ |
| Head-up-Display (610) | Ja: HUD-Einheit, HUD-Scheibe, Armaturenbrett mit Ausschnitt, Kabel, Sensor | FA 610, NBT+KOMBI, FEM | D | 600–700 € gebr. Armaturenbrett |
| Rückfahrkamera (3AG) / „Frontkamera" | Ja: Kamera + TRSVC + Kabel; „Frontkamera" ist KAFAS2, kein Einzelteil | FA 3AG, HU/TRSVC | B–C | — |
| PDC (507) | Ja: Sensoren, Kabel, ggf. Steuergerät | FA 507, HU/REM | B–C | — |
| DAB+ (654) | Ja: DAB-Tuner (HU-abhängig) oder FISTUNE-Modul | FA 654, HU | B–C | — |
| Alarmanlage (302) | Ja: Sirene, Innenraum-/Neigungssensor, Kabel | FA 302, CANS2/FZD | C | — |
| Standheizung (536) | Ja: Heizgerät, Pumpe, Kühlmittelkreis, FB | FA 536, IHKA/HU | D | — |
| Elektrische Sitze/Memory (459) | Ja: Sitze, Memory-Modul, Schalter, Kabel | FA 459, Sitzmodule | D | — |
| Anklappbare Spiegel (430) | Ja: Spiegel mit Motor, Schalter | FA 430, FEM | B | — |
| Ambientes Licht (563) | Ja: Lichtleiter/LED, Kabel | FA 563, FEM | C | — |
| Panoramadach (402) | Ja: Dachrahmen, Motor, Himmel | FA | D | — |
| Anhängerkupplung (235) | Ja: Kupplung, Trailer-Modul, Kabel | FA 235, REM/FEM | C | — |
| HiFi (676) / Harman Kardon (688) | Ja: Verstärker, Lautsprecher, Kabel | FA 676/688, HU | C | — |
| Sport-Automatik (2TB) | **Nein bei Automatik** (Schaltwippen = nur Lenkrad) | EGS (Minimum), FEM (Paddles), KOMBI/ICM (Sport+) | **A** | — |
| Lenkradheizung (248) | Ja: Lenkrad, Taster, Kabel | FA 248, FEM/IHKA | B | — |
| Sitzheizung (494) | Ja: Heizmatten, Kabel, Panel | FA 494, FEM/Sitzmodul | C | — |
| Komfortzugang (322) | Ja: Griffe mit Antennen/Sensoren, FEM/CAS, Schlüssel | FA 322, FEM/CAS | D | — |
| LED-/LCI-Scheinwerfer-Umbau | Ja: Scheinwerfer, FLE-Module, Kabel, ggf. Stoßfänger/Haube | FA, FLE/FEM; Lichtabnahme | D | — |

Zusätzlich gilt weiterhin: **Wireless CarPlay ohne WLAN-Hardware** = Hardware-Umbau (2.2); **CarPlay auf 1st-Gen-EntryNav** = nur HU-Tausch/Android-Screen; **BMW Apps/RTTI/BMW Live** = nur NBT EVO; **Video-in-Motion/DVD** = bei EntryNav ohne Laufwerk entfällt es; **6WA/6WB-Features (M-Logo, Öltemp., Sportanzeigen im Kombi)** = Hardware.

Merke: 5AS (Warnen/Bremsen) und 5AT (ACC Stop&Go + Spurhalteassistent) sind verschiedene Stufen; Spurwechselwarnung ist 5AG.

---

## 5. Tools & Ablauf

**ENET-Kabel:** RJ45-OBD auf Ethernet, CAT5, kein Billigkabel mit nur zwei Adern; Laptop mit Ethernet, Zündung an, Fahrzeug wecken (Tür auf/zu), E-Sys verbinden. Adapterqualität ist die häufigste Verbindungsfehlerquelle.

**E-Sys + Launcher PRO + psdzdata:** E-Sys = BMW-Werkstattsoftware; Launcher PRO (Drittanbieter) liefert Token/PIN und Premium-Funktionen (Versionskopplung beachten). psdzdata (SDP) enthält Codier-/Flash-Datensätze; „full" ist riesig, „lite" reicht meist. Regel: **psdzdata ≥ I-Step des Fahrzeugs**, sonst „CAFD not found" / „psdzdata too old".

**FA/VO vs. FDL:**
- FA (Fahrzeugauftrag) = Liste der SAs; VO-Codierung schreibt die Standarddatensätze aller betroffenen ECUs neu → alle FDL-Tweaks in diesen ECUs sind weg.
- FDL = einzelne Funktionen im CAFD (z. B. „TFL hinten aktiv"); nur diese Parameter ändern sich.
- Praxis: FA ergänzen → „Calculate FP" → ECUs codieren; Feintuning danach per FDL.

**I-Step/CAFD:** I-Step = Software-Integrationsstand (z. B. F020-18-07-500); CAFD = Codierdatensatz pro ECU. Beides muss zur psdzdata-Version passen; ein BMW-Update hebt den I-Step und entwertet alte psdzdata (nicht die Backups).

**BimmerCode/Carly:** App + zertifizierter Adapter; automatisches Backup je ECU; **keine** FA-/FSC-/Flash-Funktion; Expertenmodus für sicherheitsrelevante ECUs gesperrt; Headunit muss im Originalzustand sein, sonst verweigert die App (BCE-009); kritischer NBT-EVO-I-Step kann Komponentenschutz auslösen (BCE-010). Für Nachrüstungen (FA, FSC, Flashen) untauglich – nur Parameter.

**Backup vorher:** BimmerCode-Backup je ECU; mit E-Sys: FA lesen und als Text sichern, SVT/TAL speichern, NCD/CAFD je ECU kopieren, psdzdata-Version und I-Step notieren, alles auf zwei Medien.

**Typische Fehler:**
- Unterspannung: Ladegerät/Netzteil dran, Verbraucher aus – abbrechende Codierung ist der Klassiker.
- Zündung an, Motor aus, Türen zu; Start/Stop-Wiederholungen vermeiden.
- Falscher FA: SA eingetragen, Hardware fehlt → Fehlerspeicher, ECU codiert nicht durch.
- CAFD-Mismatch: psdzdata zu alt/falsch.
- HU-Softwarestand: NBT EVO mit Bug → Komponentenschutz.
- Codierung nach Update weg: FDL-Änderungen werden beim I-Step-Update überschrieben.
- Nach Codierung kurzzeitig Fehler im Kombi: Steuergerät rebootet, Zündung aus/an, Fehler löschen.
- Body-Controller hängt: 12-V-Batterie einige Minuten abklemmen.

**Rückrüstung:** Original-FA zurückschreiben und ECUs per VO codieren oder NCD-Backups zurückspielen; Hardware zurückbauen; vor Verkauf/Händlerbesuch Werkszustand.

---

## 6. Recht & Praxis (Deutschland)

- **§23 StVO (nicht StVZO):** §23 Abs. 1a erlaubt Unterhaltungselektronik nur mit kurzer Blickzuwendung; Videowiedergabe während der Fahrt ist unzulässig. Ausnahme nur bei vollständig ausgeschaltetem Motor; zulässig sind Rückwärtsfahren/Einparken bei Schrittgeschwindigkeit und fahrzeug-/verkehrsbezogene Infos (HUD). „Video-in-Motion" = Ordnungswidrigkeit, kein Betriebserlaubnis-Thema – bis etwas passiert.
- **§19 StVZO (Software-Klausel):** Softwareänderungen müssen Stand der Technik und amtliche Vorgaben beachten; nicht genehmigungspflichtige Erweiterungen (Komfort-Codierung) sind unkritisch. Genehmigungsrelevant sind Licht, Fahrwerk, Abgas, Assistenzsysteme. LED-Scheinwerfer ohne ABE/Einbauabnahme → BE erloschen, HU-Mangel.
- **HU/AU:** Codierte Parameter prüft der Prüfer normalerweise nicht; sichtbare/genehmigungsrelevante Umbauten (LED, AHK, Sitze, Standheizung) schon.
- **Versicherung:** Codierung allein beendet den Versicherungsschutz nicht; relevant wird Kausalität (freigeschaltete Funktion verursacht Unfall) – Leistungskürzung/Regress möglich; bei erloschener BE zusätzliches Regressrisiko (rechtliche Einschätzung, kein belegtes Urteil).
- **Garantie/Gewährleistung:** Premium-Selection-Bedingungen schließen Schäden aus, die durch technische Veränderung entstanden sind – „es sei denn, diese Veränderung war für den Schaden nicht ursächlich". Pauschales „Codierung = Garantie weg" ist zu pauschal; in den ersten 12 Monaten der Gewährleistung trägt der Händler die Beweislast für die Ursache.
- **Spuren:** I-Step, Ist-SVT/TAL und FA sind für ISTA/E-Sys sichtbar; abweichender FA fällt auf, FDL-Abweichungen sind per Datensatzvergleich prüfbar. Ob BMW dauerhaft Codier-Historien speichert, ist nicht belegt – kalkulierbar ist: der FA ist die auffälligste Spur.
- **Rückrüstbarkeit:** FA-basierte Codierung vollständig rückrüstbar; FDL über Backups; Hardware-Umbauten praktisch nicht wirtschaftlich.
- **Vorher dokumentieren:** Fotos aller Umbauten, FA als Text, I-Step, psdzdata-Version, NCD-Backups je ECU, Liste der geänderten FDL-Funktionen, Rechnungen, ABE/Teilegutachten – die einzige belastbare Beweislage bei Garantie, Versicherung und HU.
- **BMW-Update:** Händler-Update kann Codierungen/Freischaltungen überschreiben (besonders CarPlay/AA-Aktivierungen); vor Update Rücksprache.

---

## 7. Konkrete Prüfschritte für dein Auto

1. **Karte prüfen:** Navigation → Optionen → Navigationssystemversion: „WAY" = EntryNav2 (CarPlay möglich) / „ROUTE" = 1st Gen (nur Umbau).
2. **Softwarestand/USB:** Einstellungen → Software-Informationen fotografieren (Build); CarPlay-Anbieter brauchen das + VIN.
3. **WLAN-Port:** Beim CarPlay-Anbieter per VIN/HWEL prüfen lassen – entscheidet „nur Antenne + FSC" vs. „Hardwareumbau 399 €".
4. **Codier-Wunschliste** priorisieren (Empfehlung für 316d): Start-Stopp-Memory, Digitaltacho, Sportanzeigen (HU), TFL hinten, Abbiegelicht, Komfortschließen, Spiegel, Ambiente/Grifflicht, Gurtwarnung, Blinkerzyklen.
5. **Codierer/DIY:** ENET + E-Sys (DIY) oder BimmerCode (Komfort) – CarPlay/Maps als FSC-Service separat.

---

## Anhang A – Verifizierte FDL-Detailparameter (Master-Liste)

Quellen: davidpetric F3x-Cheat-Sheet (OCR), BimmerGuide, BimmerCode, Almaretto-XML, drive2, bmw-syndikat, f30post. ✅ = ECU + Abschnitt + Parameter belegt · ⚠️ = unsicher (Abschnitt/Name je I-Stand) · ❌ = kein FDL-Weg belegt. Parameter live im CAFD prüfen (CAFD-versionsabhängig).

### A.1 Komfort / Schließen / Fenster / Spiegel

| Funktion | ECU | FDL-Parameter (Abschnitt) | Wirkung | Voraussetzung | Status |
|---|---|---|---|---|---|
| Komfortschließen per FB | FEM_BODY | 3053 `KOMFORTSCHLIESSUNG_FB = aktiv` | Fenster/SHD schließen bei gehaltenem Zuknopf | FB; SHD optional | ✅ |
| Komfortöffnen per FB | FEM_BODY | 3053 `KOMFORTOEFFNUNG_FB = aktiv` | Fenster öffnen bei gehaltenem Aufknopf | — | ✅ |
| Komfort per Comfort Access | FEM_BODY | 3310 `KOMFORTSCHLIESSUNG_PA`, `KOMFORTOEFFNUNG_PA = aktiv` | Türgriff halten schließt/öffnet | SA 322 | ✅ |
| Startverzögerung weg | FEM_BODY | 3053 `KOMFORT_SCHLIESSEN = 00` (100-ms-Einheiten) | reagiert sofort statt ~1 s | — | ✅ |
| Fenster bei offener Tür | FEM_BODY/REM_01 | 3050 `FH_TUERAUF_STOP_MAUT = nicht_aktiv` | Fenster laufen weiter | — | ✅ vorne FEM, hinten REM |
| Spiegel anklappen bei Komfortschließen | FEM_BODY | 3110 `ASP_BEIKLAPPEN_BEI_KOMFORTSCHLIESSEN`, `ASP_AUSKLAPPEN_NACH_KOMFORTSCHLIESSEN = aktiv` | an-/ausklappen | SA 313 (meist mit 430) | ✅ sonst wirkungslos |
| Ausklapp-Geschwindigkeit | FEM_BODY | 3110 `ASP_GESCHWINDIGKEIT_AUTO_AUSKLAPPEN = 14` (20 km/h) / 28 (40) | Ausklappen ab Speed | SA 313 | ✅ |
| Spiegel-Absenkung Beifahrer | FEM_BODY | 3110 `ASP_BORDSTEINAUTOMATIK_DELTA` (Hex; Standard 5A) | Tiefe der Bordsteinabsenkung | elektr. Spiegel oder SA 459 | ✅ |
| Auto-Lock | FEM_BODY | 3040/3310 `CLM_SPEED_LIMIT_PIA_AUTO_LOCK = aktiv` | verriegelt während Fahrt | — | ⚠️ Abschnitt je I-Stand |
| Entriegeln bei Klemme 15 aus | FEM_BODY | 3040 `CLM_UNLOCK_KL15OFF_AFTER_PIA_AUTO_LOCK = aktiv` | öffnet nach Motor-aus | Auto-Lock aktiv | ✅ |
| Auto-Lock-Timeout | FEM_BODY | 3040 `CLM_TIME_PIA_LOCK_AT_TIMEOUT = 0C` (120 s) | verriegelt wieder ohne Türöffnung | — | ✅ |
| Radio aus bei Fahrertür | FEM_BODY | 3020 `TCM_LOGIC_R_OFF_DOOR = aktiv` | HU geht beim Türöffnen aus | — | ✅ |
| Heckklappe per FB schließen | HKFM | 3010 `SCH_FBD`, `SCH_TOEHKI`, `TASTER_FBD = aktiv` | FB/Taster schließt Klappe | elektr. Heckklappe (SA 316) | ✅ nur mit HW |
| Heckklappen-Verzögerung | FEM_BODY | 3040 `CLM_TIMEOUT_HK_SMO = 00` / `CLM_TIME_DELAY_BOOTLID = 00` | öffnet sofort | SA 322 | ✅ Namenswechsel |
| Hupe beim Verriegeln mit Motor an | FEM_BODY | 3040 `CLM_HORN_AT_SECURE = nicht_aktiv` | kein Hupen | — | ✅ |
| 4. FB-Taste belegen | FEM_BODY/FZD | 30D0 `RC_DEFAULT_IDG_4TH_BUTTON_SHORT/_MID/_LONG = 00…07` | Panik/Heckklappe/Follow-me-home | 4-Tasten-FB; DWA für Panik | ✅ |

### A.2 Licht

| Funktion | ECU | FDL-Parameter (Abschnitt) | Wirkung | Voraussetzung | Status |
|---|---|---|---|---|---|
| TFL hinten | REM_01 | 3062 `MAPPING_TAGFAHRL_H_L_OUTPUT = sl_l`, `_H_R_ = sl_r`; innen `_H2_L_ = sl_2_l`, `_H2_R_ = sl_2_r` | Rückleuchten mit TFL | LCI-Rückleuchten (US: 8TL) | ✅ |
| TFL-Modus | FEM_BODY | 3060 `TFL_MODUS = tfl_s` / `drl_s` | TFL an Lichtschalterstellung koppeln | — | ✅ |
| TFL-Menü im iDrive | HU_NBT/EVO | 3000 `DAYDRIVING_LIGHT = aktiv` (Default standard) | Checkbox „Tagfahrlicht" | HU_NBT/NBT_EVO | ✅ |
| TFL-Helligkeit | FEM_BODY | 3062 `MAPPING_TAGFAHRL_V_L_PWM_LEVEL_1`, `_R_ = 64` | 100 % statt 32 | Halogen/FEM-Ansteuerung | ✅ |
| Angel Eyes/Standlicht | FEM_BODY | 3062 `MAPPING_STANDL_V_L/R_PWM_LEVEL_1`, `MAPPING_PARKL_V_L/R_PWM_LEVEL_1` | Ring-Helligkeit | je Seite | ✅ |
| Abbiegelicht (NSW) | FEM_BODY | 3073 `C_CLC_ENA`, `C_BLC_ENA = aktiv`; 3066/3073 `KL_ENABLE_LI/_RE = KL_Ein`; 3062 `MAPPING_abbiegel_L/R_output = nsw_l/nsw_r` | NSW in Lenkrichtung | Nebelscheinwerfer | ✅ |
| NSW bleibt bei Fernlicht | FEM_BODY | 3060 `NSW_AUS_BEI_FL = nicht_aktiv` | NSW bleiben bei Lichthupe an | NSW | ✅ |
| NSW als Welcome Light | FEM_BODY | 3063 `MAPPING_NEBELSCHW_L/R_PART_OF_WL = Soft_On` (01) | NSW bei Entriegelung | NSW | ✅ |
| DWA-Quittung akustisch | HU + FZD/CANS2 | HU 3000 `Acoustical_lock_confirm = aktiv` | Menüpunkt + Piepton | DWA SA 302 | ✅ |
| Blink-Quittung Anzahl | FEM_BODY | 3060 `QUITTBLK_SICHERN_ANZAHL`/`QUITTBLK_ENTSCHAERFEN_ANZAHL = X-1` | Zahl der Blinkimpulse | — | ✅ |
| Fernlichtassistent-Schwellen | FEM_BODY | `C_HBA_ENA_V_HI/_LO`, `C_HBA_LHGWY_V_HI/_LO` (Hex km/h) | HBA aktiv ab/über, Highway | FLA/KAFAS | ✅ nur mit Kamera, blend-relevant |
| Coming/Leaving-Home-Dauer | — | — | — | — | ⚠️ kein belastbarer Parameter gefunden |

### A.3 Kombi / Anzeigen

| Funktion | ECU | FDL-Parameter | Wirkung | Voraussetzung | Status |
|---|---|---|---|---|---|
| Digitaltacho im BC | KOMBI | 3000 `BC_DIGITAL_V = aktiv` | digitale Geschwindigkeit im BC | L7_BASIS/L6 BO/CT_RD1 | ✅ |
| Reale Geschwindigkeit | KOMBI | 3000 `BC_V_KORREKTUR = nicht_aktiv` | unkorrigierte, GPS-nahe v | — | ✅ |
| Digitalwert über Zeiger | KOMBI | `DIGITAL_TACHO_ENABLE = kmh_kmh` | — | **nur 6WB** | ✅ |
| Kompass im BC | KOMBI | `KOMPASS_GRAPH_ENABLE = aktiv` | Kompasszeile | **nur 6WB** | ✅ |
| Lupenfunktion | KOMBI | `LUPE_DZM_ENABLE`, `LUPE_TACHO_ENABLE`, `KI_PIA_LUPENENABL` | Zeiger-Lupe | **nur 6WB** | ✅ |
| Leistungsanzeige DZM | KOMBI | `MOTORLEISTUNG_ENABLE = aktiv` | kW-Anzeige | **nur 6WB** | ✅ (nicht immer) |
| Schaltblitz | KOMBI | `SHIFT_LIGHTS_ENABLE = aktiv` | Shift-Light in Sport+ | **nur 6WB** | ✅ |
| M-Startlogo | KOMBI | 3000 `BMW_LOGO = mpm` | M-Performance-Logo | 6WA; 6WB via CT_RD1 | ✅ |
| Sportanzeigen (kW/Nm) | HU + KOMBI | HU 3000 `M_VEHICLE = aktiv`, 3009 `EFF_DYN_SPORT_UNIT`/`_CID = aktiv` | Menü + Skalen | HU_NBT/NBT_EVO; auf HU_ENTRYNAV möglich (drive2) – testen | ⚠️ Diesel teils ohne Zeigerausschlag |
| Sport+ im Menü | KOMBI | 3000 `FDS_MENUE_TEXT_1…4`, `FDS_MENUE_SIGNAL_1…4 = menue_4` | Sport+-Kachel | ICM-Pendant | ✅ |
| Reifendruck + Temperatur | HU | 3001 `RDC_SAFETY = aktiv`, `RDC_DRUCK_TEMP = druck_und_temperatur` | Werte im RDC-Menü | RDC (SA 2VB) | ✅ |
| SLI-Anzeige | KOMBI/HU | — | Tempolimit | SA 8TH + KAFAS bzw. Emulator | ⚠️ läuft über FA/FSC |
| BC-Autoreset | KOMBI | 3000 `BC_AUTORESET_ZEIT = 04` (4 h) / FF (nie) | Reset-Intervall | — | ✅ |
| Nachtdesign weiß | KOMBI | 3007 `DIM_NACHT_EIN = FF` | weiße Nachtoptik | 6WA/L7, CAFD-spezifisch | ⚠️ |
| Blinker im HUD | HU + KOMBI | 300C `HUD_TURNSIGNAL = aktiv` + KOMBI `BLINKER_HUD_ENABLE` | Pfeile im HUD | HUD SA 610 (nicht 6WB) | ✅ |
| Öltemperatur im BC | — | — | — | — | ⚠️ kein belegter Parameter |

### A.4 iDrive / HU / Audio / Video

| Funktion | ECU | FDL-Parameter | Wirkung | Voraussetzung | Status |
|---|---|---|---|---|---|
| Video-in-Motion (EVO) | HU_NBT_EVO | 3000 `VIDEO_HANDBRAKE`, `VIDEO_FRONT_LOCKED = nicht_aktiv`, `VIDEO_SPEEDLOCK_CONDITION = none`, `SPEEDLOCK_SPEEDVALUE_MIN/_MAX = nicht_aktiv`, `SPEEDLOCK_FREISCHALTMENU = aktiv`; 3006 `SPEEDLOCK_X_KMH_MIN/_MAX = FF` | Video während Fahrt | NBT EVO (SA 609) | ✅ danach Freischaltung im versteckten Menü **pro Zündung** |
| Video-in-Motion (NBT) | HU_NBT | 3000 `SPEEDLOCK_X_KMH_MIN/_MAX = FF`, `VIDEO_HANDBRAKE`, `VIDEO_FRONT_LOCKED = nicht_aktiv` | dito | HU_NBT | ✅ |
| Video/USB-Codecs | HU | 3000 `API_USB_VIDEO = both`, `ENT_CODEC_XVID/_OGG/_VCD = aktiv`, `ENT_MC_VIDEO_SUPPORT = aktiv` | USB-Filme | NBT/EVO | ✅ |
| Disclaimer weg | HU | 3001 `LEGAL_DISCLAIMER_TIME = 00`, `MACRO_CAM_LEGALDISCLAIMER = 00` | kein Hinweis | NBT/EVO | ✅ |
| Office/SMS volle Länge | HU | 3003 `PIM_Driving_Text_Length = whole_text` (EVO) / `PIM_Driving_Text = whole_text` (NBT); 3000 `SPEEDLOCK_TEXT_LENGTH` | ganze Nachricht | NBT/EVO | ✅ |
| Office ohne Speedlock | HU | 3000 `OFFICE_MESSAGES_SPEEDLOCK_CONDITION`, `SERVICES_MESSAGES_SPEEDLOCK_CONDITION = none` | Lesen während Fahrt | NBT/EVO | ✅ |
| CarPlay-Vollbild | HU_NBT_EVO | verbreitet `CARPLAY_FULLSCREEN` | 8,8″ voll | nur EVO ab bestimmter I-Stufe | ⚠️ Param nicht verifiziert |
| Bluetooth-Audio (A2DP) | HU | — | Streaming | 6NS/6AE | ⚠️ Param nicht verifiziert |
| Equalizer | HU | — | EQ-Menü | 676/688 (VO) | ❌ kein FDL |
| Kamera-Speedlocks | REM/PMA, TRSVC | 3203 `V_SCHWELLE_1/_2`, `D_SCHWELLE_1/_2 = FF`; TRSVC 3000 `SV_Activate_Speed_Limit`/`SV_Deactivate_Speed_Limit = FF` | Kamera bei jeder Speed | RFK/Side View | ✅ |
| Lautstärke-Popup/Max-Volume | HU | 3002 `VOLUME_POPUP_DISPLAY = aktiv`; `VOL_MAX_ON = 32` | Popup/Startlautstärke | NBT/EVO | ✅ |

### A.5 Fahrassistenz-Einstellungen (nur mit Hardware)

| Funktion | ECU | FDL-Parameter | Wirkung | Voraussetzung | Status |
|---|---|---|---|---|---|
| ACC-Default-Abstand | ICM | 3000 `C_Abstandsstufe_init = Stufe_1…4` | Startabstand | SA 5DF | ✅ |
| SPORT individualisierbar | ICM + HU | ICM 3000 `ICMKOD_B_SPORTINDIVIDUALISIERBAR = ein`; HU 3000 `Macro_fds = popup_and_config` | „SPORT konfigurieren" | — | ✅ |
| Sportlenkung | ICM | 3000 `ICMKOD_B_SPORTLENKUNG = aktiv` | straffere Lenkung | besser per 2TB-VO | ⚠️ |
| Blind-Spot-Aktivierung | ICM | 3000 `C_ZSW_Aktivierunggeschwindigkeit_Funktion_low = 20_kmh` | früher aktiv | SA 5AS/5AT | ✅ |
| TJA-Grenzen | ICM | 3000 `C_QalcgRel_v_Tacho_aktiv_kmh = 63`, `C_STA_Einschraenkung = 00` | Stau-Assistent bis 99 km/h | SA 5AR | ⚠️ F30 selten |
| LIM-Taste | KOMBI + ICM | KOMBI 3003 `SLD_ENABLE`; ICM `SLD_Funktion`, `C_Umschaltung_ACC_DCC`, `LDM_SET_Taste` | SET-Taste als Limiter | — | ✅ |
| Speller-Speedlock | HU_NBT_EVO | 3000 `SPEEDLOCK_SPELLER_INPUT = none_locked` | Eingabe während Fahrt | EVO | ✅ |

### A.6 Klima / Motor / Getriebe / Sonstiges

| Funktion | ECU | FDL-Parameter | Wirkung | Voraussetzung | Status |
|---|---|---|---|---|---|
| A/C-Status merken | IHKA | `MEMORY_OFF = aktiv` (3002 alt / 3003 neu) | A/C bleibt beim Neustart aus | IHKA VA01/VA02 | ✅ |
| Umluft merken | IHKA | `MEMORY_UMLUFT = aktiv` (3003) | letzte Umluftstellung bleibt | IHKA | ✅ |
| Start-Stopp default aus | FEM_BODY | 3023 `TCM_MSA_DEFAULT_OFF = aktiv` | ASS nach Start aus (in ECO PRO wieder aktiv) | — | ✅ |
| Start-Stopp Memory | FEM_BODY | 3023 `TCM_MSA_MEMORY = aktiv` | letzte Stellung bleibt | — | ✅ |
| Start ohne Bremse | FEM_BODY | 3310 `TCM_STARTLOCK_BRAKE = nicht_aktiv` | Startknopf ohne Pedal | — | ⚠️ sicherheitsrelevant |
| Segeln | FEM+HU+ICM+EGS | FEM 3310 `SEGELN_ENABLE`; HU 3000 `EFF_DYN_SAILING`; ICM `C_Segeln_vorhanden`; EGS `Segeln` | Leerlaufsegeln | nur Automatik | ✅ |
| Sport-Automatik 2TB | EGS/ICM/KOMBI | **VO-Codierung 205→2TB**, kein FDL | schnellere Schaltzeiten, Sport+ | nur Automatik/8HP | ✅ |
| Launch Control | EGS | 3000 `Applikation_LC`, `LC = aktiv` | LC verfügbar | 2TB | ✅ |
| Gurtwarnung aus | ACSM | 3000 `SeatBeltReminder_SBR_Fahrer/_Beifahrer = nicht_aktiv` (ältere Stände: `SBR_FA_GWF_SBR_FA`/`SBR_BF_GWF_SBR_BF`) | kein Gurtpiepen | — | ✅ |
| Gurt-Warndauer | ACSM | 3001 `GWF_SBR_WARNDAUER = 01` | Dauer in s | — | ✅ |
| Gurtstatus-Anzeige | ACSM | 3000 `Gurtzustandsanzeige_Fahrer_GWF_GZA_FA`, `..._Beifahrer_GWF_GZA_BF = nicht_aktiv` | Symbol aus | — | ✅ |
| Blinkerzyklen | FEM_BODY | 3060 `BLINZYKLEN_ANZAHL_TIPP = 02` (3×) / 03 (4×) | Komfortblinken | — | ✅ |
| Batterie-Typ | FEM_BODY | Parameter je I-Stand | AGM/Kapazität | nach Batterietausch | ⚠️ danach **Registrierung** per BimmerLink/ISTA zwingend |
| DME_B47 | DME | — | — | — | ❌ keine Komfort-FDL-Optionen |

### A.7 Hardware-/I-Stand-Fallen (wichtig für EntryNav2)

- **HU_ENTRYNAV:** kein Video-in-Motion, kein CarPlay-Vollbild, kein DVD → alle A.4-Video-Punkte entfallen.
- NBT-EVO-VIM: Freischaltung **pro Zündung** über verstecktes Menü, nicht dauerhaft; nach Update erneut prüfen.
- Abschnitte/Parameternamen wandern je I-Stand (`MEMORY_OFF` 3002↔3003, Kofferraum `CLM_TIMEOUT_HK_SMO`↔`CLM_TIME_DELAY_BOOTLID`, Blinker 3060 vs. G-Serie 3068/3069, `KOMFORT_*` 3053↔3310).
- 6WB-Parameter (`DIGITAL_TACHO_ENABLE`, `LUPE_*`, `SHIFT_LIGHTS_ENABLE`, Kompass, Leistung) fehlen im 6WA/Standard-CAFD → nur mit 6WB-Hardware.
- Ohne SA 313/322/459 laufen Spiegel-/Fenster-Optionen ins Leere; ASS kehrt in ECO PRO zurück; Batterie ohne Registrierung wirkungslos.
- Vor/nach dem Schreiben: NCD-Backup, Fehlerspeicher löschen, Funktion prüfen.

---

## Quellen (Auswahl)

- F30-FDL-Liste (Start-Stopp, Fenster, DRL, Video, Digitaltacho, TFL hinten, IHKA, Segeln, X-View, HKFM): https://www.drive2.ru/l/487569086562172962 und https://www.drive2.ru/l/7404145/
- Sportanzeigen auf HU_ENTRYNAV: https://www.drive2.ru/l/7404145/
- EntryNav2 (DRA72x/Alpine) Wired USB CarPlay/AA: https://www.bimmerfest.com/threads/bmw-entrynav2-alpine-linux-dra72x-wired-usb-carplay-aa-causes-dev-ttys0-bluetooth-uart-wedge-native-usb-audio-most-stream-alloc-question.1497889/
- CarPlay-Aktivierung EntryNav2 USB: https://bimmer-remote.com/products/bmw-mini-apple-carplay-activation-for-entrynav2-usb-version
- WLAN-Umbau EntryNav2 + CarPlay: https://www.bimmerfit.de/products/entrynav2-entrynav-evo-wlan-carplay-nachruestung
- WAY-Karten-FSC: https://tempadrive.com/de/fsc-codes/fsc-codes-way-maps
- EntryEvo→NBT-EVO-Umbau (Praxis/Teilenummern): https://www.f30-forum.de/forum/thread/15057-upgrade-entryevo-id5-nbt-evo-hu-display-validierung-vorgehensweise/
- BMW ROUTE/EntryNav-Karten: https://bimmercore.com/product/bmw-route-map-update/
- NBT-EVO-/AA-/CarPlay-Kosten Drittanbieter: https://tempadrive.com/de/remote-services
- Hardware-Retrofits/Kosten/Recht: f30-forum.de (KAFAS/SLI: thread/8769, ACC: thread/4892, HUD: thread/14636, 2TB: thread/14107), BimmerWorld 6WB, bimmercode.app (Codieroptionen/FAQ, BCE-009/010), §23 StVO (gesetze-im-internet.de/stvo_2013/__23.html), §19 StVZO (gesetze-im-internet.de/stvzo_2012/__19.html), g20-forum.de thread/6162 (Garantie/Premium Selection)
- FSC/Aktivierungen (Preise/Wege): bimmer-remote.com (EntryNav2 CarPlay), bimmerfit.de (F30-CarPlay-Ratgeber, EntryNav2-WLAN-Umbau), obdthink.com (CarPlay-Vollbild vs. FSC; Video-in-Motion), codingbimmer.com (SLI-FSC F30), makcoding.co.uk (NBTevo CarPlay/Fullscreen/6NS/VIM), tempadrive.com (Android Auto NBT EVO inoffiziell; WAY-FSC), bmw.de CarPlay-Vorbereitung (6CP ab 07/2016), askwert.com, junsun.de (CarPlay-Abo-Ende/Preisentwicklung)
