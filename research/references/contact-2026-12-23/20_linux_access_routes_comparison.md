# Acceso Linux y primer Hello EntryNav: comparación de rutas

Actualización posterior de esta fecha: ver `docs/21_usb_boot_recovery_reconstruction.md` y `docs/22_firmware_sources_and_access_gate.md`. Al inventariar todo UPD07032 apareció un earlystarter de rama histórica con referencia ejecutable a SSH y servicios de debug/consola. El manifiesto excluye nuestro SWFL 130 y no hay caller resuelto para Startusbrecovery: no contradice los puertos cerrados ni proporciona activación aplicable. La clasificación inicial inferior conserva su alcance temporal.

Fecha: 2026-10-22. Prioridad temporal: acceso read-only o primera ejecución propia. Multimedia y CarPlay quedan conservados, sin profundización adicional hasta resolver ese acceso.

## Dictamen

**NO SABEMOS:** una entrada utilizable ahora mismo al Linux de nuestra HU. Ninguna captura, DID, biblioteca ni interfaz local analizada ha demostrado shell, lectura arbitraria de archivos o ejecución propia.

La investigación sí distingue tres rutas de software que merecen seguimiento. El orden valora evidencia específica, utilidad y riesgo, no una probabilidad estadística de éxito. Comparten un bloqueo: el paquete USB parcial no contiene los componentes base necesarios para comprobar sus condiciones de entrada.

| Prioridad | Ruta | Qué está respaldado | Qué falta para convertirla en acceso | Riesgo de futura prueba |
|---|---|---|---|---|
| 1 | Firmware exacto → servicio de mantenimiento/red → acceso por ENET | Linux ARM en paquete aplicable; identidad/SVK propios; SSH y Telnet convencionales cerrados durante el barrido ya registrado | rootfs/init/configuración de daemon, mecanismo específico de activación, permisos y autenticación | análisis offline bajo; activar servicio puede cambiar estado o persistencia |
| 2 | systemd + GENIVI Application Launcher → ejecución puntual | código que construye `Run(s,i,b)` y `Stop(s)`, valida unidades y procesa notificaciones | servidor AppL, unidades/políticas, acceso local al bus y forma admitida de colocar/seleccionar nuestro ejecutable | moderado/alto si se manipulan servicios OEM; aún no existe entrada demostrada |
| 3 | USB updater / maintenance / recovery → canal de servicio o lectura | paquete aplicable, manifiesto con XML-DSig, registros FIS y acción `default_action` | updater, verificador, handler FIS, mount manager, scripts/unidades y recovery real | alto si se prueba instalando/modificando; ahora sólo análisis offline |

La ruta 2 es principalmente una ruta de ejecución una vez conseguido acceso o staging. No resuelve por sí sola cómo llegar al bus o introducir un archivo. La ruta 3 tampoco significa que copiar un script a un USB lo ejecute.

## Evidencia propia que no se repetirá

**CONFIRMADO EN NUESTRA HU:** TCP/22 respondió RST/ACK desde MAC Marelli `XX:XX:XX:XX:XX:XX`, IP `203.0.113.131`, frames 263–264 de `captures/ethernet/HU01_ENET_nmap_top1000_01.pcapng`, SHA-256 `c4998f33ac215814e2c71ab9d5667fb91a6a2d5b82d88ac8cb87e99d714455b9`.

**CONFIRMADO EN NUESTRA HU:** el XML Nmap de esa misma prueba incluye 22 y 23 en el rango `19-26`, y reporta los 1000 puertos como cerrados por `conn-refused`. Esto añade la cobertura explícita de Telnet convencional a partir del resultado existente; no se generó otro escaneo. Fuente: `captures/ethernet/nmap/HU01_169.254.157.131_top1000_01.xml`, líneas 6 y 13–14, SHA-256 `9cb7fa7f762eebaaf4ed9373548507911e780a7f3f8b79b298080c7b2414033c`. No prueba inexistencia de Telnet en otros estados o puertos.

**CONFIRMADO EN NUESTRA HU:** TCP/3490 en la IP Marelli observada durante ignición también fue rechazado, F-029. No se repite. Las PCAP analizadas no muestran un canal espontáneo de mantenimiento, F-023; la conclusión sólo cubre sus estados/visibilidad.

**CONFIRMADO EN NUESTRA HU:** HSFZ y lecturas UDS de identificación funcionan; F-027 contiene los 23 registros de SVK. **NO SABEMOS:** soporte de un servicio OEM de activación debug, lectura de filesystem, subida de archivos o shell mediante ese transporte.

## Ruta 1: reconstruir un acceso de mantenimiento y usar ENET como transporte

### Qué sabemos

