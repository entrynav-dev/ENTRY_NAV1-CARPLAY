# 26er CarPlay-Display-/ILM-/OMX-Diagnose (2026-12-30)

Dieser Ordner enthaelt die Quellen und die Evidenz der nicht-persistenten
Displaytests am 26er (Root-SSH, HMI aktiv, iPhone angeschlossen, kein
CarPlay installiert). Kein Tool hier ist ein Produktionsinstaller.

Vollstaendiger Bericht:
[../../reports/CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md](../../reports/CAR26-CARPLAY-DISPLAY-DEBUG-2026-12-30.md)

## Befund in einem Satz

Der OMX-Decoder dekodiert den 800x480-Testclip, ILM-Layer/Surfaces lassen
sich anlegen und abbauen, aber weder `nv_gl_eglimagesink` noch ein eigenes
EGL-/X11-Fenster noch der oeffentliche Surface-Adapter bringen ein Bild auf
das Panel. Der native 010-Daemon scheitert nach erfolgreichem
`OMX_GetHandle` in der OMX-Konfiguration (`rc=-4`); mit `shm` wird er
`ready`.

## Tools

| Datei | Zweck |
|---|---|
| `tools/ilm_probe.c` | Minimaler ILM-Test: init, Aufloesung, Layer `0x800A0000` anlegen/entfernen |
| `tools/ilm_probe_layersurface.c` | Erweitert: `getLayerIDsOnScreen`, Surface-Erzeugung, Layer-Add, Rects, Visibility, Commit, Remove |
| `tools/ilm_layer_ctl.c` | Test-Layer `0x800A0000` sichtbar machen, per Render-Order auf den Schirm legen (`on`/`off`), Originalreihenfolge in `/tmp/ilm_orig_layers.txt` |
| `tools/egl_red_test.c` | Eigenes 800x480-X11-Fenster mit EGL/GLES2, roter Clear (Alpha 1.0) |
| `tools/ilmwrap.c` | LD_PRELOAD-Wrapper fuer `libilmClient.so`: protokolliert alle ILM-Aufrufe und Rueckgabewerte des 010-Daemons |
| `tools/omxwrap.c` | LD_PRELOAD-Wrapper fuer `libnvomx.so`: protokolliert `OMX_Init`, `OMX_GetHandle`, `OMX_FreeHandle`, `OMX_Deinit` |
| `tools/xgrab.c` | X-Root-Screenshot als PPM (800x480) |

## Build (ARMv7, hard-float, kein NEON)

Die Tools wurden mit Zig als Cross-Compiler gebaut (Beispiele):

```sh
# einfache dynamische ARM-Binaries
python3 -m ziglang cc -target arm-linux-gnueabihf.2.15 -mcpu=cortex_a9-neon \
  -O2 tools/ilm_probe.c -o build/ilm_probe -ldl
python3 -m ziglang cc -target arm-linux-gnueabihf.2.15 -mcpu=cortex_a9-neon \
  -O2 tools/ilm_probe_layersurface.c -o build/ilm_probe2 -ldl
python3 -m ziglang cc -target arm-linux-gnueabihf.2.15 -mcpu=cortex_a9-neon \
  -O2 tools/ilm_layer_ctl.c -o build/ilm_layer_ctl -ldl

# EGL-/X11-Test: Header von XQuartz und Khronos, Libs aus dem 130er-EVFS
python3 -m ziglang cc -target arm-linux-gnueabihf.2.15 -mcpu=cortex_a9-neon \
  -O2 -std=c11 -I<khronos-include> -I/opt/X11/include -L<evfs-usr-lib> \
  -Wl,--allow-shlib-undefined tools/egl_red_test.c -o build/egl_red_test \
  -l:libEGL.so -l:libGLESv2.so -l:libX11.so.6 -ldl -lm

# Wrapper (shared)
python3 -m ziglang cc -target arm-linux-gnueabihf.2.15 -mcpu=cortex_a9-neon \
  -O2 -shared -fPIC tools/ilmwrap.c -o build/libilmClient.so -ldl
python3 -m ziglang cc -target arm-linux-gnueabihf.2.15 -mcpu=cortex_a9-neon \
  -O2 -shared -fPIC tools/omxwrap.c -o build/libnvomx.so -ldl
```

Hinweis: `-mcpu=cortex_a9-neon` ist die Zig-Schreibweise fuer Cortex-A9
**ohne** NEON (wie im Projekt-Makefile). Fuer Wrapper-Tests:
`LD_LIBRARY_PATH=<wrapper-dir>:/usr/lib:/lib`. Vorher `DISPLAY=:0.0` setzen.

## Benutzung / Vorsicht

- `ilm_layer_ctl on` legt Layer `0x800A0000` sichtbar ueber die HMI; `off`
  entfernt sie und stellt die gespeicherte Reihenfolge wieder her. Bei
  Abbruch muss `off` manuell laufen; sonst bleibt die Layer bis zum Reboot.
- `ilm_layer_ctl` speichert die urspruengliche Layer-Reihenfolge in
  `/tmp/ilm_orig_layers.txt`; das Verzeichnis ist tmpfs.
- `surfaceCreate` mit Surface-ID `0` scheitert auf der 26er-HU
  (`Resource already in use`); Surface `0` gehoert der HMI. Fuer Tests
  `0x00100000` verwenden.
- Der oeffentliche Surface-Adapter (`alpgucuk/entrynav1-surface-adapter`)
  wurde lokal mit Surface-ID `0x00100000`, 64-Bit-Layer-ID-Parsing und
  Logging angepasst. Der Adapter-Code selbst ist GPL-3.0 und nicht hier
  mitgeliefert; siehe Bericht.
- Keine privaten Schluessel, keine Firmware, keine Zugangsdaten in diesem
  Ordner.

## Evidenz

`evidence/` enthaelt:

- Probe-Scan/ACP und Display-Probe (JSON + Log)
- Native-Daemon-Log, Overlay-Sink-Log
- ILM-Wrapper-, OMX-Wrapper- und SHM-Wrapper-Log
- Menue-Screenshot nach Native-Test und nach Adapter-Test
- schwarze X-Root-Screenshots (Adapter/EGL-Rotfenster/Testclip)

## Ergebnis

Siehe Hauptbericht. Kurz: Decoder und ILM funktionieren; sichtbare Ausgabe
ist der offene Blocker. Naechster Test: X11-Fenster ohne `override_redirect`,
passendes Visual, Alpha 1.0, `XComposite` + sichtbare ILM-Layer; danach
GStreamer mit `gst_x_overlay_set_window_handle` und `nv_omx_videomixer`.
Keine weiteren nativen USB-Tests am 26er ohne Bench.
