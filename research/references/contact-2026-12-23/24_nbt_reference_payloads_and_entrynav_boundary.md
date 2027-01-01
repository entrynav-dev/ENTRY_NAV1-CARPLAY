# NBT SSH, IPL y HDD/SSD: análisis de referencias y límites EntryNav

Fecha: 2026-10-23. Alcance: dos archivos suministrados por el usuario y dos hilos públicos. No ejecución de payloads, emulación, instalación, USB al vehículo ni pruebas ENET/UART.

## Resultado y criterio de decisión

Los materiales sirven para investigar **cómo se obtiene ejecución en NBT**, no como procedimiento aplicable a nuestra HU_ENTRYNAV. La biblioteca recuperada es **ELF32 x86** y contiene una nota de propietario QNX; nuestro árbol OEM aplicable contiene **ARM32/Linux**. No se debe insertar `NBT_SSH.BIN` en nuestra HU ni renombrarlo como actualización EntryNav. `LP2022...` queda sin formato funcional identificado.

**CONFIRMADO POR FUENTE EXTERNA, sólo en el artefacto NBT aportado:** el plugin analizado intenta invocar un comando que deshabilita PF y otro que lanza sshd en puerto 31. Esto no es una operación read-only del sistema donde se ejecute. Su funcionamiento real, privilegios y efectos persistentes en una HU no fueron observados.

**INFERENCIA FUERTE:** no es un binario directamente compatible con la ABI ARM/Linux observada en el paquete OEM aplicable a nuestra EntryNav. Diferencias de CPU, dependencias y contrato de loader impiden tratarlo como activador universal. No se presupone que nuestra HU tenga el loader SRM ni que copiar/recompilar ese plugin supere la validación de paquetes o proporcione acceso inicial.

## 1. Identidad y conservación

| Archivo aportado | Bytes | SHA-256 |
|---|---:|---|
| `NBT_SSH.BIN` | 10240 | `7cb83e5524aa8921fa698e1cd21b4bac23c3110324196171866dfa1f6799d711` |
| `LP2022_bmwNBT_App_v3.0.bin` | 74744 | `37dbb7f53de3b8cbf2346fa5cfde78811edd83ae18b680b97c66852473d0bf4d` |

Originales: `%USERPROFILE%\Downloads`. Copias, miembros regulares e inventario completo: `analysis/firmware/nbt_user_references_01/`. Script reproducible: `scripts/inspect_nbt_reference_payloads.py`.

El extractor analítico **no usa extractall**, no crea enlaces ni materializa rutas almacenadas. Lee únicamente bytes de miembros regulares y los guarda con nombres planos nuevos. Esto importa porque el TAR está estructurado con un enlace absoluto y rutas superpuestas.

## 2. Estructura exacta de NBT_SSH.BIN

Inventario leído con Python tarfile y contrastado con `tar -tvf`:

| Índice | Offset de cabecera / datos | Tipo y tamaño | Nombre / destino |
|---|---|---|---|
| 0 | `0 / 512` | symlink, 0 | `SWIP_000014AF_002_255_077.xml/423/114` → `/var` |
| 1 | `512 / 1024` | regular, 0 | `SWIP_000014AF_002_255_077.xml` |
| 2 | `1024 / 1536` | regular, 4421 | `SWIP_000014AF_002_255_077.xml/423/114/opt/sys/libsrm.so` |
| 3 | `6144 / 6656` | regular, 267 | `SWIP_000014AF_002_255_077.xml/423/114/opt/sys/srm.cfg` |
| 4 | `7168 / 7680` | regular, 0 | `SWIP_000014AF_002_255_077.xml/423/114/opt/sys/empty.so` |

**CONFIRMADO POR FUENTE EXTERNA — bytes del archivo aportado:** el supuesto manifiesto XML está vacío. No equivale a un manifiesto BMW con firmas verificadas. La estructura usa el nombre XML simultáneamente como prefijo de rutas. No se probó cómo lo procesa el instalador NBT ni si sigue el enlace; la ruta escrita por un handler real sigue sin observarse. Un TAR válido a nivel de headers no implica un paquete autorizado, inocuo o seguro de extraer convencionalmente.

