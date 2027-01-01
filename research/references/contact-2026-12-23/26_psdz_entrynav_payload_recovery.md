# PSdZData EntryNav: recuperación selectiva y acceso inicial

Fecha: 2026-10-25. Alcance autorizado: análisis offline del paquete descargado, sin vehículo, ejecución de payloads, instalación de firmware ni cambios de arranque.

## Preguntas de esta pasada

1. Recuperar material útil sin extraer 302 GiB: selección por los SGBMID medidos y metadatos, con límites de espacio.
2. Identificar mantenimiento, arranque y aplicaciones mediante estructuras reales, no sólo strings.
3. Resolver qué aportan SSH/Telnet, USB y ENET, sin confundir servicios internos con una shell accesible.
4. Conservar la frontera entre firmware de referencia y nuestra HU instalada; delimitar la siguiente prueba necesaria.

## Extracción y espacio

**CONFIRMADO POR FUENTE EXTERNA — inventario/archivos locales:** `scripts/extract_entrynav_psdz_selection.py` selecciona 84 miembros, 2934690807 bytes (~2.73 GiB), frente a 301.664 GiB declarados por el archivo completo. Son los candidatos `130.026.001`, BTLD/FLSL `130.016.001` para contraste, el CAFD exacto, KIS F020 y algunos mappings.

El archivo es un único bloque sólido: hay que procesar hasta 211907085537 bytes descomprimidos para llegar a la última selección, pero los archivos omitidos **no se guardan**. La copia de 118 GB permanece en J:; los resultados se guardan en el proyecto de C:. No se genera una copia completa ni se mueve el original.

El lector es la copia portátil 7-Zip 26.05 verificada en docs/25, un hilo, namespace de red sin conectividad y límites de memoria (6 GiB), archivo (1.5 GiB), CPU/tiempo y descriptores. No constituye aislamiento completo del filesystem. Se verifica cada miembro por tamaño/CRC, calculando SHA-256; los archivos que alcanzan su tamaño y CRC exactos pueden analizarse mientras se atraviesa el resto del bloque. Estado final en `analysis/firmware/psdz_entrynav_130_026_01/result.json`; plan y verificaciones incrementales en `plan.json` y `verified.ndjson`.

La extracción del lector terminó con `Everything is Ok`, después de atravesar el bloque durante aproximadamente 28 minutos. El wrapper inicial detectó erróneamente un mismatch en placeholders `.bsw` vacíos porque 7-Zip deja su CRC en blanco. Se corrigió esa representación a CRC32 de archivo vacío (`00000000`) y se verificaron los **84 archivos existentes** en 6.33 segundos: todos sus tamaños/CRC coinciden, sin volver a recorrer el archivo de 118 GB. `failure.json` original se conserva; `result.json` documenta la corrección y los hashes finales. La cifra `Files:55684` del lector corresponde a entradas procesadas en el bloque, no a archivos publicados en nuestra salida.

Una segunda selección pequeña recuperó 145 ODX (5891080 bytes), con todos sus tamaños/CRC comprobados, en `analysis/firmware/psdz_entrynav_odx_01/`. No se ejecutaron los jobs Java a los que hacen referencia.

## KIS convierte los identificadores en componentes

**CONFIRMADO POR FUENTE EXTERNA — base del paquete, sin autenticidad BMW establecida:** el parser propio recorrió 20778 registros técnicos y resolvió sus árboles/enlaces y SGBMID. Informe de validación, offsets y hashes: `docs/26a_psdz_kis_static_metadata.md` y `analysis/firmware/psdz_entrynav_kis_metadata_01.json`.

| SGBMID | Descripción observada | Prioridad |
|---|---|---|
| BTLD `00001ABA` | Bootloader (scharfsig.) | Conservar separado del arranque Linux |
| FLSL `0000246E` | MAINTENANCE IMAGE ESOC(scharfsign.) | Mantenimiento y boot chain |
| SWFL `00002466` | Application File System (scharfsign.) | Aplicaciones/servicios base |
| SWFL `0000246D` | APPKERN (scharfsign.) | Kernel de aplicación |
| SWFL `00002465` | Early Video File System (scharfsign.) | Arranque temprano |
| SWFL `0000225D` | EntryMedia Extended appfs (scharfsign.) | Árbol extendido |
| SWFL `000022C4` | ISPEECH COMMON | No asumir rootfs por tamaño |
| IBAD `0000246A` | IBADATA (scharfsign.) | Conservar; no ejecutar |

