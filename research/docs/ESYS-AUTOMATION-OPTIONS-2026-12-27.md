# E-Sys-Automatisierung: Optionen und Entscheidungsvorlage (2026-12-27)

Stand: 2026-12-27. Entscheidungsvorlage, keine Implementierung. Autorisierung:
Auftrag des Seiten-Erstellers, Vollzugriff auf das eigene Projekt. Keine
Hardware, kein Fahrzeug, kein Frame an ein Fahrzeug gesendet.

**Entscheidung 27.12.2026:** Option C wird umgesetzt. Installer 0.9.1 fuehrt
den E-SYS-Weg im HUTR-Schritt mit drei Kontrollpunkten, ausdruecklicher
Bestaetigung nach Save/Code NCD, Hilfe-Link, E-SYS-Handbuch-Link und
kopierbarem Werkstattauftrag. Die Schritte und Grenzen stehen in
[ESYS-HUTR-GUIDE-EN.md](ESYS-HUTR-GUIDE-EN.md); eine E-SYS-Automatisierung
ist weiterhin nicht eingebaut.

> **Update 27.12.2026, installer 0.10.0 (owner decision):** The direct UDS
> coding path is now implemented, with post-write verification, a second
> read-only verification test and automatic restore from the coding backup;
> the install has a second service test and an automatic safety rollback.
> The automatic path is the primary two-click route in both labeled EXEs;
> E-SYS remains an optional manual fallback in the with-ESYS build, while the
> without-ESYS build is automatic-only. The owner explicitly directed that the
> private official EXEs include the L3/NCD coding keys so normal users do not
> need E-SYS or a key file. Both labeled keyed EXEs are tracked in the private
> repository under `dist/` and mirrored in AirDrop. The standalone
> `coding_keys.json` and the source ZIP contain no keys; the repository must
> remain private.
>
> This supersedes the historical "Nicht bundeln" recommendation in section
> 2.4 and the note that no automatic vehicle restore existed. The hardware
> gates below, especially Gate A3 (CPS acceptance and persistent commit) and
> Gate A4, remain open. No real-car coding run has been performed. See
> [REAL-HEADUNIT-TEST-0.10.0-EN.md](REAL-HEADUNIT-TEST-0.10.0-EN.md) and
> [INSTALLER-0.10.0-RELEASE-NOTES-EN.md](INSTALLER-0.10.0-RELEASE-NOTES-EN.md).

Zielgroesse: F31 EntryNav 1, `HU_ENTRYNAV`, SW `130.026.001`, CAFD `00000DED`,
HUTR in Coding-Gruppe 4 / `System_Adjustment`, NCD-Adresse `0x30040B`,
132-Byte-NCD-Signatur, BTLD `00001ABA`.

Belegstufen in diesem Dokument:

- **belegt**: statisch im Repo/PSdZData oder in einer Quelle nachvollziehbar.
- **plausibel**: durch Analogie oder Statik gestuetzt, nicht verifiziert.
- **ungetestet**: kein Hardware-, Fahrzeug- oder Echt-NCD-Lauf.
- **nicht verfuegbar**: im Container oder in den geprueften Quellen nicht vorhanden.

## 0. Ergebnis

- Fuer einen durchschnittlichen Nutzer ohne E-Sys ist heute **keine** Option
  sicher genug fuer eine vollautomatische Ein-EXE-Loesung.
- Kleinste sichere Zwischenloesung: **Option C** - HUTR durch E-Sys bzw. eine
  BMW-Codierwerkstatt setzen lassen; der Installer bereitet hoechstens die lokale
  NCD vor, sichert und fuehrt. E-Sys signiert und schreibt.
- Einzige E-Sys-freie Ein-EXE-Perspektive: **Option A** (direkte UDS-Codierung).
  Sie ist heute Forschungsstand: Session/Handshake, NCD-Signatur und CPS sind
  nicht ausreichend belegt; Schluessel duerfen nicht gebuendelt werden.
- **Option B** (E-Sys/PSdZData bundeln) scheidet fuer den Durchschnittsnutzer
  aus Groesse, Lizenz und fehlender Headless-Automatisierung aus.
- **Option D** (FLIC-Fallback) ist experimentell und hardware-gated; kein
  Standard.
- **Option E**: kein oeffentliches Dritt-Tool mit belegtem
  HUTR-/`System_Adjustment`-Support. BimmerCode und BimmerUtility bleiben
  Beobachtungskandidaten.

Hinweis zur Beleglage: Die Repo-Doks
[CARPLAY-GUIDE-EN](CARPLAY-GUIDE-EN.md) und
[obd2-enet-und-stock](obd2-enet-und-stock-2026-12-26.md) nennen fuer Coding
noch Session `0x60` und SecurityLevel `0x15`. Das ist durch
[NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md) korrigiert: **normale
NCD-Codierung liegt auf Level `0x01`, erwartete Session `0x41`; `0x60`/`0x15`
gilt fuer F028 und `2E 40 21`.** Der E-Sys-Ablauf (Read -> HUTR-Helfer ->
Save/Sign -> Code NCD -> DLT 3490) ist der vorgesehene Weg; ein erfolgreicher
Lauf auf einer realen HU ist in den Repo-Quellen nicht dokumentiert. Der
HUTR-Wert der Ziel-HU ist nicht gelesen.

## 1. Faktenlage

