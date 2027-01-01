# EntryNav normal: SSH real, arranque y control de firewall

Fecha: 2026-10-25. Firmware de referencia **130.026.001**, distinto del instalado `130.008.*`. Análisis estático de los árboles EVFS/AppFS y búsqueda acotada en extended appfs. Sin ejecutar archivos recuperados, montar imágenes, cambiar flags, autenticar, enviar tráfico ni abrir la sesión REA compartida.

## Resultado principal

**CONFIRMADO POR FUENTE EXTERNA — archivos recuperados de esta rama:** el EVFS normal contiene un daemon SSH real, configuración, PAM, claves de host incluidas y un enlace activador de systemd. Esto supera el hallazgo del mantenimiento, donde sólo había `sshd.service` sin daemon.

**El enlace SSH no demuestra un listener final activo.** El mismo arranque incluye `fw-debug-mode.service`, que invoca un manager con funciones para cambiar el firewall y habilitar/deshabilitar sshd. Hay reglas distintas para campo/debug; el resultado depende del manager y del estado persistente, no sólo de que el archivo exista.

**NO SABEMOS:** el estado efectivo de la HU instalada, su configuración exacta, una credencial válida ni un mecanismo de activación autorizado/read-only. No se propone ejecutar `debug_mode_manager start`, escribir un archivo switch ni ensayar una rutina por su nombre.

## Fuentes e identidad

| Árbol | Archivos regulares | Bytes regulares | SHA-256 de fuente reconstruida |
|---|---:|---:|---|
| EVFS | 1820 | 79575485 | `ea4edd7074745562469c4f5cd01464978afb049da6b68a18be80f865a11dc30b` |
| AppFS | 2098 | 270369936 | `a7b7b5faf4b3b3b5968725c0e8796fb314b3135df101d3b8313389d5dab2d79f` |
| Extended appfs | 280 | 116647504 | `4bd34c3f1bd5985bd9f5fa95c44d122a11e81a6aca2ff509b96bdbd582eccb8b` |

Inventarios: `analysis/firmware/entrynav_{evfs,appfs,extended_appfs}_flat_01/inventory.json`. La cobertura de los dos UBI es la del lector UBI/UBIFS, con longitudes reconstruidas contrastadas, sin bad blocks reportados; **no** se realizó una auditoría independiente de todos los node-CRC ni autenticación criptográfica BMW.

Snapshot principal de esta pasada: `analysis/firmware/entrynav_normal_ssh_startup_01.json` (46 configuraciones, 42 enlaces relevantes, opciones SSH activas, reglas TCP22, cuentas redactadas y grupo del manager). Script: `scripts/inspect_entrynav_normal_ssh_startup.py`. Se releen y verifican tamaños/SHA-256 de los archivos usados; los paths WSL del inventario se traducen sólo para lectura local de sus nombres planos.

No se exportó ningún campo de contraseña ni bytes de claves privadas. Las claves SSH sólo se registran por presencia/tamaño/tipo; no se usan para conectarse.

## SSH incluido y política explícita

**CONFIRMADO POR FUENTE EXTERNA — artefactos normales:**

| Archivo | Identidad y función |
|---|---|
| `/usr/sbin/sshd` | ELF ARM, 461384 bytes, SHA-256 `54ea48114843a3d7c45a2b8e447165c320ebf045c7ceed5001b4c1d4195b536a` |
| `/etc/ssh/sshd_config` | 3706 bytes, SHA-256 `72d5214d3984324e46264da323606d830ab21c331b97fc7a8bb986234e83c5d4` |
| `/lib/systemd/system/sshd.service` | 456 bytes, SHA-256 `167f1740eeb2a52a6966344d10f865f190bdb48752e445b09c68af303c7e0866` |
| `/usr/libexec/openssh/sftp-server` | ELF regular presente, 54444 bytes |

El daemon contiene un literal `OpenSSH_5.2p1` en file offset 388724. Es identidad textual del binario de referencia, **no versión medida en nuestra HU**; otros nombres OpenSSH aparecen como patrones de compatibilidad y no deben interpretarse como versiones instaladas.

Opciones **descomentadas** de `sshd_config`:

| Opción | Valor | Línea |
|---|---|---:|
| Protocol | `2` | 21 |
| PasswordAuthentication | `yes` | 64 |
| ChallengeResponseAuthentication | `no` | 68 |
| UsePAM | `yes` | 92 |
| X11Forwarding | `yes` | 103 |
| UseDNS | `no` | 116 |
| PidFile | `/run/sshd.pid` | 117 |
| Subsystem | `sftp /usr/libexec/openssh/sftp-server` | 126 |

