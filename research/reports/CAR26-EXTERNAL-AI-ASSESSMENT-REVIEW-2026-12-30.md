# Einordnung: Externe CarPlay-Assessment-Datei (2026-12-30)

Datei:
`references/entrynav-130-carplay-assessment-2026-12-30/ENTRYNAV-130.026.001-CarPlay-Assessment-EN.md`
SHA-256:
`cd82eaf495d12b0223e36ec262fe71b9131a067497aee0a5b6123878b2090031`

Die Datei entstand extern auf Basis einer neutralen technischen Frage. Sie
ist eine **statische Designanalyse**, kein Lauf auf dem 26er und kein
Hardware-Nachweis. Sie wurde hier gegen die lokalen 130.026.001-Assets und
die am 26er gesammelten Laufzeitbefunde geprueft.

## 1. Was bestaetigt ist

- **Xorg:** `/etc/X11/xorg.conf` hat `Driver "tegra"`, `OverlayDepth 0`,
  `OverlayCombineMode PremultSourceAlphaBlend`, GLX/dri/dri2 deaktiviert.
  Das ist lokal in `extract/evfs_root/1608752697/ev_fs/etc/X11/xorg.conf`
  bestaetigt.
- **GENIVI/ILM:** `libilmClient.so` exportiert unter anderem
  `ilm_displaySetRenderOrder`, `ilm_layerAddNotification`,
  `ilm_getPropertiesOfLayer` und `ilm_takeScreenshot`.
- **Renderer:** `libTegra2Renderer.so` enthaelt X11-/GLES-/Overlay-Symbole
  (`X11EglImage`, `NvOverlayWindowSystem`, `GLESGraphicsystem`).
- **HMI-ABI:** Der `handleEventWithMap`-Vtable-Slot-Wechsel 24 -> 25 und
  die groessere `PluginApp`-Konstruktor passen zum frueheren
  `ENTRYNAV-CCAP-REVIEW-2026-12-27.md`.
- **Kein oeffentliches Turnkey-Repo** fuer EntryNav1 130.026.001; die
  genannten Upstream-Projekte sind EntryNav2/NBT oder Host-USB.
- **Alpha-Hinweis:** Bei `PremultSourceAlphaBlend` muss der EGL-/GLES2-Pfad
  Alpha 1.0 ausgeben, sonst kann das Fenster transparent/unsichtbar sein.
- **X11-Fenster-Handle:** Ein `gst_x_overlay_set_window_handle` plus
  `nv_omx_videomixer` ist ein sinnvoller, noch nicht getesteter Pfad; unser
  Payload setzt kein Fenster-Handle.

## 2. Was nicht belegt oder fehlerhaft ist

- **Kein Laufzeitnachweis.** Die Datei enthaelt Code-Skizzen, keine
  getesteten Tools.
- `create_carplay_window_and_layer()` setzt die Layer auf `ILM_FALSE` und
  macht sie im gezeigten Code nie sichtbar. So bleibt das Bild schwarz.
- Die Render-Order-Logik nimmt eine Array-Reihenfolge an. Auf der 26er-HU
  lieferte `ListAllLayerIDsOnScreen(0)`:
  `0x80010000, 0x80020000, 0x80090000, 0x80030000, 0x80070000, 0x80060000,
  0x80040000, 0x80000000` (HMI zuletzt). Die Einfuegelogik sollte live
  geprueft werden, nicht geraten.
- Das gezeigte Manifest (`<pluginAppManifest>`) passt nicht zum echten
  010er-/EntryNav-Schema (`<plugin>…`). Fuer 130.026.001 sollte das
  vorhandene 010-Paket als Vorlage dienen und auf der HU geprueft werden.
- `/var/opt/hmi/data/rw/Plugins` war bei der Pruefung nicht live erreichbar
  (ENET getrennt); im Extrakt liegt `/opt/hmi/data/ro/Plugins`. Der Pfad
  muss vor einem Test verifiziert werden.
- Der native 010-Daemon scheitert nach unseren Wrapper-Logs **nicht an ILM**
  und nicht an `OMX_GetHandle`, sondern erst danach bei der
  OMX-Konfiguration. Dazu nennt die Datei keine konkrete Ursache.
- Die Aussage, ein EGL-/X11-Fenster sei ohne ILM nicht sichtbar, deckt sich
  mit unserem Rotfenster-Test (HMI an: Menue bleibt; HMI aus: schwarz;
  X-Root schwarz). Das Assessment erklaert dafuer XComposite/ILM; das ist
  plausibel, aber am 26er noch nicht positiv getestet.

## 3. Direkt nutzbare neue Testansaetze

1. **X11-Fenster + XComposite + Alpha 1.0 + ILM-Layer sichtbar:**
   - kein `override_redirect` (der getestete Surface-Adapter hatte
     `override_redirect=True`);
   - passendes Visual aus dem EGL-Config, `XMapWindow`, `XSync`;
   - Layer sichtbar schalten und korrekt in die Render-Order einfuegen
     (oberhalb HMI, unterhalb RVC);
   - Farbbalken-Test.
2. **GStreamer-Pfad mit Fenster-Handle:**
   `appsrc ! nv_omx_h264dec ! nv_omx_videomixer ! nv_gl_eglimagesink`,
   `gst_x_overlay_set_window_handle()` auf ein eigenes X11-/ILM-Fenster,
   Alpha 1.0 im Shader.
3. **HMI-Plugin:** dynamische Vtable-Erkennung per `dlsym(RTLD_DEFAULT)`
   und grosszuegiger Base-Puffer (>= 512 B) statt fester 010er-Slots;
   Manifest/XML aus dem 010-Paket uebernehmen und testen.
4. **RVC/PDC:** Layer `0x800A0000` unter `0x80010000` halten und zusaetzlich
   per `ilm_layerAddNotification` ausblenden; auf einer Bench testen.

## 4. Fazit

Die Datei ist eine gute Struktur- und Quellensammlung fuer den naechsten
Versuch. Sie ersetzt keine Hardwaretests und enthaelt mehrere
unverifizierte Code-Details. Der wichtigste neue, noch offene Test ist das
X11-/XComposite-/Alpha-1.0-Fenster mit sichtbarer ILM-Layer; der zweite ist
der GStreamer-Pfad mit `gst_x_overlay_set_window_handle` und
`nv_omx_videomixer`.

Die laufenden 26er-Befunde stehen in
[CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md](CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md).
