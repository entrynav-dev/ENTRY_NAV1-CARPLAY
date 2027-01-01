# F028 antes de Linux: Gateway y Maincontroller internos de EntryNav

Fecha: 2026-10-29. Alcance: archivos locales **130.026.001** de SWFL245C/245D/245E. No se ejecutó código del firmware, solicitó una sesión, pidió una seed, envió una key ni transmitió tráfico. Aquí «Gateway» es el **nombre KIS del componente SWFL0000245C de la HU**, no una identificación del gateway externo Lear observado en ENET.

**Seguimiento de esta nota:** [28a](28a_uds_session_security_fields_proof.md) resuelve la asociación formal con SID10/SID27, el ejecutor de la tabla, los escritores y la conversión de selectores a máscaras. La inferencia de sesión/seguridad de esta pasada queda demostrada para la referencia, precisando15 como selector impar de acceso desbloqueado. La aplicabilidad130.008 sigue pendiente.

## Hallazgo principal y su límite

**CONFIRMADO POR FUENTE EXTERNA — código y tablas de la referencia:** hay un dispatcher anterior al proceso Linux que encuentra F028 y llama a un callback con comprobaciones propias. El camino no consiste en pasar indiscriminadamente cada activación a `debug_mode_manager`.

La rama de activación con valor1 exige que dos campos de estado leídos en Maincontroller produzcan **0x60 y0x15**. De lo contrario, el callback conserva un estado interno que el constructor de respuesta traduce a **0x7E**. La consulta Results toma una rama distinta.

**INFERENCIA FUERTE:** esos campos representan sesión diagnóstica y nivel de seguridad desbloqueado. Se siguieron hasta el handler que devuelve parámetros de sesión y hasta un escritor que sólo se llama después de una verificación de key exitosa. Falta enlazar formalmente esos handlers con el registro exterior de SID0x10/0x27 para elevar sus nombres/contrato completo a identificación inequívoca. **Los valores0x60/0x15 no se proponen como comandos.**

**NO SABEMOS:** los mismos bytes/condiciones en130.008.*, valores runtime en nuestra HU, controles anteriores, algoritmo/credencial autorizada ni el puente completo entre la cola aquí encontrada y el método VMOST Linux. No se afirma que ya tengamos un desbloqueo ni una ruta aplicable.

## 1. Recuperación pequeña y trazable

**CONFIRMADO POR FUENTE EXTERNA — contenedores y XML:**

| Componente | Payload SHA-256 | Lo recuperado | Versión medida por F101 |
|---|---|---|---|
|Gateway, SWFL245C130.026.001|`d5159ba209ddfd385d0ec04a90020d81922a7597401e885a2a262cbdef149873`|4segmentos NRV→786432bytes|130.008.001|
|Vehiclecontroller FADO, SWFL245D130.026.001|`3f1693d7b6343894cb049a89ec7c3ecee43f6d7aa51362b96144af0018c13cb6`|1segmento NRV→262144bytes|130.008.001|
|Maincontroller ESOC, SWFL245E130.026.001|`9c16c7e37cb28b0d5898b1dfcd4c2f9dd79ca4f54049dbd6bf6558ff591b30f1`|1segmento sin compresión,262144bytes|130.008.001|

Se usaron `inspect_psdz_flashblocks.py` y el decodificador UCL seguro ya verificado. Para cada segmento NRV hubo una salida única aceptada: consumo completo y longitud exacta por `ucl_nrv2b_decompress_safe_8`. Los otros decoders no se aceptaron. No se verificó la firma BMW ni se estableció el algoritmo CRC16 declarado en XML.

Los seis segmentos son contiguos según sus direcciones XML, de0x40000 a0x17FFFF. Se creó una imagen de análisis de1310720bytes, SHA-256 **`6de5425a554f72514147bd0de22c8d79272e5e64f9c7f70f92ff1e90bba60bb0`**, con mapping y hashes de cada miembro en `analysis/firmware/entrynav_gateway_fado_main_130_026_mapped_27/mapping.json`. Son direcciones declaradas de la referencia, no mediciones de memoria del carro.

