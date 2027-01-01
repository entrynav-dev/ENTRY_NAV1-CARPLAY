# F028: despacho Linux, llamadores y límites de permisos

Fecha: 2026-10-29. Alcance: análisis estático de `vmostcdcfb` de **SWFL00002465 / 130.026.001**. No se transmitió ninguna solicitud, ejecutó firmware, cambió sesión ni invocó el gestor. Nuestra versión medida del componente es **130.008.003**; las direcciones siguientes pertenecen al ELF de referencia.

Seguimiento: [28b](28b_f028_mcu_to_vmost.md) y [28c](28c_f028_vmost_to_manager.md) resuelven el productor/evento, el contratoIMC y el despacho Linux previo a este receptor; [28a](28a_uds_session_security_fields_proof.md) demuestra los controlesSID10/27. La declaración de tramos pendientes de esta nota refleja la pasada27, no el cierre posterior.

## Resultado

**CONFIRMADO POR FUENTE EXTERNA — bytes y código de la referencia:** F028 es un **RID del servicio RoutineControl0x31** en este proceso. Su ejecución llega mediante un método VMOST a `CCDCFBStub`, pasa por el dispatcher de SID y después por la tabla de rutinas. No es un DID del servicio0x22 ni una interfaz de shell.

**NO SABEMOS:** si la rama instalada conserva este contrato, qué restricciones aplica el productor diagnóstico antes de VMOST y qué condiciones de sesión/seguridad efectivas rigen en nuestra HU. Los controles del Gateway de referencia ahora encontrados se documentan en docs/27d; no se declara la cadena completa libre de controles.

## Identidad y evidencia preservada

`usr/bin/vmostcdcfb`: 606804bytes, SHA-256 `24432367dea6be03737635d4c9647690c57465a8e39c248e4cc5d9c92f4cb964`. Archivo plano `analysis/firmware/entrynav_evfs_flat_01/regular_files/file_02482.bin`.

- Snapshot REA nuevo: `analysis/rea/vmostcdcfb_dispatch_130_026_snapshot_27.json`, 14984033bytes, 36registros de evidencia al guardar.
- Verificación independiente de tablas/argv/unidades: `scripts/inspect_entrynav_dispatch_tables_27.py` → `analysis/firmware/entrynav_dispatch_tables_27.json`.
- Dos funciones no creadas por el análisis automático: `analysis/firmware/entrynav_dispatch_recovered_functions_27.json`. Recuperación estática con `scripts/ghidra/RecoverEntryNavDispatch.java`, desde entradas observadas en EHABI/tabla/vtable. Su pseudocódigo no se atribuye a REA ni se presenta como código fuente original.
- Límites EHABI: `analysis/firmware/entrynav_dispatch_exidx_27.json`.

**CONFIRMADO POR FUENTE EXTERNA:** el script comprueba el hash del ELF, mappings file-backed, un único registro F028, sus tres callbacks, vtable y los tres argv. No valida firmas BMW ni comportamiento runtime.

## 1. Quién recibe la petición dentro de Linux

**CONFIRMADO POR FUENTE EXTERNA — constructor, instrucciones y unidad systemd:**

1. `vmostcdcfb.service` declara `User=udsdiag`, requiere `vmostd.socket` y ejecuta `/usr/bin/vmostcdcfb`. El socket es Unix local `/run/vmost_sockstream`.
2. `main` (`0x11a98`) busca `udsdiag`, intenta `setuid`, construye `VMOSTDispatcher`, registra el stub y entra en el main loop GLib. La instrucción `0x11d34` llama `registerStub` con el objeto global `0xa3d50`; el pseudocódigo omite un argumento y se contrastó con assembly.
3. El inicializador `0x11edc` construye ese objeto con instancia3. El constructor base `0x13220` pasa FBlockID`0xf0` a `CStbBase`.
4. La inicialización `0x131d0` pasa el método de diagnóstico situado en objeto+`0x308`, el propietario y **FuncID0x200** a `initStubData`. Los registros ARM `r0..r3` en `0x131ec..0x131fc` resuelven un prototipo incompleto del decompilador. Este FuncID **no es** el RIDF028.
5. `0x13428` acepta OpType6, lee un UWord y un stream y exige `checkEOF`; de lo contrario devuelve error de método. `0x13410` carga el propietario en miembro+`0x14` y llama a su slot virtual+`0x28`.
6. El vptr de `CCDCFBStub` es `0xa13c8`; slot+`0x28`, en `0xa13f0`, contiene `0x14b74`. Así se resuelve el enlace indirecto que no aparecía como caller directo del receptor.

