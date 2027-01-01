# PSdZData 4.49.20: integridad y revisión de seguridad inicial

Fecha local: 2026-10-25. Solicitud: comprobar la descarga antes de retirar qBittorrent y revisar el comprimido con cuidado. Alcance exclusivamente offline en la laptop; sin vehículo, ejecución de componentes del paquete ni instalación de firmware.

## Resultado y límites

**CONFIRMADO POR FUENTE EXTERNA — alcance: bytes del paquete local y resultados de herramientas, no nuestra HU:** la descarga coincide completamente con el descriptor recibido y Defender no detectó amenazas al escanear el `.7z` ni en el escaneo separado de los 41 JAR extraídos. Esto permite conservar y analizar el archivo; **no certifica ausencia de malware ni autenticidad BMW**. La revisión inicial está terminada con alcance estático y acotado.

Se puede desinstalar qBittorrent conservando el archivo en J:. El comprimido es independiente del cliente. No se ha desinstalado nada ni borrado el torrent, el archivo o su carpeta. No hace falta convertirlo a RAR; su formato real es 7z.

**NO SABEMOS:** si el distribuidor preservó todos los archivos originales BMW, si cada payload es auténtico o si existe contenido malicioso no detectado. No se verificaron firmas de proveedor de todos los miembros, ni se auditó su código completo. Los hashes del torrent sólo confirman correspondencia con esa distribución, cuya confianza es independiente.

## Identidad e integridad completa del archivo descargado

- Ruta: `J:\Programas\Reverse-ING\firmware\PSdZData_4.49.20\PSdZData 4.49.20 Full.7z`.
- Tamaño: 118352125259 bytes, aproximadamente 110.224 GiB.
- SHA-256: `be6c1e709550eb09fa3fcaad7802ff0c999d862094c805b2b2c1e111ed10fba7`.
- Descriptor original preservado: `analysis/firmware/torrent_descriptors/4.49.20_PSdZData.7z.torrent`.
- SHA-256 del descriptor: `4467759fa60d5a6f94b1c1a1bad0a1047f2979cf8dbff4475e7a5f0bd4b3498f`.
- Infohash SHA-1: `b049db4b67d9cd1617cc8e7882c442f68af06ee2`.
- Los **7055 bloques**, de hasta 16 MiB, coinciden; cero discrepancias. Tamaño/mtime permanecieron estables durante la lectura. SHA-256 y bloques se calcularon en una sola pasada de 334.86 segundos.
- qBittorrent también registraba la tarea completa y pausada; ese estado no sustituyó la verificación independiente.

Evidencia: `analysis/firmware/psdz_4.49.20_integrity_01.json`. Reproductor: `scripts/verify_psdz_download.py`. Una comprobación completa de CRC de todos los miembros descomprimidos no fue realizada; no confundirla con los hashes del archivo exterior.

## Antivirus y herramientas utilizadas

Defender terminó el escaneo personalizado del archivo con código 0 y texto `found no threats`. Sus firmas eran `1.461.202.0`, actualizadas el mismo día a las 07:56:34; protección en tiempo real activa y `DisableArchiveScanning=False`. El ejecutable utilizado tenía Authenticode válido de Microsoft Windows Publisher.

