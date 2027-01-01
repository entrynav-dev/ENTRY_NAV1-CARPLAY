# PSdZData: mapa estático KIS de los componentes EntryNav

**Seguimiento38:** la herenciaODX original se recorrió estructuralmente y se confirmóDID172A/IPIdent(5930), SID22/62 y elMUXIPv4 con12bytesIP/máscara/gateway. HU_ENTRYNAV esBASE-VARIANT y no se recuperó suECU-VARIANT diagnóstica completa. Los jobsLinux encontrados después en unSGBD local son una capa distinta; [correlación y fuentes38](38_manager_ista_decision.md).

Fecha: 2026-10-25. Alcance: JAR ya extraídos/escaneados y KIS F020 de PSdZData 4.49.20. No se ejecutó Java, SQL, jobs de programación ni tráfico al vehículo. Ninguna sesión nativa REA compartida fue abierta o alterada.

## Resultado que cambia la selección de firmware

**CONFIRMADO POR FUENTE EXTERNA — sólo metadatos del paquete descargado, sin autenticidad BMW establecida:** la base KIS asigna nombres funcionales a nuestros SGBMID. Los candidatos prioritarios para acceso inicial son:

- FLSL `0000246E`: **`MAINTENANCE IMAGE ESOC(scharfsign.)`**.
- SWFL `00002466`: **`Application File System (scharfsign.)`**.
- SWFL `0000246D`: **`APPKERN (scharfsign.)`**.
- SWFL `00002465`: **`Early Video File System (scharfsign.)`**.
- SWFL `0000225D`: **`EntryMedia Extended appfs (scharfsign.)`**.

El SWFL grande `000022C4` se llama **`ISPEECH COMMON`**, por lo que su tamaño por sí solo no justifica tratarlo como rootfs. **HIPÓTESIS:** los payloads maintenance/appfs/kernel contienen los servicios base que faltan; se confirmará al reconocer sus estructuras y archivos, no con estos nombres.

La base conserva las versiones exactas instaladas `130.8.1`/`130.8.3` como **registros descriptivos**, además de `130.16.1` y `130.26.1`. Esto no demuestra que sus binarios exactos estén incluidos en el `.7z`. Los sufijos `scharfsign.` son texto de la base, **no una verificación criptográfica realizada**.

## Correlación de plataforma sin extrapolación de NBT

**CONFIRMADO POR FUENTE EXTERNA — registros KIS F020:**

| Tabla/campo | Registro observado |
|---|---|
| `BNTNMAPPING.BTLD_ID_PART` | `00001ABA` |
| `BNTNMAPPING.BNTN_ID` | `812981144` |
| `BORDNETZTEILNEHMER.ID` | `812981144` |
| `BORDNETZTEILNEHMER.NAME` | `HU-ENTRYNAV-HU` |
| `DIAGNOSEADRESSE` | `99`, es decir `0x63` |
| `BESCHREIBUNG` | `HeadUnit ENTRY NAV Media (Magneti-Marelli)` |
| `HAS_GWT` | `N` |

Fila `BORDNETZTEILNEHMER`: offset **385596512**, tamaño 128, SHA-256 de fila `ae2074758596c635f4b5b59c832b35a6e3e6e0f58ed4193512d1ea9ddbf98a3e`.

Fila `BNTNMAPPING`: offset **384629344**, tamaño 64, SHA-256 `99398335b8813dd729bc678fa941e103e35f77400d6527017f4c70b8d04c9d8c`.

Esto corrobora externamente el BTLD y dirección ya medidos en nuestra HU. No confirma una shell, configuración de red, servicios debug ni puertos.

## Identidad de los datos y validación del parser

Entradas recuperadas por el extractor principal, con tamaño y CRC comprobados:

- `analysis/firmware/psdz_entrynav_130_026_01/members/psdzdata/kiswb/F020/KIS.data`: 1116270592 bytes, SHA-256 `e1a72a0ef8c9229473bae8cfb0af46a02fcb037c84879d8c3720929a331e8824`.
- `KIS.script`: 28697 bytes, SHA-256 `6d857c0e885d29674ff2ef7ccef0d1aefa268b066be2eeac2a06519931ebc16c`.
- `KIS.properties`: 152 bytes, SHA-256 `d4e44748d6a44520f899df0ecc322b2ed6008df4e1f7398fcb8c7a33199fee86`.

