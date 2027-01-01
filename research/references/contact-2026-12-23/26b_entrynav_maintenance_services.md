# EntryNav: servicios y condiciones de acceso del initramfs de mantenimiento

Fecha: 2026-10-25. Alcance: initramfs recuperado offline del firmware de referencia **130.026.001**, distinto de la rama instalada `130.008.*`. No se arrancó, montó ni ejecutó el sistema recuperado; sin red, autenticación, cambios de sesión o métodos D-Bus. No se abrió ni cambió la sesión nativa REA compartida.

## Resultado principal

**CONFIRMADO POR FUENTE EXTERNA — sólo este initramfs:** contiene un sistema de mantenimiento con `systemd`, Telnet habilitado por enlaces `maintenance.target.wants` y una configuración de interfaz de depuración. El hallazgo es más específico que un nombre aislado de servicio, porque existen el target por defecto, los enlaces de activación, los ejecutables y scripts correspondientes.

**SSH es un resultado distinto:** existe `sshd.service`, pero faltan su ejecutable, configuración, sockets y enlaces de activación en este inventario. No hay base para afirmar que este initramfs autónomo ofrecerá SSH.

**NO SABEMOS:** cómo entrar de forma no modificadora a este modo en nuestra versión, si el firmware instalado conserva la misma configuración, qué listener real quedaría accesible desde ENET ni la contraseña de acceso. El initramfs de referencia no equivale a una shell ya disponible en el carro.

## Identidad y conservación

Entrada: `analysis/firmware/entrynav_maintenance_initramfs_01/inventory.json`. Ese inventario preserva 1442 entradas, 821 archivos regulares y 35287740 bytes regulares. Los symlinks, nodos de dispositivos y permisos originales sólo fueron inventariados: las rutas reales se guardan como nombres planos de análisis.

- Kernel descomprimido de procedencia: SHA-256 `db5128a51af66d1796ef055d5ba2d21860fd5d19d3ee80409abc438fd2e804e4`.
- CPIO: offset 5250280 en esa fuente, 35490404 bytes, SHA-256 `011b5a05268eb99c29fdc498d83096140ee983d88469202eba874230778334a4`.
- Fuente normalizada para esta pasada: `analysis/firmware/entrynav_maintenance_services_02.json`.
- Reproductor: `scripts/inspect_entrynav_maintenance_services.py`.

La revisión relee y contrasta tamaño/SHA-256 de los archivos seleccionados, resuelve enlaces sólo sobre el inventario lógico y conserva 130 configuraciones y 99 unidades interpretadas. No crea enlaces reales ni exporta los campos de contraseña de passwd/shadow.

## Cadena de arranque pretendida

**CONFIRMADO POR FUENTE EXTERNA — enlaces y archivos del CPIO:**

```text
/init -> /bin/systemd                 [binario presente]
/lib/systemd/system/default.target -> maintenance.target
maintenance.target
  Requires=basic.target
  Conflicts=rescue.service rescue.target
  After=basic.target rescue.service rescue.target
basic.target
  Requires=sysinit.target sockets.target
maintenance.target.wants
  dbus, NET, flasher, logging, hsfz_adapter, hwvid, dlt,
  telnet, dbus_session, vmostmdfb, vmostd
```

Además existe una unidad regular `etc/systemd/system/maintenance.target.wants/logo-display.service`, que invoca `drawing` y `busybox fbsplash` con `/root/Maintenance.ppm`. No se interpreta sólo `[Install] Alias=default.target` como activación: el enlace `default.target → maintenance.target` está realmente inventariado.

Esto describe el arranque previsto por defecto; argumentos del kernel, overrides, montajes o fallos pueden cambiar el resultado. No es una observación de PID 1 live.

## Unidades, activación y ejecutables

**CONFIRMADO POR FUENTE EXTERNA — presencia en el inventario, no éxito de ejecución:**

