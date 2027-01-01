# EntryNav: interfaces de mantenimiento y exposición demostrada por ENET

Fecha de consolidación: 2026-10-29. Alcance: lectura estática del firmware de referencia **130.026.001** y de capturas/escaneos ya realizados. Sin transmitir tráfico, cambiar red, iniciar servicios, montar imágenes o ejecutar payloads. No se usó la sesión nativa REA compartida. `HmiMain3D` permanece reservado para después del acceso inicial.

Seguimiento: [28c](28c_f028_vmost_to_manager.md) acota el filtro por función: la rama inspeccionada de vmostd aplica aOpType>8; el comandoCDC usaOpType6. También cierra el despachoIMC/cliente, sin demostrar login ni cambiar las conclusiones de exposiciónENET de esta nota.

## Conclusión concreta

**CONFIRMADO EN NUESTRA HU — alcance de las capturas del vehículo:** ENET permite llegar al gateway físico `XX:XX:XX:XX:XX:XX`, IP de esas sesiones `203.0.113.104`, por TCP6801 y enrutar HSFZ/UDS hacia la ECU lógica `0x63`. También se observó otro endpoint, MAC `XX:XX:XX:XX:XX:XX`, con ARP/ICMP y rechazo explícito de los 1000 puertos TCP probados, incluido22. No se observó una shell ni un listener SSH/Telnet accesible.

**CONFIRMADO POR FUENTE EXTERNA — sólo firmware 130.026.001:** mantenimiento distingue una interfaz hacia gateway (`ifgw`, USB ID0424:9e08) de interfaces para dongles debug (`ifdeb`, varios USB IDs). Además de `NET.service`, hay un **caller binario real de `startGW.sh`** dentro de `vmosthsfzadapter`. Ese programa contiene dos listeners TCP6801/6811 cuyo factory usa `INADDR_ANY`; su inicio/parada pertenece a un flujo condicional de mensajes VMOST/activación. Por tanto no es correcto reducir todo mantenimiento al dongle debug ni declararlo activo sólo por la presencia del servicio.

**NO SABEMOS:** qué MAC/IP tiene `ifgw` o `eth0` en el Linux real de nuestra unidad, si la MACb8 observada corresponde a ese stack, qué estado de gateway expone los listeners de mantenimiento y si la rama130.008.* implementa lo mismo. **No tenemos demostrada una ruta de login de Linux por ENET.** La conectividad diagnóstica enrutable y el login de un sistema operativo son hechos distintos.

## 1. Evidencia propia: gateway HSFZ frente a endpoint IP candidato

Los siguientes datos se releyeron con TShark sobre los archivos originales, sin captura nueva. Evidencia normalizada: `analysis/firmware/entrynav_network_exposure_01/evidence.json`.

### Transporte real de F101

**CONFIRMADO EN NUESTRA HU — `ECU63_HSFZ_read_current_svk_01.pcapng`:**

SHA-256 `4f6d9606b068c3ddc2cde6199fcf2c67da6f282f1596b7b49ffc7b03bc4530fc`.

| Frame | Ethernet/IP observado | Contenido diagnóstico acotado |
|---:|---|---|
|16|Laptop `XX:XX:XX:XX:XX:XX`, `203.0.113.111:20762` → `203.0.113.104:6801`|HSFZ control1, sourceF4,target63; UDS22F101|
|17|MAC `XX:XX:XX:XX:XX:XX`, `203.0.113.104:6801` → laptop|ACK HSFZ control2|
|19|Misma MAC/IP gateway → laptop|HSFZ source63,targetF4; respuesta62F101, 212bytes de payload TCP|

La identificación software de0x63 se correlaciona por separado con F101/KIS. Esta captura demuestra una ruta **a través del gateway**; no muestra una conexión TCP directa desde la laptop al proceso Linux de la HU. La respuesta lógica source63 no convierte la MAC Ethernet del gateway en MAC de la HU.

El escaneo previo dirigido al gateway declaró TCP6801 y6811 abiertos;7811/tcp cerrado. Sólo6801 recibió después mensajes HSFZ/UDS válidos en estas lecturas. No se atribuye el protocolo de6811 únicamente por su número de puerto. Fuente XML preservada: `captures/ethernet/nmap/GW01_169.254.90.104_targeted_01.xml`, identidad y estados en el JSON de esta pasada.