La evidencia de extracción reside en `psdz_entrynav_130_026_01/verified.ndjson`. No se ha ejecutado el SQL de `KIS.script`; contiene declaraciones y se lee como texto.

`kis.jar` configura HSQLDB mediante `org.hsqldb.jdbcDriver` y `HSQLDialect`. `kis.properties` declara versión KIS `5.23.30`, fecha `2024-07-15`, revisión `112751`. El mapping `com/bmw/kis/data/TechnischeEinheitBE.hbm.xml` describe `KIS.TECHNISCHEEINHEIT`, con `SGBMID`, `WERT` (clase de proceso), `SGBM_NR`, `MAJOR`, `MINOR`, `PATCH` y `BESCHREIBUNG` (nombre de la unidad técnica).

`scripts/inspect_psdz_kis_cached_rows.py` interpreta exclusivamente las tablas necesarias mediante lecturas de sólo lectura del binario. Usa `SET FILES SCALE 32`, raíces de índice y esquema de `KIS.script`. En este archivo, el layout aceptado es longitud de fila, 16 bytes por nodo de índice, y valores tipados con marcadores de nulabilidad. **Este parser específico no se presenta como soporte general de cualquier versión HSQLDB.**

| Tabla recorrida por el primer índice | Filas declaradas | Filas aceptadas |
|---|---:|---:|
| `TECHNISCHEEINHEIT` | 20778 | 20778 |
| `BORDNETZTEILNEHMER` | 119 | 119 |
| `BNTNMAPPING` | 154 | 154 |

Se comprobaron límites de punteros y longitudes, inexistencia de ciclos/duplicados, enlaces a padres, balance de nodo en rango, marcadores nulos y unicidad del ID primario. Además, **las 20778 filas técnicas cumplen** la fórmula SGBMID reconstruida de bytecode:

```text
(processClass << 56) | (hex(SGBM_NR) << 24) |
(MAJOR << 16) | (MINOR << 8) | PATCH
```

Fuente: `com/bmw/kis/data/TechnischeEinheitBE.class`, SHA-256 `31f445f1156563616a96e9051fb99711dfd87fe4e8bbf2a86916f29090a621c1`, método `getSGBMID(ILjava/lang/String;III)J`, Code offset **15883**, 32 bytes:

```text
1a851038792b1010b80070101879811c10107885811d100878858115048581ad
```

La API no se invocó: sólo se interpretaron instrucciones. La validación cruzada con todas las filas limita el riesgo de una lectura accidentalmente plausible. El parser decodifica texto UTF-8 con reemplazo, no implementa todo Java modified UTF-8; los nombres seleccionados aquí son ASCII.

Salida completa preservada: `analysis/firmware/psdz_entrynav_kis_metadata_01.json` (539 registros técnicos que coinciden en número de SGBM, con sus offsets, tamaños y hashes de fila). No se volcó ni cargó toda la base de 1.1 GB en un motor SQL.

## Descripciones de los 23 identificadores

**CONFIRMADO POR FUENTE EXTERNA — nombres KIS, no inspección del payload:** las filas siguientes muestran la versión instalada de la tabla medida y el nombre descrito. Los offsets son de `KIS.data` F020.