**INFERENCIA FUERTE — arquitectura del código:** PowerPC VLE produce prólogos, ramas, tablas y referencias cruzadas coherentes entre estos componentes. Ghidra se configuró como `PowerPC:BE:64:VLE-32addr` con contexto `vle=1`; eso no identifica por sí solo el modelo físico exacto de MCU. Sus prototipos/valores de retorno son reconstruidos y se contrastaron con instrucciones. No se adopta el resultado automático de un `undefined4` retornado como si fuera el contrato ABI original.

## 2. Consumidor real y corrección de la primera asociación

**CONFIRMADO POR FUENTE EXTERNA — `0x14c310`:** comprueba longitud mínima3, extrae subfunción y RID del payload y los guarda en dos campos globales. RIDs especiales toman otras ramas; para F028 llama a `0x4cd2c`.

`0x4cd2c` pasa a `0x4c530` el inicio de tabla **0x4D7E0** y longitud **0x2A registros**. El consumidor usa stride8, compara el RID de **registro+4** y llama al puntero de **registro+0**, enmascarado con0xFFFFFFFE.

| Entrada verificada | Bytes big-endian | RID real | Callback real |
|---|---|---|---|
|índice32,VA0x4D8E0|`00 0D DB C0 F0 28 00 00`|F028|0xDDBC0|
|índice33,VA0x4D8E8|`00 0D D9 90 A0 48 00 00`|A048|0xDD990|

La primera lectura de candidatos había asociado F028 con el puntero **siguiente**,0xDD990. El consumidor refuta esa asociación: **0xDD990 pertenece a A048**. Sus condiciones basadas en selectores8/0x3D no se atribuyen a F028. Los archivos iniciales se conservan para trazabilidad, pero no apoyan la conclusión final.

Verificador reproducible: `scripts/inspect_entrynav_gateway_dispatch_27.py` → `analysis/firmware/entrynav_gateway_dispatch_tables_27.json`. Relee los42registros, comprueba ambas asociaciones y conserva las ramas candidatas. Las coincidencias de bytes solas no se presentan como callers ejecutados.

## 3. Control observado en el callback F028 correcto

**CONFIRMADO POR FUENTE EXTERNA — cuerpo0xDDBC0..0xDDC5B y assembly:**

| Rama observada | Condición antes de llamar a0x4C480 |
|---|---|
|Subfunción1|Longitud de payload4|
|Subfunción1, byte de activación1|Getter0x14A09C devuelve0 y byte0x60; getter0x14A0DC devuelve0x15|
|Subfunción1, otro byte|No aplica esa pareja de comparaciones en este callback; el valor todavía puede ser rechazado por Linux|
|Subfunción2|Estado internoF1; no reenvía aquí|
|Subfunción3|Longitud3; no usa la pareja de comparaciones de activación en este callback|
|Otra subfunción o longitud incompatible|Estado internoF1 o2 según rama|

No se construye una trama con estos datos. Longitudes son las del payload que maneja este handler, no del paquete Ethernet entero. La ausencia de una condición en Results no demuestra ausencia de restricciones en el dispatcher exterior o la versión instalada.

**CONFIRMADO POR FUENTE EXTERNA — dos campos y sus lectores:**

- `0x14A09C` lee el byte de referencia en0x4005A524 si el subsistema está inicializado; en fallback devuelve byte1 al caller y resultado0.
- `0x14A0DC` lee el byte siguiente,0x4005A525; fallback0.
- El callback sólo llama a0x4C480 si su estado interno final es0.
- `0x4C480` marca un flag, guarda el puntero de petición y llama a0x77A50 con argumentos0xB/4. **INFERENCIA FUERTE:** despacho asíncrono por evento. La función consumidora de ese estado y su envío VMOST aún no están unidos extremo a extremo.

Estas direcciones son observaciones del código de referencia, **no offsets autorizados para leer/escribir en el vehículo**.

### Correspondencia con sesión y seguridad

**CONFIRMADO POR FUENTE EXTERNA — código preservado:**