`#Port 22`, `#ListenAddress ...`, `#PermitRootLogin yes`, `#PermitEmptyPasswords no`, `#AuthorizedKeysFile ...` y `#PubkeyAuthentication yes` son **comentarios**. No se ejecutó `sshd -T` ni se reconstruyeron aquí todos sus defaults compilados: no se presentan esos comentarios como valores efectivos. El 22 sí está explícitamente admitido en las tablas firewall debug, como se detalla abajo.

La unidad SSH ejecuta `/usr/sbin/sshd -D`, tiene `User=root`, `Group=root` y ordena después de `var.mount` y `late-sysinfra.target`. Aunque `[Install] WantedBy=multi-user.target` está comentado, **sí existe** `/lib/systemd/system/multi-user.target.wants/sshd.service → ../sshd.service`. Es evidencia de activación más fuerte que la sección Install.

## Arranque: el cmdline resuelve la diferencia con default.target

**CONFIRMADO POR FUENTE EXTERNA — header del kernel APPKERN:** `analysis/firmware/entrynav_appkernel_decoded_01/container_header.json` registra un contenedor `ANDROID!` con fuente SHA-256 `5a0659f14b21325f3341a4eb80c288496b263cba3c4a19354c102c0455c840d1` y cmdline que contiene:

```text
ubi.mtd=2 root=ubi0:ev_fs rootfstype=ubifs rw rootwait
console=ttyS0,57600n8 systemd.unit=start.target
```

No se confunde ese contenedor con Android como sistema operativo de la HU. Tampoco se convierte su cmdline de referencia en pinout/baud observado de nuestra placa.

En EVFS:

```text
/sbin/init -> /bin/earlystarter
kernel systemd.unit=start.target
start.target
  Requires=multi-user.target
  After=multi-user.target
multi-user.target
  Requires=sync-overlay-fs.target graph-sysinfra.target diag-hmi-ent.target
  wants: sshd, firewall-debug, fw-debug-mode, servicios OEM...
```

`default.target → late-sysinfra.target` también existe, pero **no debe sustituir el target indicado por cmdline**. `start.target` requiere multi-user, lo que explica los activadores SSH/firewall encontrados. No se observó el arranque real ni su resultado de éxito.

Los timers `StartUp` y `RunningSet` activan acciones PSM/estado de lanzamiento, no son evidencia por sí solos de un selector SSH. La condición final de SSH se debe resolver en el manager y su caller, no inferirla del reloj de esos timers.

## Cruce EVFS → AppFS y persistencia

Los scripts firewall se referencian por `/opt/system/etc/fw/...` desde unidades de EVFS, mientras el AppFS contiene `system/etc/fw/...`.

**CONFIRMADO POR FUENTE EXTERNA — unidades:** `sync-overlay-fs.target` depende de `overlay-fs.target` y `readahead-app-early.service`. `aufs-mounting.service` contempla montar aufs con capas `/aufs/kisu/active_area=ro:/aufs/opt=ro` en `/opt` cuando existe `/aufs/kisu/data/do_mount_overlay`. La rama alternativa `aufs-binding.service` enlaza `/aufs/opt` a `/opt`; `wait_start_overlay.sh` espera `/tmp/bootwart/start_overlay`.

La pasada nativa complementaria del padre en `earlystarter.main` corrobora el montaje `ubi1:app_fs → /aufs/opt` y el bind a `/opt` cuando no hay overlay; referencia de evidencia `ev_3843a8e3947efdb20f5e1ec8399b37ab46e56b3ba1434c9c24fbeb0187be0dd4`. No se ejecutó esa secuencia.

**Límite:** un área persistente KISU puede sobreponer archivos diferentes a la base. No disponemos de ese estado de la HU. Algunas unidades de montaje, como `aufs-opt.mount`, no están como archivos estáticos del inventario: no se fabrican sus contenidos; hay trabajo temprano de arranque fuera de esas unidades.

`var.mount` declara `/dev/mmcblk0p1 → /var`, ext4 `rw,noexec,nosuid,nodev,...`. `home.mount` declara `/dev/mmcblk0p2 → /home`, ext4 `ro,noexec,nosuid,nodev,...`, con `home.automount` activado; `/root → /home/root`. Esto deja fuera de estos UBI los datos persistentes de home y posibles authorized_keys. No se afirma que no existan claves de usuario porque no aparezcan en la imagen base.

## Firewall de campo frente a debug

**CONFIRMADO POR FUENTE EXTERNA — scripts/unidades y tablas del AppFS:**