| Eslabón | REA Evidence |
|---|---|
| main | `ev_0360617439a94db31d9898a8fba267438ce2636758de3faeccf9b26db666fc86` |
| assembly de main | `ev_679bcdeaf104abbca8da13ba4fd196c49e46e435149124c8c3a0126da978e6f7` |
| inicializador | `ev_ad9bf456b2d8834867d4983afa48b1dd398fb2c9cba7f603e0de3b65585cef8a` |
| constructor base | `ev_57d4b608cea9c416cd4d23b84415d1b6941a0bacc0c25cd14bb56615def31918` |
| inicialización del método, assembly | `ev_dcfc9206a81b548ad9138e901e409b75091ef1f654b5f6aa29262848cc815bd0` |
| parser del método | `ev_8834910129e70413517dfe47a19a89db3546edeb76805f4ff481847e75f9bfda` |
| llamada virtual, assembly | `ev_e81dcd2913b8394c6a7c0f9fbcc1ee065f07c721365a8fd5d098291691929dcf` |
| bytes de vtable | `ev_4ab0c1bd07899905300b4c4142aefaedadade706b8a46d987520afe07c3bec53` |

**NO SABEMOS:** el productor extremo a extremo de este método desde el HSFZ del carro. Configuración IMC, cola del Gateway y filtros aportan eslabones, pero no se reemplaza ese hueco con una flecha presentada como demostración. VMOST/D-Bus locales no quedan accesibles a la laptop por conocer su contrato.

## 2. Del método al RID

**CONFIRMADO POR FUENTE EXTERNA — cuerpo recuperado de `0x14b74`:** extrae el stream, añade un UWord de contexto al final del buffer y separa SID/payload. En estado normal llama a `Diag_HandleSidReq` (`0x14744`). La interpretación del UWord como dirección diagnóstica de origen es **INFERENCIA FUERTE** por su recorrido; no se usa como prueba de autenticación.

La selección alternativa consulta un byte en objeto+`0x398`, inicializado a0. El cuerpo de `Diag_HandleDataRescue` y las ramas que lo establecen corresponden a un flujo de rescate/transferencias. Ese byte **no está identificado como nivel de SecurityAccess**. F028 no está entre los tres RID que seleccionan ese flujo en el receptor. Si ya está en rescate, la rama de rutinas de ese handler no ofrece F028 como rutina normal.

`Diag_HandleSidReq` separa explícitamente SID0x31 hacia `Cdc_RoutineControl_Mandatory` (`0x163c8`). Éste lee subfunción y RID big-endian y llama a `DIAG_ServiceRtnCtrlExec` (`0x16dd0`).

**CONFIRMADO POR FUENTE EXTERNA — consumidor de la tabla:** `0x16dd0` busca el RID en registros de16bytes, con límite61 y sentinelFFFF. Si encuentra el registro, selecciona callback Start(+4), Stop(+12) o Results(+8), rechaza subfunciones no soportadas y no llama punteros nulos.

| Subfunción interpretada por ese consumidor | Campo de F028 | Destino |
|---|---|---|
|1, Start|+4|`0x2ae14`|
|2, Stop|+12|NULL; se rechaza en este dispatcher|
|3, Results|+8|`0x2b118`|

Registro observado: VA`0xa3b90`, fileoffset605072, índice54 de la tabla iniciada en`0xa3830`: palabras little-endian `0000f028 / 0002ae14 / 0002b118 / 00000000`. Hay60registros hasta el sentinel, incluido éste; el límite61 es el del código, no60rutinas válidas.

La tabla `Diag_ServiceDesc` de12bytes es distinta: el consumidor `0x16b38` busca **DIDs** para lectura/escritura. Su nombre no la convierte en una tabla de permisos de F028.