La base conserva los identificadores/versiones medidos en nuestra HU como **registros**, aunque sus binarios exactos `130.008.001`/`130.008.003` no aparecen por nombre en esta distribución. El puente `BTLD 00001ABA → HU-ENTRYNAV-HU → 0x63 → HeadUnit ENTRY NAV Media (Magneti-Marelli)` corrobora externamente nuestra identificación. No demuestra estado de servicios live.

## FLSL: de los segmentos XML a dos filesystems diferentes

**CONFIRMADO POR FUENTE EXTERNA — XML y bytes de `130.026.001`:** el XML describe `Linux Bootloader and Maintenance`, QB stage1, QB stage2, Installer Kernel e Installer File system (`tar.lzma`). El parser `scripts/inspect_psdz_flashblocks.py` comprobó intervalos sin solapamiento y cobertura contigua del archivo completo. Los cinco segmentos declaran estado `UNCOMPRESSED` en el contenedor SWE; el contenido del cuarto es a su vez LZMA. No confundir ambas capas.

Fuente FLSL: SHA-256 `3affd941c7ef18f95e914a4c921fde11712d9c95cafec78b31fbf740326e1e1e`. XML: `27137a320f516a8d0717a5dd314b0c98f233497bc228c652fabdaab8133e3ec6`. Mapa completo: `analysis/firmware/entrynav_flsl_130_026_segments_01/segments.json`.

| Segmento | Offset original FLSL | Bytes | Interpretación respaldada |
|---|---:|---:|---|
| 0 | 0 | 59380 | QB stage1 según XML; strings QUICKBOOT |
| 1 | 59380 | 34095 | QB stage2 según XML; nombres KERNEL_PRIMARY/RECOVERY/EOL y `BOOTM=%u` |
| 2 | 93475 | 2746368 | Contenedor de kernel con magic `ANDROID!` y cmdline `init=/init.sh` |
| 3 | 2839843 | 21423317 | LZMA-alone con TAR del instalador |
| 4 | 24263160 | 396 | Cola de metadatos SWE; autenticación no comprobada |

Los nombres de partición, cadenas BOOTM y opciones no establecen una forma de seleccionarlas ni sus valores válidos. No se inventan mensajes de activación.

`130.016.001` y `130.026.001` de este FLSL difieren en **un único byte**, offset 24263166, en la cola. Todos los bytes anteriores a 24263160 coinciden. Esto prueba igualdad de los cuatro payloads principales en esas dos versiones adquiridas; no prueba igualdad con nuestro FLSL instalado `130.008.003`. Comparación preservada: `analysis/firmware/entrynav_flsl_016_026_byte_comparison_01.json`.

### A. Filesystem del instalador: no es una entrada read-only

El segmento LZMA se decodificó con límite de memoria/tamaño, fin de stream válido, sin trailing data y longitud coincidente con la cabecera: 36915200 bytes de TAR, SHA-256 `6527ec57f1898439be6654d91f661a24fcb1f27d8d43d7abbfe4c79b4dab1db0`.

El TAR contiene 1891 entradas: 348 archivos regulares (35850709 bytes), 365 enlaces y 1178 directorios. `scripts/inspect_entrynav_lzma_tar.py` sólo materializa bytes regulares bajo nombres planos de analista: no crea enlaces, dispositivos ni rutas originales, y no restaura permisos originales. Inventario: `analysis/firmware/entrynav_maintenance_130_026_01/inventory.json`.

**CONFIRMADO POR FUENTE EXTERNA — script y decompilación, no ejecución observada:** `init.sh` llama a `usr/bin/./maintkernelupdate` antes de un `exec /bin/bash`. El programa tiene una rama que carga `/usr/bin/zImage.img`, valida MD5, solicita la actualización de `KERNEL_RECOVERY`, relee para comparar y solicita reboot mediante señalización FADO. La rama exitosa espera indefinidamente; no se puede afirmar que el shell final del script se alcance tras éxito.

| Evidencia REA | Procedimiento observado |
|---|---|
| `ev_d6176419bed3ae8b4746d2bc4c80d467154b64a13f6436db9fa052621d5f7e9f` | entry pasa `0x8bd0` a `__libc_start_main` |
| `ev_1f444532422b8d97510c823ee65a01497323e58352f0bf175f55e128ac0280d6` | main: `/installChk`, llamada de actualización y señalización |
| `ev_619c539eefe705b8ddf5bc4be1a208f2fd43c88683166fdd6cf3c4167bb49538` | `0x9344`: lectura de imagen, MD5 antes/después, invoca escritura con parámetro 0 |
| `ev_a30105506d95744ff6eca2748bbc7a2154bf91656a94f41f9cc176721e06248c` | `0xaad4`: parámetro 0 selecciona `KERNEL_RECOVERY`, bucle de transferencia a función de escritura |

