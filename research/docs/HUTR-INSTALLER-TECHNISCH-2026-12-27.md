# HUTR-Installer: technische Vorbereitung (2026-12-27)

Status: Vorbereitung fuer die spaetere neue UI. In diesem Schritt wurde nur
der Installer-Baustein `installer/hutr.py` samt Tests angelegt. `core.py`,
die HTTP-API, die aktuelle Web-UI sowie Bundle und EXE sind noch nicht
angepasst. Die Verdrahtung in die neue UI folgt, sobald diese vorliegt.

**Nachtrag 27.12.2026 (Version 0.9.0):** Die Verdrahtung ist inzwischen
erfolgt. `state["hutr"]`, die Aktionen `hutr_scan`/`hutr_prepare`/
`hutr_restore`, die optionale `path`-Uebergabe, die neue UI, `build_bundle.py`
und die EXE enthalten den Baustein. Die Abschnitte 5 bis 8 dieses Dokuments
beschreiben die urspruengliche Planung und sind insoweit historisch; der
aktuelle Stand und die Grenzen stehen in
[INSTALLER-0.9.0-RELEASE-NOTES-EN.md](INSTALLER-0.9.0-RELEASE-NOTES-EN.md).
Die E-Sys-Automatisierung bleibt offen; Optionen und Testplan stehen in
[ESYS-AUTOMATION-OPTIONS-2026-12-27.md](ESYS-AUTOMATION-OPTIONS-2026-12-27.md).

**Nachtrag 27.12.2026 (Version 0.9.1):** Der HUTR-Schritt ist eine gefuehrte
Drei-Schritt-Strecke mit ausdruecklicher Bestaetigung nach E-SYS Save und Code
NCD. Ein lokaler Re-Scan mit HUTR 01 verifiziert den Schritt nicht mehr
automatisch. Der Hilfe-Link `ESYS-HUTR-GUIDE-EN.md`, das E-SYS-Handbuch und
der Werkstattauftrag sind eingebaut; die Fuehrung unterscheidet Ein- und
Zwei-Port-Modus und verlangt keinen Neustart vor dem Installationslauf.

## 1. Ziel und Abgrenzung

Der Installer soll den sicherheitskritischen Teil der HUTR-Aenderung
uebernehmen:

- die von E-Sys gelesene NCD-Datei fuer die Headunit finden,
- sie pruefen und lokal sichern,
- HUTR von Standard (`00`) auf Hybrid (`01`) setzen,
- alle anderen Bytes unveraendert lassen,
- eine Wiederherstellung der Sicherung anbieten.

Der Baustein schreibt **nichts** auf die Headunit und sendet **keine**
Fahrzeug- oder Netzwerkframes. E-Sys bleibt fuer das Lesen der Codierung,
das Neu-Signieren beim Speichern und das Schreiben (`Code NCD`) zustaendig.
Eine GUI-Automatisierung von E-Sys ist nicht Teil dieses Bausteins.

Der Grund: E-Sys ist eine Java-GUI; ihre Batch-Funktionen decken nicht den
kompletten Ablauf "verstecktes Byte aendern, neu signieren, codieren" in
einer stabilen Kopfautomatik ab. Der Installer bearbeitet daher die lokale
NCD-Datei, die E-Sys anschliessend mit seinen eigenen Schluesseln signiert
und schreibt. Die verbleibenden E-Sys-Klicks muessen in der neuen UI klar
gefuehrt werden.

## 2. Ablauf fuer den Nutzer

1. In E-Sys `HU_ENTRYNAV` auswaehlen und **Read coding data** ausfuehren.
   E-Sys legt die NCD-Datei fuer CAFD `00000DED` im CAF-Ordner ab.
2. In der neuen Installer-UI den CAF-Ordner oder die NCD-Datei auswaehlen
   (leer lassen = automatische Suche). Der Installer ruft `hutr.scan`.
3. Der Installer zeigt Pfad, Aenderungszeit, CAFD-Version, Anzahl der
   Kandidaten und den aktuellen HUTR-Wert an. Der Nutzer bestaetigt.