- `firewall-debug.service` ejecuta el script `fw-debug-rules start -i v4` y `v6` después de `sync-overlay-fs.target`.
- `fw-debug-mode.service` ejecuta **`/bin/debug_mode_manager automatic`**, después de los servicios firewall y requiriendo `/var` y overlay.
- Existen unidades alternativas `firewall-field.service` y `firewall-field-hyb.service`. No se infiere que las tres tablas estén activas simultáneamente.
- `fw-debug-rules start` restaura las tablas `fw-debug-mode-v4/v6` y modifica sysctls. Su rama **`stop` restaura las tablas de campo**; la ayuda que habla de vaciar/desactivar no sustituye ese cuerpo real. Su rama `status` sólo selecciona protocolo y ejecuta `iptables/ip6tables -L`, pero no da acceso inicial.

Las seis tablas base tienen política `filter INPUT/FORWARD/OUTPUT DROP`. En **debug** existen saltos:

```text
INPUT -i eth0      -> debug-input-hsfz
INPUT -i usbDLink0 -> debug-input-debug
```

y reglas TCP destino 22 `ACCEPT` en ambas cadenas:

| Tabla | Regla debug USB | Regla debug hsfz |
|---|---:|---:|
| `fw-debug-mode-v4` | línea 126 | línea 139 |
| `fw-debug-mode-v6` | línea 108 | línea 121 |

Las tablas `fw-field-mode-v4/v6` y `fw-field-hyb-mode-v4/v6` no contienen un `ACCEPT --dport 22` en su snapshot. **INFERENCIA FUERTE:** con esas tablas base sin cambios, una nueva conexión SSH no queda admitida como en debug. No es una lectura del firewall activo; reglas de ejecución, overlays o estado establecido pueden cambiar la decisión.

El nombre de cadena `hsfz` no demuestra que TCP22 viaje por el protocolo HSFZ: la regla es sobre una interfaz de red. No se inventa un túnel UDS→SSH.

## Selección de modo: ubicación y permisos del manager

`/bin/debug_mode_manager` es un enlace a `debug_mode_manager-3.9.0`, ELF de 29052 bytes, SHA-256 `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`.

**CONFIRMADO POR FUENTE EXTERNA — metadatos de la imagen:** UID 0, GID **2002**, modo **04750**. `/etc/group` identifica GID 2002 como **`udsdiag`**, con miembro explícito **`hbcom`**. Los permisos originales sólo están inventariados; no se materializaron ni ejecutaron con setuid en la laptop.

El ELF expone nombres `check_debug_mode`, `get_coding_flags`, `set_sshd`, `check_and_set_sshd`, `do_field_mode`, `do_debug_mode`, `do_default_mode`, setters de reglas y módulos. Contiene la ruta `/var/opt/firewall/switch` en offset 21944 y textos de creación/borrado de links e inicio/parada de sshd. **Estos literales son semillas, no sustituyen la decompilación de decisiones.** El análisis nativo complementario del manager corresponde al padre.

La combinación de unidad automatic, setters y archivo persistente explica por qué el grafo empaquetado no basta para declarar abierto SSH. No se propone escribir el switch ni llamar al modo `start`: además de modificar el sistema, eso presupone que ya existe acceso local.

## Interfaces normales: diferentes del mantenimiento

**CONFIRMADO POR FUENTE EXTERNA — udev/scripts normales:**

| Entrada | Efecto declarado |
|---|---|
| USB `0424:9e08` | Renombrar interfaz interna a `eth0`; ejecutar `dhclient-udev-script.sh start` |
| USB `2001:3c05`, producto `DUB-E100` | Renombrar a `usbDLink0`; ejecutar `startNET.sh $name`; solicitar `remote-login.target` |
| USB `0b95:772b` | Igual ruta `usbDLink0` |

`startNET.sh` **normal**, a diferencia del maintenance, sí utiliza los argumentos: `NETIF=${1:-usbDLink0}` y `NETADDR=${2:-192.0.2.2}`. Configura esa interfaz con `ifconfig ... up`. El script udev de eth0 levanta la interfaz y lanza `/opt/system/sbin/dhclient`, usando archivos de PID y lease.

`96-ethDLink.rules` incluye `ENV{SYSTEMD_WANTS}=remote-login.target`, pero **no se encontró un archivo con ese nombre en EVFS ni AppFS**. Esa referencia queda incompleta; no se declara que conectar un dongle active SSH automáticamente. Drivers, estado del manager y autenticación seguirían pendientes aunque se resolviera ese target.

No se mezclan estos nombres `eth0/usbDLink0` con `ifgw/ifdeb` del initramfs maintenance, ni se asume idéntico naming en nuestra versión instalada.

## Autenticación: contraseña requerida, no conocida

**CONFIRMADO POR FUENTE EXTERNA — configuración base:** raíz UID 0 tiene shell `/bin/sh` y campo shadow no vacío/no marcado como bloqueado. Se registra únicamente `password_required_hash_present`, sin contraseña verificada ni hash exportado.

