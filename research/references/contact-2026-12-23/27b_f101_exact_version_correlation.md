# F101: correlación exacta de versiones y frontera de los bytes disponibles

Fecha de consolidación: 2026-10-29. Alcance: captura original, tabla docs/15, registros KIS, selección PSdZData existente, ambos UPD preservados y árboles ya recuperados. No se extrajo de nuevo el archivo de 118 GB; sin red, vehículo, ejecución de firmware/SQL/JAR ni sesión REA nativa compartida. HmiMain3D queda fuera de esta pasada.

## Resultado principal

**CONFIRMADO EN NUESTRA HU:** el PCAP original conserva una respuesta positiva a F101 con **23 registros**, que se reconstruyeron de sus bytes y coinciden exactamente, en orden, con docs/15.

**CONFIRMADO POR FUENTE EXTERNA — metadatos KIS:** los 23 identificadores, clases y versiones medidos también tienen un registro exacto en KIS. **Esto no proporciona sus archivos de firmware.**

**CONFIRMADO POR FUENTE EXTERNA — bytes locales:** los árboles normales EVFS/AppFS y sus componentes de acceso proceden de **130.026.001**. No se han adquirido archivos identificados como el earlystarter, debug_mode_manager, sshd o las reglas de firewall de **130.008.003**. Los UPD aportan actualizaciones parciales aplicables a esa base, pero sus bytes no se convierten por ello en bytes instalados de la base.

**NO SABEMOS:** si la unidad instalada conserva los mismos callbacks, controles de acceso, comandos, rutas de activación o flags de 130.026.001. No se afirma que hayan cambiado: falta el contraparte antiguo identificado para compararlo.

## 1. Relectura de F101 desde la captura original

Fuente: `captures/ethernet/ECU63_HSFZ_read_current_svk_01.pcapng`, 4924 bytes, SHA-256 **`4f6d9606b068c3ddc2cde6199fcf2c67da6f282f1596b7b49ffc7b03bc4530fc`**.

`scripts/correlate_entrynav_f101_versions.py` relee PCAPNG y valida límites/trailers; interpreta Ethernet/IPv4/TCP y las longitudes HSFZ. No llama al script de sondeo ni abre una conexión. Se observaron los mismos 24 paquetes del informe asociado.

| Frame | Bytes HSFZ verificados | Alcance |
|---:|---|---|
| 16 | `00 00 00 05 00 01 F4 63 22 F1 01` | Solicitud conservada |
| 17 | `00 00 00 05 00 02 F4 63 22 F1 01` | ACK conservado |
| 19 | `00 00 00 CE 00 01 63 F4 62 F1 01` + valor | Respuesta positiva de 0x63 |

El valor tiene 201 bytes: 17 de encabezado, seguidos de 23 registros de 8 bytes. Cada registro se conserva como clase raw1 + identificador4 big-endian + versión3 (conversión byte a entero decimal). El encabezado raw es:

```text
01 01 00 17 16 09 13 8A A4 B4 01 00 00 01 23 00 00
```

No se inventó una interpretación del resto de ese encabezado. Las etiquetas de clase HWEL/FLSL/BTLD/SWFL/IBAD/CAFD se corroboran externamente por KIS; los números y versiones proceden del paquete real.

Evidencia persistida: `analysis/firmware/entrynav_f101_exact_versions_01.json`, con request/ACK/respuesta íntegros, encabezado, cada registro raw y su offset absoluto dentro del PCAP. Comprobaciones: 23 registros; coincidencia exacta ordenada con `docs/15_programming_data_acquisition.md`; una y sólo una fila KIS exacta por registro.

El informe asociado `ECU63_HSFZ_read_current_svk_01_analysis.md` coincide con esta relectura. En la búsqueda acotada de nombres/logs del proyecto no apareció un transcript separado que añada otros bytes F101; la fuente primaria usada es el PCAP, no una reconstrucción a partir de la explicación previa.

**Límite:** F101 identifica inventario de software; no contiene hashes de archivos, un dump ni el estado de firewall/autenticación.

