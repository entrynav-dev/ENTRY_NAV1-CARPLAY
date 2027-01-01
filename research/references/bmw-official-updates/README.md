# Offizielle BMW-Update-Readmes (Textauszüge via r.jina.ai)

Abgerufen am **20.12.2026** über `https://r.jina.ai/https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/pdf/Readme_<VERSION>_en.pdf`. Die Textdateien sind die Markdown-/Textausgabe des Readers, keine Original-PDFs. Direkte Shell-Downloads der PDFs/BINs von `static.bmw.com` schlugen in dieser Umgebung fehl (Timeout/HTTP2); der Reader hatte Zugriff.

Offizielle Quellen (laut Gist `miurhz/29d47…`, Abschnitt „Working links“):

- `Readme_UPD07041_en.pdf`: https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/pdf/Readme_UPD07041_en.pdf ; Bin: `.../bin/UPD07041.bin`
- `Readme_UPD07044_en.pdf`: https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/pdf/Readme_UPD07044_en.pdf ; Bin: `.../bin/UPD07044.bin`
- `Readme_UPD07052_en.pdf`: https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/pdf/Readme_UPD07052_en.pdf ; Bin: `.../bin/UPD07052.bin`

Vollständige Binaries, Manifeste, ELF-Analyse und Hashes: [`upd07041-analysis/README.md`](upd07041-analysis/README.md) (20.12.2026; ECU=EntryNav, keine OS-/Rootfs-/CarPlay-Pakete, nicht installiert).

Inhalt laut BMW: „Software Update for External Devices – Multimedia and Telephone“; Zielsoftwarestände (Auszug): UPD07041 → MV 110.005.011, TV 110.005.030, HV 130.017.032; UPD07044 → u.a. TV 130.025.041, MV 130.008.020, HV 130.025.041; UPD07052 → u.a. TV 130.027.051, HV 130.027.051. Bedienung: Datei ins Hauptverzeichnis eines USB-Sticks, USB in Mittelarmlehne, `Software update` im iDrive; „Restore software“ dokumentiert. Keine dieser Anleitungen ist ein Root-/SSH- oder CarPlay-Verfahren.