Se pidió `-DisableRemediation` para analizar sin solicitar borrado/cuarentena mediante ese escaneo; no se cambió ninguna exclusión ni configuración de protección. La [documentación de Microsoft sobre MpCmdRun](https://learn.microsoft.com/en-us/defender-endpoint/command-line-arguments-microsoft-defender-antivirus) describe los parámetros. La evidencia observada queda transcrita, expresamente como transcripción y no exportación nativa, en `analysis/firmware/psdz_4.49.20_defender_archive_01.json`.

**NO SABEMOS:** cuánto contenido interno inspeccionó efectivamente ese primer escaneo del archivo sólido de 118 GB. Por ello se seleccionaron además los JAR para revisión separada. No se subió manualmente el archivo a VirusTotal u otro servicio; Defender conserva su política previa de envío de muestras.

El 7-Zip existente en WSL era 23.01. Para no procesar este archivo con un lector antiguo se obtuvo una copia portátil de **7-Zip 26.05**, sin instalación global, desde la [página oficial de descargas](https://www.7-zip.org/download.html), enlazada al repositorio oficial `ip7z/7zip`, release `26.05`.

- Bundle `7z2605-linux-x64.tar.xz`, SHA-256 `22cf82fcc6eb7474f1d5bb4f02c0f8ebd573a718089d6833dc30f8350a3b232e`: coincide con el digest del asset publicado por GitHub Releases. Esto verifica el asset servido por esa fuente; no es una firma BMW ni del firmware.
- `7zz`, SHA-256 `d32657a7a0e4cdc0a8aa57cafe474746944d76e861e753e9c902b9c9356fa886`.
- Herramientas preservadas en `analysis/tools/7zip_26.05/`.
- Lector ejecutado dentro de un namespace de red sin conectividad y con límites de CPU, memoria, ficheros y tiempo. **No es una VM ni un aislamiento del filesystem**: el proceso conserva los accesos de archivos de su usuario.

## Inventario sin extracción masiva

**CONFIRMADO POR FUENTE EXTERNA — sólo metadatos del comprimido:**

| Dato | Resultado |
|---|---:|
| Entradas totales | 96029 |
| Archivos declarados | 94410 |
| Directorios declarados | 1619 |
| Tamaño total descomprimido declarado | 323908752493 bytes / 301.664 GiB |
| Formato y método | 7z, LZMA2:32 |
| Bloques sólidos | 1 |
| Rutas absolutas, `..`, ADS, controles, enlaces o cifrado detectados por el inventario | 0 |
| Candidatos por extensiones ejecutables/scripts revisadas | 41; todos `.jar` |
| Comprimidos anidados por extensiones revisadas | 640; 628 `.gz`, 12 `.tar` |

Todas las entradas declaran atributos `A` o `D`. No hay colisiones de nombres al convertir a minúsculas, ni componentes terminados en punto/espacio ni controles bidireccionales U+202A..U+202E en la comprobación adicional. Estas comprobaciones de nombres no identifican código malicioso oculto en binarios, clases o contenedores.

No se encontraron miembros con las extensiones finales `.exe`, `.dll`, `.sys`, `.msi`, `.com`, `.scr`, `.bat`, `.cmd`, `.ps1`, `.vbs`, `.vbe`, `.js`, `.jse`, `.wsf`, `.hta`, `.lnk`, `.url`, `.sh`, `.py`, `.jar`, excepto los 41 JAR. **La ausencia de esas extensiones no demuestra ausencia de ejecutables**, especialmente en un paquete de firmware con nombres versionados.

Los JAR son `extLibs/codesyslib.jar`, `extLibs/kis.jar` y 39 copias de `PSDZ_JOBS.jar` bajo variantes de `mainseries`. Sus nombres son coherentes con una distribución PSdZData; **INFERENCIA FUERTE sólo de estructura**, no de seguridad ni autoría. El total declarado de los 41 es 88181106 bytes, aproximadamente 84.096 MiB.

Evidencia completa: `analysis/firmware/psdz_4.49.20_listing_01/{listing.slt,listing.stderr.txt,inventory.json,summary.json}`. SHA-256 del listado original: `49ffc4c9e436455b186ad81ebff0395bcaa5e7ebc0d6b36df0302d4ef16c43a0`. Script: `scripts/inventory_psdz_archive.py`.

El analizador se corrigió para contar directorios por `Attributes=D` y reconocer nombres reales `swfl_ID.bin.VERSION`; el `.slt` original no cambió. La primera búsqueda con patrón incorrecto no se toma como evidencia de ausencia.

## Revisión separada de los JAR

La selección usa nombres exactos previamente comprobados, sin extracción del resto del paquete. Guarda sólo los 41 JAR en una carpeta nueva bajo el proyecto; no los abre con Java ni registra asociaciones. `scripts/review_psdz_jars.py` verifica tamaño/CRC y calcula SHA-256, además de leer el directorio ZIP y manifiestos pequeños, sin ejecutar clases.

El primer intento, `psdz_4.49.20_jars_01`, se detuvo por el límite de memoria de 4 GiB: el método declara un diccionario de 4 GiB, que requiere memoria adicional para el lector. Esto **no indica malware ni corrupción**. Se comprobó que WSL disponía de unos 18 GiB y se reintentó con un hilo y límite de 6 GiB en `psdz_4.49.20_jars_02`. Los logs de ambos intentos se conservan.

El bloque sólido exige procesar aproximadamente 15.9 GiB para alcanzar todos los JAR, aunque sólo se guarden 84 MiB. No se ha extraído el paquete entero. El segundo intento terminó en 120.27 segundos, con retorno 0. Se comprobaron los archivos realmente materializados: exactamente los 41 permitidos, sin extras ni enlaces, con tamaño y CRC coincidentes.

Los 41 JAR tienen 10 hashes distintos. El inventario de sus directorios ZIP no detectó rutas inseguras, enlaces, cifrado ni miembros con las extensiones de código nativo/scripts comprobadas por el script. No contienen nombres de firmas JAR `META-INF/*.{SF,RSA,DSA,EC}`: no se ha autenticado ningún JAR. La ausencia de firma no demuestra malware. Sus clases **no** se ejecutaron ni se auditaron semánticamente.

| JAR | SHA-256 | Entradas ZIP |
|---|---|---:|
| `codesyslib.jar` | `4cfa55101294a7584cda809febde660db5a42ea28928b5e9d2894a41409721c1` | 11 |
| `kis.jar` | `769c1211cdd0c7694832ae64e9e7cc7b06aef711d4de376b6834f5d69bf983dd` | 16056 |

Ambos manifiestos de `extLibs` sólo declaran `Manifest-Version: 1.0`. Esto no impide ejecutar clases si un programa las carga. Inventario, hashes y cobertura: `analysis/firmware/psdz_4.49.20_jars_02/report.json`.

**CONFIRMADO POR FUENTE EXTERNA — resultado del escáner, no garantía:** el escaneo separado de la carpeta que contiene exactamente los 41 JAR terminó en 83.81 segundos, retorno 0 y texto `found no threats`. Evidencia original capturada: `defender.json` y `defender.stdout.txt` en esa misma carpeta. No se ejecutó contenido ni se desactivó la protección. Este resultado mejora la cobertura respecto del comprimido exterior, pero no demuestra inspección de cada clase ni excluye malware no reconocido.

## Utilidad concreta para el proyecto

**CONFIRMADO POR FUENTE EXTERNA — coincidencia de nombres, no validación de payload:** el listado incluye 1 coincidencia exacta de clase+ID+versión de nuestra tabla: `psdzdata/swe/cafd/cafd_00000ded.caf.003_015_028` (130681 bytes declarados). También aparecen 243 miembros del mismo identificador en otras versiones; incluyen `.bsw`, `.bin`, `.xml` y otros CAFD, no 243 imágenes distintas de firmware.

Los IDs BTLD `00001ABA`, FLSL `0000246E`, IBAD `0000246A` y los 18 SWFL de la tabla están representados en otras versiones. Para la mayor parte aparecen `130_016_001` y `130_026_001`; `SWFL 00002467` y `00002469` muestran `130_026_001` pero no `130_016_001`. También hay ramas `010_*`, que no se consideran equivalentes a nuestra rama instalada.

No se encontraron nombres de los BTLD/FLSL/SWFL/IBAD de nuestras versiones instaladas `130.008.001`/`130.008.003`, ni un miembro HWEL `000019F8/004.002.001` por ese esquema. **No se afirma que ese HWEL esté ausente de bases de datos internas no inspeccionadas.**

**HIPÓTESIS:** los binarios con nuestros SGBMID y versiones posteriores pueden aportar firmware base y servicios de arranque/debug útiles como referencia. Se confirmará al recuperar payloads, inspeccionar sus metadatos y reconocer estructuras/binaries; se refutará para cada candidato si el contenido no corresponde o carece de esos componentes. Su presencia no proporciona shell, rootfs ni acceso live por sí sola.

Próximo trabajo offline: una selección de candidatos y metadatos para reconstruir su formato, conservando versiones separadas. Ninguna coincidencia autoriza instalación, actualización ni prueba USB en la HU.

## Decisión de almacenamiento

La copia comprimida permanece en J:. Al revisarla había unos 104 GiB libres allí: no caben los 301.664 GiB declarados de una extracción completa. El análisis selectivo se guarda en el proyecto de C:, sin mover ni duplicar el `.7z` de 118 GB. No se necesitan ambos paquetes PSdZData ni mantener qBittorrent para este análisis.