`srm.cfg`, SHA-256 `f268c29089b24aabd88e28f3d0d12cfcf20d71ea82ac6736ac1592f0bace1306`, declara `SRM-config`, ToolSpec ActionId `1`, Name `/../var/opt/sys/libsrm`, SinkId `3`, Arg `0` y StartupSpec ActionId `1`. Su semántica de carga depende de un SRM no incluido; no se ejecutó.

## 3. Análisis nativo del plugin

Miembro: `member_02_libsrm.so`, SHA-256 `46886d39fad4e95849a108f1d6ac6b31e248924a0af6338e11c0abf19690eace`.

- Cabecera ELF: clase 32, little-endian, ET_DYN, EM_386 (`3`). `file` confirma Intel 80386, biblioteca compartida sin stripping.
- Dependencias DT_NEEDED: `libcpp.so.4`, `libc.so.3`; DT_SONAME `libsrm.so.1`.
- Nota en offset de miembro `0x59c`: bytes `040000000800000003000000514e58000000000000100000`, propietario `QNX`. `readelf -n` advierte `corrupt QNX note: data size is too small`; no se infiere una versión QNX ni un contrato ABI completo de esa nota.
- Ghidra importó con base analítica `0x10000`. Sus direcciones siguientes **no son offsets de archivo ni direcciones de nuestra HU**.

### Funciones verificadas estáticamente

| Función / dirección analítica | Observación | REA Evidence |
|---|---|---|
| `plugin_cb_main`, `0x104df`, 62 bytes | llamadas system con los dos literales siguientes, sleep(15), salto al bucle | `ev_5e4050a57bc6d47ad488b59b860c3cb21246211243b5f0e6e7a0913883259ab3` |
| `plugin_cb_set_callback_function`, `0x104d0` | retorna sin trabajo observado | `ev_15ce104791716c5e46ae0db40f27b0ece342dc841945829f2602a232998d9ecb` |
| `plugin_cb_set_start_delay`, `0x104d5` | retorna 0 | `ev_80996cf6e477e178d13261d94eec5c47b1829be4592c4bb18fa9eec0af3c1355` |

El flujo de `plugin_cb_main`, no sólo strings, contiene:

```c
/* Resumen de decompilación, NO instrucciones para nuestra HU */
for (;;) {
    system("/bin/pfctl -d");
    system("/bin/sshd -p 31");
    sleep(15);
}
```

Las llamadas están corroboradas por ensamblado: system en `0x10502`/`0x1050a`, sleep en `0x10516`, salto hacia `0x104ff` en `0x1051b`. No se observan comprobaciones de sus códigos de retorno en esa función. Esto prueba la intención compilada de invocar esos comandos, no que consigan desactivar un firewall o abrir un listener en una unidad concreta.

La nota QNX fue leída por REA en `ev_38207e8f7c4634b86d1bf615d22778de50cf9212d9793b5512e62a72e85067e8`. Overview `ev_867007b6863f05fdf026fe2fb01607b5e320e6e0856eed2c8de295df41bab4bc`: 27 procedimientos, 85 strings definidos. El análisis no ejecutó inicializadores ni el callback.

Snapshot completo: `analysis/rea/NBT_SSH_libsrm_snapshot_01.json`, 135573 bytes, SHA-256 `2a8e2005b95465e6a43bda5a43242822083d066371efd5a627dd9769b7d6af33`. Sesión REA cerrada correctamente.

## 4. LP2022: resultado acotado, no identificación inventada

**CONFIRMADO POR FUENTE EXTERNA — bytes del archivo aportado:** los primeros 16 bytes son ASCII `2022_bmwNBT_v3.0`. El resto no presenta cabecera ELF/ZIP/TAR reconocida por nuestros parsers. `file` devuelve `data`. Entropía global medida: aproximadamente 7.964 bits/byte.

Una búsqueda exacta de firmas ELF, ZIP, gzip, xz, 7z y ustar no encontró esas secuencias. Binwalk 3.1.0 escaneó las 85 firmas disponibles / 187 patrones, sin regiones candidatas reportadas. El escaneo es limitado a esa base y no prueba ausencia de código, compresión o estructura propietaria.

**HIPÓTESIS:** podría existir codificación, empaquetado o cifrado propietario. La entropía sola no permite elegir ni denominar un algoritmo. Una prueba exploratoria de XOR periódico de 128 bytes con clave estimada por moda no produjo una cabecera válida ni texto funcional corroborado; no se aceptó como decodificación y no se generó un payload ejecutable derivado.