Artefacto `maintkernelupdate` SHA-256 `8acc92f9c2f8576650831c55c51aee99ccc907c136527bbe327b4c6f97c9ba7a`, ELF32 ARM. Snapshot preservado y sesión cerrada: `analysis/rea/maintkernelupdate_130_026_snapshot_01.json`. Los offsets/direcciones son del análisis de ese binario, no de la HU instalada.

**Decisión:** no arrancar, insertar ni instalar esta imagen para obtener una consola. Su flujo incluye modificación de almacenamiento y señalización de reinicio; no entra en el alcance read-only autorizado.

### B. Kernel de mantenimiento anidado: initramfs recuperado

El TAR anterior incluye `usr/bin/zImage.img`, 16576512 bytes, SHA-256 `dc0a38ed10828ed0714354540629c31de57ee0140184dfd2870e2cb52e9ab1ad`. Su MD5 coincide con el fichero auxiliar `maint_kernel_md5sum`; esta igualdad no autentica al fabricante.

Se validó su cabecera de contenedor `ANDROID!`, con page size 2048 y kernel de 16572680 bytes, y magic zImage ARM `0x016f2818` dentro de ese kernel. **Esta cabecera no demuestra un sistema Android**: el contenido inspeccionado es un kernel Linux con initramfs y systemd. Campos/cmdlines de ambos contenedores: `analysis/firmware/entrynav_flsl_android_container_headers_01.json`.

El gzip del kernel, a offset 15683 dentro del kernel (17731 en el contenedor), terminó con EOF y CRC válidos: salida 41108676 bytes, SHA-256 `db5128a51af66d1796ef055d5ba2d21860fd5d19d3ee80409abc438fd2e804e4`. Una segunda coincidencia de magic se rechazó por flags inválidos. Derivación: `analysis/firmware/entrynav_maintenance_kernel_01/derivations.json`.

En esa salida se validó un CPIO `newc` a offset 5250280, cabeceras/longitudes/alineación y trailer `TRAILER!!!`, 35490404 bytes, SHA-256 `011b5a05268eb99c29fdc498d83096140ee983d88469202eba874230778334a4`. Contiene 1442 entradas y 821 archivos regulares (35287740 bytes). De nuevo sólo se guardaron archivos planos, sin enlaces ni permisos/dispositivos. Parser: `scripts/inspect_entrynav_cpio.py`; inventario: `analysis/firmware/entrynav_maintenance_initramfs_01/inventory.json`.

La cmdline de este contenedor declara `console=ttyS0,57600n8 init=/bin/systemd systemd.unit=maintenance.target`. La cadena de versión del kernel recuperado dice Linux `3.1.10-WR3.0.2ax_standard`, compilación de octubre de 2015. **NO SABEMOS:** su correspondencia con la consola física, pin/voltaje ni el kernel live de nuestra unidad.

El primer escaneo REA/Binwalk del contenedor sólo devolvió firmas candidatas poco útiles; no se adoptaron como particiones válidas. El parsing explícito de contenedor/zImage/gzip/CPIO es la evidencia de recuperación. Reporte REA `ev_ad49f3ba615a8a64bed131f211a88c08bff28111bb1f173c5e445580af6778f5`, exportado en `analysis/rea/entrynav_maintenance_image_regions_01.json`.

## Servicios de mantenimiento: frontera de acceso

Análisis detallado en `docs/26b_entrynav_maintenance_services.md`. **CONFIRMADO POR FUENTE EXTERNA — ese initramfs:** el target de mantenimiento habilita Telnet y varios servicios BMW; existe una unidad sshd pero no su daemon en el árbol recuperado. La configuración de una interfaz de debug para adaptadores USB Ethernet no demuestra que ENET/OBD esté conectado a ella. No se conoce una contraseña válida ni un trigger read-only de entrada a mantenimiento.

**NO SABEMOS:** que estos servicios estén activos durante el funcionamiento normal de nuestra HU. No se han probado puertos nuevos ni cambiado el estado del vehículo.

## Aplicaciones y arranque normal recuperados

**CONFIRMADO POR FUENTE EXTERNA — XML y bytes de los SWFL seleccionados:**

