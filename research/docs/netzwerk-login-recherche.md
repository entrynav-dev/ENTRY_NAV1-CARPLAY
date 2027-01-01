# Netzwerk, IP, Login und Adapter – Recherchestand 20.12.2026

## 1. EntryNav-1-spezifische Firmware-Funde (primär)

Die `Connectivity`-Binaries aus UPD07044 und UPD07052 (18.421.220 Bytes) enthalten:

- `/fs/usb0/` (Offset `0xed2a82` in UPD07044) – ein USB-basiertes Interface namens `usb0`.
- `127.0.0.1;160.48.199.99` (Offset `0xf00621`) – eine interne Adressliste (Loopback + 160.48.199.99; Kontext `CBrowserConfig.cpp`, lokale Browser-/Proxy-Konfiguration).
- `Ifconfig_NoResponse`, `Ifconfig`, `DhcpcOn_NoResponse`, `DhcpcOn`, `/dev/shmem/dhcp_%s.txt` – Anwendungscode für Interface-/DHCP-Status.
- Weitere IPs nur in anderem Kontext: `160.48.199.226` (TCB-/Telematics-Monitor), `192.0.2.2` (CPUSBDeviceAdapter/GPRS), `134.60.1.111` (unspezifisch) – **nicht** als SSH-Ziel verwenden.
- **Auslegung:** Das Firmware-Image von EntryNav 1 kennt `160.48.199.99` als lokale Adresse. Das ist **genau die feste IP**, die bei CIC mit DUB-E100 berichtet wird. Zusammen mit `usb0` ist das ein starker Hinweis, dass EntryNav 1 für den USB-Ethernet-Adapter dieselbe Adresse/Subnetz nutzt wie CIC. Es ist **kein** direkter Nachweis der Interface-Konfiguration; die relevanten Netzwerk-Startskripte liegen nicht in den Update-Paketen.

## 2. Analogie-Berichte zu CIC (nicht EntryNav 1; nur Testhypothese)

