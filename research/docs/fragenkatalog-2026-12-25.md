# Fragenkatalog F31 CarPlay Installer (25.12.2026)

**OBSOLET:** Dieser Katalog wurde durch den automatischen Stock-Versuch des
Installers ersetzt (OBD2-ECUReset + Boot-Race, siehe Installer 0.6.3). Die
Fragen sind nur noch historisch.

Der historische Installer 0.5.0 ist gebaut. Enthalten sind Debug-SSH mit Schluessel oder
Passwort, der qemu-getestete Hybrid-DLT-Boot-Race (Neustart, Startlog,
bestaetigter Warmup, Leak, Root-Kommando) sowie Vorpruefung, Backup, Upload,
Dienst, Test und Rollback. Fuer eine komplett stock HU fehlt noch die Antwort,
welcher Zugangsweg bei deinem Fahrzeug tatsaechlich offen ist. Bitte
nummeriert und kurz antworten; 1 bis 3 reichen fuer den naechsten Schritt.

1. **USB-Ethernet-Adapter an der Headunit**
   - Welcher Hersteller/Typ ist es? Bitte die USB-Hardware-ID aus Windows:
     Geraete-Manager > Adapter > Eigenschaften > Details > Hardware-IDs
     (zwei Werte wie `VID_xxxx&PID_xxxx`), oder unter Linux `lsusb`.
   - Ist es ein D-Link DUB-E100 (`2001:3c05`) oder ASIX AX88772B
     (`0b95:772b`)?
   - Falls nein: kannst du einen dieser beiden Adapter besorgen?
   - Warum: Nur diese beiden Adapter sind fuer den USB-Netzwerkpfad der
     EntryNav1 vorgesehen. Ein anderer Chip wird dort nicht als `usbDLink0`
     erkannt.

2. **Portstatus nach dem Verbinden**
   - Installer starten (Windows-ZIP entpacken, `Start-F31-CarPlay-Installer.cmd`),
     Adapter in die Mittelkonsole, Ethernet zum Laptop, auf "Adapter & Netz"
     bzw. "Headunit" pruefen.
   - Ist Port 3490 offen (Hybrid-Feldmodus) oder sind 22 und 3490 zu?
   - Falls bekannt: Coding-Gruppe 4, Byte 0x0B = 1 (Hybrid) oder 0?
   - Warum: Der getestete DLT-Boot-Race braucht DLT 3490. Ist der Port zu,
     gibt es ueber diesen Weg keinen Root-Zugang.

3. **OBD2-Kabel und Tool**
   - Genaues Modell/Anschluss: ENET/RJ45, USB-OBD-Dongle, ICOM, anderes?
   - Welche Software/Codierung nutzt du damit? Kann sie F028-Debug
     aktivieren, die Headunit codieren (z.B. Hybrid-Feldmodus setzen), oder
     nur Diagnose lesen?
   - Warum: F028-Start und Debug sind RSA-gesichert; ein reines Diagnosekabel
     oeffnet sie nicht. Kann dein Tool Debug oder Coding, kann ich den Weg
     gezielt einbauen.

4. **Root-Passwort oder F028-Key**
   - Ist das Root-Passwort der Headunit bekannt? (Offline-Hash
     `[REDACTED-ROOT-HASH]`.)
   - Gibt es einen F028-SecurityAccess-Key, einen Signaturdienst oder ein
     Tool, das F028 startet?
   - Warum: Falls vorhanden, ist der Debug-SSH-Weg sofort nutzbar; sonst
     bleibt der DLT- oder Medienweg.

5. **Medien-USB als Stock-Fallback**
   - Kannst du an der Mittelkonsole zusaetzlich einen USB-Datenstick
     anschliessen, notfalls ueber einen USB-Hub?
   - Waere ein Test mit einer praeparierten FLIC-Mediendatei fuer dich okay?
   - Warum: Der Medienweg ist der einzige bekannte gate-freie Einstieg, ist
     aber nur unter qemu belegt und auf Hardware nicht getestet. Ohne
     USB-Medienpfad bleibt dieser Fallback zu.

6. **CarPlay-Anzeige und Bedienung**
   - Reicht dir, dass CarPlay beim Einstecken des iPhones automatisch startet
     (ohne iDrive-Menue)?
   - Brauchst du ein iDrive-Menue, manuelles Ein-/Ausblenden oder
     Rueckfahrkamera-Prioritaet?
   - Warum: Das HMI-Plugin (`EntryCarPlayDW`) ist in dieser Version nicht
     enthalten; der Dienst startet automatisch beim iPhone. Ein Menue waere
     ein eigener Bauabschnitt.

7. **Tests am Fahrzeug**
   - Ist die Headunit fuer mehrere Neustarts und Testlaeufe verfuegbar?
   - Kannst du die USB-ID und die Portanzeige aus dem Installer liefern?
   - Warum: Der Boot-Race verlangt einen Headunit-Neustart; der
     DLT-Hardwaretest steht noch aus.