| Unidad | Enlace en maintenance.wants | ExecStart / destino | Presencia |
|---|---|---|---|
| `NET.service` | Sí | `/lib/systemd/scripts/startNET.sh 203.0.113.80` | Script regular presente |
| `telnet.service` | Sí | `/usr/sbin/telnetd` | Symlink a BusyBox presente |
| `sshd.service` | **No** | `/usr/sbin/sshd -D` | **Ejecutable ausente** |
| `flasher.service` | Sí | `/usr/bin/Flasher` | ELF ARM regular presente |
| `hsfz_adapter.service` | Sí | `/usr/bin/vmosthsfzadapter` | ELF ARM regular presente |
| `hwvid.service` | Sí | `/opt/system/bin/fadohwvid -u` | ELF ARM regular presente |
| `dlt.service` | Sí | `/usr/bin/dlt-daemon` | ELF ARM regular presente |
| `logging.service` | Sí | `/bin/logging` | Archivo regular presente |
| `dbus_session.service` | Sí | `/lib/systemd/scripts/startdbussession.sh` | Script regular presente |
| `vmostd.service` | Sí | `/usr/bin/vmostd` | ELF ARM regular presente |
| `vmostmdfb.service` | Sí | `/usr/bin/vmostmdfb` | ELF ARM regular presente |
| `dbus.service` | Sí | `/bin/dbus-daemon --system --address=systemd: ...` | Unidad y destino presentes |

Dependencias relevantes:

- `telnet.service`: `Wants=NET.service`, `Requires=dbus_session.service`; **no** declara `After=NET.service`. No debe describirse como una espera garantizada a que haya red.
- `flasher.service` y `vmostmdfb.service`: requieren y ordenan después de `vmostd.service`.
- `hsfz_adapter`, `hwvid` y `logging`: requieren `vmostd`, `dlt` y `systemd-tmpfiles-setup`.
- `vmostd`: requiere `vmostd.socket` e `imcd.socket`; los sockets declaran rutas Unix en `/var/run` y `/tmp`.
- `sshd.service`: `[Install] WantedBy=multi-user.target`; `After=connmand.service sys_start.service`. Esas dos unidades tampoco aparecen en el inventario, pero `After=` por sí solo no las requiere. El bloqueo concreto observado es que el daemon no está incluido ni activado por maintenance.

La presencia de ejecutables no prueba que todas sus dependencias/capacidades se satisfagan o que los servicios arranquen. Se preservan `DT_NEEDED` y símbolos dinámicos importados de los binarios principales en el JSON, sin cargarlos.

## La interfaz NET real: ifdeb, no la IP del argumento

**CONFIRMADO POR FUENTE EXTERNA — cuerpo completo de `startNET.sh`:**

```text
HUINTERFACE=ifdeb
HUDEFAULTIP=192.0.2.2
HUMASK=255.255.255.0
```

Aunque la unidad pasa `203.0.113.80`, el script sólo usa `$1` para distinguir `stop` de arranque y para el log. **No asigna `$1` a la IP.** Espera aproximadamente diez segundos a `/sys/class/net/ifdeb`; si aparece, llama `ifconfig ifdeb 192.0.2.2 netmask 255.255.255.0` e `iproute` para la ruta `/24`. Si no aparece, termina con RETVAL 1. `ifconfig`, `route`, `iproute`, `sh` y `ip` tienen destinos BusyBox inventariados.

`etc/network/interfaces` coincide: `ifdeb` está definido estáticamente como `192.0.2.2/24`; `ifgw` usa DHCP.

**CONFIRMADO POR FUENTE EXTERNA — reglas udev `95-ethernet.rules`:**

| Nombre lógico | Condición de dispositivo declarada |
|---|---|
| `ifgw` | USB vendor `0424`, product `9e08` |
| `ifdeb` | `eth*`, producto `DUB-E100`, vendor `2001`, product `3c05` |
| `ifdeb` | `eth*`, vendor `0b95`, product `772b` |
| `ifdeb` | `eth*`, vendor `0424`, product `9500` |
| `iftcb` | `eth*`, producto `TCB` |

**INFERENCIA FUERTE:** la interfaz debug prevista requiere un adaptador USB Ethernet compatible conectado al lado HU, reconocido por su kernel y renombrado por udev. No están confirmados el puerto físico utilizable, alimentación, driver efectivo ni su aplicación a la unidad instalada. No se recomienda comprar/conectar un adaptador como si esto activara el modo automáticamente.

**NO SABEMOS:** el bind real de Telnet. Su unidad no usa `-b`/`-p`; el hecho de configurar `ifdeb` no demuestra que Telnet se limite a esa interfaz ni que ENET/ifgw nunca pudiera alcanzarlo si existiera conectividad. Tampoco se afirma que la dirección de debug sea la IP de la HU observada por OBD en modo normal.

## startGW: red distinta y efectos, sin caller de unidad resuelto

