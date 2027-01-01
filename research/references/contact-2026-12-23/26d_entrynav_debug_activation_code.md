# EntryNav 130.026.001: cadena de control de SSH y puente diagnóstico candidato

Fecha: 2026-10-25. Análisis estático REA–Ghidra de binarios recuperados. Sin ejecutar comandos del firmware, métodos D-Bus, tráfico UDS, cambios de firewall, coding o escrituras al vehículo. No se aplican direcciones/callbacks de esta referencia a la versión instalada.

**Seguimiento2026-10-29:** docs/27a resuelve el dispatcher Linux y confirma SID0x31/RIDF028; docs/27d encuentra el callback anterior en Gateway interno de la HU y sus condiciones. Las incógnitas de despacho de esta nota histórica no representan el estado más reciente. La compatibilidad130.008 y la cadena completa siguen sin demostrarse; conclusión vigente en `docs/27_initial_access_chain_status.md`.

## Resultado que cambia el bloqueo de acceso

**CONFIRMADO POR FUENTE EXTERNA — código de esta rama:** existe una cadena concreta entre un componente diagnóstico y el gestor de debug que controla SSH. Ya no dependemos sólo de encontrar una cadena `sshd` en un dump.

```text
vmostcdcfb: tabla de callbacks con identificador numérico F028
  → callback de activación Linux debug
  → execv /bin/debug_mode_manager con argumento start/stop
  → gestor cambia enlace/estado de sshd, módulos, reglas y estado persistente
```

**INFERENCIA FUERTE:** los nombres `Diag_RtnCtrlFnPtrStart...`/`MsgFlow...` y el formato de tabla corresponden a una interfaz de rutinas diagnósticas. **NO SABEMOS:** el contrato UDS completo, su filtro de sesión/autorización, el camino HSFZ/VMOST hasta esa tabla y su presencia/comportamiento en nuestra `130.008.*`. **F028 no se presenta como DID de lectura.** No se ha construido ni enviado una solicitud de activación.

La activación es modificadora. El hallazgo no autoriza probarla antes de resolver versión, permisos, efectos, reversión y backups. No se necesita conectar el carro para seguir reconstruyendo el dispatcher offline.

## 1. Arranque normal y Earlystarter

Artefacto `/bin/earlystarter`: ELF ARM, 49308 bytes, SHA-256 `912558507df277da806c456f52935b1184eee98efc7743eba1d99a97d32cf4fb`. Proviene del volumen `ev_fs`, no del initramfs de mantenimiento.

**CONFIRMADO POR FUENTE EXTERNA — `main`:**

- Adjunta UBI y monta `ubi1:app_fs` en `/aufs/opt` con flag 1 (`MS_RDONLY` en Linux).
- Monta `/dev/mmcblk0p5` en `/aufs/kisu` y `/dev/mmcblk0p6` en `/optmmc`.
- Si falta `/aufs/kisu/data/do_mount_overlay`, hace bind de `/aufs/opt` sobre `/opt`. La rama con overlay requiere las unidades/servicios correspondientes; no se simuló ni se creó ese marcador.
- Lanza `/bin/systemd` con `systemd.unit=start.target`, `SYSTEMD_UNIT_PATH=/lib/systemd/system` y `SYSTEMD_SKIP_API_MOUNTS=1`.

Esto corrobora el argumento `start.target` de la cabecera del kernel normal. El grafo de unidades muestra `start.target → multi-user.target`, cuyos enlaces incluyen SSH y el gestor de debug; el estado final depende de este último. Ver docs/26c.

REA `main`: **`ev_3843a8e3947efdb20f5e1ec8399b37ab46e56b3ba1434c9c24fbeb0187be0dd4`**. Snapshot: `analysis/rea/earlystarter_130_026_snapshot_01.json`.

### Startusbrecovery sigue sin ser una vía demostrada

La función también está en esta rama (`0xa0d4`): fork, espera 30 segundos, comprueba `/dev/sda`, carga un módulo EHCI y trata de ejecutar `/usr/bin/sshd` si no aparece el dispositivo. **No se encontraron callers directos en el análisis de este binario**; llamadas indirectas/exteriores permanecen desconocidas. Además, el daemon recuperado normal está en `/usr/sbin/sshd`; no se presume que el path alternativo se resuelva por un overlay no adquirido.