- [„BMW Let's hack the CIC!“ (clien.net, 14.04.2014)](https://www.clien.net/service/board/cm_car/5819028): DUB-E100 in die USB-Buchse des CIC/Handschuhfachs; CIC bekommt die **feste IP `160.48.199.99/198.51.100.128`**; PC z. B. **`160.48.199.98/198.51.100.128`**. Nur die **alte graue Hardware-Revision** funktioniere, neuere schwarze nicht; der Autor bestätigt `grey Rev. B1`. Ferner Telnet/FTP-Kommandozugang.
- [CarTechnology 13732](https://cartechnology.co.uk/showthread.php?tid=13732) (Suchindex 2016): „All connected **160.48.199.98, SM 198.51.100.128, DG 160.48.199.99**“.
- [MHH AUTO „BMW CIC FTP How to“](https://mhhauto.com/Thread-BMW-CIC-FTP-How-to) (Suchindex 2014): CIC `root`, Passwörter alt `cic0803` / neu `Hm83stN`; mit Adapter feste IP. (Nicht unser EntryNav-1-Passwort! Beide Klartexte wurden gegen `[REDACTED-ROOT-HASH]` getestet → kein Treffer.)
- [CarTechnology 36761](https://cartechnology.co.uk/showthread.php?tid=36761) (Snippet): bei eigener DHCP-Server-Lösung bekam ein CIC z. B. `198.51.100.102`; ENET-CIC-Variante `203.0.113.98`, Subnetz `255.255.255.0`, Gateway `203.0.113.99` (Thread 35773, Snippet).
- **Nicht übertragbar:** EntryNav2 nutzt ENET/`203.0.113.1`; NBT/CIC-Adressen und Root-Passwörter sind **nicht** für EntryNav 1 belegt. Bei EntryNav1 sind SSH/ENET getrennt; bїшшёяSLO nennt ausdrücklich DUB-E100/AX88772B am HU-USB-Port.

## 3. Arbeitshypothese für den Test am Fahrzeug (nicht bestätigt)

| Parameter | Kandidat | Belegstärke |
|---|---|---|
| Auto-IP am USB-Ethernet | `160.48.199.99` | mittel–hoch (Firmware-Konstante + CIC-Analogie) |
| Netzmaske | `198.51.100.128` (/25) | mittel (CIC-Berichte; EntryNav1 nicht verifiziert) |
| Laptop-IP | `160.48.199.98` /25, Gateway `160.48.199.99` | mittel (CIC-Berichte) |
| Benutzername | `root` | mittel (CIC/EntryNav2-Analogie; bei EntryNav1 nicht bestätigt) |
| Port | **22 (SSH)** | mittel (bї sagt „SSH“; Standardport); 23/Telnet nur als Fallback |
| Passwort | unbekannt; nur DES-Hash `[REDACTED-ROOT-HASH]` | niedrig (nicht geknackt) |

**Testplan (nur beobachten, kein Passwort-Bruteforce am Auto):**
1. Zuerst den unterstützten Adapter (DUB-E100 oder AX88772B) an die HU-USB-Datenbuchse stecken und dessen Link prüfen. Kein USB-Hub, direkt.
2. Laptop-Ethernet auf `160.48.199.98/198.51.100.128` setzen (Gateway `160.48.199.99` optional); parallel `tcpdump -ni <iface>` laufen lassen.
3. Zuerst `ping 160.48.199.99`; dann `nc -vz -w 3 160.48.199.99 22`, optional 23. Keine Passwortfolgen durchprobieren. Mit `ssh -o PreferredAuthentications=none root@160.48.199.99` nur Aushandlung/Key-Typ beobachten (kein Passwortversuch).
4. Falls keine Antwort: `arp -a`, `dmesg`/`ip link` auf Laptop beobachten; DHCP-Server-Log/ARP ansehen. Das Headunit-Interface könnte DHCP-Client sein. Alternativ IPv6-Link-Local prüfen. Erst dann andere Subnetze/IPs testen; nicht blind 192.168.x.x scannen.
5. Der Adapter muss vom Headunit-Linux erkannt werden. CIC berichtet, dass die graue Rev B1 funktioniert und neuere schwarze nicht; bї nennt für EntryNav1 DUB-E100 und AX88772B ohne Revision. **Ein Adapter mit genau ASIX AX88772B ist daher die bessere Spezifikation als irgendein alter DUB-E100.**

## 4. Warum alte 100-Mbit-Adapter, warum nicht der UGREEN-/Amazon-Gigabit-Adapter?

- Die Headunit ist ein **älteres Linux** auf ARM; Netzwerk via SSH braucht nur wenige KB/s. 100 Mbit sind mehr als genug.
- Der USB-Ethernet-Treiber ist Teil des Headunit-Kernels. Wahrscheinlich unterstützt er nur bestimmte alte `asix`-Chipsätze (bї: „only these two: D-Link DUB-E100, ASIX AX88772B“). Moderne USB-C-auf-Gigabit-Adapter nutzen meist **Realtek RTL8153/RTL8156** oder **ASIX AX88179**; deren Treiber fehlen vermutlich im alten Headunit-Kernel. Ohne erkannte Netzwerkkarte gibt es kein SSH.
- Ein USB-C-auf-USB-A-Steckeradapter ändert den Chipsatz nicht. USB-Stromversorgung/Modus ändert ebenfalls nichts.
- **Der Amazon-Link B07M8GSLQB ist UGREEN USB-C → Gigabit Ethernet (ca. 10 €)** und für die **Laptop-Seite** passend (Laptop-USB-C → RJ45). Für die Auto-Seite brauchst du zusätzlich DUB-E100 oder einen Adapter, dessen **ASIX AX88772B-Chipsatz ausdrücklich zugesichert** ist (10/100 Mbit, USB-A). Für die Laptop-Seite kann der UGREEN-Adapter verwendet werden; für das Auto nicht.

## 5. Hash: Zweck und Aufwand

- Verwendung: Er ist nur die **verschlüsselte Prüfsumme des (vermutlich SSH-)Passworts**. SSH braucht das **Klartext-Passwort**; der Hash selbst ist kein Login. Wenn der Klartext gefunden wird, kann er nur helfen, falls SSH Passwort-Authentifizierung erlaubt und das Passwort (für welchen Benutzer auch immer) tatsächlich das dortige ist; das ist unbelegt.
- Getestet ohne Treffer: Top-10-Mio-Listen, RockYou, Best66-Regeln, Web2, EntryNav-/BMW-/BOLO-Varianten, 7-/8-stellige Ziffern, 6 Kleinbuchstaben, 8 Hex-Zeichen; CIC-Standardpasswörter probeweise; hashes.com-Datenbank „0 found“.
- **Zeitabschätzung mit 17,3 MH/s (M1-Pro-GPU, DESC-crypt; DES ignoriert alles ab dem 9. Zeichen):**
  - 8 Ziffern: ~6 s; 8 Hex: ~4 min (getestet, kein Treffer).
  - 8 Kleinbuchstaben: ~3,4 h; 8 aus Kleinbuchstaben+Ziffern: ~45 h (grobe Obergrenze; 7 Kleinbuchstaben ~8 min, 6 Kleinbuchstaben+Ziffern ~2 min).
  - 8 aus Groß-/Kleinbuchstaben+Ziffern: ~146 Tage; 8 druckbare ASCII: >10 Jahre.
  - Mit einer geliehenen/Cloud-GPU grob 10–100× schneller; ein 8-stelliges Kleinbuchstabenwort wäre dann Minuten, 8 zufällige Kleinbuchstaben+Ziffern jedoch weiterhin Stunden, 8 volle AlNUM-Zufallszeichen Tage und mehr. Ohne Kenntnis des Zeichensatzes ist „wirklich knacken“ nicht seriös in eine feste Zeit zu setzen.
- **Folge:** Der Hash ist derzeit kein Engpass, den man sinnvoll vor den Adapter-Test stellen sollte. Wenn der Adapter getestet ist und SSH nur das Passwort verlangt, lohnt weiteres Cracking mit größeren Wortlisten/GPU. Bis dahin gilt: **Ergibt sich Passwort/User/IP nicht aus dem Auto-Test oder Forumskontakt, ist der Weg nicht fertig.**

## 6. Hilfreiche Kommandos für den Test (Laptop, deutsch)

```bash
# Laptop-Ethernet-Interface finden (macOS/Linux)
ifconfig -a        # macOS; Linux: ip addr
# macOS-Beispiel: en7; Linux-Beispiel: eth0
sudo ifconfig en7 160.48.199.98 netmask 198.51.100.128 up
sudo tcpdump -ni en7 -e -vv 'arp or (udp port 67 or 68) or (tcp port 22 or 23)'
ping -c 3 160.48.199.99
nc -vz -w 3 160.48.199.99 22
ssh -o PreferredAuthentications=none -o PubkeyAuthentication=no root@160.48.199.99
```

Linux: `sudo ip addr add 160.48.199.98/25 dev eth0; sudo ip link set eth0 up`. Keine Passwörter an die Headunit im Test senden; keine FC-/E-Sys-Writes.