`/etc/pam.d/sshd` incluye `system-auth`, `pam_nologin`, `pam_loginuid` y `pam_keyinit`. `system-auth` utiliza `pam_unix.so try_first_pass nullok` seguido de `pam_deny` y procesamiento de cuenta/sesión. La opción `nullok` no demuestra acceso sin contraseña para un campo no vacío.

`PermitRootLogin` no está establecido explícitamente en el config. No se afirma aquí que la cuenta root vaya a ser aceptada por SSH. Las claves de host incluidas permiten identificar que el paquete contempla SSH, no que podamos autenticar como usuario. `/root` reside en home persistente no adquirido; no se presume ausencia de authorized_keys ni se intenta obtenerlas.

## Búsqueda acotada de callers: nuevo candidato, no comando de prueba

`scripts/search_entrynav_access_callers.py` buscó los literales exactos `debug_mode_manager`, `firewall/switch`, `/var/opt/firewall` y `fw-debug-mode.service` en **4189 archivos regulares / 466584458 bytes** de EVFS, AppFS y extended appfs, excluyendo archivos de contraseñas y claves privadas. Se comprobaron tamaños y SHA-256 durante las lecturas.

Resultado: seis archivos coincidentes, todos EVFS:

1. `00_integrity/A-3.xmlf`: inventario/integridad, no caller.
2. `etc/fis/db/00003A.xml`: inventario FIS, no caller demostrado.
3. `fw-debug-mode.service`: caller de arranque ya identificado.
4. `debug_mode_manager-3.9.0`: autorreferencias.
5. `earlystarter`: referencia al servicio firewall.
6. **`usr/bin/vmostcdcfb`**, nuevo candidato a caller externo.

**CONFIRMADO POR FUENTE EXTERNA — bytes estáticos del candidato:** `vmostcdcfb` tiene 606804 bytes y SHA-256 `24432367dea6be03737635d4c9647690c57465a8e39c248e4cc5d9c92f4cb964`. Literales completos:

| Offset | Texto |
|---|---|
| 531112 | `Diag_RtnCtrlFnPtrStartLinuxDebugFacilitiesActivation_F028` |
| 531172 | `Diag_RtnCtrlFnPtrMsgFlowLinuxDebugFacilitiesActivation_F028` |
| 531260 | `/bin/debug_mode_manager` |
| 531352 | `/tmp/CDC_IC_DebugStatus.txt` |
| 531572 | `debug_mode_manager` |
| 531592 | `stop` |

Al cerrar esta pasada, el análisis nativo complementario del padre confirmó el puente interno, sin ejecutarlo. **CONFIRMADO POR FUENTE EXTERNA — código y datos de este binario:** `FUN_0002ae14` lee un byte de activación y puede invocar `execv` sobre el manager con argumentos `stop` o `start`. La tabla de argv en VA `0xa11c0` está contrastada con bytes/ELF. Un registro de `.data` en file offset **605072** contiene las palabras `0xF028`, `0x2ae14`, `0x2b118`, `0`; registros vecinos tienen una estructura comparable.

Evidencia de función: `ev_f2bfd2db1b6eccec86b4db1a7debab21906ca34d90695a2e64cdd0f2aa772a2b`. Tablas y mapeo ELF preservados por el padre en `analysis/firmware/entrynav_linux_debug_callback_table_01.json`; snapshot `analysis/rea/vmostcdcfb_linux_debug_130_026_snapshot_01.json`.

**NO SABEMOS:** el transporte/protocolo de extremo a extremo, los bytes de solicitud, sesión, seguridad/autorización, condiciones previas o disponibilidad en la rama instalada. El registro numérico y el callback **no demuestran por sí solos un DID UDS ni una secuencia de prueba**. No se construye ni envía una petición a partir de ellos. Habilitar/deshabilitar debug mediante ese manager es una operación modificadora, no una lectura inocua.

Evidencia: `analysis/firmware/entrynav_access_callers_literals_01.json` y `entrynav_vmost_debug_activation_seed_01.json`. La ausencia de literales en otros árboles no excluye construcción dinámica de strings, llamadas de biblioteca ni overlays persistentes no adquiridos.

## AppL conservado, subordinado al acceso inicial

EVFS contiene `org.GENIVI.AppL.service` de D-Bus con `SystemdService=al_daemon.service`; su unidad ejecuta `/usr/bin/al-daemon --start -v` con root y entorno de sesión. `systemd-launcher` es un wrapper shell de 1252 bytes: valida un ejecutable, busca PID y hace `exec $@` o `systemd-notify --take=PID`. Se conserva como infraestructura local; no proporciona por sí solo acceso desde ENET ni resuelve el contrato de registro de AppL.

No se retomó multimedia/CarPlay. El siguiente análisis útil es el caller CDC y la selección del manager, manteniendo las fronteras entre **configuración incluida**, **decisión estática reconstruida** y **comportamiento live de nuestra HU**.