### IP/MAC observadas y SSH rechazado

**CONFIRMADO EN NUESTRA HU — alcance: endpoint del enlace observado, no identificación de proceso/OS:**

- `HU01_ENET_linkcycle_01.pcapng` registra DHCP/ARP de MACb8 y la selección link-local169.254.233.129, con cambios de IP respecto de otras sesiones. Frames102/113/130 son probes;142/152 anuncios. El análisis original conserva SHA-256 `726db7f59dc5039c1abce6a5e8a68270d988051dd3ffe22c19210fed5894b1de`.
- `HU01_ENET_nmap_top1000_01.pcapng`, SHA-256 `c4998f33ac215814e2c71ab9d5667fb91a6a2d5b82d88ac8cb87e99d714455b9`, contiene exactamente1000SYN y1000RST/ACK para MACb8. En esa sesión su IP era169.254.157.131.
- Frame263: SYN de laptop a169.254.157.131:22. Frame264: RST/ACK desde169.254.157.131:22, MACb8:24:10:f7:16:32. No hubo SYN/ACK.

**INFERENCIA FUERTE:** el contexto, fabricante atribuido y correlación de wake/link hacen a ese endpoint un candidato de la plataforma HU. **NO SABEMOS:** si es el Linux que contiene sshd, otro stack de esa plataforma, un proxy o una configuración de versión/overlay distinta. Ninguna de esas alternativas se presenta como identificación demostrada.

Los datos son del estado capturado en septiembre; no garantizan estado actual ni todos los modos, puertos o protocolos.

## 2. Mantenimiento: interfaces diferentes, ambas relevantes

**CONFIRMADO POR FUENTE EXTERNA — reglas/scripts del initramfs de referencia:**

| Nombre lógico | Evidencia del archivo | Configuración/efecto |
|---|---|---|
|`ifgw`|udev0424:9e08; comentario Gateway Interface|`startGW.sh` configura IP/máscara/gateway recibidos, o intenta DHCP/zero-conf|
|`ifdeb`|udev2001:3c05(DUB-E100),0b95:772b,0424:9500|`NET.service` invoca `startNET.sh`; el script fija192.168.0.2/24|
|`iftcb`|producto USB `TCB`|Sólo nombre/regla; función y conector físico no reconstruidos|

Fuentes exactas:

- `etc/udev/rules.d/95-ethernet.rules`, SHA-256 `60b1d0632fc90f440e56686f67d642a5ed227da76f79e4818524e49121218098`.
- `lib/systemd/scripts/startGW.sh`, SHA-256 `2ce8be2d4833f7e5fdde56a2c141c14fe5e08cbfefd5d9d5507d7ec58e07fbf9`.
- `startNET.sh`, SHA-256 `56f812be311c56d959ebb7498b9cfea1b65ac904b0f10b89452ee2312c28a13a`.

El argumento169.254.20.80 de `NET.service` **no es la IP asignada por ese script**: `startNET.sh` maintenance sólo compara el primer argumento con `stop`. No se reutiliza como IP estática de la HU.

`startGW.sh` usa `GWINTERFACE=ifgw`, consulta SKU, cambia un GPIO y espera la interfaz. Con dirección no nula aplica los parámetros; en ausencia de dirección intenta `ifup` y `zcip`. Esto es una descripción del código, no una orden ejecutada ni una prueba de cableado. No se convierten números de GPIO en pines del conector.

**INFERENCIA FUERTE:** el ID0424:9e08 y los comentarios de red normal describen un PHY interno visto mediante USB por Linux. Los dongles debug son una interfaz distinta. **NO SABEMOS:** el trayecto eléctrico/switch/MCU exacto desde ese PHY hasta OBD ni cómo cambia entre modos en nuestra unidad.

### El caller de startGW ya está resuelto en código

**CONFIRMADO POR FUENTE EXTERNA — assembly ARM, no sólo strings:** `usr/bin/vmosthsfzadapter`,47296bytes, SHA-256 `0e48f2d09656e6df68232592ce9e5e1d273b8a5d29b74b1629fb8a526166ee2f`.