| Thema | Befund | Belegstatus | Quelle |
|---|---|---|---|
| HUTR | Byte `0x0B` in Coding-Gruppe 4 / `System_Adjustment`; `00` = Standard, `01` = Hybrid; in der NCD bei `0x30040B` | belegt (Statik/CAFD); Wert der Ziel-HU ungetestet | [NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md), [HUTR-INSTALLER](HUTR-INSTALLER-TECHNISCH-2026-12-27.md), [OBD2/ENET](obd2-enet-und-stock-2026-12-26.md) |
| CAFD / NCD | CAFD `00000DED`; Helfer akzeptiert nur diese; NCD ist ASCII-Motorola-S-record | belegt; Helfer nur mit synthetischen NCDs getestet | [HUTR-INSTALLER](HUTR-INSTALLER-TECHNISCH-2026-12-27.md), [ncd_hutr.py](../scripts/ncd_hutr.py) |
| Normales Coding-Gate | Gateway-Handler fuer SID `0x2E`, DIDs `0x3000..0x37FE`, verlangt exakt Level `0x01`; RID `0x0F01` (CheckCodingSignature) verlangt Level `0x01` | belegt (Statik); kein Hardwaretest | [NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md), [Gateway-Gate](gateway-gate-und-securityaccess-2026-12-24.md) |
| Ablauf-Hypothese | `10 03`, `10 41`, `27 01`/`27 02` (L3), `2E 3000..3007`, `31 01 0F 01`, `2E 37FE` (CPS), Neustart | plausibel / ungetestet | [NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md) |
| BTLD `00001ABA` Schluessel | L3-Key (sec_auth_l3, Selektor 3, Level `0x01`/`0x11`), L4-Key (sec_auth_l4, Selektor 4, Level `0x13`) und NCD-Key (sec_ncdkeys) entpackbar | frueher belegt; resource.jar und entschluesselte Keys nicht mehr im Container; Repo speichert keine Keys | [NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md) |
| Selektor-5-Key | nicht in PSdZData 4.63.11, E-Sys 3.40.0 oder geprueftem Public-Tooling | nicht verfuegbar; blockiert direkten F028-Start | [NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md) |
| NCD-Signatur | DID `0x3007`; Verifier-Callback `0x4A3AC`; Zuordnung zu BTLD-Modulus-Index 4 sowie genaue Digest-Abdeckung nicht gesichert | Key-Rolle plausibel, Signaturerzeugung ungetestet | [NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md) |
| CPS | DID `0x37FE`, 7 Byte, schliesst die Sequenz ab und setzt den Coding-State zurueck; E-Sys berechnet die CPS aus FA/VIN (`-fwl2Ncd`) | Existenz belegt; eigener Algorithmus unbekannt | [NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md), [E-Sys-Handbuch](https://bimmerguide.de/wp-content/uploads/2022/10/E-Sys_Manual_V22_06_ENG.pdf) |
| FLIC | Installer 0.7.0 kann `p.mp4` mit SSH-Pubkey bauen; Nachweis nur unter qemu mit `gst-launch`/`decodebin2`, nicht mit der Default-vmost-Kette, nicht auf Hardware | ungetestet; Hardware-Gate | [NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md), [CARPLAY-GUIDE-EN](CARPLAY-GUIDE-EN.md) |
| Public-Algorithmen | NBTcode (Apache-2.0) oeffentlich: PSdZ-Schluesselabruf, L3-Handshake und BMWSigVerify; gilt fuer NBT EVO/NBT original, nicht EntryNav 1 | belegt fuer NBT; Uebertragbarkeit plausibel | [NBTcode](https://github.com/FreZZZeR/nbtcode) |

## 2. Option A: Direkte UDS-Codierung ohne E-Sys

### 2.1 Wiederhergestellte Sequenz und Reichweite

Aus der Statik abgeleitet und vor einem Schreibtest zu bestaetigen:

```text
10 03
10 41
27 01 <4 Byte>                       -> 8-Byte-Seed
27 02 <132 Byte L3-Antwort>
2E 3000..3007                        -> geaenderte Gruppen + neue NCD-Signatur
31 01 0F 01                          -> CheckCodingSignature
2E 37FE <7 Byte>                     -> CPS
Neustart
```

**Belegt (Statik):** Die DID-Tabelle fuehrt `0x3004` als 150-Byte-Gruppe
`System_Adjustment`; HUTR liegt bei Byte `0x0B`. Fuer SID `0x2E` gilt Level
`0x01`; `0x0F01` prueft die 132-Byte-Signatur. Der fruehere Probe
`10 03` + `27 01` lief mit `7F 27 7F`, also wird die Session `0x03` den
SecurityAccess nicht anbieten; Session `0x41` ist die Erwartung, nicht
gemessen. Fuer Level `0x01` nennt die Leveltabelle drei Versuche, 8-Byte-Seed
und 132-Byte-Key ([NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md),
[Gateway-Gate](gateway-gate-und-securityaccess-2026-12-24.md)).

**Plausibel:** NBTcode implementiert fuer NBT EVO denselben Ablauf
(`10 03`, `10 41`, `27 01/02`, Datengruppen schreiben, Signatur zuletzt,
`31 01 0F 01`, `2E 37 FE`, Reset) und zeigt in `nbtcode/l3.py` die
L3-Formel `MD5(UserID4 || BTLD4 || seed8)`, rohe RSA-Signatur mit `e=3`,
132-Byte-Antwort mit Count-Prefix und Wort-Swap
([protocol.md](https://github.com/FreZZZeR/nbtcode/blob/main/docs/protocol.md),
[l3.py](https://github.com/FreZZZeR/nbtcode/blob/main/nbtcode/l3.py)). Das
passt zur F028-Formel `MD5(request4 || 00 00 1A BA || seed8)` aus
[f028-crypto](../research/f028-crypto/README.md). Die L3-Antwort fuer
EntryNav 1 ist damit naheliegend, aber nicht nachgewiesen.

**Ungetestet:** Session `0x41` mit `27 01/02` am fahrzeugnahen Gateway,
Antwort auf `2E`, Verhalten bei falscher Signatur, tatsaechliche Persistenz
der Aenderung im Linux-Pfad (`gateway RAM -> CODINGAPP_TASK -> codingappstub
-> /coding`).

### 2.2 Schluesselabruf und resource.jar

Der frueher benutzte Weg (laut [NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md) mit
eigenem PSdZData und einem E-Sys-3.40.0-`resource.jar`):

1. Aus `resource.jar` die beiden Logo-PNGs entnehmen. Sie tragen in den
   niedrigen zwei Bits der Pixel eine Passphrase-Liste: `bmw_mini_logo.png`
   den AES-Schluessel, `bmw_logo.png` den AES-CBC-Ciphertext.
2. Passphrase fuer die `pid` der `security/sec_security.lic` auslesen;
   Passwort = `HEX_UPPER(SHA1(passphrase))`; damit das PKCS#12 in
   `sec_security.lic` oeffnen. Darin liegt der E-SYS-Schluessel.
3. Aus `security/sec_keyreference.xml` die per `encKeyRef` benannte
   Session-Key-Daten nehmen, mit dem E-SYS-Schluessel RSA-entpacken.
4. Den Eintrag der BTLD (`btld-00001ABA`) in `sec_auth_l3.xml`,
   `sec_auth_l4.xml` bzw. `sec_ncdkeys.xml` mit AES-128-CBC (IV 0)
   entschluesseln; Ergebnis ist ein PKCS#8-RSA-Privatschluessel.

Die oeffentliche Referenzimplementierung steht in
[nbtcode/psdz.py](https://github.com/FreZZZeR/nbtcode/blob/main/nbtcode/psdz.py)
und [nbtcode/keys.py](https://github.com/FreZZZeR/nbtcode/blob/main/nbtcode/keys.py)
(Apache-2.0, keine BMW-Geheimnisse eingebettet). Fuer BTLD `00001ABA` sind
Eintraege in allen drei Security-Dateien vorhanden; der NCD-Eintrag traegt
`testKey="false"`. Die entschluesselten Schluessel aus der frueheren Analyse
und `resource.jar` sind im Container nicht mehr vorhanden (Suche 2026-12-27);
das Repo enthaelt keine Key-Dateien.

**Was in resource.jar steckt:** keine BTLD-Privatschluessel. Es liefert die
verschleierte Passphrase-Liste, mit der das PKCS#12 und damit der E-SYS-Key
geoeffnet werden. Die eigentlichen L3-, L4- und NCD-Privatschluessel liegen
in den PSdZData-Security-XMLs. Der Selektor-5-Key fehlt weiterhin.

**Ist resource.jar beschaffbar?** Als offizielle freie Einzeldatei nicht
gefunden. Sie ist Bestandteil der E-Sys-/PSdZ-Installation (Pfad laut
NBTcode: `PSdZ/bin/psdz/resource.jar`). Oeffentliche E-Sys-Pakete zirkulieren
in Foren, z.B. ein Thread mit `ESys_Setup-3.40.0_64bit-JDK11` (Login
erforderlich; [BinUnlock](https://binunlock.com/t/e-sys-colection-3-40-0-XX:XX:XX:XX:XX:XX-01.3547/)).
Das sind Rehosts ohne Lizenznachweis; sie wurden hier nicht geladen. Der
Algorithmus ist oeffentlich, die BMW-Datei selbst nicht frei.

**Aufwand:** mittel. Der Abruf ist mit oeffentlichem Code und wenigen
hundert Zeilen machbar, braucht aber eigene PSdZData plus `resource.jar`
und muss fuer BTLD `00001ABA` verifiziert werden. Fuer den
Durchschnittsnutzer ist das zu viel.

### 2.3 NCD-Signatur und CPS

**Kann man die NCD-Signatur mit dem `NCodSigKey` erzeugen?**
Mathematisch ja, wenn das Schema BMWSigVerify ist und die Digest-Abdeckung
feststeht. Fuer EntryNav 1 ist das heute **nicht belegt**:

- Der NCD-Key fuer BTLD `00001ABA` ist vorhanden und seine Rolle als
  E-Sys-Signierschluessel spricht fuer Modulus-Index 4. Die BTLD-Selektoren
  3/4/5 nutzen die Moduli 0/1/2; Index 4 hat dort keinen Zweig. Die Zuordnung
  des Verifiers `0x4A3AC` zu Index 4 ist daher **plausibel, nicht bewiesen**.
- Nicht geklaert ist, welche Bytes in welcher Reihenfolge und mit welchem
  Hash signiert werden. Fuer NBT EVO beschreibt NBTcode
  `MD5(Datengruppen 0x3000..0x300F)`, Signatur in `0x3010`; EntryNav 1 hat
  die Signatur in DID `0x3007` und sechs Coding-Gruppen. Eine Uebertragung
  ist nicht zulaessig, solange die Signatur einer vom Auto gelesenen NCD
  nicht bytegleich reproduziert ist.
- Ohne diese Reproduktion waere jede Signatur ein Blindflug.

**CPS:** Die 7-Byte-CPS in `2E 37FE` beendet die Sequenz. E-Sys berechnet
sie aus FA und VIN (Batch-Befehl `-fwl2Ncd` verlangt die VIN, um die CPS zu
berechnen; [E-Sys-Handbuch](https://bimmerguide.de/wp-content/uploads/2022/10/E-Sys_Manual_V22_06_ENG.pdf),
S. 214). Ein E-Sys-freier Algorithmus ist nicht bekannt. Ohne korrekte CPS
ist der Commit nicht belegt; die Statik zeigt nur, dass `0x37FE` den
Coding-State zuruecksetzt.

**CPS-Wiederverwendung als moegliche Abkuerzung:** NBTcode liest vor dem
Schreiben die aktuelle CPS per DID `0x37FE` und schreibt genau diesen Wert
zurueck; nur wenn sie `FF`-gefuellt ist, setzt es die letzten sieben
VIN-Zeichen. Fuer eine HUTR-Aenderung ohne VIN-/FA-Aenderung kann das
theoretisch genuegen. Ob EntryNav 1 die uebernommene CPS bei `2E 37FE`
akzeptiert und den Commit persistiert, ist aber nicht getestet. Gate A3
muss daher sowohl die Wiederverwendung der gelesenen CPS als auch einen
eigenen Algorithmus pruefen.

### 2.4 Bundling und Risiken

**Darf der Schluessel gebuendelt werden?** Eine Erlaubnis zur Weitergabe der
BMW-Schluessel wurde nicht gefunden. Sie stammen aus BMW-PSdZData; NBTcode
bettet bewusst nichts ein und verlangt die Dateien des Nutzers. Ein
oeffentliches EXE mit eingebetteten L3/NCD-Privatschluesseln waere
extrahierbar und wuerde BMW-Schluesselmaterial weitergeben; `resource.jar`
selbst ist BMW-Software ohne freie Lizenz. Fuer eine verteilte EXE bleibt
nur: Schluessel zur Laufzeit aus den Dateien des Nutzers ableiten oder
vom Nutzer mitgeben lassen. Beides ist fuer den Durchschnittsnutzer keine
Loesung. **Nicht bundeln.**

**Risiken:**

- Falsche Signatur oder falsche CPS: `0F01` bzw. `37FE` werden
  voraussichtlich abgelehnt; ob die Aenderung dann sicher verworfen wird,
  ist ungetestet.
- Falsche Session oder falscher Handshake: NRC; nach drei Fehlversuchen
  drohen Sperre (`0x36`) und Reset noetig.
- Teilweise `2E`-Schreibvorgaenge landen zunaechst im RAM; ein Abbruch kann
  einen inkonsistenten Coding-State hinterlassen. Ohne E-Sys-Backup und
  Wiederherstellungskonzept kein Schreibtest.
- Die Persistenz ueber den Linux-Commit-Pfad ist nicht verifiziert. Ein
  scheinbar akzeptiertes Coding kann nach Neustart zurueckfallen oder
  Fehlercodes erzeugen.
- Es gibt keine automatische Fahrzeug-Ruecknahme im Installer; das Backup
  muss vorher vorliegen und ein E-Sys-Restore-Weg bereitstehen.

### 2.5 Bewertung Option A

Technisch die einzige Option, die mittelfristig eine Ein-EXE ohne E-Sys
erfuellen koennte. Heute aber: Prototyp nicht gebaut, Signatur und CPS
offen, Session ungetestet, Key-Bundling nicht vertretbar, kein Hardwaretest.
**Empfehlung: nicht als Standard anbieten; als Forschungsziel erst nach den
Bench-Gates in Abschnitt 9.**

## 3. Option B: E-Sys und PSdZData bundeln oder automatisieren

### 3.1 Groesse, Abhaengigkeiten, Lizenz

- E-Sys ist eine Java-Desktolanwendung; die 3.40er-Linie ist Java-8-/JDK11-
  aera, 22.06+ nutzt Java 11, 26.x Java 17. Fuer Windows 11 und alte E-Sys-
  Versionen sind Java-Probleme dokumentiert (Haendlerangabe:
  [esysmax](https://esysmax.com/e-sys-connection-errors)). Laut
  OpenLauncher-Releases gibt es eine Linux-Variante von BMWs E-Sys; der
  OpenLauncher-Linux-Testbuild ist ausdruecklich ohne Fahrzeugtest
  ([OpenLauncher-Releases](https://github.com/shamair28/OpenCAFDMap/releases)).
- Groessen (Haendler-/Forenangaben, nicht selbst gemessen): E-Sys ca. 1 GB,
  PSdZData Lite ca. 10 GB entpackt, PSdZData Full 150 GB oder mehr
  ([esysmax PSdZData](https://esysmax.com/psdzdata)). Lokal im Container:
  `psdzdata` Full 4.63.11 entpackt 113 GB (`du -sh
  /workspace/PSdZData/extracted/psdzdata`). Eine einzelne EXE mit E-Sys
  plus PSdZData Lite ist damit nicht realistisch.
- E-Sys und PSdZData sind BMW-Software. Eine Lizenz zur Weitergabe im
  Installer wurde nicht gefunden. Oeffentliche Downloads sind Rehosts.
  PSdZData ist zudem versionsgebunden an die I-Step des Fahrzeugs.

### 3.2 Automatisierung

Das E-Sys-Handbuch dokumentiert Batch-Betrieb und viele Befehle, u.a.
`-readNcd`, `-generateNcd`, `-fwl2Ncd`, `-signNcd` und TAL-Ausfuehrung
(S. 198-219; [BimmerGuide](https://www.bimmerguide.de/e-sys-im-batch-mode/)).
Entscheidend:

- Der FDL-Editor ist eine GUI; beim Speichern wird die NCD automatisch
  signiert, mit BTLD-Auswahl (Handbuch S. 70). Fuer klassisches NCD 1.0
  (unser Fall, 132-Byte-Signatur) ist lokales Signieren der dokumentierte
  Weg; Secure Coding (NCD 2.0/3.0) braucht BMW-Backend-Login
  ([E-Sys NCD 2.0](https://esysmax.com/e-sys-ncd-2-0)).
- `-signNcd` signiert eine Liste fertiger NCDs. Das Handbuch stellt klar:
  "The NCDs must be complete (incl. CPS). Validation or modification of the
  NCD-files is no longer possible" (S. 215). Ein Batch-Befehl "verstecktes
  Byte aendern, CPS neu berechnen, signieren, Code NCD" ist nicht
  dokumentiert; die GUI bleibt fuer den Editier- und Schreibschritt.
- GUI-Automatisierung einer Java-Swing-Anwendung ist fragil; der
  HUTR-Installer-Baustein hat sie deshalb bewusst nicht eingebaut
  ([HUTR-INSTALLER](HUTR-INSTALLER-TECHNISCH-2026-12-27.md)).

**Headless-Ansatz mit E-Sys-Bibliotheken:**

- [bmw-ai-bridge](https://github.com/PolcioHubi/bmw-ai-bridge) betreibt einen
  Java-PSdZ-Worker, der NCD patchen und mit BTLD signieren kann. Es setzt
  E-Sys 22.06+ voraus; E-Sys 3.x (3.27-3.40) wird ausdruecklich nicht
  unterstuetzt. Live-Schreibvorgaenge sind nicht am Fahrzeug getestet, die
  Lizenz ist PolyForm Noncommercial. Es braucht weiterhin E-Sys und
  PSdZData.
- [esys-cli](https://github.com/Solarthis/esys-cli) ist Alpha; die native
  E-Sys-Anbindung wurde an 3.39.1 charakterisiert, native Programmierung ist
  nicht am Fahrzeug validiert, ein NCD-Editier-/Signierweg ist nicht
  dokumentiert.
- [OpenLauncher](https://github.com/shamair28/OpenCAFDMap) ist ein freier
  Launcher fuer lesbare Namen; kein Coding-Engine, E-Sys bleibt Pflicht.

### 3.3 Bewertung Option B

E-Sys selbst ist im manuellen Betrieb gereift, aber fuer den
Durchschnittsnutzer zu gross, lizenzrechtlich unklar und ohne stabile
Headless-Kette fuer genau diesen Ablauf. Selbst der E-Sys-Weg
"NCD bearbeiten -> Save -> Code NCD" ist mit dem versteckten HUTR-Byte auf
Hardware ungetestet. **Empfehlung: fuer den Durchschnittsnutzer ablehnen.**

## 4. Option C: Offline-NCD-Weg mit E-Sys/Werkstatt

### 4.1 Was heute existiert

[scripts/ncd_hutr.py](../scripts/ncd_hutr.py) und
[installer/hutr.py](../../installer/hutr.py) (`scan`, `prepare`, `restore`)
finden eine NCD im CAF-Ordner, pruefen CAFD `00000DED`, S-record-
Pruefsummen und den HUTR-Wert, sichern die Originaldatei, setzen Byte
`0x30040B` von `00` auf `01` und schreiben atomar. Die uebrigen Bytes,
insbesondere die Signaturgruppe, bleiben unveraendert. Der Installer sendet
keine Fahrzeugframes und enthaelt keine Schluessel.

Nach [HUTR-INSTALLER](HUTR-INSTALLER-TECHNISCH-2026-12-27.md) bestehen 9
Tests mit synthetischen S-Records. Die Tests nutzen keine echte NCD und kein
Fahrzeug.

### 4.2 Ablauf und offene Punkte

1. E-Sys: `Read coding data` fuer `HU_ENTRYNAV`; Original-NCD sichern.
2. Installer: NCD finden, HUTR anzeigen, bestaetigen lassen, Backup
   anlegen, HUTR auf `01` setzen.
3. E-Sys: FDL-Editor bzw. `Edit NCD` oeffnen, speichern (E-Sys signiert
   automatisch, BTLD `00001ABA` waehlen), dann `Code NCD`.
4. Neustart, DLT 3490 mit DUB-E100/AX88772B pruefen; nach dem Speichern
   erneut scannen, ob HUTR noch `01` ist.

**Belegt:** Das E-Sys-Handbuch beschreibt automatisches Signieren beim
Speichern (S. 70); der Helfer ist synthetisch getestet.
**Ungetestet:** ob der FDL-Editor den versteckten Byte-Wert beim Speichern
erhaelt und die NCD mit BTLD `00001ABA` neu signiert, ob `Code NCD` die HU
akzeptiert, ob HUTR `01` nach Neustart bleibt und DLT 3490 oeffnet.

### 4.3 Fuer wen und Erkennung/Fuehrung

Die Option setzt E-Sys oder eine Werkstatt mit E-Sys/PSdZData voraus. Fuer
einen durchschnittlichen Nutzer ist sie kein Selbstbedienungsweg, sondern
die sichere Zwischenloesung: Der Codierschritt bleibt bei jemandem, der
E-Sys bedienen und ein Backup wiederherstellen kann.

Automatische Erkennung und Fuehrung sind bereits angelegt: Suche in
`F31_ESYS_CAF`, `ESYS_CAF_DIR`, `C:/Data/CAF`, `C:/ESysData/CAF` usw.;
Anzeige von Pfad, Aenderungszeit, CAFD-Version, HUTR und Kandidatenzahl;
Bestaetigung vor Aenderung; Backup und SHA-256; kein "Coding geschrieben"-
Status, solange DLT 3490 nicht bestaetigt ist. Bei mehreren Kandidaten oder
abweichender Version abbrechen.

### 4.4 Bewertung Option C

Die kleinste sichere Zwischenloesung, weil E-Sys die kryptografisch
kritischen Schritte (CPS, Signatur, Schreiben) ausfuehrt und der Helfer
rein lokal arbeitet. Sie ist nicht E-Sys-frei und noch nicht mit echter NCD
belegt. **Empfehlung: als sofortige, ehrliche Route fuehren; vorher
Bench-Test C1.**

## 5. Option D: FLIC/HUTR=0-Fallback

### 5.1 Was er heute kann

Installer 0.7.0 kann eine `p.mp4` mit dem SSH-Pubkey des Installers bauen.
Der Besitzer spielt sie im Medienbrowser ab; die FLIC-Root-Stufe soll den
Key installieren und `sshd` starten; danach Adapter tauschen und der normale
SSH-Installationspfad folgt. Kein E-Sys, kein OBD2-Reset, kein DLT.

### 5.2 Beleglage und Hardware-Gate

Der End-to-End-Lauf ist nur unter qemu mit dem `gst-launch`/`decodebin2`-
Bench belegt ([CARPLAY-GUIDE-EN](CARPLAY-GUIDE-EN.md)). Laut
[NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md) nutzte dieser Lauf die
gst-launch-Variante, nicht die Default-vmost-Kette
(`g_uri_unescape_string`, `c_str`-Gadget `0xb4d84`, Kommando `0x197020`).
Der echte `libauxin-player`/MSD-Player kann Video-Pads ignorieren und den
FLIC-Stream nie bis EOS oder zum zweiten `playTrack` dekodieren. Vor jedem
Schreib-Payload ist eine harmlose FLIC-Probe auf der echten HU noetig. Auf
Hardware ist nichts gelaufen; auch das HMI/CarPlay selbst ist ungetestet.

### 5.3 Kann er HUTR=1 ersetzen?

Nur als Zugangsweg: Er aendert HUTR nicht und umgeht die Hybrid-Codierung.
Wenn er auf der konkreten HU zuverlaessig funktioniert, koennte er die
E-Sys-Abhaengigkeit fuer den Zugang vermeiden. Das ist heute nicht belegt.

### 5.4 Bewertung Option D

Experimentell, kein Standard. Risiken: Player haengt oder stuerzt ab, keine
Wirkung, wiederholtes Abspielen, keine Sichtbarkeit ohne seriellen Zugang.
**Empfehlung: als markierten Fallback behalten; nur nach bestandener
FLIC-Probe und Root-Stage auf einer Bench-HU bewerben.**

## 6. Option E: Weitere Tools und Wege

| Tool/Weg | Belegtes | HU_ENTRYNAV / SW 130.026.001 | HUTR / System_Adjustment | Bewertung |
|---|---|---|---|---|
| BimmerCode | F30/F31 unterstuetzt; Expert Mode; [Handbuch](https://bimmercode.app/manual/); Foren nutzen Expert Mode fuer HU_ENTRYNAV-Gruppen 3000/3001/3004 ([NAM-Thread](https://www.northamericanmotoring.com/forums/navigation-and-audio/332416-touch-controller-ecu.html), [F30-Thread](https://f30.bimmerpost.com/forums/showthread.php?t=1597044)) | Modell ja; SW-spezifisch nein; die F30-Funktionsliste nennt fuer Headunit-Funktionen nur HU_CIC/HU_NBT/HU_NBT_EVO ([BimmerCode F30](https://bimmercode.app/vehicles/f30/)) | kein oeffentlicher Beleg; Expert Mode ist ohne Support; kein Beleg fuer System_Adjustment | nicht belegt; Bench-Kandidat |
| BimmerUtility | Standalone-App fuer F/G/I; FDL-Editor offline; kostenpflichtige Lizenz; Secure Coding 2.0 eingeschraenkt ([BimmerUtility](https://www.bimmerutility.com/), [FDL-Editor](https://www.bimmerutility.com/fdl-editor), [Support](https://www.bimmerutility.com/support)) | F/G/I allgemein; kein HU_ENTRYNAV-spezifischer Beleg | kein HUTR-Beleg | nicht belegt; kostenpflichtig |
| BimmerCode Backup Editor (OpenCAFDMap) | bearbeitet BimmerCode-Backups bytegenau; **berechnet keine Signatur**; geaenderte Backups tragen die alte Signatur; ob BimmerCode beim Restore neu signiert, ist ungeprueft ([BC_EDITOR.md](https://github.com/shamair28/OpenCAFDMap/blob/main/docs/BC_EDITOR.md)) | setzt BimmerCode-Backup der HU voraus | kein Beleg | kein Signier-Orakel; nur Testidee |
| BimmerLink / bimmer-tool | Diagnose, Live-Daten, Service-Funktionen; kein Coding ([BimmerLink](https://bimmerlink.app/), [bimmer-tool](https://bimmer-tool.com/index.php/application/)) | nein | nein | ausgeschlossen |
| E-Sys Launcher PRO / E-Sys MAX / OpenLauncher | Start-/Namens-/Komforttools; E-Sys und PSdZData bleiben noetig ([OpenLauncher](https://github.com/shamair28/OpenCAFDMap), [E-Sys MAX](https://esysmax.com/)) | ueber E-Sys | keine bekannte HUTR-Funktion | kein Ersatz |
| NBTcode | NBT EVO + NBT original (QNX), Coding/HSFZ, Key-Recovery und Signatur oeffentlich; Apache-2.0 ([Repo](https://github.com/FreZZZeR/nbtcode)) | laut Scope nicht EntryNav 1 | nein | wertvolle Referenz fuer A |
| nbt-evo-toolkit | NBT EVO Reverse Engineering | nein | nein | nicht anwendbar |
| esys-cli | Alpha-CLI fuer externe E-Sys-Installationen; E-Sys-3.39.1-Anbindung charakterisiert; native Programmierung nicht am Fahrzeug validiert ([Repo](https://github.com/Solarthis/esys-cli)) | nicht getestet | nein | nicht reif |
| bmw-ai-bridge | PSdZ-Worker kann NCD patchen/signieren; E-Sys 22.06+; 3.x nicht unterstuetzt; Live-Coding nicht am Fahrzeug getestet; PolyForm Noncommercial ([Repo](https://github.com/PolcioHubi/bmw-ai-bridge)) | nicht fuer EntryNav 1 getestet | kein HUTR-Beleg | zeigt Machbarkeit mit E-Sys-Bibliotheken, kein Nutzerweg |

**BimmerCode-Backup-Signatur:** Wird ein bearbeitetes Backup in BimmerCode
zurueckgespielt, ist offen, ob BimmerCode die NCD neu signiert oder die
gespeicherten Bloecke unveraendert schreibt. Das ist ein moeglicher
Bench-Test mit einer risikoarmen Aenderung, aber kein belegter Weg zu HUTR.

**Carly und andere Consumer-Apps:** Kein HUTR- oder
System_Adjustment-Beleg gefunden; nicht naeher bewertet.

## 7. Vergleichstabelle

| Option | Voraussetzungen beim Nutzer | Groesse / Aufwand | Technische Reife | Belegstatus | Risiko | Empfehlung |
|---|---|---|---|---|---|---|
| A Direkte UDS | Laptop, ENET, PSdZData + resource.jar oder Schluessel; kein E-Sys | kleine EXE; Entwicklung mittel bis hoch | Prototyp nicht gebaut | L3/NCD-Keys frueher entschluesselt; Session/Signatur/CPS offen; kein HW-Test | hoch | Ziel nach Bench-Gates |
| B E-Sys bundeln | Windows/Java, E-Sys, PSdZData Lite, ggf. Backend | >10 GB; Automatisierung hoch | E-Sys manuell gereift; Automatisierung nicht | Batch-Doku vorhanden; kein Ein-Kommando-Edit/Sign/Code; Lizenz unklar | hoch | fuer Durchschnittsnutzer ablehnen |
| C Offline-NCD | E-Sys bzw. Werkstatt | klein; Helfer vorhanden | Helfer synthetisch getestet; Ablauf mit E-Sys/echter NCD ungetestet | Helfer-Tests belegt; E-Sys-Signatur im Handbuch belegt; kein HW-Test | mittel | kleinste sichere Zwischenloesung |
| D FLIC | USB-Stick, Medienwiedergabe, Adapter | Installer vorhanden | qemu-only; Hardware-Gate | qemu gst-Bench; Default-Kette nicht getestet | hoch | experimentell, nicht Standard |
| E Dritt-Tools | je nach Tool (App, Lizenz, Adapter) | variabel | kein HUTR-Nachweis | kein oeffentlicher HUTR-Beleg | mittel bis hoch | nicht empfehlen; beobachten |

## 8. Empfehlung

**Fuer den durchschnittlichen Nutzer ist heute keine Option sicher genug
fuer eine vollautomatische, E-Sys-freie Ein-EXE.** Das wird klar gesagt:
Option A ist vielversprechend, aber nicht schreibreif; Option D ist
experimentell; Option B ist zu gross und nicht lizenzierbar; Option E hat
keinen HUTR-Beleg.

**Kleinste sichere Zwischenloesung:** Option C, aber mit klarer
Aufgabenteilung. Der Nutzer geht zu einer BMW-Codierwerkstatt oder jemandem
mit E-Sys; dort wird Coding-Gruppe 4 / `System_Adjustment`, Byte `0x0B`
gelesen und bei `00` auf `01` gesetzt (mit vorherigem Backup). Der Installer
bereitet die NCD nur vor, sichert und fuehrt; er behauptet nicht, selbst
codiert zu haben. Der Helfer darf erst nach Bench-Test C1 als "funktioniert"
bezeichnet werden. Bis dahin ist auch er "experimentell, nicht auf Hardware
geprueft".

**Entwicklungsziel:** Option A, weil nur sie eine Ein-EXE ohne E-Sys
ermoeglichen wuerde. Voraussetzung sind die Bench-Gates in Abschnitt 9.
Option D kann parallel als experimenteller Zugangsweg geprueft werden, aber
nicht als Standard vermarktet. Bundling von E-Sys, PSdZData, resource.jar
oder BMW-Privatschluesseln wird nicht verfolgt.

## 9. Minimaler Testplan (Bench/Fahrzeug)

Voraussetzungen: Bench-HU (moeglichst passende SW; siehe offene Punkte),
stabile Spannungsversorgung, ENET-/OBD-Adapter, DUB-E100 oder AX88772B,
E-Sys mit eigener PSdZData zum Lesen/Sichern/Wiederherstellen. Vor jedem
Schreibtest: Original-NCD, FA, SVT und falls verfuegbar ein Dump sichern.
Keine Tests am rollenden Alltagsauto; keine Frame an ein Fahrzeug aus dem
Container.

### Gate 0: Baseline lesen (Pflicht fuer alle Optionen)

1. F101 lesen: SW `130.026.001`, BTLD `00001ABA`, CAFD `00000DED` und
   Version bestaetigen.
2. HUTR per E-Sys aus Gruppe 4 / `System_Adjustment` lesen; Wert
   dokumentieren (`00` oder `01`).
3. Original-NCD, FA, SVT sichern; DLT 3490 als geschlossen dokumentieren.

### Gate A1: Read-only-Protokoll (nur Option A)

1. `10 41` senden; positive Antwort pruefen.
2. `27 01 <4 Byte>` senden; 8-Byte-Seed pruefen.
3. `27 02 <132 Byte>` mit dem L3-Key bilden; positive Antwort pruefen.
   Bei Ablehnung/Fehlversuchen abbrechen, keine Wiederholung blind.
4. DIDs `0x3000..0x3007` lesen und mit der E-Sys-NCD vergleichen.
   **Keine Schreibframes in diesem Gate.**

### Gate A2: Signatur offline reproduzieren

1. Aus der vom Fahrzeug gelesenen NCD die 132-Byte-NCD-Signatur
   extrahieren.
2. Mit dem NCD-Key (`sec_ncdkeys`, BTLD `00001ABA`) und der vermuteten
   Digest-Abdeckung die Signatur lokal berechnen.
3. **Bytegleiche Reproduktion** ist Pflicht. Sonst zuerst `0x4A3AC`,
   Digest-Eingabe und Wort-Reihenfolge aufklaeren; kein Schreibtest.

### Gate A3: CPS reproduzieren oder verifiziert wiederverwenden

1. Die 7-Byte-CPS aus einer E-Sys-NCD bzw. einem Lesevorgang (`22 37 FE`)
   gewinnen.
2. Aus FA/VIN mit dem E-Sys-Batch (`-fwl2Ncd`) eine Vergleichs-CPS erzeugen.
3. Entweder einen eigenen CPS-Algorithmus nachweisen oder auf der Bench
   belegen, dass die unveraenderte, gelesene CPS bei `2E 37 FE` akzeptiert
   wird und der Commit einen Neustart ueberlebt (wie in NBTcode fuer NBT EVO).
   Ohne einen dieser Nachweise bleibt Option A blockiert.

### Gate A4: Identisches Coding schreiben

1. Dieselben Coding-Gruppen und dieselbe Signatur/CPS, die gelesen wurden,
   per `2E 3000..3007` schreiben, dann `31 01 0F 01`, dann `2E 37FE`.
2. Alle Antworten positiv? Neustart; NCD und DIDs erneut lesen; keine
   Fehlercodes erzeugen. Damit wird nur der Commit-Pfad getestet, nicht die
   HUTR-Aenderung.

### Gate A5: HUTR 00 -> 01

1. Backup bestaetigen; HUTR auf `01` setzen, Signatur und CPS neu berechnen.
2. Schreiben, `0F01` positiv, `37FE` positiv; Neustart.
3. HUTR erneut lesen: `01`; DLT 3490 mit DUB-E100/AX88772B offen?
4. Mindestens drei Kaltstarts; HUTR bleibt `01`; DTCs pruefen.
5. Danach Wiederherstellung testen: Original-NCD per E-Sys zurueck,
   HUTR `00`, HU weiter funktionsfaehig.

### Gate A6: Fehlerfaelle und Wiederherstellung

1. Falsche Signatur, fehlende CPS, falsche CAFD, falsche VIN: jeweils
   erwartete Ablehnung, keine dauerhafte Aenderung.
2. Drei-Fehlversuche-Sperre vermeiden; falls ausgeloest, nur mit bekanntem
   Reset-Weg weiterarbeiten.
3. Nach jedem Fehlversuch E-Sys-Restore der Original-NCD und
   Funktionspruefung.

### Gate C1: Echter NCD-Weg (Option C)

1. Echte NCD per E-Sys lesen; Helfer anwenden; E-Sys FDL-Editor/Edit NCD
   speichern (BTLD `00001ABA`).
2. Pruefen, dass die Signatur neu ist und HUTR `01` noch steht.
3. `Code NCD`, Neustart, HUTR lesen, DLT 3490 pruefen, Backup-Restore
   testen.

### Gate D1-D3: FLIC (Option D, nur Bench)

1. Harmlose FLIC-Probe im echten `vmostAuxInUSB`/MSD-Player: Erreicht der
   Stream EOS und den zweiten `playTrack`? Kein Schreib-Payload.
2. Erst danach Root-Stage mit Key-Installation und `sshd`.
3. Danach normaler SSH-Installationspfad inklusive Backup, Test und
   Rollback auf der Bench-HU.

## 10. Konkrete naechste Schritte

1. Widerspruch in der Doku bereinigen: `0x60`/`0x15` gilt fuer F028 und
   `2E 40 21`; normale NCD-Codierung nutzt Level `0x01` und Session `0x41`
   ([NEW-FINDINGS](NEW-FINDINGS-2026-12-27.md)). Das gehoert in die
   Wissensbasis und in die UI-Hinweise.
2. Option C als sofortige Route fuehren: UI sagt ausdruecklich, dass E-Sys
   oder eine Werkstatt den Codierschritt macht; Helfer nur nach Gate C1 als
   "funktioniert" bezeichnen.
3. Gate C1 zuerst auf einer Bench-HU durchfuehren. Dafuer eine eigene
   E-Sys-/PSdZData-Installation und eine echte NCD bereitstellen.
4. Fuer Option A: eigene PSdZData plus `resource.jar` verifizieren, die
   L3-/NCD-Keys lokal fuer BTLD `00001ABA` ableiten (nicht ins Repo, nicht
   in die EXE), einen Offline-Signaturpruefer bauen und Gate A2/A3
   abschliessen. Ohne diese Nachweise keine UDS-Schreibframes.
5. Gate A1 (nur lesen, sobald der L3-Key verfuegbar ist) und Gate A4
   (identisches Coding) auf der Bench; erst dann A5. Keine Schreibversuche
   ohne E-Sys-Backup und Restore-Plan.
6. `resource.jar`, E-Sys, PSdZData und BMW-Privatschluessel nicht bundeln;
   keine Dritt-Tool-Binaerdateien als Standard in die EXE aufnehmen.
7. Option D nur mit Bench-HU und harmloser FLIC-Probe weiterverfolgen;
   nicht als Standard ausliefern.
8. Vor jedem Einsatz die tatsaechliche Ziel-HU per F101 bestaetigen.
   [software-und-zugang.md](software-und-zugang.md) nennt fuer eine
   Kontakt-HU `130_008_003`, waehrend der Auftrag `130.026.001` setzt;
   die passenden 130_008-Bytes fehlen in PSdZData. Die SW der Ziel-HU muss
   vor dem ersten Schreibtest feststehen.

## 11. Quellen

### Repo und PSdZData

- [docs/NEW-FINDINGS-2026-12-27.md](NEW-FINDINGS-2026-12-27.md): Keys,
  Coding-Gate, NCD-Signatur, CPS, FLIC-Korrektur, fehlender Selektor-5-Key.
- [docs/HUTR-INSTALLER-TECHNISCH-2026-12-27.md](HUTR-INSTALLER-TECHNISCH-2026-12-27.md):
  Helfer, Ablauf, Tests, offene Hardwarepunkte.
- [research/f028-crypto/README.md](../research/f028-crypto/README.md):
  F028-Verifier, MD5/RSA-Aufbau, Moduli.
- [scripts/ncd_hutr.py](../scripts/ncd_hutr.py),
  [installer/hutr.py](../../installer/hutr.py),
  [installer/tests/test_hutr.py](../installer/tests/test_hutr.py): Helfer
  und synthetische Tests.
- [docs/CARPLAY-GUIDE-EN.md](CARPLAY-GUIDE-EN.md),
  [docs/obd2-enet-und-stock-2026-12-26.md](obd2-enet-und-stock-2026-12-26.md),
  [docs/gateway-gate-und-securityaccess-2026-12-24.md](gateway-gate-und-securityaccess-2026-12-24.md):
  Ausgangsstand; Gate-Aussagen gemaess NEW-FINDINGS korrigiert.
- [docs/btld-crypto-und-shadow-2026-12-25.md](btld-crypto-und-shadow-2026-12-25.md):
  BTLD-Moduli und Verifier-Kette.
- [docs/software-und-zugang.md](software-und-zugang.md): Hinweis auf
  Kontakt-HU mit `130_008_003`.
- `PSdZData`: `/workspace/PSdZData/extracted/psdzdata/security/sec_auth_l3.xml`,
  `sec_auth_l4.xml`, `sec_ncdkeys.xml`, `sec_keyreference.xml`,
  `sec_security.lic`; CAFD `swe/cafd/cafd_00000ded.caf.*`.
- `research/f028-crypto/analysis/moduli.json` und
  `extract_output.txt`: fuenf BTLD-Moduli, Selektoren.

### Web (abgerufen 2026-12-27)

- NBTcode: [Repo](https://github.com/FreZZZeR/nbtcode),
  [keys.py](https://github.com/FreZZZeR/nbtcode/blob/main/nbtcode/keys.py),
  [psdz.py](https://github.com/FreZZZeR/nbtcode/blob/main/nbtcode/psdz.py),
  [l3.py](https://github.com/FreZZZeR/nbtcode/blob/main/nbtcode/l3.py),
  [coding.py](https://github.com/FreZZZeR/nbtcode/blob/main/nbtcode/coding.py),
  [protocol.md](https://github.com/FreZZZeR/nbtcode/blob/main/docs/protocol.md).
- E-Sys-Handbuch V22.06:
  [PDF](https://bimmerguide.de/wp-content/uploads/2022/10/E-Sys_Manual_V22_06_ENG.pdf)
  (FDL-Editor S. 70; Batch/NCD S. 198-219; CPS S. 214; `-signNcd` S. 215).
- [BimmerGuide: E-SYS im Batch-Mode](https://www.bimmerguide.de/e-sys-im-batch-mode/).
- [BimmerCode Quick Start](https://bimmercode.app/manual/),
  [BimmerCode F30/F31](https://bimmercode.app/vehicles/f30/),
  [BimmerCode F30-Funktionsliste](https://bimmercode.app/vehicles/bmw/3-series-m3/f30/).
- [NAM: HU_ENTRYNAV-Coding mit BimmerCode/Expert Mode](https://www.northamericanmotoring.com/forums/navigation-and-audio/332416-touch-controller-ecu.html),
  [BimmerPost F30: HU_ENTRYNAV-Gruppen](https://f30.bimmerpost.com/forums/showthread.php?t=1597044).
- [BimmerUtility](https://www.bimmerutility.com/),
  [FDL-Editor](https://www.bimmerutility.com/fdl-editor),
  [Support](https://www.bimmerutility.com/support).
- [OpenLauncher/OpenCAFDMap](https://github.com/shamair28/OpenCAFDMap),
  [Releases inkl. Linux-Testbuild](https://github.com/shamair28/OpenCAFDMap/releases),
  [BC_EDITOR.md](https://github.com/shamair28/OpenCAFDMap/blob/main/docs/BC_EDITOR.md).
- [bmw-ai-bridge](https://github.com/PolcioHubi/bmw-ai-bridge),
  [esys-cli](https://github.com/Solarthis/esys-cli).
- [esysmax: PSdZData Lite/Full](https://esysmax.com/psdzdata),
  [NCD 2.0/secure coding](https://esysmax.com/e-sys-ncd-2-0),
  [E-Sys-Fehler/Java](https://esysmax.com/e-sys-connection-errors).
- [BinUnlock: E-Sys-3.40.0-Rehost](https://binunlock.com/t/e-sys-colection-3-40-0-XX:XX:XX:XX:XX:XX-01.3547/).

## 12. Restunsicherheiten

- Kein Hardware-, Fahrzeug- oder Echt-NCD-Test; alle Hardwareaussagen sind
  offen.
- `resource.jar` und die frueher abgeleiteten Schluessel fehlen im Container;
  der Schluesselabruf konnte hier nicht erneut ausgefuehrt werden.
- Die NCD-Signatur fuer EntryNav 1 ist nicht mit der NBTcode-Signatur
  gleichzusetzen; Digest-Abdeckung, Wort-Reihenfolge und Modulus-Zuordnung
  sind offen.
- Die CPS-Berechnung ist ungeloest.
- Die tatsaechliche SW der Ziel-HU (Auftrag: `130.026.001`; Kontakt-HU in
  der Doku: `130_008_003`) ist vor dem Test per F101 zu bestaetigen.
- Groessenangaben zu E-Sys/PSdZData stammen aus Haendler- und Forenquellen;
  lokal gemessen ist nur die entpackte PSdZData-Groesse von 113 GB.
- Lizenzfragen zu BMW-Software, PSdZData und Schluesseln sind keine
  Rechtsberatung; belegt ist nur, dass keine Weitergabeerlaubnis gefunden
  wurde.
- BimmerCode/BimmerUtility-Unterstuetzung ist nur ueber Foren und
  Herstellerseiten belegt, nicht am Fahrzeug; ein HUTR-Beleg fehlt.