## 2. Matriz de los 23 registros frente a KIS y PSdZData

**CONFIRMADO EN NUESTRA HU:** las columnas clase/ID/versión instalada. **CONFIRMADO POR FUENTE EXTERNA:** fila KIS y archivo de la distribución adquirida.

Se usa el miembro de versión130.026.001 para cada componente, salvo el CAFD exacto. Los hashes son del contenedor SWE/CAFD, no de archivos internos ni de memoria leída al vehículo. El listado completo del 7z sólo tiene una coincidencia exacta clase+ID+versión de estas 23 claves: CAFD.

| # | Clase / ID | F101 instalado | KIS exacto | Payload seleccionado | Bytes | SHA-256 del payload | Coincide con F101 |
|---:|---|---|---|---|---:|---|---|
| 1 | HWEL `000019F8` | 4.2.1 | Sí | Sin payload | — | — | No |
| 2 | FLSL `0000246E` | 130.8.3 | Sí | 130.26.1 | 24263556 | `3affd941c7ef18f95e914a4c921fde11712d9c95cafec78b31fbf740326e1e1e` | No |
| 3 | BTLD `00001ABA` | 130.8.1 | Sí | 130.26.1 | 318771 | `e5af9a7d15a82d6d93407afae4dec46db6aca5a9be2e1bc6402933738b23a0d5` | No |
| 4 | SWFL `0000245C` | 130.8.1 | Sí | 130.26.1 | 395633 | `d5159ba209ddfd385d0ec04a90020d81922a7597401e885a2a262cbdef149873` | No |
| 5 | SWFL `0000245D` | 130.8.1 | Sí | 130.26.1 | 113529 | `3f1693d7b6343894cb049a89ec7c3ecee43f6d7aa51362b96144af0018c13cb6` | No |
| 6 | SWFL `0000245E` | 130.8.1 | Sí | 130.26.1 | 262144 | `9c16c7e37cb28b0d5898b1dfcd4c2f9dd79ca4f54049dbd6bf6558ff591b30f1` | No |
| 7 | SWFL `0000245B` | 130.8.1 | Sí | 130.26.1 | 4557 | `f9d9bc16e2f919c7c5482f38062945ec15eee9c5ca941b440f312ea8b0440a06` | No |
| 8 | SWFL `0000245F` | 130.8.1 | Sí | 130.26.1 | 196608 | `a925c8fa48095c61263f9df8012b71c00546dea608c10b408cb0b3e987150b49` | No |
| 9 | SWFL `00002460` | 130.8.1 | Sí | 130.26.1 | 786432 | `8bdb892c25b3a164dccdb6578d707321366b1365f8dd179236625a6aac291325` | No |
| 10 | SWFL `00002461` | 130.8.1 | Sí | 130.26.1 | 196608 | `60b1b3ea398cb604461ac14b1a8a32aa641ed80049fa287e18a5b649f04fa76e` | No |
| 11 | SWFL `00002462` | 130.8.1 | Sí | 130.26.1 | 655360 | `dddba6204c4ccb78b93b1ae29e974b275ed86976381ad56b158b9ba28cb1536a` | No |
| 12 | SWFL `00002250` | 130.8.1 | Sí | 130.26.1 | 327680 | `8b338d69f02fee4d7aded8f62afeaf7a0ada0a498c9b8cef45438d12f1e1095e` | No |
| 13 | SWFL `00002251` | 130.8.1 | Sí | 130.26.1 | 65536 | `77d0ba4c73cd8001b7c49c736c5992466553e1de3f2cf1bc76401eeb9dc29a76` | No |
| 14 | SWFL `0000246D` | 130.8.3 | Sí | 130.26.1 | 4370828 | `5e6a9d5265728aec00740b0ef51d6fb8612ebd6b61551869988d05d599ed14a2` | No |
| 15 | SWFL `00002465` | 130.8.3 | Sí | 130.26.1 | 30223722 | `6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7` | No |
| 16 | SWFL `00002466` | 130.8.3 | Sí | 130.26.1 | 110086260 | `c7c1eb85e9cd9765e0ae409aeeb0dd6451ea0d95166059531132e63876df3ff9` | No |
| 17 | SWFL `0000225D` | 130.8.3 | Sí | 130.26.1 | 28932271 | `06e2b81ee0f5d16df4b3991a6c2d1000024f9ea1201708a5784c06a326a78b42` | No |
| 18 | SWFL `0000225F` | 130.8.3 | Sí | 130.26.1 | 285962778 | `c845864c064243dfaa538fc7aba21de5541558ddaabea1867ce902526bf8d8b9` | No |
| 19 | SWFL `000022C4` | 130.8.1 | Sí | 130.26.1 | 974562188 | `d5012be5c0bcaac48cbacde0e37ea3f6f09a48dcec2b5bfdff912c39f45adec0` | No |
| 20 | SWFL `00002467` | 130.8.3 | Sí | 130.26.1 | 3047635 | `f57a487e5716e434ab88bff47a96ca0380d322637536a2a5736f346177c3fcdc` | No |
| 21 | SWFL `00002469` | 130.8.3 | Sí | 130.26.1 | 1011167 | `f29b09e3ff70870a221e5668448434b18e859ddac0aba3e18d2bead3dc7396a3` | No |
| 22 | IBAD `0000246A` | 130.8.3 | Sí | 130.26.1 | 327416204 | `1b053031c8847d3984d69f80ff12e46b45d9230fce91c7df6045bdcdd6bc9842` | No |
| 23 | CAFD `00000DED` | 3.15.28 | Sí | 3.15.28 | 130681 | `e8d6e45b2284e880e392193c079ef26f27c2b8d677ea68d249d023425d0e1df9` | Sólo identidad/versión CAFD |

