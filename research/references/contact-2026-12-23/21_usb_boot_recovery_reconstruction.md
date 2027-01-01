# USB, arranque y acceso inicial: evidencia nueva y decisión

Fecha: 2026-10-22. Análisis de archivos y documentación; vehículo desconectado. No se ejecutaron scripts OEM, instaladores ni binarios ARM.

## Resultado que cambia la investigación

**CONFIRMADO POR FUENTE EXTERNA:** el contenedor completo `UPD07032.bin` incluye un payload de configuración de arranque que no formaba parte de nuestra extracción aplicable inicial. Contiene `earlystarter`, dos unidades systemd, un script de espera, una FIS y `post_inst.scr`.

**CONFIRMADO POR FUENTE EXTERNA:** su compatibilidad NO incluye nuestro `SWFL 00002466 / 130.008.003`. Es referencia histórica de EntryNav original, no firmware exacto de nuestra HU. Todos los resultados siguientes mantienen esa frontera.

**Decisión de trabajo:** ENET queda condicionado a recuperar el equivalente de arranque/configuración de la rama 130; USB no tiene una función de lectura demostrada que justifique una prueba en el carro. Si no aparece firmware exacto, la siguiente adquisición física útil sería información de boot RX-only tras identificar la PCB y niveles. Todavía no hay pinout/baud confirmados para hacerla.

## 1. Inventario completo y verificación de paquetes

Se inventariaron todos los miembros de todos los SWUP, no sólo los tres payloads seleccionados inicialmente:

| Fuente | Tamaño | SWUP | SHA-256 |
|---|---:|---:|---|
| `UPD07032.bin`, original preservado | 38471680 | 12 | `c09d91b5d41337595a7c0cd81c55d09624bb143d028abe4560a8706c293d8277` |
| `UPD07044.bin`, descargado directamente del CDN BMW en esta fase | 11100160 | 5 | `15e2d46690b498992d7d0b2cbdec63a5ef6744345459f2dc0a44254e2175468a` |

**CONFIRMADO POR FUENTE EXTERNA:** los 12/12 y 5/5 hashes SHA-256 de SWUP coinciden con sus respectivos atributos `HashValue` de los manifiestos. Esto verifica correspondencia interna de bytes; no autentica criptográficamente el manifiesto.

Los XML-DSig declaran RSA-SHA256/SHA256 en SWIP. Las FIS de la extracción aplicable inicial declaran RSA-SHA1/SHA1. No contienen `KeyInfo` ni certificado X.509 embebido. No conocemos el trust store, el orden del verificador ni su política runtime. La ausencia de certificado dentro del documento no implica ausencia de verificación externa.

Artefactos reproducibles:

- `scripts/inspect_usb_update.py`: parser tar/XML sin extracción global ni ejecución.
- `analysis/firmware/UPD07032_all_swup_inventory_02.json`.
- `analysis/firmware/UPD07044_all_swup_inventory_02.json`.

Para UPD07044, el inventario `_03` añade los fragmentos XML de compatibilidad y confirma tres payloads para nuestro `SWFL 00002466 / 130.008.003` exacto. No cambia los hashes verificados en `_02`.

Los inventarios `_01` se conservan como preliminares. En ellos el campo `fis` proviene siempre del árbol previo `UPD07032_tree`, incluso al inspeccionar 07044: no debe interpretarse como FIS de 07044. Los `_02` corrigen explícitamente ese campo a `reference_fis_from_existing_07032_tree` y añaden comprobación de hashes por SWUP.

## 2. Payload de boot recuperado y aplicabilidad

Contenedor: `SWUP_00002452_110_005_010.bin`, SHA-256 `fb33bade228ec11c419a7039b39f5fb4e89a544b4d6b2cb07601c3f3d6bfb49d`.

El manifiesto lo dirige a EntryNav, ECU decimal 99, y admite estos estados exactos de `SWFL 00002466`:

```text
110.004.001
110.002.002
100.011.001
010.012.001
```

