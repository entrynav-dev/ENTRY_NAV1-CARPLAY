> **Publication note (2027-01-01):** The cleartext password, DES hash and
> other credential values from this document are redacted in the published
> archive and are not reproduced here. The operational finding (root login
> credential verified for the named rootfs versions, DES-crypt hash) is kept
> without the secret. See [../SANITIZATION.md](../SANITIZATION.md).

# Verifiziertes Root-Passwort der EntryNav-1-Headunit

Stand: 2026-12-26
Quelle: Besitzerangabe, gegen den bekannten DES-Hash geprueft.

## Ergebnis

- Benutzer: `root`
- Klartextpasswort: `[REDACTED-ROOT-PASSWORD]`
- DES-crypt-Hash: `[REDACTED-ROOT-HASH]` (Salt `/i`, 13 Zeichen)
- Status: **verifiziert**. `crypt.crypt("[REDACTED-ROOT-PASSWORD]", "/i")` liefert exakt `[REDACTED-ROOT-HASH]`.
- Gueltig fuer die Rootfs 130.016.001 und 130.026.001 mit diesem Hash. Der alte
  Stand 010.006.019 hat einen anderen Root-Hash; dort ist `[REDACTED-PASSWORD]` als Klartext
  dokumentiert.

Das ist **kein Hash**, sondern das Klartextpasswort. Es darf nicht als
"encrypted hash" bezeichnet werden.

## Einbau in den Installer

- Konstante in `installer/core.py`:
  `KNOWN_ROOT_PASSWORD = "[REDACTED-ROOT-PASSWORD]"` und `KNOWN_ROOT_HASH = "[REDACTED-ROOT-HASH]"`.
- `AccessManager.acquire()` probiert zuerst den Installer-Schluessel. Ist SSH 22
  offen und der Schluessel nicht installiert, wird das bekannte Passwort
  automatisch geprueft. Bei Erfolg installiert der Installer seinen Schluessel
  und arbeitet danach schluesselbasiert weiter; das Passwort wird nicht
  gespeichert und nicht geloggt.
- Der bisherige manuelle Passwortdialog bleibt als Fallback, falls das bekannte
  Passwort nicht akzeptiert wird.
- **Grenze:** Das Passwort oeffnet SSH 22 nicht. Bei HUTR=0 (SSH und DLT
  geschlossen) ist weiterhin der FLIC-Trigger bzw. ein anderer Zugangsweg
  notwendig. Es vereinfacht nur den Login, sobald SSH erreichbar ist.

## Nachweis

```python
import crypt
assert crypt.crypt("[REDACTED-ROOT-PASSWORD]", "/i") == "[REDACTED-ROOT-HASH]"
```

Zusaetzlich: `installer/tests/test_installer.py` prueft die automatische
Verwendung des Passworts im `AccessManager` mit gemocktem SSH.

## Sicherheit

Das Repository enthaelt damit ein Klartext-Root-Passwort der Headunit. Das
Repository muss privat bleiben. Bei einer Veroeffentlichung oder einem
verlorenen Geraet das Passwort auf der Headunit aendern (sofern moeglich) und
die Dateien bereinigen. Das Passwort gilt fuer die genannten Rootfs; das
010.006.019-Image hat ein anderes Passwort.
