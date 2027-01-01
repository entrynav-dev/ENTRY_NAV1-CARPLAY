# SSH-Host-Schluessel: in allen EVFS-Staenden identisch (23.12.2026)

## Quelle

Der Kontakt hat sechs Dateien aus `/etc/ssh/` seiner EVFS-Extraktion genannt
(`analysis/firmware/psdzdata_4_02_13/extracted/evfs_130_008_003_flat/regular_files`)
und davor gewarnt, sie zu veroeffentlichen ("claves PRIVADAS compartidas por
toda la flota. No publicar."). Es sind **Host-Schluessel** der Headunit, keine
Benutzer- oder Autorisierungsschluessel.

Die Dateien liegen unveraendert unter `references/ssh-host-keys-2026-12-23/`.
Sie wurden aus unserem 130_016_001-Extrakt kopiert; alle Hashes sind identisch
mit den fuenf vom Kontakt fuer 130_008_003 genannten Werten.

## Kreuzvergleich

Die sechs Dateien sind in **allen drei EVFS-Extrakten unseres Repos** bytegleich:
`evfs_010_006_019` (2013), `evfs_130_016_001` (2017/2018), `evfs_root/1608752697`
(= 130_026_001, 2019). Fuenf SHA-256-Werte hat der Kontakt fuer **130_008_003**
genannt; sie stimmen exakt. Der sechste Wert (`ssh_host_key`) stammt aus
unserem Extrakt.

| Datei | Groesse | SHA-256 | Rolle | Fingerprint |
|---|---:|---|---|---|
| `ssh_host_rsa_key` | 1675 | `8758f0bba4adb131f9e18c0f9fc93d05c55a1afa043fdb9c32f9d2d9e89498e0` | privater RSA-Hostkey | 2048 SHA256:vzV4M5OnWwoUcu1ByuBjxsWiYA5MqBZvRVw+CCBflX4 (MD5 XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:9f:40:c3:22) |
| `ssh_host_rsa_key.pub` | 393 | `d3656bf8c38872574705d55a7371d3a75bc86f8a7bad2c2f2fad98486c58b2da` | oeffentlicher Teil | s. o., Kommentar `root@(none)` |
| `ssh_host_dsa_key` | 668 | `7d36ebf0516fc2c4f0f66a69b5bb76ddfa3306367d47c5138b2ae348d1687edc` | privater DSA-Hostkey | 1024 SHA256:ViIQav9RMiqH8663a0z9yr0GPqHeCDW7scNtqKLcrsM (MD5 XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:6b:a1:fe:b4) |
| `ssh_host_dsa_key.pub` | 601 | `af37e8da0910084376ce10a5e1ddb9e3f41a4ba21a5c84cc4b499c7d2a85dd16` | oeffentlicher Teil | s. o., Kommentar `root@(none)` |
| `ssh_host_key` | 974 | `91eb3cafc1af08d1e501ca73e7302c314ca62fd0f24ea434f19106e3fa8c2869` | privater SSH1-RSA-Hostkey (Binärformat) | 2048 Bit (SSH1, Legacy) |
| `ssh_host_key.pub` | 638 | `abfafe7515944875bac2323be5c7d82e72a60b9a35b8fc961f4d33b0ddddad3b` | oeffentlicher Teil, `2048 35 ... root@(none)` | - |

Die Paarung wurde mit `ssh-keygen -yf` gegen die `.pub`-Dateien geprueft: RSA
und DSA passen. Der Hostkey-Kommentar ist `root@(none)`. SHA-256-Werte:
`references/ssh-host-keys-2026-12-23/SHA256SUMS`.

## Was das ist - und was nicht

- **Host-Schluessel** identifizieren den SSH-Server. Der private Teil signiert
  den Schluesselaustausch; der oeffentliche Teil landet beim Client in
  `known_hosts` bzw. wird als Fingerprint angezeigt. sshd benutzt dafuer
  `/etc/ssh/ssh_host_*_key`.
- **Es sind keine Autorisierungsschluessel.** Kein `authorized_keys`, keine
  `~root/.ssh` in den EVFS-Extrakten (Suche im Repo-Baum: 0 Treffer). Sie
  gewaehren keinen Login. Fuer den Root-Login gilt weiter der Passwort-Hash
  `[REDACTED-ROOT-HASH]` (130_016/130_026; 130_008 nicht bei uns) bzw. ein spaeterer
  Eintrag in `authorized_keys`.
- **Trotzdem sicherheitsrelevant:** Die privaten Hostschluessel sind fuer die
  ganze Flotte gleich und damit kein Geheimnis mehr. Jeder mit diesen Dateien
  kann eine SSH-Verbindung als die erwartete Headunit auftreten (MITM), wenn er
  im Netzweg sitzt. Host-Key-Pinning schuetzt dann nicht. Der normale
  USB/Ethernet-Debugzugang im eigenen Auto ist davon nicht direkt betroffen.
- Der SSH1-Hostkey (`ssh_host_key`) ist ein Legacy-Format. Ob sshd 5.2p1
  Protokoll 1 tatsaechlich anbietet, ist hier nicht geprueft; er ist jedenfalls
  in allen Staenden enthalten.
- Die Identitaet ueber alle Generationen (010_006_019 bis 130_026_001) und die
  Meldung fuer 130_008_003 sprechen dafuer, dass `/etc/ssh` nicht pro Unit neu
  erzeugt wurde, sondern aus derselben PSdZData-Basis stammt.

## Einordnung

Fuer die weitere Arbeit sind die Keys kein Login-Weg, aber ein belegter
Hinweis auf unveraenderte, fleet-weite sshd-Dateien in der Firmware. Der
direkte Nutzen: Man erkennt eine Standard-EntryNav-1-SSH-Session am bekannten
RSA-Fingerprint `SHA256:vzV4M5OnWwoUcu1ByuBjxsWiYA5MqBZvRVw+CCBflX4` und kann
die sshd-Kette aus 130_026_001 auch in 130_008_003 erwarten (nicht vollstaendig
bewiesen, da uns die 130_008-Bytes ausser diesen Hashes fehlen).

## Quellen

- Kontaktangabe mit den sechs Dateinamen/SHA-256, 23.12.2026 (private Nachricht)
- `references/ssh-host-keys-2026-12-23/` (Kopien + `SHA256SUMS`)
- `extract/evfs_010_006_019_root/.../etc/ssh/`,
  `extract/evfs_130_016_001_root/.../etc/ssh/`,
  `extract/evfs_root/1608752697/ev_fs/etc/ssh/`
