Binary: entrynav_carplayd_entrynav.alloc4m.maxfps
SHA-256: 0de528afa8045b44db60e25ad1c06a5f64285763bff576231102f90631052553 (295912 bytes)

Dynamischer ARM-Linux-QEMU-Test (daemon-maxfps/run-daemon-maxfps.sh) mit dem finalen Binary:
  --max-fps 15/20/25/30/60 --help -> Exit 0 (akzeptiert)
  --max-fps 10/14/61 --help      -> "invalid --max-fps (expected 15 to 60)", Exit 2
Ungepatchter Daemon (Kontrolle): 30/60 Exit 0; 20/10/15/29/31/61 -> "invalid --max-fps (expected 30 or 60)", Exit 2.

Der gepatchte Parser speichert den Originalwert weiter (r3) und akzeptiert 15..60.
Flow: parse option -> cp_daemon_create copies value from caller config+0x117c to
object+0x11a8; cp_daemon_start reads object+0x11a8 into AirPlay cfg max_fps;
cp_airplay_build_info_bplist emits cfg+0x12 as maxFPS (static code-flow check).

Hinweis: Die Laufzeit-Usage bricht bei beiden Daemon-Varianten wegen eines
praeexistenten NUL im Usage-String vor der Max-FPS-Zeile ab. Die Fehlermeldung
bei Ablehnung nennt den korrekten Bereich 15 to 60. Kein Laufzeit-Test mit
echtem iPhone/Netzwerk; nur Parser-/Help-Pfad.