- En VA 0xa2b8..0xa4a0, una rama toma doce bytes del objeto y usa `sprintf` para construir `sh /lib/systemd/scripts/startGW.sh %d.%d.%d.%d %d.%d.%d.%d %d.%d.%d.%d`; después llama `system` en 0xa3c0. El formato aparece en el archivo a offset 35292.
- La rama contraria referencia `sh /lib/systemd/scripts/stopGW.sh` y llama `system` en0xa470.
- `VMOSTHSFZAdapter::OnMostMessage` llama esa función en0xb780 tras una comprobación; otra rama llama `ControlDiagnosticPort` en0xb7d4. Hay retornos/ramas que esperan activación en vez de iniciar todo incondicionalmente.

Así se cierra el hueco de docs/26b que sólo había buscado un caller textual en unidades: la ausencia de `GW.service` no implica que `startGW.sh` no se invoque. La procedencia/semántica completa de los doce bytes y los mensajes habilitadores no se ha reconstruido aquí; no se fabrica una solicitud de activación.

### Sockets diagnósticos de mantenimiento

**CONFIRMADO POR FUENTE EXTERNA — instrucciones y literales:**

| Evidencia de código | Observación |
|---|---|
|Factory0x1035c..0x10418|`socket(2,1,6)`, sockaddr de16bytes; campo IPv4 a0; swap del argumento puerto; `bind`|
|Loop0xc7e4..0xc8ac|Carga literal6811 en0xc8a8, llama factory, después `listen` y `accept`|
|Loop0xca04..0xcac0|Carga literal6801 en0xcabc, mismo factory, después `listen` y `accept`|
|ControlDiagnosticPort0xa210..0xa2b8|Ramas de inicio/parada del servidor, no una consulta pasiva|

La semántica Linux del factory es IPv4/TCP con dirección **INADDR_ANY**. No hay un bind a `ifdeb`/192.0.2.2 en esa función. Por eso tampoco se puede afirmar que esos sockets diagnósticos queden limitados exclusivamente al dongle debug. Un bind wildcard no garantiza conectividad por cualquier interfaz: hace falta interfaz/IP activa, rutas, filtros y que la rama inicie el servidor.

Estos dos puertos son del programa de diagnóstico, **no el bind de Telnet** ni prueba de que los dos puertos homónimos abiertos en la MACLear sean este proceso. Se conservan instrucciones/rangos, bytes fuente, literales y dependencias en `entrynav_network_exposure_01/evidence.json` y seis archivos `.assembly.txt`; herramienta GNU objdump. No se etiquetan como REA Evidence.

### Telnet y buses locales

**CONFIRMADO POR FUENTE EXTERNA — grafo maintenance:** `telnet.service` está habilitado e invoca `/usr/sbin/telnetd` (BusyBox) sin `-b`/`-p`. No reconstruimos en esta pasada sus defaults/bind efectivo; no se demuestra exclusividad a `ifdeb` ni exposición desdeENET. El login tiene autenticación; no se conoce una credencial válida.

`vmostd.socket`, sockets IMC y D-Bus declaran endpoints Unix locales. La existencia de esos buses no es evidencia de que la laptop pueda hablarles directamente porENET. Los imports `bind/listen` del programa se complementaron con instrucciones concretas; no se convirtió un import genérico de cualquier daemon en listenerTCP demostrado.

## 3. Red normal: mismo dispositivo previsto, nombres distintos

**CONFIRMADO POR FUENTE EXTERNA — EVFS/AppFS normales de referencia:**

- `95-eth_usb0.rules`,501bytes,SHA-256 `3fdf4808c41d906f2f10e8a22bf890821898aa3d29385b522b50140ab37bb4e0`, llama al dispositivo0424:9e08 **internal PHY**, lo renombra `eth0` e invoca `/etc/dhclient-udev-script.sh start`.
- Ese script (SHA-256 `e9c7346d327a524d5d64df33dbdb38cd787ea3a767d7af6cfac5ccdb8b2336ad`) subeeth0 y ejecuta `/opt/system/sbin/dhclient`, con PID/lease locales.
- `96-ethDLink.rules` renombra dongles2001:3c05/0b95:772b a `usbDLink0`, ejecuta `startNET.sh $name` y pide `remote-login.target`. Ese target no está como archivo en los dos volúmenes recuperados: no se afirma login automático por insertar dongle.
- `startNET.sh` normal sí acepta interfaz/IP por argumentos y default192.168.0.2, a diferencia del script maintenance.
- Las tablas firewall debug tienen reglas explícitas TCP22 para `eth0` y `usbDLink0`. Eso permite una hipótesis de SSH normal a través del camino de gateway si el modo, rutas y versión lo permiten; no acredita exposición live.