4. Der Installer ruft `hutr.prepare`: Er legt eine Sicherung an und setzt in
   der NCD-Datei HUTR von `00` auf `01`.
5. In E-Sys: CAFD rechts anklicken -> **Edit NCD** / **Edit FDL** -> **Save**
   -> **Code NCD**. Beim Signieren gegebenenfalls Bootloader `00001ABA`
   waehlen.
6. Headunit neu starten. Mit einem DUB-E100/AX88772B am USB-Port und
   `192.0.2.2` pruefen, ob DLT `3490` offen ist. Erst dann ist Hybrid
   aktiv.

Wenn Schritt 5 oder 6 scheitert, kann der Installer mit `hutr.restore` die
urspruengliche NCD-Datei zuruecklegen; der Nutzer muss sie dann in E-Sys
erneut speichern und codieren. Die Wiederherstellung ist keine automatische
Fahrzeug-Ruecknahme.

## 3. Dateiformat und erlaubte Aenderung

E-Sys schreibt das NCD-Format als ASCII-Motorola-S-record:

- `S0` enthaelt CAFD-ID und Version.
- `S2`-Datensaetze enthalten die Coding-Gruppen; die Gruppe `3004` beginnt
  bei Adresse `0x300400`.
- HUTR ist Byte `0x0B` in dieser Gruppe, also Adresse `0x30040B`.
- HUTR `00` = Standard, HUTR `01` = Hybrid.

`installer/hutr.py` aendert ausschliesslich das Datenbyte an `0x30040B` und
berechnet die Pruefsumme genau des betroffenen S-Records neu. Das
S-record-Format, die CAFD-Kennung, die Version, alle anderen Gruppen und
insbesondere die Signaturgruppe bleiben unangetastet. Die eigentliche
Neusignatur erfolgt erst durch E-Sys beim Speichern.

Unterstuetzte CAFD: nur `00000DED`. Andere Module werden abgelehnt.

## 4. Backend-API (`installer/hutr.py`)

Die Datei ist reines Python (Standardbibliothek) und enthaelt keinen
Netzwerk-, SSH- oder Fahrzeugcode.

| Funktion | Aufgabe | Ergebnis |
|---|---|---|
| `empty_state()` | Leerer UI-/Backend-Zustand | Status-Dictionary |
| `inspect_ncd(path)` | NCD lesen und validieren | Pfad, CAFD, Version, HUTR, Groesse, mtime; wirft `HutrError` bei ungueltiger Datei |
| `scan(search=None)` | NCD suchen und pruefen | Status `found` oder `error`, Pfad, HUTR, `candidates`, `modified` |
| `prepare(path_value=None, state=None, backup_dir=None)` | HUTR auf `01` setzen | Status `edited`, `already_hybrid` oder `error`, Backup-Pfad, SHA-256 |
| `restore(path_value=None, state=None, backup_dir=None)` | Urspruengliche NCD zurueckkopieren | Status `restored` oder `error` |

Statuswerte: `idle`, `found`, `edited`, `already_hybrid`, `restored`,
`error`.

Wichtige Zustandsfelder:

```text
status, error, message, path, cafd, version, hutr, candidates,
modified, backup, original_sha256, edited_sha256,
scanned_at, prepared_at
```

### Suche

`scan` akzeptiert:

- einen Dateipfad zu einer `.ncd`,
- einen CAF-Ordner (rekursive Suche nach `.ncd`),
- `None` fuer die automatische Suche.

Automatische Suchorte (erster vorhandener Treffer):

```text
F31_ESYS_CAF, ESYS_CAF_DIR (Umgebungsvariablen)
C:/Data/CAF
C:/ESysData/CAF
C:/E-Sys/Data/CAF
C:/EC-Apps/ESG/E-Sys/Data/CAF
~/ESysData/CAF, ~/Data/CAF, ~/.ESysData/CAF
```

Bei mehreren gueltigen CAFD-`00000DED`-Dateien wird die zuletzt geaenderte
gewaehlt; die Anzahl der Kandidaten steht in `candidates`. Die neue UI muss
diesen Pfad und `modified` sichtbar machen und bei mehr als einem Kandidaten
eine Bestaetigung verlangen.

### Sicherheitsverhalten