Pseudocódigo: `ev_e42871848cbb00e30527e01406ac3aab7226dc73bf953c845f2180178140865f`. Callers vacíos: `ev_3046e5a64638489ee6907a4afca65cf426e6d419ccfe10f4c63509677399fe90`. No se convierte el nombre de esa función en un procedimiento USB de activación.

## 2. Gestor real de modo debug/field

Archivo regular `bin/debug_mode_manager-3.9.0`, 29052 bytes, SHA-256 **`85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`**. El enlace lógico `bin/debug_mode_manager` apunta a él. Metadatos empaquetados: UID 0, GID 2002 (`udsdiag`, miembro explícito `hbcom`), modo 04750; no se restauraron esos permisos sobre archivos de análisis.

**CONFIRMADO POR FUENTE EXTERNA — flujo estático:**

| Rama del gestor | Resultado observado en código |
|---|---|
| `automatic`, estado persistente debug | Solicita SSH activo, módulos y reglas debug, conserva/escribe estado |
| `automatic`, estado field | Solicita SSH inactivo; usa un indicador coding para módulos/reglas field/híbridas |
| `automatic`, estado ilegible | Fallback a field; solicita SSH inactivo y escribe estado |
| `start` | Solicita modo debug con cambios de servicios/red/estado |
| `stop` | Solicita modo field con cambios de servicios/red/estado |
| `status` | Consulta y presenta debug/field/undefined; no proporciona acceso inicial |

La tabla describe ramas de código, no instrucciones para ejecutarlas. Ni siquiera `status` está disponible por ENET sin una interfaz que lo invoque; no se ha ejecutado en ninguna máquina.

`main` usa `/var/opt/firewall/switch`. `check_debug_mode` espera un formato de dos bytes y produce estado debug/field/indefinido; no se recomienda fabricar o modificar ese archivo. La persistencia efectiva puede ser alterada por el sistema instalado y sus overlays, que no se han adquirido live.

`get_coding_flags` invoca `CCodeDataMgrReaderInterface::GetValue(instance,4,0xb,0xff)` y comprueba valor 1 sin error. **Es una tupla de una API interna, no un DID, offset CAFD o parámetro FDL demostrado.** En field/default, un resultado verdadero afecta módulos ASIX/Edimax y reglas híbridas, **no convierte la rama en SSH habilitado**: la llamada de SSH sigue recibiendo false.

`set_sshd(true)` crea el enlace `/lib/systemd/system/multi-user.target.wants/sshd.service` hacia `/lib/systemd/system/sshd.service` y ejecuta `/bin/systemctl` con su tabla de argumentos. La rama false elimina el enlace y solicita detener el daemon. El código espera el proceso hijo y revisa su resultado. La rama `check_and_set_sshd` puede evitar la llamada si el enlace ya coincide con el estado esperado; un enlace empaquetado no garantiza que el daemon se inicie en cualquier estado runtime.

| Procedimiento / dirección de análisis | REA Evidence |
|---|---|
| main, `0xcca4` | `ev_6f99293b2119723a28189c2eb25dd15283902a4958b93143eaf158cae03329ab` |
| get_coding_flags, `0xab10` | `ev_ba5a76f916b9265ebeb9fdede31ac167c8b1138277a39928c321fd783601cfde` |
| check_debug_mode, `0xac20` | `ev_4bd1e02f73b7f587083e9ac13feb529c6904dd9adb50fca48ede77bc3f9da13d` |
| set_sshd, `0xbbc4` | `ev_9ff42e7be4d460104007295c2e9b70130140cd47535cad4f87e8659a3fc68861` |
| check_and_set_sshd, `0xbe84` | `ev_df6e490bdcc8237aefda47b6b2c62d20e93e0a5babff8e941c0d90d44e72e22f` |

Snapshot completo: `analysis/rea/debug_mode_manager_130_026_snapshot_01.json`. Son direcciones enlazadas de ese ELF, no offsets HU instalados ni direcciones live.

**INFERENCIA FUERTE:** un gestor que deshabilita SSH en field/default es consistente con haber observado TCP22 cerrado en nuestra HU. **No demuestra que ésa fuera la causa concreta** de la respuesta capturada, porque no leímos nuestro estado ni contrastamos esos bytes de firmware.