FLSL y BTLD también se conservaron en130.016.001 para contraste; los resultados de esa comparación están debajo. HWEL es un identificador de hardware con fila KIS, no un archivo de firmware recuperado.

**CAFD:** la coincidencia de clase/ID/versión y existencia del archivo `cafd_00000ded.caf.003_015_028` no prueba igualdad con los valores de coding/FDL de la HU. No se adquirió su configuración live.

Las rutas exactas de todos los miembros, SHA, versiones y filas KIS se incluyen en `entrynav_f101_exact_versions_01.json`; la selección final íntegra está en `psdz_entrynav_130_026_01/result.json`. El `verified.ndjson` incremental se detuvo antes de algunos placeholders; para los 84 miembros completos se usa el `result.json` final, no se interpreta el log parcial como ausencia.

## 3. Fuente SWE → árbol → componente de acceso

**CONFIRMADO POR FUENTE EXTERNA — trazabilidad del material recuperado:** SWFL2465 produce el EVFS normal; SWFL2466 produce AppFS; SWFL225D produce extended appfs. La reconstrucción de formatos/segmentos/UBI está registrada en docs/26 y sus inventarios.

| Componente lógico | Fuente SWE | Árbol | Versión de origen | Versión owner en F101 | Bytes | SHA-256 del archivo | Contraparte exacta130.008 |
|---|---|---|---|---|---:|---|---|
| `bin/earlystarter` | SWFL `00002465` | evfs | 130.026.001 | 130.8.3 | 49308 | `912558507df277da806c456f52935b1184eee98efc7743eba1d99a97d32cf4fb` | No adquirido |
| `bin/debug_mode_manager-3.9.0` | SWFL `00002465` | evfs | 130.026.001 | 130.8.3 | 29052 | `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4` | No adquirido |
| `usr/sbin/sshd` | SWFL `00002465` | evfs | 130.026.001 | 130.8.3 | 461384 | `54ea48114843a3d7c45a2b8e447165c320ebf045c7ceed5001b4c1d4195b536a` | No adquirido |
| `etc/ssh/sshd_config` | SWFL `00002465` | evfs | 130.026.001 | 130.8.3 | 3706 | `72d5214d3984324e46264da323606d830ab21c331b97fc7a8bb986234e83c5d4` | No adquirido |
| `lib/systemd/system/sshd.service` | SWFL `00002465` | evfs | 130.026.001 | 130.8.3 | 456 | `167f1740eeb2a52a6966344d10f865f190bdb48752e445b09c68af303c7e0866` | No adquirido |
| `lib/systemd/system/fw-debug-mode.service` | SWFL `00002465` | evfs | 130.026.001 | 130.8.3 | 315 | `daa15d1ec26765e5ebe9dad1268c3182880cc2d080345218995983c2dc643929` | No adquirido |
| `usr/bin/vmostcdcfb` | SWFL `00002465` | evfs | 130.026.001 | 130.8.3 | 606804 | `24432367dea6be03737635d4c9647690c57465a8e39c248e4cc5d9c92f4cb964` | No adquirido |
| `system/etc/fw/fw-debug-rules` | SWFL `00002466` | appfs | 130.026.001 | 130.8.3 | 3178 | `1331625e0a5424a84edab61ed808a154ec4f1ea106d873e7115096f84809376e` | No adquirido |
| `system/etc/fw/fw-debug-mode-v4` | SWFL `00002466` | appfs | 130.026.001 | 130.8.3 | 8025 | `19303774223c08bc8bc12edca7c0818454d213245b501dea86d58e5d33ee000a` | No adquirido |
| `system/etc/fw/fw-debug-mode-v6` | SWFL `00002466` | appfs | 130.026.001 | 130.8.3 | 7484 | `44f581b96af74df725e8fad38eb7c9d053263acf080e024c9be1faceb22af213` | No adquirido |
| `system/etc/fw/fw-field-mode-v4` | SWFL `00002466` | appfs | 130.026.001 | 130.8.3 | 5358 | `346bbcef365594df9fb929d9e2b01b409e3199edc1c9f8126952c8bd495f1051` | No adquirido |
| `system/etc/fw/fw-field-mode-v6` | SWFL `00002466` | appfs | 130.026.001 | 130.8.3 | 4439 | `14e4b2974c91b9446b118dcd105af501bd563454beba12a0f462a74087022c38` | No adquirido |