| Fuente | Formato interno validado | Resultado de recuperación |
|---|---|---|
| SWFL2466, Application File System | Prefijo ASCII de tamaño + segmento LZMA-alone → UBI/UBIFS `app_fs` | 2658 entradas, 2098 regulares, 270369936 bytes regulares |
| SWFL2465, Early Video File System | Prefijo ASCII de tamaño + segmento LZMA-alone → UBI/UBIFS `ev_fs` | 3757 entradas, 1820 regulares, 79575485 bytes regulares |
| SWFL225D, EntryMedia Extended appfs | TAR dentro de LZMA-alone | 280 regulares, 116647504 bytes regulares |
| SWFL246D, APPKERN | Contenedor de kernel, magic `ANDROID!` | Cabecera/cmdline recuperadas; kernel principal no descomprimido en esta pasada |

AppFS: 169738240 bytes UBI, SHA-256 `a7b7b5faf4b3b3b5968725c0e8796fb314b3135df101d3b8313389d5dab2d79f`. EVFS: 48758784 bytes UBI, SHA-256 `ea4edd7074745562469c4f5cd01464978afb049da6b68a18be80f865a11dc30b`. Ambas capas LZMA validaron longitud, EOF y ausencia de trailing data.

REA rechazó la imagen AppFS de 169 MB por su límite de entrada de 128 MiB; ese límite de herramienta no es corrupción del firmware. Se continuó con la API del lector `ubi_reader 0.8.16` ya instalado, sin llamar a su extractor que restaura paths/enlaces/dispositivos. `scripts/inspect_entrynav_ubi_flat.py` lee el índice y reconstruye bytes regulares en nombres planos, con límites de nodos/bloques/tamaños/salida y sin montar la imagen. Ambos volúmenes reportaron lista vacía de bad blocks, PEB 131072 y LEB 126976; se comprobaron longitudes de archivos. **No se realizó una auditoría independiente de todos los CRC de nodos ni de firmas criptográficas.**

Inventarios completos: `entrynav_appfs_flat_01/inventory.json`, `entrynav_evfs_flat_01/inventory.json`, `entrynav_extended_appfs_flat_01/inventory.json`, bajo `analysis/firmware/`. Los paths publicados por el lector WSL usan `/mnt/c/...`; corresponden al mismo proyecto en C:.

En los cinco árboles recuperados (instalador, mantenimiento, EVFS, AppFS y extendido) se preservaron 5367 archivos regulares, contando cada árbol por separado y sin deduplicarlos. El conjunto de nuevos artefactos de firmware ocupa aproximadamente **3.85 GiB**, más unos MiB de snapshots REA/documentos, aparte del comprimido original en J:. No se extrajeron 302 GiB. Registro de medida: `entrynav_selection_storage_and_scans_01.json`.

Defender no detectó amenazas en los archivos regulares decodificados de mantenimiento, EVFS, AppFS y extendido; logs en cada carpeta (`defender.json`). Resultados del escáner, no certificación de seguridad ni prueba de cobertura exhaustiva. No se ejecutaron payloads ni se cambió protección/exclusiones.

### SSH normal y selector de modo: resultado distinto del mantenimiento

EVFS incluye **daemon real `/usr/sbin/sshd`**, configuración/PAM, `sshd.service` y enlace activador. La cadena normal es `/sbin/init → earlystarter → systemd start.target → multi-user.target`. El `main` de Earlystarter corrobora montajes y paso a systemd; no se dedujo sólo de los nombres de los archivos. El gestor de modo puede retirar/detener SSH y cambiar firewall; por tanto la presencia empaquetada del enlace no demuestra un listener live.

AppFS aporta las reglas de firewall y EVFS aporta `debug_mode_manager`. Código y datos revelan un puente candidato desde `vmostcdcfb` con identificador numérico `F028` hacia ese gestor. Se estudió por decompilación, no se invocó. **No se presenta como DID ni como una prueba UDS lista para enviar**: dispatcher, sesión/autorización y compatibilidad con130.008 siguen abiertos. Es modificador.

Configuración/graph: `docs/26c_entrynav_normal_ssh_and_startup.md`. Flujo nativo y callback: `docs/26d_entrynav_debug_activation_code.md`. Estas evidencias reemplazan la pregunta genérica de si existe SSH por preguntas concretas de modo, alcanzabilidad y autorización.

### HMI identificado por sus propios artefactos