| Eslabón | REA Evidence |
|---|---|
| dispatcher SID | `ev_c2d4d1390fa34d02c94183016cae5e216d008d7b554975a491dde5d6bf021af0` |
| wrapper RoutineControl | `ev_20fe3f98ed95ce785f811eba163154f0cbc2395b2697a370dbdbf57b7944e30a` |
| consumidor RID | `ev_fa6902a4fa29452cf3c94ad23fd212dea16d61ce79a93f0823f52fef7b5db9d3` |
| tabla completa, bytes | `ev_68f8e5b2f9549647079f2d2675a0e5aed5ae3c4a1ac6671e0a2f17a11aeed9ca` |
| handler DataRescue | `ev_d53ef556483efe78107f8761d5451d7b299d3e564371b0cfe3cbd81862088cce` |
| getter de byte de modo | `ev_3c2013d6a1216363a22cc45856f08b7103a3bd25d296e6b61662fe5cb963c878` |
| consumidor de tabla DID separada | `ev_438f92dfddc1276d402dad130346edc8147b6705b4202cd61aa2ed1c9e709500` |

## 3. Qué verificaciones se vieron y cuáles siguen abiertas

**CONFIRMADO POR FUENTE EXTERNA — alcance de los cuerpos anteriores:**

| Capa | Control observado | Límite |
|---|---|---|
|Método VMOST|OpType6, deserialización y EOF|Validez de mensaje no equivale a autenticación|
|Receptor CDC|Selección normal/DataRescue; copia/contexto|No se reconstruyó la política del productor|
|SID normal|Límite superior y selección de servicios|No basta para certificar todas las longitudes mínimas|
|Tabla RID|Existencia, subfunción, callback no nulo|Sin máscara de sesión/seguridad en sus16bytes|
|StartF028|Existencia del gestor, valor de activación, fork/exec/espera|No se verificó acceso remoto al callback|
|Procesos/permisos|CDC como udsdiag; manager empaquetado root:2002,04750|Metadatos de archivo no demuestran setuid efectivo live|
|VMOST antes de CDC|Filtrado por FBlock/Inst/FuncID/OpType y cliente|Política/estado efectivos pendientes; docs/27c|
|Gateway antes del canal Linux|Condiciones locales alrededor de F028|Nuevas ramas documentadas en docs/27d; semántica y sesión pendientes|

En el tramo **receptor Linux → dispatcher SID → dispatcher RID → StartF028** inspeccionado no se observó una comprobación explícita de sesión diagnóstica, seed/key, contraseña o nivel desbloqueado. **NO SABEMOS:** si la aplica otra capa. No se concluye «F028 sin seguridad», «funciona en defaultSession» ni «basta ENET».

La unidad y `main` confirman la intención de ejecutar como udsdiag. El UID/GID/mode del gestor provienen del inventario UBIFS; no se restauraron en Windows/WSL. Estado de mounts `nosuid`, overlays, políticas de ejecución y credenciales efectivas de la unidad instalada permanecen desconocidos.

## 4. Results tampoco es un simple lector de memoria

**CONFIRMADO POR FUENTE EXTERNA — función recuperada `0x2b118` y literales verificados:** hace fork, abre/crea `/tmp/CDC_IC_DebugStatus.txt` con flags0x42 y modo0600, redirige stdout/stderr, ejecuta el manager con argv`status`, espera y lee el texto. Traduce `field`/`debug`/otro a un byte.

Esto **no activa `start`**, pero genera archivo temporal y procesos. No se ha propuesto ni enviado como prueba puramente pasiva de la HU. En otra versión, esos efectos no pueden darse por iguales.

Los argv en `0xa11c0`, `0xa11cc` y `0xa11d8` son respectivamente stop/start/status; el callback Start es distinto del callback Results. Los literales de `/tmp`/manager/field/debug se reconstruyeron con los mappings ELF y sumas PC-relative del código; están en `entrynav_dispatch_tables_27.json`.

## 5. Decisión de esta pasada

El despacho **dentro del proceso Linux de referencia** queda reconstruido. La cadena anterior sigue parcialmente abierta y, además, no hay contraparte130.008 para comparar. No se confecciona una activación F028, no se solicita un cambio de sesión y no se prueba una contraseña. La comparación exacta está en docs/27b, las interfaces en27c y el nuevo control upstream en27d.

Una eventual prueba deberá tener solicitud exacta, interpretación de negativos/inconclusos y efectos conocidos según docs/00. Aquí no se recomienda una nueva prueba activa: sigue habiendo trabajo offline concreto que resuelve los bloqueos.