Nuestro estado `130.008.003` no aparece. Se extrajo a `analysis/firmware/UPD07032_bootconf_110_reference/`, separado del árbol aplicable.

| Archivo recuperado | SHA-256 |
|---|---|
| `bin/earlystarter` | `ba8d16883a66caf208bebc0b8991534f4c0c37696801a1bd530391afb41f35d2` |
| `post_inst.scr` | `ba03cde5fda0edf340608be4924c948f7a600215523cbe77b776169069dd848e` |
| `lib/systemd/scripts/wait_start_bootwart.sh` | `b5a89c18b5963c59090f63f3a21b2987bf1c1458520f10215dfc18e3520ef9de` |
| `lib/systemd/system/load-cddriver.service` | `a59c06d6db07fa32725c12de887758e09cae6109c66ccb6d41858987907f1461` |
| `lib/systemd/system/bootwart-vmost-signal.service` | `9f07f96dd354677e7c518de806f94bab201f85d80e564690937eb08d7e775724` |
| `fisdb/15034A.xml` | `fe3a14472c48317a7987292792051adbce2cd65d34323af731e2feace5175aac` |

La FIS enumera tres archivos: earlystarter y las dos unidades. Sus tres MD5 coinciden. El script de espera también está en el tar pero no figura como registro en esa FIS; no se declara una validación FIS inexistente para él.

## 3. Postinstalación KISU: código de escritura confirmado

**CONFIRMADO POR FUENTE EXTERNA, rama histórica:** `post_inst.scr` busca los archivos instalados dentro de `/aufs/kisu/install_area/`, prepara nombres `_original`, copia los nuevos archivos a `/bin` y `/lib/systemd`, copia la FIS a `/etc/fis/db/`, realiza `sync` y tiene una función `failure_handling` para intentar restaurar versiones previas.

Esto demuestra lo que haría el script si el motor lo invoca. No tenemos ese motor y no se ha observado cómo valida ni cuándo ejecuta el hook. El script no es una interfaz de exportación: contiene sustituciones, movimientos y borrados. Su función de error no demuestra atomicidad ni recuperación completa ante pérdida de alimentación.

Las unidades recuperadas son concretas:

- `load-cddriver.service`: oneshot, depende de `overlay-fs.target` y `mm_MMP.path`, incluye configuración de variante y declara `ExecStart=/sbin/modprobe CDBlkDrv`.
- `bootwart-vmost-signal.service`: después de `vmostd.service`, ejecuta el script de espera y luego envía USR2 a `bootwart-daemon` mediante `pkill`.
- El script de espera consulta `/sys/fs/cgroup/cpu/cgSystem/tasks`, espera hasta el límite programado y sale. No proporciona shell interactiva ni arranca SSH.

**NO SABEMOS:** si estas unidades/campos siguen iguales en la rama 130. No se ejecutan en Windows, WSL ni en la HU.

## 4. Earlystarter: cadena de arranque y función SSH

**CONFIRMADO POR FUENTE EXTERNA, rama histórica:** `main` (`0xa4fc`) monta sistemas temporales, lanza componentes, prepara mounts y termina transfiriendo control a `/bin/systemd` con `systemd.unit=start.target`. Pasa `SYSTEMD_UNIT_PATH=/lib/systemd/system` y `SYSTEMD_SKIP_API_MOUNTS=1`.

Evidence REA: `ev_12d8569e6cde528ca939fd64642d06f2bc12e8cd812e952a0e2c3d86b1f20ee2`.

En el código aparecen `/aufs/kisu`, `/optmmc`, `/aufs/opt` y `/aufs/kisu/data/do_mount_overlay`. El marker interviene en la elección del montaje/bind de `/opt` y en readahead. **NO SABEMOS:** el equivalente de estos dispositivos/particiones/marker en nuestra HU. No se propone crear, borrar ni modificar ese marker.

### `Startusbrecovery`, dirección `0x9f64`