En el árbol extendido aparecen `hmi/bin/HmiMain3D`, 19018668 bytes, SHA-256 `005c406bf77c6157bcb28d5aa98d37531677f3e2d0879dfd4d26bac93e18acc0`, y su `hmi/contrib/lib/systemd/system/HMI.service`, SHA-256 `bacc28b6e7000b86ab043da81425e33ce8d283a0875f8c8ca06f7c9f2d5b5bfc`.

La unidad declara `ExecStart=/opt/hmi/bin/HmiMain3D ...`, `DISPLAY=:0.0`, dependencias de LayerManager y VMOST, y una relación con videoserver. **Confirmado sólo en esta referencia EntryNav**, sin extrapolar rutas de NBT EVO. No se analizó su API ni se propone modificarlo. Se conserva el material para la integración futura después del acceso inicial.

## BTLD: descompresión sin tratarlo como shell Linux

Los cuatro segmentos BTLD declaran `NRV`. Una biblioteca portátil UCL adquirida del repositorio oficial de Ubuntu, cuyo hash coincide con el índice configurado, permitió probar sólo decoders seguros con buffers acotados. En los cuatro segmentos el único resultado aceptado fue `ucl_nrv2b_decompress_safe_8`, retorno 0 (entrada consumida) y tamaño de salida igual al XML. Se recuperaron 786432 bytes, sin ejecutar código.

Metadatos/bytes/trials en `analysis/firmware/entrynav_btld_130_026_decoded_01/report.json`; script `scripts/decode_psdz_nrv_segments.py`. La biblioteca no se instaló globalmente; fuente/hashes en `analysis/tools/ucl_1.03_ubuntu/`. Los CRC16 probados no coinciden con los checksums XML: su algoritmo permanece **NO SABEMOS**. No se verificó firma criptográfica.

Las cadenas recuperadas contienen FADO e IMC; se conservan como semillas de análisis, no como prueba de arquitectura CPU ni mecanismo de activación. No se confunde este BTLD con sshd, una shell o el bootloader Linux completo.

## ODX/IDR no equivale a dump por ENET

**CONFIRMADO POR FUENTE EXTERNA — ODX y bytecode del paquete:** HU_ENTRYNAV hereda servicios de identificación/coding/programación/autenticación. El backup IDR usa objetos APPDATA y los jobs cambian a sesión extendida e invocan rutinas antes de RequestUpload. No hay aquí una shell ni una lectura arbitraria de filesystem demostrada. `HDDD_UDS` describe actualización de HDD, no exportación de rootfs.

No se ejecutaron esos jobs, no se emitieron bytes UDS y no se propone utilizarlos como prueba read-only de sesión predeterminada. Referencias exactas en docs/26a y `psdz_entrynav_{odx_static,appdata_struct,idr_bytecode}_01.json`.

## Estado de las preguntas y siguiente paso

| Pregunta | Estado de esta pasada |
|---|---|
| Evitar extraer 302 GiB | Resuelto por allowlist; candidato seleccionado <3 GiB |
| Identificar componentes por SGBMID | Resuelto mediante KIS; no sólo nombres de archivo |
| Recuperar mantenimiento real | Resuelto para rama de referencia 130.026.001, no dump live |
| Riesgo de arrancar el instalador | Código muestra actualización de KERNEL_RECOVERY; no propuesto |
| SSH/Telnet en arranque normal de nuestra HU | NO SABEMOS |
| Trigger seguro para mantenimiento | NO SABEMOS |
| Appfs/kernel normal y startup | EVFS/AppFS/extendido recuperados y startup decompilado; cabecera de kernel recuperada |
| Mecanismo de control de SSH normal | Gestor debug/field y callback interno candidato identificados en esta referencia |
| Ejecutar Hello EntryNav | Todavía no hay vía live demostrada |

Las cuatro preguntas quedaron resueltas para recuperación/estructura y parcialmente para acceso: falta el consumidor del registro diagnóstico, sus filtros de sesión/seguridad y contrastar con la rama instalada. Esa es ahora la siguiente investigación concreta; no repetir escaneos ni insertar paquetes de activación. Una prueba modificadora necesitaría además respaldo/reversión y autorización específica. La consola UART pasiva sigue siendo una fuente posible de evidencia propia, condicionada a identificar físicamente pinout y niveles.

No se marca obtenido un dump de nuestra HU ni un acceso live. Se preservan por separado los hallazgos multimedia/AppL anteriores; no se reinstala iDrive ni se cambia de sistema operativo.