- Falsche CAFD, fehlende Zieladresse, falsche S-record-Pruefsumme oder ein
  HUTR-Wert ausserhalb von `00`/`01`: Abbruch ohne Dateiaenderung.
- Vor jeder Aenderung wird die Originaldatei nach
  `<Installer-Datenordner>/backups/` kopiert.
- Schreiben erfolgt in eine temporaere Datei und dann atomar per
  `os.replace`. Ist die Datei von E-Sys gesperrt, bleibt das Original
  unveraendert; der Fehler nennt die Ursache, die Sicherung bleibt erhalten.
- Nach dem Schreiben wird die NCD erneut geprueft: HUTR muss `01` sein.
- `restore` sichert die aktuell im CAF-Ordner liegende Datei zusaetzlich,
  bevor die alte Sicherung zurueckkopiert wird.
- Keine privaten Schluessel, keine Zugangsdaten, keine Netzzugriffe.

## 5. Einbindung in `core.py` (wenn die neue UI da ist)

Dies ist der vorgesehene Code, noch **nicht** eingebaut:

```python
try:
    import hutr as hutrmod
except ImportError:
    from . import hutr as hutrmod

# in empty_state()/initial_state():
"hutr": hutrmod.empty_state(),

# in ACTION_LABELS:
"hutr_scan": "Find E-Sys coding file",
"hutr_prepare": "Set HUTR to Hybrid",
"hutr_restore": "Restore original NCD",
```

Vorgesehene Action-Handler:

```python
def _act_hutr_scan(self, params: Dict[str, Any]) -> None:
    path = str(params.get("path") or "").strip() or None
    state = hutrmod.scan(path)
    with self.lock:
        self.state["hutr"] = state
    if state["status"] == "error":
        self.log("HUTR: " + state["error"], "ERROR")
        raise InstallerError(state["error"])
    self.log("HUTR: " + state["message"])

def _act_hutr_prepare(self, params: Dict[str, Any]) -> None:
    path = str(params.get("path") or "").strip() or None
    with self.lock:
        previous = copy.deepcopy(self.state.get("hutr") or {})
    state = hutrmod.prepare(path, previous, self.data_dir / "backups")
    with self.lock:
        self.state["hutr"] = state
    if state["status"] == "error":
        self.log("HUTR: " + state["error"], "ERROR")
        raise InstallerError(state["error"])
    self.log("HUTR: " + state["message"])

def _act_hutr_restore(self, params: Dict[str, Any]) -> None:
    path = str(params.get("path") or "").strip() or None
    with self.lock:
        previous = copy.deepcopy(self.state.get("hutr") or {})
    state = hutrmod.restore(path, previous, self.data_dir / "backups")
    with self.lock:
        self.state["hutr"] = state
    if state["status"] == "error":
        self.log("HUTR: " + state["error"], "ERROR")
        raise InstallerError(state["error"])
    self.log("HUTR: " + state["message"])
```

`start_action`/`_worker` in `core.py` finden die Handler automatisch ueber
`_act_<name>`. Fuer Demo-Zustand (`--demo`) muessen die drei Handler einen
realistischen Fake-Zustand liefern (z.B. `path="C:/Data/CAF/CAFD_00000DED..."`,
`hutr=0/1`) und duerfen keine Datei anfassen.

## 6. HTTP-API

`installer/f31_carplay_installer.py` muss neben `password` auch `path`
weiterreichen:

```python
if "path" in body and isinstance(body["path"], str):
    params["path"] = body["path"][:4096]
```

Die UI sendet:

```json
{"action": "hutr_scan", "path": "C:/Data/CAF"}
{"action": "hutr_prepare", "path": "C:/Data/CAF/CAFD_00000DED_....ncd"}
{"action": "hutr_restore"}
```

`path` ist optional. Ohne `path` wird automatisch gesucht bzw. beim
Preparen der zuletzt gefundene Pfad aus `state["hutr"]["path"]` benutzt.

## 7. Vorgaben fuer die neue UI

Die UI muss mindestens:

1. Vor dem Scannen erklaeren: zuerst E-Sys `Read coding data` fuer
   `HU_ENTRYNAV`; der Installer aendert nur die lokale NCD-Datei.