**CONFIRMADO POR FUENTE EXTERNA:** `UPD07032` aplica exactamente al `SWFL 00002466 / 130.008.003` de nuestra respuesta SVK y contiene ELF ARM/Linux. Esto justifica estudiar el firmware de esta familia para localizar daemons y políticas.

La búsqueda negativa de F-034 ya está hecha: no se recuperaron ejecutable/configuración sshd, Dropbear, claves host ni banner SSH fuera de la licencia. Portable OpenSSH y Telnet en textos legales no confirman instalación o activación. No se ha repetido esa búsqueda como si fuera nueva evidencia.

**NO SABEMOS:** si SSH, Dropbear o Telnet forman parte del rootfs completo, si se activan con systemd/socket/otro supervisor, si requieren modo de ingeniería, interfaz física distinta o autenticación de taller. Ningún nombre de unidad de SSH está confirmado; `sshd.service`, `dropbear.service`, una unidad socket o configuración inetd serían patrones de búsqueda genéricos, no archivos observados en EntryNav.

### Documentación pública de activación: alcance real

La consulta documental complementaria no produjo un procedimiento reproducible respaldado por artefactos para la EntryNav original de esta unidad. Este resultado describe las consultas efectuadas, no toda la documentación existente.

- El proveedor [FlashXCode](https://www.flashxcode.com/shop/carplay-full-screen) anuncia apertura SSH para **EntryNav2** y EVO. Es una declaración primaria de su propio producto, no un procedimiento ni evidencia aplicable a EntryNav original.
- [EsysX](https://esysx.com/esysnext-prices/) agrupa SSH bajo el enabler **NBT Evo**; que también enumere FSC para EntryNav en otra tabla no vincula ambas funciones.
- [NW Digital Agency](https://nw-agency.de/en/products/hu-imagetool-by-nw-digital-agency) describe un producto NBT Evo que requiere SSH previamente abierto y enumera EntryNav en un roadmap. No demuestra un mecanismo existente para nuestra HU.
- El [whitepaper original de KeenLab](https://keenlab.tencent.com/en/whitepapers/Experimental_Security_Assessment_of_BMW_Cars_by_KeenLab.pdf) describe root shell en NBT/QNX. La aparición de ENTRYNAV en el documento no convierte ese mecanismo en aplicable a nuestra plataforma.

**NO SABEMOS:** un comando de activación SSH/Dropbear/Telnet específico y justificado para nuestra EntryNav. No se proponen credenciales, códigos de Feature Installer ni rutinas tomadas de otras HUs.

### Archivos faltantes prioritarios

Rootfs y datos de arranque correspondientes a los identificadores de `docs/15_programming_data_acquisition.md`, en especial `BTLD 00001ABA / 130.8.1`, `FLSL 0000246E / 130.8.3` y los SWFL. No se conoce todavía qué SGBMID contiene cada daemon o partición.

Dentro del rootfs: configuración real de init/systemd, servicios/sockets, políticas de red, scripts de mantenimiento, usuarios/permisos y mecanismo de autenticación. `/lib/systemd/system/` está observado como directorio en el cliente, pero no tenemos sus unidades.

### Qué permitiría probarla

Primero debe aparecer un daemon y una condición de activación verificable en firmware o documentación específica. Después se puede diseñar una sola comprobación de conexión/banner en la IP/MAC y estado pertinentes. SYN/ACK más banner confirma listener, no login ni acceso a archivos. RST refuta listener en esa condición; timeout es inconcluso.

La activación misma no está definida y por tanto no tiene bytes ni comando autorizado para transmitir. Cualquier cambio persistente/auth requiere evaluación aparte conforme a la política. Una vez disponible un canal legítimo, la primera lectura debe ser identificación/mounts/listado, con privilegios mínimos y sin habilitar autostart.

## Ruta 2: ejecución nativa mediante systemd y GENIVI AppL

### Hallazgo nuevo: contrato del cliente resuelto

**CONFIRMADO POR FUENTE EXTERNA:** `ConnStarter`, SHA-256 `54116f6b7ed80323b5f2441838109edfa149aebccfe250ae0ff9e74742f8c039`, en `0x266c4`, construye:

```text
destination: org.GENIVI.AppL
object path: /org/GENIVI/AppL
interface:   org.GENIVI.AppL
Run:         string servicio, int32 PID del cliente, boolean true
Stop:        string servicio
```

Las firmas `sib` y `s` describen los argumentos que ESTE cliente añade, no una introspección completa del servidor. El significado del booleano más allá de su valor `true` es **NO SABEMOS**. La cadena de servicio no es un comando de shell.

Evidence REA `ev_34d43f37d9928e9be176cc684a2b7e7e388680b22745c51bd1a9ac4c99dedca0` y contraste ARM de `scripts/access_startup_inventory.sh`. `Run` está en file offset `0xc326c`, dentro del literal `Ready2Run`; `Stop` en `0xc328d`, dentro de `Prepare2Stop`. La instrucción carga precisamente el sufijo. `Start` (`0xc40af`) se usa sólo para logging. Esto resuelve la limitación de `connstarter_static_analysis_01.md`.

**CONFIRMADO POR FUENTE EXTERNA:** el constructor de objetos de servicio (`0x29018`) selecciona nombres de una tabla con índices 1–12, construye `/lib/systemd/system/<nombre>.service` y comprueba acceso mediante `HBFileOperations::isGranted(...,4,...)`. Activa el indicador de validez si pasa. Evidence `ev_3378ad22fb77b1d9a56cc517e6bf10d989f30ecbd1f79883fd7e3cfb4e8cf118`. El `4` se conserva como valor observado; la implementación de esa función de permisos falta.

`0x24c94` y `0x24a28` procesan StartService/StopService por ID, verifican validez/estado, llaman preacciones y envían Run/Stop. Evidence `ev_bf9f0b3d517e065d3d089a4a757711ac4837ff54fb539f7320dcc0448cc353b2` y `ev_c6bb20f8d6add7195dd1908f9c4c368923cd0b6d2add072c90cb5887ed99f444`. No se ha observado en este camino un parámetro libre `ExecStart` o una ruta de binario proporcionada desde ENET.

**CONFIRMADO POR FUENTE EXTERNA:** `0x26a2c` registra `/com/harman/ConnStarter/ApplLauncher` y matches de `TaskStarted`/`TaskStopped`; `0x26858` procesa notificaciones con argumentos `int32,string`. Evidence `ev_51858517a72a159f62d0e20204a24b04438b93eb01f7f696d609c1692ed753b4` y `ev_64c4fc09c0b1b8a9d5cafb084a479b54630521f741308fc54ff6ee452754738b`.

Ese registro es un objeto/callback del cliente y sus suscripciones. No prueba que podamos registrar arbitrariamente una app ni que exista una API `RegisterApplication`. Los logs son mensajes embebidos en el binario; no tenemos un journal runtime que confirme lanzamientos reales.

**CONFIRMADO POR FUENTE EXTERNA:** otra función (`0x1f7f0`) lee `/proc/cmdline`. Evidence `ev_3bfd66099f7b63c5d6927843f4bb2d38593c4d8365c61c839f8ca8f08b800148`. No revela el valor real de los bootargs ni un trigger de debug.

### Qué falta y riesgo

Servidor de `org.GENIVI.AppL`, sus unidades/políticas DBus, listado real de registros/servicios, `ExecStart`, UID, entorno, restricciones, dependencias y particiones/permisos. Falta también un canal para colocar un ELF y acceder al bus local.

**HIPÓTESIS:** con staging y permisos legítimos, un lanzamiento puntual podría ejecutar Hello EntryNav. **NO SABEMOS:** si AppL permite unidades nuevas, si impone allowlist o si sólo reconoce servicios OEM.

Lanzar/parar un servicio OEM puede afectar comunicaciones, watchdog y potencia. No se recomienda reemplazar `Connectivity`, editar una unidad existente ni reiniciar la HU como prueba de ejecución.

### Qué confirmaría la ruta

Offline: servidor/configuración que demuestre cómo se registra una tarea y cómo se valida el ejecutable. Live, sólo tras acceso/staging conocido: una ejecución puntual propia con salida verificable, PID/proceso propio y código de retorno, sin autostart. Un `TaskStarted` aislado de una tarea OEM no prueba ejecución de nuestro ELF. Un rechazo de política o allowlist descarta esa variante de lanzamiento, no toda ejecución en Linux.

## Ruta 3: updater USB, mantenimiento y recovery

### Qué está demostrado

**CONFIRMADO POR FUENTE EXTERNA:** `UPD07032.bin` es un paquete oficial aplicable a nuestro SWFL. Su manifiesto declara XML-DSig RSA-SHA256. Las tres bases FIS contienen 27 registros (7 TV, 19 MV, 1 HV), declaran `/usr/sbin/default_action` y estructuras XML-DSig RSA-SHA1. Se verificaron hashes de payload/archivos en la extracción anterior.

Esto identifica formato, destinos y una acción declarada. No tenemos el ejecutable `default_action`, el consumidor FIS ni el verificador del paquete. No se verificó una cadena criptográfica BMW confiable ni se observó el enforcement en runtime. Un MD5 o hash de payload correcto no autoriza un paquete modificado.

`SWUpdateKisu` en `ConnStarter` es un nombre de estado observado. **NO SABEMOS:** la secuencia de entrada, sus efectos, interfaces de mantenimiento, trigger USB o relación exacta con recovery.

### Archivos que cambiarían el diagnóstico

Updater y su servicio, código que acepta manifiestos, política/cadena de verificación, FIS/default_action, mount manager y reglas de medios removibles, ejecutable/scripts de recovery y bootloader/configuración. Los nombres exactos de muchos de esos componentes no están confirmados: son roles funcionales a localizar, no rutas inventadas.

**HIPÓTESIS:** alguno podría ofrecer exportación de logs/listados, modo de servicio o ejecución temporal prevista por el fabricante. El paquete actual no demuestra tal función. No se identificó un autorun genérico, nombre mágico de script ni bypass de firmas aplicable.

### Qué necesitaríamos para probarla

Primero reconstruir offline una función de exportación o maintenance específica, sus entradas y sus efectos. Si sólo existe instalación que sustituye archivos, no satisface el objetivo read-only y pierde prioridad. Si aparece un modo de exportación, el resultado confirmatorio debe ser un archivo generado con contenido propio de la HU y alcance acotado; un rechazo de medio/paquete es evidencia negativa de esa combinación. No se introduce un USB modificado ni se fuerza recovery para averiguarlo.

Riesgo: persistencia, fallo de integridad, interrupción del boot y pérdida de configuración. Recovery operativo no equivale a recovery forense/read-only. La salida de esta fase es un contrato analizado, no un payload de instalación.

## ENET/HSFZ: valor y límites

**CONFIRMADO EN NUESTRA HU:** el gateway enruta las lecturas que dieron identificación y SVK. Esto permite seleccionar firmware concreto y eventualmente evaluar un job diagnóstico documentado para esta variante.

**NO SABEMOS:** un DID/rutina de apertura SSH, shell, read-file o file-transfer específico de EntryNav original. No se deduce de `0x22`, `F101`, ACK HSFZ o `0x63`. Los PRG/SGBD/ODX que podrían documentar jobs específicos aún faltan.

La siguiente investigación diagnóstica debe partir de la definición de un job real, sus bytes, precondiciones y efectos. No se enumera genéricamente `RoutineControl`, no se inicia sesión de programación y no se interpreta un NRC como invitación a desbloquear. `6811/tcp` pertenece al gateway y su función permanece desconocida; no es una shell HU confirmada.

DBus interno y TCP ENET son ámbitos distintos. Ninguno de los endpoints DBus recuperados está demostrado como accesible por ENET. `DeletePersonalData` y `ResetDB` siguen excluidos por sus efectos y porque no aportan acceso.

## UART: alternativa futura, sin promoverla a consola

F-026 preserva un RFQ de EntryNav que sitúa la UART externa opcional Log & Trace en el MCU secundario y propone RS-232. No es confirmación de consola Linux/Tegra, pinout ni nivel de nuestra PCB.

Una publicación reciente del autor de un proyecto [MINI F56 2016](https://www.reddit.com/r/CarHacking/comments/1x0q2k1/hacking_2016_f56_mini_head_unit/) afirma haber localizado login serie en PSdZData y obtenido contraseña. **HIPÓTESIS como pista de investigación:** podría existir una vía similar en alguna variante EntryNav. La publicación no aporta aquí binario, hash, pinout verificado ni transcript suficiente para trasladar su método. No se adoptan baud, credenciales, modelo Tegra ni parámetros de boot de esa publicación.

No entra en las tres rutas software prioritarias por requerir acceso físico y pruebas de identidad eléctrica todavía ausentes. Puede proporcionar boot logs con RX-only si se identifica HU TX, nivel y destino del canal. HU RX permanecería desconectado; tampoco se interrumpe U-Boot como parte de una captura pasiva.

## Siguiente acción concreta

1. Buscar en datos legítimos exactos por los 23 SGBMID ya medidos, no por nombres de apps de multimedia. Rootfs/unidades/updater/bootloader y definición diagnóstica de la variante tienen prioridad.
2. Una vez aparezca ese material, inventariarlo offline y resolver en este orden: daemon/activación de mantenimiento; servidor AppL y unidades; updater/recovery.
3. Mantener separado el objetivo mínimo de lectura (identificación, mounts, filesystem) del objetivo de ejecución (staging + ELF + lanzamiento). Para Hello bastará stdout y salida limpia, sin CID, HMI, autostart, CAN o privilegios root innecesarios.

**NO SABEMOS:** una prueba activa concreta que ahora cumpla las precondiciones de cualquiera de las tres rutas. Por eso no se propone reconectar ni repetir barridos. Este informe entrega la comparación y los criterios de avance; no afirma haber obtenido acceso.

Snapshot REA: `analysis/rea/ConnStarter_access_snapshot_01.json`, 14 evidencias, SHA-256 `4b23c3effce84704d41962289554f83d2a8ef3d4d56105e7488dd9c6d2388033`. La comparación conserva el historial de multimedia y todos los originales.