| Clase / ID | Versión del registro | Descripción exacta KIS | Offset fila |
|---|---|---|---:|
| HWEL `000019F8` | 4.2.1 | `MED_US_10DF_12` | 1077071776 |
| BTLD `00001ABA` | 130.8.1 | `Bootloader (scharfsig.)` | 1079593184 |
| FLSL `0000246E` | 130.8.3 | `MAINTENANCE IMAGE ESOC(scharfsign.)` | 1079594784 |
| SWFL `0000245C` | 130.8.1 | `Gateway (scharfsign.)` | 1079593920 |
| SWFL `0000245D` | 130.8.1 | `Vehiclecontroller FADO (scharfsign.)` | 1079591744 |
| SWFL `0000245E` | 130.8.1 | `Maincontroller ESOC (scharfsign.)` | 1079592608 |
| SWFL `0000245B` | 130.8.1 | `HMI ENTRYNAV (scharfsign.)` | 1079591936 |
| SWFL `0000245F` | 130.8.1 | `Equalization data (scharfsign.)` | 1079594080 |
| SWFL `00002460` | 130.8.1 | `MP3 (scharfsign.)` | 1079592128 |
| SWFL `00002461` | 130.8.1 | `WAV (scharfsign.)` | 1079594272 |
| SWFL `00002462` | 130.8.1 | `GW tables (scharfsign.)` | 1079593760 |
| SWFL `00002250` | 130.8.1 | `Ikon Pattern (scharfsign.)` | 1079593568 |
| SWFL `00002251` | 130.8.1 | `ESoC Logistic (scharfsign.)` | 1079593376 |
| SWFL `0000246D` | 130.8.3 | `APPKERN (scharfsign.)` | 1079592288 |
| SWFL `00002465` | 130.8.3 | `Early Video File System (scharfsign.)` | 1079592800 |
| SWFL `00002466` | 130.8.3 | `Application File System (scharfsign.)` | 1079594592 |
| SWFL `0000225D` | 130.8.3 | `EntryMedia Extended appfs (scharfsign.)` | 1079595136 |
| SWFL `0000225F` | 130.8.3 | `HMI_EVA (scharfsign.)` | 1079592448 |
| SWFL `000022C4` | 130.8.1 | `ISPEECH COMMON` | 1079594432 |
| SWFL `00002467` | 130.8.3 | `HDR (scharfsign.)` | 1079595488 |
| SWFL `00002469` | 130.8.3 | `SDARS (scharfsign.)` | 1079595328 |
| IBAD `0000246A` | 130.8.3 | `IBADATA (scharfsign.)` | 1079591584 |
| CAFD `00000DED` | 3.15.28 | `Codierdaten` | 1077240768 |

Los correspondientes registros `130.26.1` preservan esos nombres. La relación es una pista fuerte para priorizar la extracción, no prueba de que cada binario sea una imagen de disco directamente montable o de que sus firmas sean válidas.

## Qué aporta y qué no aporta el Java de PSdZData

`kis.jar` no devolvió coincidencias de texto `HU_ENTRYNAV`, `00002466`, `swfl_` o `.bin` en la búsqueda acotada a sus miembros `com/bmw/*.{class,xml,properties}`. Esas ausencias no cubren todo el archivo ni demuestran que no pueda ayudar indirectamente. El catálogo concreto está fuera del JAR, en KIS.

En `PSDZ_JOBS.jar` de `F020_24_07_520_V_004_000_000`, las clases de programación sí describen la interfaz consumida:

- `AbstractPerformECUFlashOrFlashBL$SWEDataBlockInfo`: obtiene `MCDDbFlashData`, llama `loadSegments(String)` y consulta `getEncryptionCompressionMethod()`. Referencias a `getSourceStartAddress`, `getSourceEndAddress`, `getCompressedSize` y `getUncompressedSize`.
- `AbstractPerformECUFlashOrFlashBL.getFileExtensionFromFlashData`: lee el nombre mediante `MCDDbFlashData.getDataFileName()` y toma el texto entre puntos. No es un decoder de firmware.
- `flashSegment`: contiene textos de método `noCompressionMethod and noEncryptingMethod` y `NRV and noEncryptingMethod`, y solicita `UDSServices.requestDownload(...)`. Son ramas de programación genéricas; **no demuestra que nuestro payload use NRV**.
- `SignatureFlashSegment` se identifica como `SweSignaturSegment`, texto `This is the Flashsegment with the signature of a SWE.`; `SweListFlashSegment` como `SweListSegment`.

**NO SABEMOS:** el formato completo del encabezado SWE `.bin` a partir de estos JAR. Las clases delegan carga y segmentos a interfaces **ASAM MCD**, cuyo proveedor no se ha reconstruido aquí. No se encontró un decoder universal que permita convertir el nombre de SWE en una shell o que sustituya inspeccionar `.bin` y sidecars `.xml`.