El nombre de cadena `debug-input-hsfz` en reglas de `eth0` no significa que SSH viaje dentro de HSFZ/UDS. Es una selección de interfaz de red.

## 4. RST observado no se explica simplemente con DROP de la referencia

**CONFIRMADO EN NUESTRA HU:** la sesión escaneada obtuvo RST/ACK de MACb8, no silencio. **CONFIRMADO POR FUENTE EXTERNA:** las tablas base `fw-field-mode-v4`/`fw-field-hyb-mode-v4` tienen política `filter INPUT DROP`, sin aceptación TCP22 ni reglas `REJECT`/`tcp-reset` en sus bytes preservados. Tampoco contienen una aceptación general de ICMPecho poreth0 equivalente a debug.

**NO SABEMOS:** qué reglas runtime existían en la sesión del carro y qué proceso/stack respondió. Por tanto, los paquetes **no prueban** que estuviera actuando ese firewall field ni identifican su interfaz Linux. Una versión/overlay distinto, otro stack o un proxy son posibilidades abiertas, no hechos establecidos. No se prescribe un nuevo escaneo para resolverlo.

## 5. Frontera VMOST anterior a CDC: filtro de funciones, no login

**CONFIRMADO POR FUENTE EXTERNA — sólo referencia 130.026.001:** el lector de `EnableFunctionBasedFiltering` está en la pareja `vmostd` + `libvmost`. No se atribuye al callback UDS de F028.

| Artefacto | Evidencia estática |
|---|---|
|`vmostd` normal, SHA-256 `1101f3846fee61323e84b3a7d8242af100708c3e049c68cf40ee07bd566ffe02`|Descriptor de 16 bytes en VA `0x2c864`, offset `116836`: nombre del flag, tipo `3`, destino `0x2cb0c` = `vmostDaemonConfiguration+8`. `main` llama `vmostConfParse` en `0xc328` con 11 descriptores.|
|`libvmost.so.1.5.8`, SHA-256 `f4dbf21ea1c6d271609eba1d36033af9ca9b36d5e0bd122e9799085bedd52d51`|La rama booleana de `vmostConfParse` llama `g_key_file_get_boolean` en `0x26a0` y escribe al destino del descriptor en `0x26a4`.|
|`vmostd` maintenance, SHA-256 `c775a523d37efe881c68cc7bac8050add0b620b538d5e951cebf8b235afe1835`|También contiene un descriptor tipo `3`: VA `0x2b874`, offset `112756`, destino `0x2bb1c`. No se intercambian sus offsets con el normal.|
|Configuraciones `etc/vmostd.conf`|Normal: `EnableFunctionBasedFiltering=true`; maintenance: `false`. Ambos seleccionan `MostPlugin=vmostpluginimc`.|

**CONFIRMADO POR FUENTE EXTERNA — aplicación del flag en el binario normal:** se observan cargas de `vmostDaemonConfiguration+8` en `0xda54`, `0x15238` y `0x1bff8`, con ramas posteriores según cero/no cero. En la primera ruta se leen campos del mensaje, se obtiene una tabla del cliente, se llama `g_hash_table_lookup_extended` (`0xdb94`) y `g_hash_table_insert` (`0xdc30`). Otra rama crea una tabla (`0xee58`); también hay escrituras de bits en memoria del cliente (`0xdf98..0xdfc0`). Los mensajes de log identifican los campos de filtro como `FBlockID/InstID/FuncID/OpType` y describen apertura de filtros/notificaciones por cliente.