El pseudocódigo y los bytes revelan esta secuencia:

1. `fork`; el padre retorna.
2. El hijo registra `Start usbrecovery` y espera 30 segundos.
3. Llama `access("/dev/sda", 0)`.
4. Si el resultado es distinto de cero, intenta cargar `ehci-hcd.ko` desde una ruta `/opt/system/lib/modules/3.1.10-WR3.0.2ax_standard/...`.
5. Llama `execl` con `/usr/bin/sshd`, argv0 igual y argumento `-D`.

Evidence REA `ev_2f580a029a324644166f30bf4643a5ff4b6d4f9add4866e922018d722d72c6ff`; bytes del argumento, `ev_e07e5362a611399946ce8d321b62336b5d3d765220b4c2f5a730fc3343e8d92a`. El helper `0x9688` usa `init_module`, evidence `ev_8a2464c105fd529ff311954e8b96d77fbe107a86fffe6c375421844cfd742145`.

**CONFIRMADO POR FUENTE EXTERNA:** existe código que intenta iniciar SSH en este artefacto histórico de EntryNav. Esto supera una mera mención de licencia.

**NO SABEMOS:** cómo se llega a esa función. Ghidra no resuelve callers y `xrefs(0x9f64)` queda vacío; `main` analizado no la llama. Evidence de búsqueda `ev_d8d42918b7b7dac95aa8cac07ffcd2094d18ab92a0a5ff817df3cc7fbd562519`. Puede tratarse de código no utilizado o depender de una referencia indirecta no reconstruida. Tampoco recuperamos sshd ni su configuración de esta rama.

La condición `access != 0` sólo indica que la comprobación falló; no distingue ausencia del nodo, permisos u otros errores. No demuestra que insertar/retirar un USB active la función. No se interpreta `-D` como activación de ingeniería: es el literal que el programa pasa al daemon.

### Nombres de servicios: tabla de precarga, no lista de servicios activos

Se observan, entre otros:

```text
/lib/systemd/system/sshd.service
/lib/systemd/system/console-shell.service
/lib/systemd/system/serial-getty@.service
/lib/systemd/system/start_getty.service
/lib/systemd/system/firewall-debug.service
/lib/systemd/system/firewall-field.service
/lib/systemd/system/fw-debug-mode.service
/lib/systemd/system/al_daemon.service
/lib/systemd/system/kisuswagnt.service
/lib/systemd/system/kisuswman.service
/lib/systemd/system/kisu-sessrollback.service
/lib/systemd/system/kisu-isteprestore.service
/lib/systemd/system/var-recovery.service
/lib/systemd/system/home-recovery.service
```

El consumidor `0x97a0` abre los archivos en lectura y usa `readahead`; no ejecuta ni habilita unidades. Evidence `ev_88866e8751e7eb7334480f51670efacd76d0cef031f22e531df0b168f2c519df`. Los cuerpos de esas unidades faltan. La tabla da nombres reales de búsqueda para firmware histórico, no prueba listeners, consola autenticable o modo debug vigente.

## 5. Reconstrucción USB/update: qué parte conocemos

| Etapa | Evidencia disponible | Estado |
|---|---|---|
| Selección desde USB/HMI | readme oficial BMW de UPD07044 | CONFIRMADO POR FUENTE EXTERNA para actualización de media/teléfono |
| Contenedor externo | tar con SWIP y SWUP | CONFIRMADO POR FUENTE EXTERNA |
| Selección de versión | tablas de compatibilidad por SWE/versión | CONFIRMADO POR FUENTE EXTERNA |
| Integridad de SWUP | SHA-256 declarado y verificado localmente | CONFIRMADO POR FUENTE EXTERNA |
| Autenticación criptográfica | estructura XML-DSig; trust store/verificador ausentes | NO SABEMOS su implementación/enforcement |
| Extracción/área de instalación | postinst referencia `/aufs/kisu/install_area` | CONFIRMADO POR FUENTE EXTERNA en rama histórica |
| Sustitución de archivos | instrucciones de `post_inst.scr` y FIS | CONFIRMADO POR FUENTE EXTERNA en rama histórica |
| Rollback | función de error y nombres de unidades | Parcial; rollback general NO SABEMOS |
| Lectura/exportación de filesystem/logs por USB | sin handler o contrato encontrado | NO SABEMOS |
| Recovery USB que abra SSH en nuestra HU | función histórica sin caller, otra versión | NO SABEMOS |

