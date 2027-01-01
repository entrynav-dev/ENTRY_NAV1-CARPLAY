# PSdZData: inspección de descriptores compartidos

Fecha: 2026-10-22. Alcance: metadatos locales, sin cliente BitTorrent, contacto con peers ni descarga de payloads.

## Fuente y resultados reproducibles

El usuario aportó la [carpeta ISTA_Standalone](https://drive.google.com/drive/folders/1uMVuDt3LQx2qX0GuCy1fcG4ww02qAgUT). Se pudo listar públicamente sin iniciar sesión. También se revisó la subcarpeta [old versions](https://drive.google.com/drive/folders/11LA2J7IOBVrqsupcsuj1T_54XzNQK_jo).

**CONFIRMADO POR FUENTE EXTERNA, exclusivamente contenido de los descriptores:** se descargaron y decodificaron dos archivos pequeños; el nombre «Full» es una declaración del publicador, no una comprobación de contenido/completitud.

| Descriptor | Único payload declarado | Bytes de payload | GB decimales / GiB |
|---|---|---:|---:|
| `4.49.20_PSdZData.7z.torrent` | `PSdZData 4.49.20 Full.7z` | 118352125259 | 118.35 / 110.224 |
| `v4.61.20_PSdZData.7z.torrent` | `PSdZData 4.61.20 Full.7z` | 145203446830 | 145.20 / 135.231 |

Descriptores: 141317 y 173317 bytes respectivamente. Se preservaron en `analysis/firmware/torrent_descriptors/`. Sus SHA-256 son:

- 4.49.20: `4467759fa60d5a6f94b1c1a1bad0a1047f2979cf8dbff4475e7a5f0bd4b3498f`
- 4.61.20: `787e8f3c3260e7080c5cf5323fea5d17e59b23c0c6a0d8d3d77a5ec4f9c1b99a`

Informe estructurado con rutas de las copias preservadas: `analysis/firmware/psdz_torrent_metadata_03.json`. Reproductor: `scripts/inspect_torrent_metadata.py`. Este script no contiene operaciones de red y calcula el infohash sobre los bytes originales de `info`.

En la UI también aparecen descriptores PSdZData 4.56.20, 4.59.30 y 4.60.11. No se descargaron ni se decodificaron en esta comprobación. Tampoco se descargó ni ejecutó ningún instalador ISTA.

## Qué resuelve y qué no

**CONFIRMADO POR FUENTE EXTERNA:** ninguno de los dos descriptores inspeccionados enumera SWFL/BTLD individuales; cada lista sólo un archivo `.7z`. Por tanto, los metadatos torrent obtenidos no permiten seleccionar un SWFL como archivo separado ni verificar el inventario interno de ese `.7z`.

**NO SABEMOS:** autenticidad BMW, integridad del payload no adquirido, si realmente son Full, si incluyen HU_ENTRYNAV original, nuestras versiones exactas, un rootfs reconstruible, servidores disponibles, tamaño extraído o estado de compresión/cifrado. Un infohash o SHA-256 del descriptor no certifica procedencia BMW.

**CONFIRMADO EN NUESTRA HU:** ya disponemos de 23 identificadores y versiones en `docs/15_programming_data_acquisition.md`, entre ellos BTLD `00001ABA/130.8.1`, FLSL `0000246E/130.8.3` y SWFL `00002466/130.8.3`. No necesitamos otra lectura live para repetir esa identificación.

**HIPÓTESIS:** alguno de los paquetes declarados Full podría contener firmware EntryNav original útil para reconstruir arranque/SSH/USB. El nombre del paquete y su antigüedad no establecen compatibilidad con nuestra HU ni conservación de versiones históricas.

## Decisión y siguiente entrada útil

1. Obtener un listado interno del `.7z` (por ejemplo, una salida de `7z l` realizada por quien ya lo tenga) o acceso a sus archivos de programación. Contrastar clase+ID+versión y metadatos de HU_ENTRYNAV. No elegir por número de versión PSdZData solamente.
2. Si se consigue el paquete localmente, inventariarlo sin ejecutar sus componentes. Los payloads candidatos se validarán y analizarán antes de considerar cualquier prueba en vehículo.
3. No se inició una descarga de 118/145 GB ni se instaló un cliente BitTorrent. La alternativa de adquirir un paquete completo requiere decidir primero almacenamiento, transferencia y fuente; esta revisión no demuestra que sea necesario descargar ambos.
4. Mantener carro apagado y ENET desconectado para esta fase. Conectarlo no revela el inventario de un archivo remoto ni supera el bloqueo actual de acceso. La puerta para una nueva prueba ENET/USB sigue siendo la evidencia y los criterios de `docs/22_firmware_sources_and_access_gate.md`; no se repiten escaneos ni pruebas negativas.

La revisión termina con una pista concreta de adquisición, no con acceso al sistema ni una promesa de activación SSH.

## Comparación documental rápida antes de descargar (2026-10-23)

Petición del usuario: investigar si 4.49.20 o 4.61.20 ofrece mejor cobertura de nuestra HU antes de transferir un paquete grande. No se inició ninguna descarga de payload.

Se buscaron combinaciones de ambas versiones con `HU_ENTRYNAV`/`ENTRYNAV`, inventarios (`file list`, `filelist`), y nombres/identificadores `swfl_00002466`, `00002466/130_008_003`, `btld_00001aba`, `00001aba/130_008_001`. Se buscaron también versiones `130.008.003`/`130.008.001` junto con PSdZData. La búsqueda no produjo un inventario interno verificable para ninguno de los dos paquetes ni un payload exacto correlacionable. Resultados de foros con MV/TV o índices que contienen EntryNav y PSdZData en temas distintos no demuestran inclusión de archivos.

La [publicación de investigación de iDrive](https://www.reddit.com/r/CarHacking/comments/1w6dpde/bmw_idrive_8_virtualized/) incluye un testimonio en primera persona de `expl0itz` que afirma haber extraído HU_ENTRYNAV y orienta a obtener SWFL de PSdZData Full. **HIPÓTESIS como pista de adquisición**, ya registrada en docs/22: el testimonio no identifica 4.49.20 ni 4.61.20, no proporciona nuestros SGBMID/versiones y no permite elegir entre ambos. La extracción de MGU descrita por otro autor no se extrapola a nuestra HU.

Los anuncios de distribución de ambas versiones sólo las describen como Full/Programming Data. No se adopta como evidencia técnica la compatibilidad genérica anunciada por distribuidores. No se encontró una comparación publicada de los archivos EntryNav de esos dos archivos concretos.

**NO SABEMOS:** cuál contiene más material útil de EntryNav original ni cuál conserva la rama instalada 130.8.1/130.8.3. El mayor tamaño de 4.61.20 no demuestra que incluya más versiones históricas de EntryNav; la menor antigüedad de 4.49.20 respecto de nuestra HU tampoco lo demuestra.

**Decisión:** no hay ganador técnico demostrado tras esta búsqueda acotada. La propuesta de empezar por 4.49.20 sigue siendo únicamente una decisión de coste exploratorio (26.851 GB decimales menos de transferencia), no una afirmación de compatibilidad o mejor cobertura. La comparación definitiva exige inventarios internos o inspección de los payloads. Un resultado negativo de búsqueda no demuestra ausencia de firmware en los paquetes.

## Adquisición iniciada por autorización del usuario (2026-10-23)

Actualización posterior, 2026-10-25: la descarga ya se completó y se verificaron los 7055 bloques; inventario y revisión inicial de seguridad en `docs/25_psdz_download_integrity_and_security_review.md`. Las afirmaciones de estado pendiente que siguen describen la sesión de adquisición original, no el estado actual.

El usuario autorizó iniciar un solo paquete y guardarlo en J:. Se añadió `4.49.20_PSdZData.7z.torrent` a qBittorrent 5.3.0, con destino configurado y confirmado en el panel General:

`J:\Programas\Reverse-ING\firmware\PSdZData_4.49.20`

La UI mostró un único torrent, `PSdZData 4.49.20 Full.7z`, estado «Descargando», conexiones a semillas y recepción de datos (más de 16 MiB de sesión al comprobarlo). Tamaño objetivo: 118352125259 bytes / 110.22 GiB. No se añadió 4.61.20. Este estado no significa descarga completa ni contenido validado.

Controles previos observados: adaptador `SurfsharkWireGuard` Up, qBittorrent configurado para ese adaptador y Surfshark conectado con indicador «Kill Switch On». Se comprobaron por lectura/UI; no se cambiaron opciones de privacidad ni se realizó una desconexión de prueba. La configuración y esos indicadores no son una prueba independiente de ausencia total de fugas.

No se ejecutó firmware, instalador de ISTA, activador, script del paquete ni extracción. El carro permaneció fuera del alcance de esta operación. Se usa la habilidad de control de aplicaciones para introducir el descriptor y el destino, sin tocar los controles de privacidad.

Pendiente al terminar: confirmar finalización, verificar los bloques mediante qBittorrent, calcular SHA-256 del archivo adquirido y listar el contenedor en un entorno de análisis antes de seleccionar componentes. La presencia de nuestra versión exacta sigue en **NO SABEMOS**. La transferencia queda a cargo del cliente abierto; no se creó monitoreo recurrente ni se promete un aviso automático.