**CONFIRMADO POR FUENTE EXTERNA — script:** `startGW.sh` usa `GWINTERFACE=ifgw`, lee `/proc/skuinfo`, y escribe `1` en un GPIO seleccionado por SKU antes de esperar la interfaz. Acepta IP/máscara/gateway opcionales; sin ellos llama `ifup ifgw` y contempla `zcip` con `/etc/network/zcip.script` si falta IPv4. `stopGW.sh` elimina rutas, baja la interfaz y escribe `0` en el GPIO correspondiente.

No se ejecutaron. Son operaciones modificadoras de red/hardware, **no una consulta de estado**. No se encontró una unidad del inventario que invoque esos scripts por su texto `startGW`/`stopGW`, ni un `GW.service`. Esa búsqueda no descarta llamadas desde binarios.

La existencia de DHCP/zero-conf en ese script no prueba que esta ruta se active al arrancar maintenance. También hay un detalle que merece conservarse: las reglas de retirada del dongle invocan `startNET stop`, mientras el archivo incluido se llama `startNET.sh`; no se ha demostrado cómo se resuelve ese nombre en ejecución.

## Telnet, login y cuentas: evidencia sin contraseñas

**CONFIRMADO POR FUENTE EXTERNA — archivos:**

- `/usr/sbin/telnetd` es un symlink lógico a `/bin/busybox`.
- BusyBox es ELF ARM regular, 797996 bytes, SHA-256 `7edb075c2d4ed29f2618734532e5addacff523394ba2e4ee472f330db46930b2`.
- Contiene el nombre de applet `telnetd` en offset 707497 y literal `/bin/login` en 710246. **No se ha decompilado aquí la ruta entre ambos**: su uso como login de Telnet se mantiene como INFERENCIA FUERTE, no ejecución observada.
- `/bin/login` es **otro ELF ARM regular**, 20652 bytes, SHA-256 `32d05dd91d941ebf613e63f6a9dbc5f3813069195a6b486c7c9e2e050a534da2`; no es un symlink a BusyBox. Su tabla dinámica importa `pam_start`, `pam_authenticate`, `pam_acct_mgmt`, `pam_open_session` y otras funciones PAM, con `libpam.so.0` y `libpam_misc.so.0` entre dependencias.
- `nsswitch.conf` configura passwd/shadow mediante `files`.

La inspección de cuentas sólo exporta estado y shell:

| Cuenta/alcance | Estado observado |
|---|---|
| `root`, UID 0 | Campo shadow no vacío, no empieza por marcadores de bloqueo y tiene forma crypt reconocida; contraseña requerida/presente, **no probada ni conocida** |
| Shell de root | `/bin/sh`, enlace a BusyBox |
| Otras 36 cuentas | Marcadas como bloqueadas en shadow |

No se copiaron ni imprimieron hashes de contraseña, no se intentó crackearlos y no se adivinó ninguna credencial. Que el campo tenga una forma reconocida no demuestra que un login vaya a ser aceptado ni que la rama instalada tenga esa cuenta.

PAM `login` incluye `system-auth`, `pam_nologin`, `pam_securetty`, `pam_loginuid`, `pam_namespace` y otros módulos. `system-auth` usa `pam_unix.so try_first_pass nullok` seguido de `pam_deny`; **nullok no convierte el hash no vacío de root en contraseña vacía**. `/etc/securetty` está ausente del inventario; no se interpreta esa ausencia como permiso ni denegación efectiva sin comprobar el módulo y su invocación.

No se confirmó un puerto/bind efectivo de Telnet ni autenticación live. No hay evidencia de autologin o shell sin contraseña en la unidad Telnet.

## Consola y UART: archivos presentes, activación distinta

`getty@.service` y `serial-getty@.service` invocan `/sbin/getty 57600 %I`; `start_getty.sh` lee el primer `console=` de `/proc/cmdline` y, si falta, elige `tty0`. Sin embargo, su enlace de activación está en **`multi-user.target.wants`**, no en maintenance.wants. Existe además `console-shell.service` que usa `sulogin`, no una shell libre.

**NO SABEMOS:** si el generador getty/argumentos de kernel activan una consola en este arranque, ni el baud/pin de nuestra placa. No se debe transformar el `57600` de una plantilla genérica en un parámetro UART confirmado de la HU.

## D-Bus, HSFZ y Flasher: endpoints locales, no shell ENET

**CONFIRMADO POR FUENTE EXTERNA — configuración:**