2. Ein optionales Pfadfeld (CAF-Ordner oder `.ncd`) und die Aktionen
   `Find E-Sys coding file`, `Set HUTR to Hybrid`, `Restore original NCD`
   anbieten.
3. Nach `scan` Pfad, Aenderungszeit, HUTR (`Standard`/`Hybrid`),
   CAFD-Version und Kandidatenzahl anzeigen. Bei mehr als einem Kandidaten
   vor dem Aendern bestaetigen lassen.
4. Vor `prepare` eine klare Bestaetigung zeigen; nach `prepare` den
   Backup-Pfad und die beiden Hashes anzeigen.
5. Nach `edited` die E-Sys-Schritte sichtbar fuehren:
   **Edit NCD/Edit FDL -> Save -> Code NCD**, Bootloader `00001ABA` falls
   gefragt, danach Neustart und DLT-`3490`-Test.
6. Nach dem E-Sys-Save erneut `hutr_scan` anbieten, um zu pruefen, dass
   HUTR noch `01` ist.
7. Den Status nicht als "Coding geschrieben" oder "SSH aktiv" bezeichnen.
   Der Installer hat nur die lokale NCD vorbereitet.
8. Bei Fehler den genauen Modultext anzeigen und die Datei unangetastet
   lassen; keine automatischen Wiederholungen.

## 8. Build und EXE

Beim Einbau in die neue UI:

- `installer/build_bundle.py`: `copy(HERE / "hutr.py", build / "hutr.py")`
  und `"hutr.py"` in die Pflichtliste von `validate_bundle` aufnehmen.
- Der Standalone-EXE-Build muss `hutr.py` mit Cython als `.pyd` uebersetzen
  und in das Staging aufnehmen (gleiches Muster wie `obd.py`/`flic.py`).
- `APP_VERSION`, Bundle-`VERSION.txt`, README und Release Notes
  aktualisieren.
- Erst danach ZIP und EXE neu bauen.

Derzeit sind weder `build_bundle.py` noch der EXE-Build angepasst. Das ist
Absicht: Die neue UI und ihre finale Verdrahtung werden zuerst erwartet.

## 9. Tests

Angelegt: `installer/tests/test_hutr.py`. Getestet mit synthetischen
S-Records:

- Lesen und Erkennen von CAFD `00000DED`, Version und HUTR.
- Aendern von `00` auf `01`; andere Gruppen und die Signaturgruppe bleiben
  bytegleich.
- Sicherung der Originaldatei und deren unveraenderter Inhalt.
- Idempotenz bei bereits gesetztem HUTR (`already_hybrid`).
- Ablehnung fremder CAFD, defekter Pruefsummen und unerwarteter HUTR-Werte.
- Auswahl der neuesten NCD bei mehreren Kandidaten.
- Wiederherstellung der Originaldatei inklusive zusaetzlicher Sicherung.

Ausfuehrung:

```bash
python3 installer/tests/test_hutr.py -v
```

Ergebnis am 2026-12-27: 9 Tests, alle bestanden. Die Tests verwenden keine
echte NCD und kein Fahrzeug.

## 10. Offene Punkte vor Hardware-/Coding-Einsatz

1. E-Sys-Test auf einer Bench: Wird das geaenderte Byte beim `Save` im
   FDL-Editor erhalten und die NCD mit Bootloader `00001ABA` neu signiert?
2. Wird die neue NCD von der Headunit akzeptiert (`Code NCD`), bleibt HUTR
   `01` nach Neustart, und oeffnet DLT `3490`?
3. Verhalten bei gesperrter NCD-Datei (E-Sys geoeffnet) auf Windows.
4. Erst wenn diese Punkte belegt sind, darf die UI den Ablauf als
   funktionierend darstellen. Bis dahin bleibt der Status "experimentell,
   nicht auf Hardware geprueft".
5. Fuer eine spaetere Vollautomatisierung ohne E-Sys waere eine direkte
   UDS-Codierung notwendig; dafuer sind Session und NCD-Signatur noch nicht
   ausreichend verifiziert und nicht Teil dieses Bausteins.