Identidades de clases revisadas sin ejecución:

| Clase | Bytes | SHA-256 |
|---|---:|---|
| `AbstractPerformECUFlashOrFlashBL$SWEDataBlockInfo.class` | 6178 | `2f863ff5f3f669045161f504ded91a95b60e5a74443899c58c81e4c96a214f87` |
| `AbstractPerformECUFlashOrFlashBL.class` | 46683 | `28fa513ae524c14cb966a3da0626d51b573d13a894488f6d329999b23faf082f` |
| `SignatureFlashSegment.class` | 807 | `909fd5df0851a1350c0fed44efe23459e7ac63dfd8a71de2c003110476b506bc` |

No se propone invocar esas clases: preparan programación y pueden escribir/resetear el vehículo.

## Preguntas resueltas y pendientes

| Pregunta | Estado al cerrar esta pasada KIS |
|---|---|
| ¿Qué payloads por ID parecen base/maintenance/kernel? | Respondida mediante nombres KIS, aún sin comprobar contenido |
| ¿KIS conoce nuestras versiones instaladas y hardware? | Sí, como metadatos; no significa que conserve sus `.bin` |
| ¿Hay una correlación independiente de `00001ABA` con EntryNav/0x63? | Sí, mediante tablas y filas enlazadas |
| ¿Los JAR implementan por sí solos el parser SWE? | No demostrado; el cliente visto delega a ASAM |
| ¿El binario está comprimido/cifrado/firmado y con qué formato? | Pendiente de bytes y sidecars; no inferirlo del texto `scharfsign.` |
| ¿Existe acceso inicial read-only o Hello EntryNav? | Sin demostrar; estos registros sólo dirigen la extracción offline |

## ODX de EntryNav: delimitar backup/programación frente a acceso inicial

Pasada adicional solicitada sobre los ODX ya extraídos y verificados de `F020_24_11_500_V_004_000_000`. No se ejecutó ningún servicio ni job. Snapshots de definiciones y referencias: `analysis/firmware/psdz_entrynav_odx_static_01.json` y `psdz_entrynav_appdata_struct_01.json`. Evidencia de llamadas Java estáticas, en el JAR de esa misma variante: `analysis/firmware/psdz_entrynav_idr_bytecode_01.json`.

**CONFIRMADO POR FUENTE EXTERNA — contrato ODX offline:** `HU_ENTRYNAV.odx-d` hereda grupos `IDR_UDS`, `COD_UDS`, `PROG_UDS`, `GW_SERVICES`, `HDDD_UDS`, `SWT_UDS`, `HU_SERVICES` y `AUTH_UDS`. Su descriptor omite explícitamente algunos jobs de `PROG_UDS` y `GW_SERVICES`; no se debe interpretar una lista genérica de jobs como disponibilidad efectiva sin resolver herencia y exclusiones.

Los parámetros de comunicación se resolvieron contra `UDS_BMW_CPS.odx-c`: `MODE_CHANGE=2`, `MODE_CHANGE_PARAMETER=2`, `ACTIVATE_ETH_SWITCH=1`, `SECURITY=1`, `IDR_USECASE=2`, `IDR_REQUIRED_BEFORE_FLASH=1` e `IDR_REQUIRED_BEFORE_UPDATE=1`. Son valores del descriptor de programación/backup, **no un mecanismo SSH ni observaciones live**. La interpretación completa de enums y secuencias sigue fuera de esta pasada.

| Grupo | Definiciones observadas | Consecuencia para acceso inicial |
|---|---|---|
| `HU_SERVICES` | Tres servicios PIA (`RDBI_STATUS_PIA_AGENT`, cambio de perfil y recogida de datos) y el job `PREPARE_ECU_ID_BACKUP_RESTORE_DELETE` | No describe shell ni launcher remoto |
| `HDDD_UDS` | Estado HDD; rutinas start/stop download; escrituras IPSAFE/coding; jobs AUTH/CHECK/PREPARE/START/STOP/FINALIZE HDDUPDATE | Flujo de actualización, no exportación read-only de rootfs demostrada |
| `IDR_UDS` | RequestUpload/Download y jobs de datos individuales, backup/restore y procesamiento APPDATA | Pista de lectura de objetos individuales; no archivos arbitrarios ni shell |