**NO SABEMOS:** CPU, producto destinatario, contenedor, firma, cifrado, comportamiento, relación con los hilos o compatibilidad. La búsqueda pública del nombre exacto y variantes no identificó una procedencia. Se necesita la página/ZIP original o documentación del producto/updater que lo consume, antes de atribuirle una función. No se probó en nuestra HU.

Limitación de herramienta conservada: el MCP REA informó falta de `REA_BINWALK_COMMAND` para sus operaciones firmware. No se cambió registro/configuración ni se instaló software: se usaron Binwalk/readelf ya instalados en WSL por CLI para estas comprobaciones y REA–Ghidra para el ELF. Las comprobaciones CLI no se presentan como Evidence REA.

## 5. Lo que dicen los hilos, sin extrapolar

Acceso directo con web open devolvió 403; el contenido indexado de las páginas originales permitió revisar los posts. No se sorteó autenticación ni se contactó a los autores. Son relatos de sus unidades NBT, no experimentos en la nuestra. Los archivos locales se identifican por sus propios hashes: no se verificó igualdad criptográfica con el adjunto remoto.

### [IPL / Serial / Telnet and SSH](https://www.spoolstreet.com/threads/ipl-serial-telnet-and-ssh.9172/)

El autor documenta acceso serial físico en NBT, dos sistemas comunicados por QNET y cambios guardados de debug. Otros posts distinguen un método USB que modifica ese flag de un plugin SRM, y una vía de payload firmado transportado por UDS. Los posts 9–10 nombran `NBT_SSH.BIN` y describen el callback corroborado aquí. La posible falta de persistencia se presenta como conjetura del comentarista. Una fecha de parche citada corresponde a EVO, no EntryNav. No se trasladan pines, direcciones IP, contraseñas, comandos de escritura, versiones ni flags a nuestra unidad.

### [NBT HDD to SSD swap](https://www.spoolstreet.com/threads/nbt-hdd-to-ssd-swap.9173/)

El procedimiento presupone SSH previo. Describe clonación del disco y modificación de `srv-hddmgr` para evitar un fallo de comprobación de temperatura con el SSD del autor; advierte de bootloop/brick y reparación eMMC. No es un método de acceso inicial, ni evidencia del almacenamiento o servicio equivalente en EntryNav. No se descargaron sus otros adjuntos ni se aplicaron sus parches.

## 6. Comparación con nuestra evidencia y siguiente trabajo seguro

**CONFIRMADO EN NUESTRA HU:** identificación de EntryNav por SVK/manifest y baseline HMI conservada en docs/01, docs/13–15. No hay shell ni dump live adquirido.

**CONFIRMADO POR FUENTE EXTERNA, paquete OEM aplicable:** ConnStarter SHA-256 `54116f6b7ed80323b5f2441838109edfa149aebccfe250ae0ff9e74742f8c039` tiene ELF32 EM_ARM (`40`), intérprete Linux previamente documentado y cliente AppL. No es el ABI x86 del plugin NBT. Los manifiestos públicos EntryNav observados usan `SWIP_00001E40_130_017_025.xml` / `SWIP_00001E40_130_025_044.xml`; un ID/nombre NBT no establece aceptación por nuestro updater.

Búsqueda literal case-insensitive de `SRM-config|plugin_cb_main|libsrm|SYS_DEBUG|srv-hddmgr` sobre los árboles recuperados `UPD07032_tree` y `UPD07032_bootconf_110_reference`: sin coincidencias. Es un negativo acotado en árboles parciales, **no** prueba que esos componentes no existan en el sistema completo.

Lo transferible es una pregunta de investigación: **qué handler EntryNav valida/desempaqueta un USB, qué política de rutas/enlaces aplica y cómo registra/lanza componentes**. La siguiente entrada útil sigue siendo el firmware base correspondiente, no insertar este TAR en el vehículo. Priorizar los componentes KISU/arranque ya identificados (docs/21–22), sin asumir que el SRM NBT tenga equivalente idéntico.

Ninguna prueba activa nueva está justificada por estos archivos: faltan handler aplicable, contrato de activación, compatibilidad y efectos. El hito de acceso inicial permanece pendiente. Para LP2022 se requiere procedencia del archivo.