- Bus system: `unix:path=/var/run/dbus/system_bus_socket`, autenticación `EXTERNAL`.
- Bus session: `unix:tmpdir=/tmp`.
- `startdbussession.sh`: sólo ejecuta `dbus-daemon --session --fork --print-address`; no exporta explícitamente una variable de entorno en ese script.
- `vmostd.socket`: `/var/run/vmost_sockstream`; `imcd.socket`: varias rutas `/tmp/IMC_*`.
- `flasher_dbus.conf`, bajo `system.d`, permite a root poseer `com.magnetimarelli.ENTRYNAV.Flashing.Flashing` y permite envíos a ese destino en la política default. **No define métodos, listener TCP, ni una autorización read-only.**

El binario Flasher incluye la ruta de objeto `/com/magnetimarelli/ENTRYNAV/Flashing`, el nombre de bus anterior y una tabla `dbus-glib` con seis métodos. Evidencia independiente: `analysis/firmware/entrynav_maintenance_flasher_dbus_01.json`, con offsets, tokens y callbacks; tabla de métodos en file offset **199996**, metadatos desde **199360**.

| Método observado en tabla | Entrada / salida declarada | Callback VA |
|---|---|---|
| `CheckMemory` | sin entrada; salida `errorCode:y` | `0x2477c` |
| `CheckProgrammingDependencies` | sin entrada; salida `errorCode:y` | `0x24924` |
| `EraseMemory` | `u`; salida `y` | `0x25b10` |
| `RequestDownload` | `y,u,b,u,u`; salida `y` | `0x24bb0` |
| `RequestTransferExit` | sin entrada; salida `y` | `0x24dc0` |
| `TransferData` | `ay,u`; salida `y` | `0x24ef4` |

**NO SABEMOS:** que `CheckMemory` o `CheckProgrammingDependencies` carezcan de efectos; el nombre no basta. No aparece un `GetStatus`, shell o lectura arbitraria en esa tabla de seis métodos. Esto no excluye interfaces adicionales fuera de esa tabla. Antes de proponerlos como consultas hay que analizar los callbacks y sus callees.

La selección real del bus de Flasher sigue pendiente: hay política bajo system.d, pero un mensaje del binario menciona `Couldn't connect to session bus`. Ni la ubicación del XML ni esa frase sustituyen reconstruir `dbus_g_bus_get(...)` y su valor. Ambos buses configurados aquí son Unix locales; no se presume acceso desde ENET.

`hsfz_adapter.service` inicia un binario que contiene referencias a control del puerto diagnóstico y al puente VMOST, pero no se reconstruyó aquí su bind/puerto ni el protocolo completo. No se transforma HSFZ en una shell.

## Por qué maintenance no queda autorizado como entorno read-only

El grafo previsto inicia **Flasher** junto al acceso Telnet, y local-fs incluye `systemd-fsck` y remount de root. `/etc/fstab` declara rootfs `rw`; no es una política de protección del almacenamiento persistente. El XML y la tabla D-Bus contienen operaciones explícitas de borrado/descarga/transferencia. **Este informe no demuestra un borrado automático al arrancar**, pero tampoco permite llamar inocuo al modo por el hecho de que pueda ofrecer login.

Los efectos completos de bootstrap y escritura corresponden al análisis del kernel/updater y Flasher, separado de esta reconstrucción de configuración. No se propone arrancar maintenance, programar FLSL ni activar rutinas en nuestra HU.

## Condiciones que faltan para convertir esto en una prueba útil

| Condición | Evidencia actual | Pendiente |
|---|---|---|
| Imagen de mantenimiento real | Kernel/initramfs recuperados y hasheados | Aplicabilidad a versión instalada y selección de boot |
| Activación | Target por defecto del initramfs | Caller/estado seguro que lleve a él sin flasheo ni borrado |
| Red de debug | ifdeb y reglas VID/PID concretas, IP192.168.0.2/24 | Hardware/driver/puerto físico y estado efectivo |
| Listener | Telnet activado y BusyBox incluido | Bind/puerto y ejecución real; posible alcance por ifgw sin presuponerlo |
| Autenticación | Root no vacío/no bloqueado, shell y PAM incluidos | Credencial legítima y aceptación efectiva; sin adivinación |
| Consulta no modificadora | Candidatos por nombre CheckMemory/Dependencies | Decompilación de efectos, selección de bus y contrato de autorización |
| Aplicación a nuestra HU | Mismos IDs, otra versión de referencia | Comparación con installed130.008.* o evidencia propia |

La siguiente acción sigue siendo **offline**: reconstruir callbacks y callers de mantenimiento y contrastar con el appfs recuperado. No hay todavía una prueba activa que cumpla los requisitos de efecto y versión para ejecutarse automáticamente.