En `RU_IDR`, la petición usa el SID decimal `53` (`0x35`) y un campo **`memoryObjectIdentifier`**, con DOP `APPDATA_MOI_EOP_STRUCT`. Esa estructura contiene ARCI de 16 bits, ASRCI de 16 bits y ControlId en offset 4. `APPDATA_CI_DOP`, definido en `APPDATA_SERVICES_UDS`, es un bytefield variable de 1 a 11 bytes. La descripción textual habla de longitud de dirección 5 mientras AFID tiene constante 6; sin reconstruir el ControlId y el proveedor ASAM no debe construirse una petición a partir de esa frase ni tratarlo como memoria física general. No se emiten bytes de prueba.

**CONFIRMADO POR FUENTE EXTERNA — instrucciones del cliente Java, no ejecución observada:** el job `MCD3_IdrBackup` incluye llamadas reales decodificadas en límites de instrucción, no sólo cadenas:

| Método / llamada | Offset dentro de `.class` |
|---|---:|
| `executeUDSServices` → `switchSGToExtendedDiagnosticSession` | 14176 |
| `switchSGToExtendedDiagnosticSession` → `UDSServices.diagnosticSessionControl` con cadena `extendedDiagnosticSession` | 16868 |
| `requestListEntry` → `routineControlProcessingApplicationDataIDR` | 18000 |
| `requestListEntry` → `requestUploadIDR` | 18485 |
| `executeUDSServices` → `switchSGToDefaultDiagnosticSession` | 14202 |

La clase `MCD3_PrepareECUIdBackupRestoreDelete` también invoca `diagnosticSessionControl` con `extendedDiagnosticSession` en offset 1686. Se conservan todos los invokes y constantes `ldc` relevantes con BCI, offset de clase, descriptor y hash de método en el snapshot.

| Clase del JAR F020 24_11 | Bytes | SHA-256 |
|---|---:|---|
| `com/bmw/psdz/jobs/idr/MCD3_IdrBackup.class` | 20138 | `f4892b3137fd125d98d4adc1974de9cb4a3c1d40d31b199586e6af7011628708` |
| `com/bmw/psdz/jobs/idr/MCD3_PerformUploadIDR.class` | 8461 | `b4ee3bd107c9729e271fb3850087fe15a448b718710cb2f0b3f7e4dfa57b5ca1` |
| `com/bmw/psdz/jobs/uds/MCD3_PrepareECUIdBackupRestoreDelete.class` | 2041 | `9d2c09fe6fb8937417ea22fbace2e4b3f7bbca04087d3df2f34e9005bbaf7a8e` |

La política del proyecto requiere aprobación antes de cambios de sesión/rutinas/transferencias: no se propone invocar estos jobs como una simple lectura predeterminada. **NO SABEMOS:** qué objetos concretos expondría nuestra HU, con qué permisos/estado, ni si servirían para recuperar algo más que datos individuales. Este hallazgo no convierte UDS en shell.

Identidades ODX principales:

- `HU_ENTRYNAV.odx-d`: 7842 bytes, SHA-256 `45f4170d21f150b81ecf1b812ae3507ca732da6d1280b18bdddf769b61a1ece5`.
- `HU_SERVICES.odx-d`: SHA-256 `fafd58e30db8bd9aad8d62c8a8f65fc77b6482bc8e79fe9c4545974ae2961419`.
- `HDDD_UDS.odx-d`: SHA-256 `ecf33ceea9ed99950f35a5db3f06f32be8bdee861979e79ca6d8b7af64eae9a4`.
- `IDR_UDS.odx-d`: SHA-256 `be4de564cd4fa2e6e38c70519ec445b410e038ddd373732a62afd2172c9d42d4`.

La decisión sigue siendo recuperar maintenance/appfs y reconstruir servicios locales primero. El catálogo de backup es útil para descartar una confusión de protocolos, no justifica reconectar ni programar el vehículo ahora.