Evidencia estructurada: `analysis/firmware/entrynav_access_components_version_matrix_01.json`.

Las versiones de la columna130.026.001 pertenecen a los contenedores padres: no se atribuye a cada ELF una cadena interna130.026.001 ni se afirma que cada archivo cambie entre revisiones. Tampoco se infiere que un componente con el mismo path tenga igual API.

Otras capas ya existentes:

| Fuente | Árbol/resultado | Relación con lo medido |
|---|---|---|
| FLSL246E130.026.001 | Instalador y kernel/initramfs de mantenimiento | Otra versión que FLSL246E130.008.003; no es dump de nuestro recovery |
| SWFL246D130.026.001 | Cabecera/cmdline del kernel normal | Otra versión que APPKERN130.008.003 |
| SWFL225D130.026.001 | Extended appfs | Otra versión que130.008.003; HmiMain3D preservado, no analizado aquí |
| BTLD1ABA130.026.001 | Segmentos NRV ya decodificados | Otra versión que BTLD130.008.001; no se trata como shell Linux |

El initramfs de mantenimiento de referencia incluye otro entorno y no aporta los archivos normales130.008 que faltan. Los ficheros normal y maintenance no se intercambian aunque compartan nombres.

## 4. Qué contienen realmente UPD07032 y UPD07044

Se reabrieron **sólo** los dos TAR USB ya locales, recorriendo los SWUP y TAR.GZ interiores como datos, sin materializar paths. Se calcularon SHA-256 de los miembros regulares y se contrastaron los SHA declarados por SWIP. No se verificó firma/cadena BMW.