Esto confirma **estado de filtrado mantenido por cliente**, con tablas y bitmaps. **NO SABEMOS:** la política completa, todos sus productores, el contenido efectivo en ejecución o qué combinación corresponde al canal CDC de nuestra HU. No se ha encontrado en esta pasada una lista estática que autorice o deniegue DIDs/RIDs concretos. No se convierte `FuncID` de VMOST en `RID` UDS ni se presenta el flag como comprobación de sesión, credenciales o `SecurityAccess`. Tampoco se concluye que no existan controles anteriores.

`readConfig` de `vmostd` es otra función: recorre un directorio y lee `Application`, `FBlocks`, `CommandLine` y `WorkingDirectory`. Es evidencia de registro/configuración de aplicaciones por FBlock; no prueba que el filtro use una allowlist UDS ni que una petición externa ejecute libremente ese command line.

**CONFIRMADO POR FUENTE EXTERNA — frontera local:** el plugin normal `libvmostpluginimc.so.1.5.8` (SHA-256 `dca4cdb5b9c14221f35c3df951e011750a5dbd1da46f39414fe425283203d60f`) contiene `/tmp/IMC_Vmost_socket` en offset `36876`; el socket de `imcd` maintenance declara ese mismo endpoint Unix. La configuración y esos archivos no aportan un endpoint TCP para hablar directamente a VMOST/D-Bus desde ENET. El productor IMC/FADO y los controles anteriores al receptor CDC siguen siendo una frontera pendiente.

`isMessageValid` de `libvmost.so.1.5.8` (`0x3020..0x306c`) sólo comprueba en ese cuerpo si el campo de offset `20` es mayor que `2`: devuelve válido para valores `0..2` y registra/devuelve falso en otro caso. No lee un DID/RID en esas instrucciones. Su nombre no basta para presentarlo como validación de permisos.

La evidencia reproducible adicional está en `scripts/inspect_entrynav_vmost_filter.py` y `analysis/firmware/entrynav_network_exposure_01/vmost_filter_evidence.json`: identidades, descriptores con bytes, rangos ARM y referencias a los textos. `filter_literal_search.json` conserva la búsqueda exacta sobre los tres árboles recuperados; sus coincidencias son semillas, no prueba de que todos esos binarios implementen la política.

## 6. Evidencia específica que sigue faltando

Para afirmar login aplicable porENET falta, al menos:

1. **Atribución runtime de interfaz:** una correlación propia entre MAC/IP capturada y el nombre Linux `eth0`/`ifgw`, con sus rutas/listeners. F101 es evidencia de ECU lógica, no ese inventario de interfaces.
2. **Versión/mode correctos:** los archivos de red/sshd/adapter/firewall de130.008.* o una adquisición propia que permita compararlos con referencia. No extrapolar nombres y flags130.026.
3. **Alcanzabilidad de mantenimiento:** evidencia del cambio de modo y mensajes de activación que efectivamente exponen interfaz/socket. La función `startGW.sh` y el factory son código estático, no estado observado.
4. **Autenticación de login:** política efectiva y una credencial/mecanismo autorizado; habilitar red/daemon no equivale a poder entrar.

Esos puntos pueden cerrarse con archivos exactos, logs propios de arranque/red que identifiquen interfaz/MAC/estado, o una posterior observación controlada de un estado documentado. Este informe no autoriza provocar ese estado: el código de instalación/mantenimiento y los setters de debug modifican red/almacenamiento/estado, y siguen sujetos al respaldo y autorización del proyecto.

## Reproducción y cobertura

Script `scripts/inspect_entrynav_network_exposure.py`; salida `analysis/firmware/entrynav_network_exposure_01/evidence.json`: 30 configuraciones con lectura/tamaño/SHA contrastados, seis rangos de assembly del adapter con bytes originales, literales de puertos, campos acotados de los PCAP y estados del XML Nmap. Incluye referencia con hash al análisis adicional de VMOST. No se exportó VIN, campos de contraseñas ni claves.

No se analizó HmiMain3D ni se reconstruyó todo el binario de red. Las conclusiones de exposición se limitan a las capturas existentes; las de configuración a los archivos extraídos. La pregunta del usuario queda resuelta con un límite concreto: **diagnóstico por ENET demostrado; acceso Linux por ENET todavía no demostrado**, y con un caller real y dos listeners de mantenimiento ahora documentados para el análisis posterior.
