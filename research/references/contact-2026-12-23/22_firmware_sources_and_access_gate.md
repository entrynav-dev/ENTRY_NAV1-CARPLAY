# Fuentes de firmware y criterio para pasar a ENET o banco

Fecha de comprobación: 2026-10-22. Complementa `docs/21_usb_boot_recovery_reconstruction.md`.

## Resultado de adquisición

**CONFIRMADO POR FUENTE EXTERNA:** hay dos paquetes USB oficiales accesibles y analizados completamente. **NO SABEMOS:** una URL pública verificada que entregue nuestro rootfs o BTLD/FLSL/SWFL exactos. No se descargó ni identificó un dump completo que coincida con los 23 SGBMID.

| Fuente concreta | Estado comprobado | Coincidencia con nuestra unidad | Utilidad para acceso |
|---|---|---|---|
| [CDN BMW UPD07032](https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/UPD07032.bin) | local, 12 SWUP inventariados y hashes contrastados | tres payloads aplicables al SWFL medido; bootconf 110 expresamente no aplicable | primera evidencia de earlystarter/SSH/recovery en rama histórica; no contiene rootfs |
| [CDN BMW UPD07044](https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/UPD07044.bin) | HTTP 200, 11100160 bytes; descargado, SHA-256 registrado y cinco SWUP validados | XML admite exactamente `SWFL 00002466 / 130.008.003` para MV/TV/HV | actualización parcial; no earlystarter, rootfs, sshd, unidades base ni motor updater en los miembros inventariados |
| [BMW AOS](https://aos.bmwgroup.com/) / [BMW TIS](https://bmwtechinfo.bmwgroup.com/tisUI/?oss_module=ISTA3) | portal oficial; TIS muestra login y suscripción | retención de nuestras versiones históricas aún NO SABEMOS | fuente oficial candidata para Programming Data completos; sin descargar tras login en esta fase |
| [Guía oficial BMW](https://bmwtechinfo.bmwgroup.com/assets/site_information.pdf), sección ISTA Installation | distingue ISTA Client de ISTA Programming data | no es catálogo por SGBMID | confirma que debemos buscar los datos de programación, no instalar más herramientas diagnósticas para obtenerlos |
| [bmwfirmware](https://github.com/Idries/bmwfirmware/blob/main/README.md) | índice de enlaces de media/telefonía al CDN, no hospedaje de firmware propio | mapea versiones de actualización USB | útil para localizar UPD; no se acepta como fuente de rootfs exacto |
| Dumps de donante / firmware de otras ramas | ningún archivo exacto adquirido en esta fase | no establecida | sólo referencia histórica hasta validar HWEL/SVK, procedencia y hashes |

Fuente de nuestro estado: lectura F101, F-027, y tabla completa de `docs/15_programming_data_acquisition.md`.

## Búsqueda por identificadores: alcance negativo

Se consultaron, entre otras, estas cadenas exactas y combinaciones:

```text
"btld_00001aba" "130_008_001"
"flsl_0000246e" "130_008_003"
"swfl_0000245c" "130"
"swfl_00002465" "130"
"swfl_00002466" "130"
"swfl_0000225d" "130_008_003"
"00001ABA" "EntryNav" firmware download
"EntryNav" "rootfs" firmware
"EntryNav" "earlystarter"
"EntryNav" "usbrecovery"
```

No se obtuvo un archivo descargable verificable de nuestras versiones exactas. Los resultados que coinciden sólo en el número hexadecimal pueden ser offsets de código completamente ajeno. Logs de TAL o publicaciones con otra versión no son un enlace al payload ni confirman rootfs.

Este es un resultado acotado de búsqueda documental. No demuestra que el firmware no exista en catálogos privados, paquetes históricos o servidores no indexados. No se fabricaron URLs de SWFL ni se probaron rutas de servidor a ciegas.

Una [publicación de extracción de PSdZData](https://www.reddit.com/r/CarHacking/comments/1w6dpde/bmw_idrive_8_virtualized/) incluye un participante que afirma haber trabajado con HU_ENTRYNAV y extraído SWFL. Es **HIPÓTESIS como pista** para priorizar los datos completos; no publica allí nuestros hashes, SGBMID/versiones ni un rootfs verificable. No se contactó al autor ni se trataron sus afirmaciones como observaciones propias.

## Qué material aceptaremos como siguiente entrada

**CONFIRMADO EN NUESTRA HU:** identificadores prioritarios medidos:

| Clase | ID | Versión |
|---|---|---|
| HWEL | `000019F8` | `4.2.1` |
| BTLD | `00001ABA` | `130.8.1` |
| FLSL | `0000246E` | `130.8.3` |
| SWFL, selección no exhaustiva | `0000245C`, `0000245D`, `0000245E`, `0000245B` | `130.8.1` |
| SWFL, selección no exhaustiva | `00002465`, `00002466`, `0000246D`, `0000225D` | `130.8.3` |

Los otros SWFL siguen en la tabla de 23 registros. No está confirmado cuál contiene rootfs, kernel, earlystarter o credenciales. La identidad de un archivo exige clase+ID+versión y metadatos EntryNav; un nombre parecido no basta.

Si sólo aparece firmware posterior de EntryNav original, puede aportar layout y nombres, pero sus mecanismos de acceso se mantendrán como referencia hasta comparar con nuestra rama. No se propone instalarlo para facilitar el análisis.

## Objetivos de extracción que ahora tienen nombres reales

**CONFIRMADO POR FUENTE EXTERNA en el earlystarter histórico:** nombres para buscar en el firmware, con transferencia a rama 130 pendiente:

| Componente | Evidencia real | Pregunta pendiente |
|---|---|---|
| `/bin/earlystarter` | archivo recuperado y decompilado | ¿existe `Startusbrecovery` y un caller en 130? |
| `/usr/bin/sshd`, `sshd.service` | llamada a execl y nombre en tabla de readahead | ¿binario/config, autenticación, interfaz y trigger reales? |
| `fw-debug-mode.service`, `firewall-debug.service`, `firewall-field.service` | nombres en tabla de readahead | ¿condición debug y qué red/puerto permite cada política? |
| `console-shell.service`, `serial-getty@.service`, `start_getty.service` | nombres en tabla de readahead | ¿qué TTY, login y nivel físico corresponden? |
| `kisuswman.service`, `kisuswagnt.service` | nombres en tabla de readahead | ¿qué ejecutables verifican/instalan y qué API ofrecen? |
| `/usr/sbin/default_action`, `/etc/fis/db/` | FIS y script postinst | ¿validación, acciones y fallo/rollback? |
| `kisu-sessrollback.service`, `kisu-isteprestore.service`, `home-recovery.service`, `var-recovery.service` | nombres en tabla de readahead | ¿restauran estado o exportan algo? No se deduce sólo del nombre. |

**NO SABEMOS:** presencia/activación de Dropbear o Telnet en el sistema completo. La referencia nueva identifica OpenSSH por ruta y argumento, no esos otros daemons.

## Decisión operativa

1. **Ahora, offline:** adquirir/analizar Programming Data exactos, si están disponibles legítimamente. Ya no merece la pena repetir baselines ENET ni instalar otro UPD para buscar una shell.
2. **ENET se habilita como siguiente prueba sólo** al encontrar un mecanismo de servicio aplicable y alcanzable. La función histórica sin caller no cumple ese requisito.
3. **USB se habilita como siguiente prueba sólo** al reconstruir una operación documentada de lectura/exportación sin modificaciones. Actualizar/restaurar no cumple ese requisito.
4. **Si no conseguimos rootfs**, el siguiente paso para producir evidencia propia es identificación física y luego boot log pasivo. Antes hacen falta etiqueta/PCB, identificación del canal y niveles; no existe aún un esquema seguro para banco. Un log del MCU no bastaría para afirmar consola Linux.

No se requiere conectar el carro para las acciones offline restantes. El bloqueo actual es disponibilidad del firmware base o, alternativamente, acceso físico futuro para adquirir evidencia; no falta instalar más programas.