- UPD07032: SHA-256 `c09d91b5d41337595a7c0cd81c55d09624bb143d028abe4560a8706c293d8277`; 12 SWUP.
- UPD07044: SHA-256 `15e2d46690b498992d7d0b2cbdec63a5ef6744345459f2dc0a44254e2175468a`; 5 SWUP.
- Revisión nueva: **194 miembros regulares** de payload, 111640314 bytes de UPD07032 y33704490 de UPD07044, sin extracción al disco.

Los manifiestos incluyen cláusulas SWE cuyo intervalo acepta exactamente el SWFL2466/130.008.003 observado para estos paquetes:

| Paquete USB | SWUP cuyo manifiesto acepta la base medida |
|---|---|
| UPD07032 | `00001E44/130.009.020` (MV), `00001E45/130.017.020` (TV), `00002450/130.017.021` (HV) |
| UPD07044 | `00001E44/130.009.020` (MV), `00001E45/130.025.041` (TV), `00002450/130.025.041` (HV) |

Esto es una correlación de **cláusulas de dependencia**, no una recomendación de instalación ni una evaluación de todas las condiciones del updater.

### La confusión130.008.020

También existen `SWUP_00001E44_130_008_020.bin` y `SWUP_0000244D_130_008_020.bin`. Su nombre no significa que contengan el SWFL2466/130.008.003 instalado: **SWUP e SWFL son clases e identificadores diferentes**. Las cláusulas relevantes de esos paquetes apuntan a SWFL2466/130.007.002, no al130.008.003 medido.

Incluso un paquete USB declarado aplicable a nuestra base contiene **destinos de actualización parcial**. Aplicable no equivale a instalado, ni a una copia del sistema base. No se etiquetan Connectivity/ConnStarter de esos UPD como un dump exacto de130.008.

### Componentes de acceso en los UPD

Al inventariar ambos paquetes completos por estructura TAR y hashes, el único archivo identificado con uno de los nombres de acceso investigados —earlystarter, debug_mode_manager, sshd, firewall/fw-* o vmostcdcfb— fue:

```text
UPD07032
  SWUP_00002452_110_005_010.bin
    boot_conf-kisu.tar.gz
      bin/earlystarter
```

- Tamaño45176 bytes.
- SHA-256 `ba8d16883a66caf208bebc0b8991534f4c0c37696801a1bd530391afb41f35d2`.
- Sus cláusulas de dependencia **no aceptan** el SWFL130.008.003 medido.
- Es la referencia histórica110 analizada antes; no proporciona un earlystarter130.008.

No se recuperó de estos UPD un daemon sshd, manager o conjunto de reglas firewall identificado como perteneciente a la base instalada. La ausencia se limita a los archivos identificados en estas estructuras: no se convierte en una afirmación universal sobre contenidos opacos o distribuciones no adquiridas.

Los 24 archivos regulares de `UPD07032_tree` coinciden por SHA con miembros de payloads USB preservados. Ese árbol original contiene principalmente media/connectividad y licencias; su validez como extracción y su aplicabilidad no lo convierten en un rootfs ni en una medición de archivos instalados.

## 5. Comparaciones de bytes posibles, sin inventar el viejo faltante

Script: `scripts/compare_entrynav_usb_reference_bytes.py`. Evidencia: `analysis/firmware/entrynav_usb_reference_byte_correlations_01.json`.

Se compararon directamente los bytes de **155 intersecciones de path lógico** entre miembros USB y árboles de referencia130.026.001; **42** resultaron idénticas. Estas cifras cuentan las apariciones por paquete, no archivos únicos ni porcentaje de identidad del firmware. Se conservaron también coincidencias SHA por contenido.

Entre los archivos de paquetes aplicables, hay identidades concretas en datos/librerías auxiliares de conectividad. **No son archivos del mecanismo de acceso inicial**, ni convierten los demás archivos de esas imágenes en copias exactas de lo instalado.

### earlystarter histórico110 frente al normal130.026

| Fuente | Bytes | SHA-256 |
|---|---:|---|
| SWUP2452/110.005.010 | 45176 | `ba8d16883a66caf208bebc0b8991534f4c0c37696801a1bd530391afb41f35d2` |
| SWFL2465/130.026.001, EVFS | 49308 | `912558507df277da806c456f52935b1184eee98efc7743eba1d99a97d32cf4fb` |

