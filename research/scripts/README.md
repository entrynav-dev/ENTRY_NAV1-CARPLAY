# Skripte

## `entrynav1-inventory.sh`

Read-only Bestandsaufnahme für eine **Bench-EntryNav-1**, sobald irgendein Shellzugang besteht (SSH, UART-Konsole, Root-Konsole). Keine Schreibzugriffe, kein Netzwerk-Scan, kein Flashen, keine Modul-/Firewall-Änderung. Gibt nur nach stdout aus; Fehler landen in `2>&1`.

Aufruf auf der Unit (Ausgabe lokal in eine Datei ist Schreiben auf dem *Client*, nicht auf der Unit):

```sh
sh entrynav1-inventory.sh > /tmp/entrynav1-inventory.txt 2>&1
```

Dann die Datei vom Bench-Rechner abholen und **vor Weitergabe prüfen** (Hostname, Seriennummern in `/sys`, App-/Fahrzeugdaten möglich).

Das Skript sammelt:

- Kernel, `uname`, libc, ELF-Header von `/bin/sh`, CPU/Device-Tree
- Speicher, Partitionen/Mounts, `/dev/mmcblk*`, `/dev/mtd*`, `/sys/class/mmc_host`, `/sys/class/mtd`
- Grafik/Framebuffer/DRM, Sound/ALSA, Input-Geräte, I²C-/TTY-/USB-Geräte
- USB-Geräte aus sysfs/usbfs, passive Netzwerkinterfaces und Listening-Sockets
- Bibliotheksnamen (`libBMWi*`, `libApple*`, `libvmost*`, `libxsvideo*`, `libasound*`, Layer-/EGL-/GStreamer-/OpenMAX-Bibliotheken)
- Prozesse, systemd-/init-Dienste, `/opt/hmi`, Plugins, `/var/local/data`, Udev-Regeln
- verfügbare Werkzeuge für den nächsten Schritt

**Grenzen:** Das Skript ist ungetestet auf EntryNav 1; es ist ein für BusyBox-`sh` geschriebener Lese-Sammler. Es enthält keine Annahme über genaue Pfade – fehlende Pfade werden als `absent/unreadable` gemeldet. Es beweist keinen Zugang und verändert nichts. Vor einem echten Einsatz auf der Bench die Ausgabe auf sensible Daten prüfen.

**Nicht enthalten (absichtlich):** Flash-/Dump-Befehle, `dd` auf Blockgeräte, Login-/Passwortänderungen, Werkzeuginstallation, Deaktivieren von Firewall/SELinux, Schreiben in `/opt`, `/etc`, `/var`, `i2cdetect`-Scan (nur `i2cdetect -l`), USB-Reset, Reboot, Modul-Laden. Ein Dump braucht einen separaten, geprüften Plan mit Größen-/Recovery-Kontrolle.
