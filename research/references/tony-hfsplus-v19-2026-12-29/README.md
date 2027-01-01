# USB exploit v19 — builder HFS+ (no es OBD/ENET)

**Fecha:** 2026-12-29 (America/Guatemala)  
**Script principal:** `build_workqueue_v19_probe.py`  
**Ruta usada:** HFS+ local, CVE-2012-2319 → workqueue → usermodehelper → reglas debug por `iptables-restore` → `nc` root en TCP/65200.  
**No usa:** ENET, gateway OBD, HSFZ/UDS ni flasheo de la EVFS. El script de OBD/ENET es otro: `enet_evfs_flash.py`.

## Contenido

| Ruta | Descripción |
|---|---|
| `build_workqueue_v19_probe.py` | Builder v19; genera las imágenes raw y USB. |
| `base/hfsplus_cve2012_2319_rop_nc_shell_compact.img` | Base raw requerida, 8,388,608 B, SHA-256 `6c4d99ddf1c6910360703871becfcdfcf5befb6c9c4974f37322d7a114eaefb9`. |
| `base/usb_hfsplus_cve2012_2319_rop_nc_shell_compact.img` | Base USB-MBR requerida, 9,437,184 B, SHA-256 `6178b241ee45fde8a25af69dbc02c3ba139ef50b1c84df654da863f12c2018b7`. |
| `out/` | Salida generada por el builder. |

## Cómo generar las imágenes

No requiere paquetes externos; usa solo la biblioteca estándar de Python. Desde esta carpeta:

```powershell
C:\Python312\python.exe .\build_workqueue_v19_probe.py
```

El script verifica primero los SHA-256 de las dos imágenes base y escribe en `out/`:

| Archivo | Bytes | SHA-256 |
|---|---:|---|
| `hfsplus_cve2012_2319_probe_workqueue_v19_directfw_nc65200_newuuid_2026-12-29.raw.img` | 8,388,608 | `67d8c0e7402a011639bb79cdb88f1fc18d9bffdf6043f94b95bb3c4482243fde` |
| `usb_hfsplus_cve2012_2319_probe_workqueue_v19_directfw_nc65200_newuuid_2026-12-29.usb.img` | 9,437,184 | `b6410350ef69c284d840137b8ace857594664aff233aef0a8131580a26d95e3a` |
| `workqueue_v19_directfw_nc65200_newuuid_build_meta.json` | 1,984 | `87c2c314a010aa3de4a9dd95b36304929e72d20d9770a99dea94b2b8e12fa58c` |

Las imágenes y el metadato generados son **byte a byte idénticos** a los del builder v19 original. La única diferencia del script es la resolución de rutas (lee `base/` y escribe `out/`) y la creación de `out/` si no existe. El paquete ya trae los resultados generados.

## Estado real — leer antes de usarlo

- **v19 es el último builder USB, pero está en estado de build offline.** Se generó el 2026-12-29; el metadato dice `offline build only; not written to USB yet`. No hay log de escritura USB de v19, no hay monitor v19 ejecutado, no hay `root_proof_v19` y no hay resultado de campo.
- Los intentos USB anteriores **no han dado un shell root validado**. Los monitores de v17 y v18 terminaron con `success=false` y `root_proof_time=null`; v8/v9 tampoco dieron conexión. No existe en este proyecto un exploit USB-only con root/SSH demostrado.
- El payload v19 incluye un listener root `nc -ll -p65200 -e /bin/sh` y, si nadie se conecta, un `echo b > /proc/sysrq-trigger` tras unos 120 s. Eso es un mecanismo de marcador, no una prueba de éxito. Para usarlo habría que tener listo el monitor/cliente adecuado antes de insertar la USB; no existe intención aquí de ejecutarlo en el coche.
- Este paquete no fue probado en la HU 08, no se insertó en el coche y no modifica la EVFS. No es una ruta de recuperación probada ni el exploit OBD.
- No forma parte del bundle `HFS_08_TONY_BUNDLE_2026-12-29` (que contiene v1–v9 y ya quedó cerrado); es material de trabajo separado para el owner.

## Piezas que no están en este paquete

La grabación de la imagen a una USB y la monitorización de la conexión son pasos distintos y no se incluyen aquí. Los originales siguen en el proyecto de trabajo:

- monitor: `experiments/umh_bypass_sshd_2026-12-27/tools/v19_nc_monitor.py`
- escritor USB: `logs/write_usb_v19_clear_raw.ps1`

El escritor original incluye comprobaciones del disco físico y de la USB; no se copió a este paquete. Las pruebas de grabación a USB deben hacerse solo sobre una memoria identificada y con el coche fuera de cualquier sesión OBD.