Son distintos:38264 posiciones difieren dentro de la longitud común, y el segundo tiene4132 bytes adicionales. **No es una comparación con130.008.003** ni un diff semántico de funciones. No se atribuye esa diferencia al salto130.008→130.026.

### ConnStarter de un update aplicable frente al AppFS130.026

| Fuente | Bytes | SHA-256 |
|---|---:|---|
| UPD07032, SWUP1E45/130.017.020 | 1139040 | `54116f6b7ed80323b5f2441838109edfa149aebccfe250ae0ff9e74742f8c039` |
| SWFL2466/130.026.001, AppFS | 1139040 | `83b304a285051c234fd4a00a4e42a3e0a59ed33fce8e29a4442317f6e3c03e25` |
| UPD07044, SWUP1E45/130.025.041 | 1139116 | `abc0b1936225d773edcd54e884fc3571e02d0899b9b53d66a31d6086f88f29c7` |

Los dos primeros difieren **sólo en cuatro bytes**, offsets59736–59739. Eso permite reutilizar análisis estático con un límite de identidad explícito, pero no se interpretó aquí qué hacen esos bytes. El tercero difiere además en tamaño/contenido. Ninguno se presenta como el ConnStarter medido por F101: F101 no midió sus bytes.

### Dos referencias posteriores: FLSL y BTLD130.016 vs130.026

- FLSL246E: ambos24263556 bytes; un solo byte distinto, offset24263166. Confirma la igualdad del resto de esos contenedores de referencia; **no** incluye130.008.
- BTLD1ABA: ambos318771 bytes;111450 posiciones distintas dentro del contenedor. La compresión impide convertir esa cifra en diferencias semánticas del bootloader. **No** incluye130.008.

SHA completos y offsets quedan en el JSON. No se fabricó una comparación del manager/sshd/firewall130.008: no tenemos esos contraparte identificados.

## 6. Evidencia exacta que falta y prioridad de adquisición

| Prioridad | Entrada que resolvería la frontera | Qué falta demostrar |
|---:|---|---|
| 1 | **SWFL2465/130.008.003** completo, con sidecar y procedencia verificable, o copia read-only equivalente de la HU | Bytes antiguos de earlystarter, manager, sshd, vmostcdcfb, unidades y dispatcher; comparar sus hashes/código con la referencia |
| 2 | **SWFL2466/130.008.003** completo o archivos equivalentes identificados | Reglas de firewall y componentes AppFS de esa base, sin asumir que los paths/contratos actuales ya existían |
| 3 | **SWFL246D/130.008.003** | Cmdline/kernel/arranque de la versión instalada, para contrastar el header130.026 |
| 4 | **FLSL246E/130.008.003**, si el mantenimiento siguiera siendo necesario | Recovery/instalador de esa base y sus efectos; la referencia actual no autoriza arrancarlo |
| 5 | Estado persistente realmente adquirido y autorizado: home, KISU/overlay y selección de firewall | Una imagen base exacta por sí sola no identifica las credenciales, overrides y flags actuales |
| Complementaria | **BTLD1ABA/130.008.001** y los demás componentes base faltantes si se requiere respaldo integral | Integridad de una copia completa; BTLD no sustituye acceso Linux |

La existencia de KIS exacto para todas estas versiones es útil para solicitar/localizar el archivo correcto, pero no elimina el hueco de bytes. Un paquete más antiguo sólo serviría si su inventario demuestra estas claves concretas; no se prescribe otra descarga grande por su número de versión.

**Decisión de esta pasada:** conservar como referencia todos los hallazgos130.026 y la conectividad/ABI del update aplicable, marcando su alcance. Para compatibilidad de acceso necesitamos el counterpart130.008 o evidencia propia equivalente, y para una prueba modificadora además reconstruir condiciones de sesión/autorización, efectos y reversión. No se propone ningún sondeo ni escritura nueva en este informe.