El [readme BMW de UPD07044](https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/pdf/Readme_UPD07044_en.pdf) documenta actualización y restauración de software previo. No documenta un comando de shell, dump o exportación diagnóstica. Restaurar software es una operación modificadora; no se propone probarla.

## 6. Firma de AppL Run, comprobada a nivel ARM

**CONFIRMADO POR FUENTE EXTERNA, artefacto aplicable:** en `ConnStarter` la rama Run añade:

```text
0x26740                 getpid()
0x26748 / 0x2674c       guarda PID y valor 1
0x26774                 primer tipo 0x73 ('s')
0x2677c                 segundo tipo 0x69 ('i')
0x26758 / 0x2675c       tercer tipo 0x62 ('b') en argumentos de pila
0x26780                 dbus_message_append_args(..., 0 terminador)
```

Resultado: firma de entrada enviada por ese cliente **`sib`**: string de servicio, int32 PID, boolean true. Stop envía **`s`** en `0x26788–0x26798`.

Bytes originales preservados por REA `ev_5ac6a8a269cc9d407ecbbb3737ff3a31a7a988380b9e25ed5675c99ef7c3da7e`; pseudocódigo previo `ev_34d43f37d9928e9be176cc684a2b7e7e388680b22745c51bd1a9ac4c99dedca0`.

**NO SABEMOS:** firma de respuesta, semántica del booleano, allowlist y contrato completo del servidor. No se afirma `Run(binary_path, args)` ni ejecución arbitraria. No se ha invocado desde el vehículo.

## 7. Decisión entre ENET, USB y UART/banco

| Opción | Decisión actual | Evidencia que cambiaría la decisión |
|---|---|---|
| ENET | No repetir puertos. Priorizar offline equivalente 130 de earlystarter + `sshd.service`, firewall y modo debug. El código histórico aumenta el valor de esta búsqueda, no autoriza conexión nueva. | caller/trigger y configuración aplicables a nuestra versión; entonces una comprobación limitada de listener en estado justificado |
| USB | No insertar paquetes para intentar acceso. El material descubierto contiene cambios de arranque, no exportador read-only. No seguir acumulando UPD salvo contenido nuevo identificado. | handler de exportación/maintenance específico, inputs/efectos reconstruidos y compatibilidad exacta |
| UART/banco | Mejor siguiente fuente de evidencia propia si el firmware exacto sigue inaccesible, empezando por identidad de PCB y adquisición pasiva. No alimentar un banco ni conectar adaptador con el material actual. | etiqueta/revisión, trazado del canal hacia Tegra, nivel eléctrico y HU TX confirmados; después RX-only para boot log |

La UART externa opcional Log & Trace del RFQ podría terminar en el MCU secundario; no se equipara a la consola Linux. El binario histórico nombra consolas pero no pinout ni baud. Una señal con logs MCU no confirmaría acceso Linux.

**Resultado concreto:** se encontró por primera vez código EntryNav que invoca sshd y se identificaron los nombres de servicios que necesitamos, pero en una rama no aplicable y sin trigger alcanzable. La siguiente prueba útil aún es documental/forense: comparar esos componentes con rootfs de rama 130; si no se consigue, adquirir boot log pasivo tras identificación física. No hay ahora bytes de activación ENET/USB justificados para transmitir.

Snapshots: `analysis/rea/earlystarter_110_reference_snapshot_01.json` y `analysis/rea/ConnStarter_run_abi_snapshot_02.json`.