1. `0x14AFE8` acepta un byte de selección, busca una de ocho entradas de6bytes en0x148D18, usa el primer campo como estado previo y produce una respuesta de5bytes con selección y dos parámetros temporales. La tabla incluye01,02,03,41,42,43,60 y un registro cero.
2. `0x14AD18` separa peticiones impares/pares, usa una tabla de niveles, distingue secuencia pendiente, genera un desafío y verifica una respuesta con llamadas distintas. Contiene respuestas negativas24/35/36/37 y un contador de intentos.
3. Sólo tras resultado0 del verificador llama a `0x14A110` con el selector del nivel; ese escritor guarda el segundo campo,0x4005A525. No se ejecutó ese verificador ni se analizó aquí cómo calcular una respuesta válida.

**INFERENCIA FUERTE:** primer campo = sesión actual, segundo = nivel desbloqueado por el flujo SecurityAccess. Esto explica una barrera anterior al callback Linux. Para cerrar formalmente nombres y cobertura faltan el registro exterior de esos handlers y las políticas previas por transporte/cliente.

### Rechazo: internoF5 no es NRCF5

**CONFIRMADO POR FUENTE EXTERNA — `0x4C040`:** el constructor común traduce estado internoF5 a0x7E, F1 a0x12,2 a0x13,4 a0x22 y F6 a0x33. Hay otros estados y validaciones de secuencia/longitud de respuesta. Se preserva la distinción entre enum interno y código de respuesta.

Se contrastó el retorno con assembly: después del callback indirecto en0x4C660, el consumidor guarda los registrosr3/r4 en dos palabras consecutivas en0x4C666/0x4C66A. El callback carga sus dos palabras de retorno al salir. El pseudocódigo con un prototipo escalar incompleto no se usa para negar la propagación del estado; se conservan esas instrucciones en `f028_gate_and_identifiers.json`.

Por tanto, un futuro0x7E no se podría interpretar automáticamente como «RID inexistente» ni como una negativa del proceso Linux: esta referencia puede producirlo **antes de reenviar la activación**. Un0x7E real en nuestra HU aún requeriría registrar solicitud, contexto y alcance; no se observó tal respuesta en esta pasada.

## 4. Artefactos aceptados y límites del análisis

En `entrynav_gateway_fado_main_130_026_mapped_27`:

- `f028_gate_and_identifiers.json`: callback correcto, getters, consumidor de tabla y wrapper.
- `main_sid_and_return_status.json`: handler de rutina, construcción de respuesta y timeout.
- `session_field_writer.json`: escritor del segundo campo y handler compatible con control de sesión.
- `security_access_writer.json`: flujo de desafío/verificación que escribe ese campo.
- Cada salida tiene su log; incluye instrucciones, referencias, cuerpo y pseudocódigo. Son resultados de un script Ghidra propio, **no REA Evidence IDs**.

En `entrynav_gateway_130_026_mapped_27` se conservan los intentos previos. El primero sin contexto VLE produjo `halt_baddata` y cuerpos de1byte: **interpretación fallida**, no evidencia de funciones vacías. El siguiente con `vle=1` decodificó coherentemente. Una salida cuyo decompilador diga `completed` no basta si hay instrucciones inválidas; el runner comprueba ahora también cuerpo/instrucciones y `halt_baddata`.

La recuperación es selectiva. No hay CFG completo de todos los handlers, auditoría del bootloader ni identificación de todas las comprobaciones de sesión/seguridad. No se interpreta un acceso estático a RAM no adquirida como el valor actual de ese campo.

## 5. Consecuencia para el proyecto

**Decisión:** ENET sigue siendo la ruta lógica más prometedora para investigar acceso normal, pero la activación debug no está demostrada ni lista para nuestra130.008. Hay evidencia de un control upstream concreto que debe compararse con nuestra versión, además del dispatcher Linux y sus permisos.

Prioridades offline: recuperar contrapartes exactas Gateway245C/Maincontroller245E130.008.001 y EVFS2465130.008.003; completar registro exterior/consumidor del evento. No se solicita entrar a sesión0x60, desbloquear nivel0x15 o activar debug. Esos pasos exceden una lectura y no se convierten en la siguiente prueba automática. HmiMain3D permanece después del acceso inicial.