## 3. Puente encontrado en vmostcdcfb

La búsqueda acotada recorrió 4189 archivos regulares de EVFS/AppFS/árbol extendido (466584458 bytes). Sólo seis archivos contenían los literales buscados; el caller externo candidato al gestor fue `usr/bin/vmostcdcfb`. Esta búsqueda de strings sólo proporcionó la semilla; la conclusión siguiente usa código y una tabla binaria.

Artefacto: ELF ARM, 606804 bytes, SHA-256 **`24432367dea6be03737635d4c9647690c57465a8e39c248e4cc5d9c92f4cb964`**. Inventario lógico: `entrynav_evfs_flat_01`, índice 2482.

`FUN_0002ae14`, 728 bytes, referencia el nombre `Diag_RtnCtrlFnPtrStartLinuxDebugFacilitiesActivation_F028`. Lee un byte de activación, comprueba existencia de `/bin/debug_mode_manager`, hace fork/execv con uno de dos argv, espera y revisa retorno. Se observaron estas tablas, no se ejecutaron:

| Datos observados | Interpretación estática |
|---|---|
| argv en VA `0xa11c0` (file `0x911c0`) | `debug_mode_manager`, `stop`, NULL |
| argv en VA `0xa11cc` (file `0x911cc`) | `debug_mode_manager`, `start`, NULL |
| Registro .data en file `0x93b90` / 605072 | palabras `0xf028`, `0x2ae14`, `0x2b118`, `0` |
| Registros vecinos con formato comparable | `0xf020`, `0xf021`, `0xf026`, otros IDs/callbacks |

La sección fue comprobada a partir de la tabla ELF: `.data`, file offset `0x93828`, VA `0xa3828`, 1098 bytes. Se evita confundir un valor de una tabla de símbolos o un UUID ODX con un identificador de rutina. La búsqueda textual en los ODX recuperados no aportó una definición exacta de LinuxDebugFacilitiesActivation; coincidencias de `f028` dentro de UUID no se aceptan.

La rama de activación maneja dos valores y rechaza otros. No se da aquí una trama de transporte: la longitud, empaquetado, contexto y autorización del dispatcher siguen pendientes. Los códigos de retorno internos **no se interpretan automáticamente como NRC UDS**.

- Dossier del callback: **`ev_f2bfd2db1b6eccec86b4db1a7debab21906ca34d90695a2e64cdd0f2aa772a2b`**.
- Bytes de la tabla argv: `ev_7340fe89a2990bb16678b1b06080b040f5ad16102d6677da7c7c8da1f134bf5d`.
- Mapa de archivo y contexto binario: `analysis/firmware/entrynav_linux_debug_callback_table_01.json`.
- Búsqueda/candidatos: `entrynav_access_callers_literals_01.json` y `entrynav_vmost_debug_activation_seed_01.json`.
- Snapshot preservado, sesión cerrada: `analysis/rea/vmostcdcfb_linux_debug_130_026_snapshot_01.json`.

El callback no tuvo callers directos reconstruidos por Ghidra; la tabla de punteros aporta la relación estática, pero su consumidor debe reconstruirse antes de afirmar alcanzabilidad por ENET. El callback de flujo en `0x2b118` no estaba definido como función en el análisis automático; no se inventó su pseudocódigo.

## 4. Decisión concreta y condición de prueba

**Prioridad offline:** seguir el consumidor de la tabla, máscaras de sesión/seguridad y adaptación VMOST/HSFZ, y localizar una referencia de nuestra versión instalada. Esa investigación es más específica que repetir escaneos de puertos, ejecutar jobs IDR o insertar un pendrive de otra plataforma.

No se propone una prueba activa ahora. Para formularla faltarían:

1. compatibilidad de nuestra rama y evidencia de que el dispatcher usa ese registro;
2. protocolo exacto y condiciones de sesión/autorización;
3. estado previo, respaldo verificado y procedimiento de reversión;
4. autorización específica para el cambio modificador, porque no es una lectura read-only.

Si la rama instalada no contiene ese mecanismo o su tabla no es alcanzable por esa ruta, la hipótesis de activación se refuta para esa combinación. Un timeout o un puerto cerrado no resuelve por sí solo esos puntos. No se probaron credenciales ni se modificaron servicios, enlaces, flags, coding o firewall.
