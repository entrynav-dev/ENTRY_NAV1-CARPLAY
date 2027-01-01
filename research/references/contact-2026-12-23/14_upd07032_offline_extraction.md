# Extracción offline del paquete BMW UPD07032

Actualización 2026-10-22: el análisis posterior resuelve el contrato del cliente AppL como `Run(s,i,b)`/`Stop(s)`. Las notas de incertidumbre siguientes conservan el historial inicial; el estado vigente y sus límites están en `docs/20_linux_access_routes_comparison.md`.

## Procedencia y control

Descarga directa, sin VIN ni mirror, desde el CDN oficial BMW:

<https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/bin/UPD07032.bin>

- tamaño: 38,471,680 bytes;
- SHA-256: `c09d91b5d41337595a7c0cd81c55d09624bb143d028abe4560a8706c293d8277`;
- formato real: tar POSIX/GNU;
- estado: original read-only; nunca copiado a USB ni ejecutado.

El readme oficial correspondiente describe actualizaciones de telefonía/media, no un firmware integral:

<https://static.bmw.com/content/dam/bmw/staticContent/static_bmw_com/bluetooth/updates/bmw/pdf/Readme_UPD07032_en.pdf>

## Manifiesto SWIP

`SWIP_00001E40_130_017_025.xml`:

- SHA-256 `4ff70b56094e6a2642df91bd1c39e79c31315bcc4099e3f20df07b3ec11ec3a0`;
- `CreatedBy="MM"`, fecha `2017-09-25`;
- `targetECU 99`;
- cada payload declara `ECU address="99" name="EntryNav"`;
- contiene XML-DSig RSA-SHA256, pero no se verificó contra certificado/cadena BMW confiable;
- `vinallow=*`.

Nuestra respuesta `F101` contiene `SWFL 00002466 / 130.008.003`. El manifiesto acepta exactamente ese SWE/versión para tres payloads:

| Subsistema | SWUP | Destino | SHA-256 verificado contra manifiesto |
|---|---|---|---|
| MV | `00001E44` | `130.009.020` | `d035d023183f09cf3581ac4fabeec77cf2eaca5eb4e7f808012f4e6fcc8fa7f8` |
| TV | `00001E45` | `130.017.020` | `83fffc3aaed2066115cd688e993ebc2f8eb56fc2ee3c4ceb55818a06805fc20c` |
| HV | `00002450` | `130.017.021` | `fd83738d567b6d8d090b4605b8861dd410cb03cc85e0b7e2bf751220ce9f5ce4` |

La coincidencia directa confirma de nuevo `99 decimal = 0x63 = EntryNav` para el SWFL de nuestra ECU.

## Capas del paquete

```text
UPD07032.bin (tar)
├── SWIP manifest XML
└── SWUP_*.bin (tar)
    ├── beschreibungstabelle.sgbm
    └── *_payload.tar.gz
        ├── fisdb/*.xml
        └── árbol parcial destinado a /opt
```

Los tres payloads aplicables contienen:

- MV: `media/bin`, `media/lib`, `fisdb/17333H.xml`;
- TV: `conn/Connectivity`, `conn/WiCoME`, datos PIM y `fisdb/17333F.xml`;
- HV: `hmi/data/ro/license.txt`, `fisdb/17384A.xml`.

Las bases FIS declaran las rutas de destino completas y `/usr/sbin/default_action` como acción de instalación. De 27 registros FIS:

- 20 archivos regulares extraídos coinciden exactamente con sus hashes MD5 FIS;
- 7 registros son enlaces simbólicos `mode=120777`; Windows no los creó, pero sus targets versionados sí están presentes y validados.

## ABI y runtime

Los ejecutables `Connectivity`, `ConnStarter`, `bullet`, `bullet-diagnosis`, `bullet-test`, `vmostAuxInUSB` y `vmostMMP` son:

- ELF 32-bit little-endian;
- ARM EABI5, ARMv7-A, Thumb-2;
- VFPv3-D16 y argumentos VFP según atributos ELF;
- intérprete `/lib/ld-linux.so.3`;
- marcados para GNU/Linux 3.1.10;
- dinámicamente enlazados y stripped.

Esto es **CONFIRMADO POR ARTEFACTO BMW EXTERNO** específicamente dirigido a EntryNav `0x63` y aplicable al SWFL instalado. Todavía no sustituye un dump live de nuestra versión exacta.

Dependencias relevantes observadas:

- IPC/runtime: DBus, GLib, Qt4, BMW/Harman DSI/Colibry/MoCCA;
- logging: `libdlt.so.2`, `libauxin-generic-dlt.so`;
- gráficos: `libEGL.so`, `libGLESv2.so`;
- audio: `libasound.so.2`;
- startup: `libsystemd-daemon.so.0`, `libbootwart.so`;
- almacenamiento/datos: SQLite, `/var/opt`, `/mnt/share`;
- MOST/vehículo: `libvmost*`, `libimp_sys_most_base_entrynav.so`;
- Apple/USB: `libauxin-apple.so.1.6`, strings `CAppleDevice`, A4A y opciones de UI/rotary/screen.

El nombre `libsys_qnxcomm.so` aparece como dependencia de varios ELF Linux. El nombre no demuestra que el sistema principal sea QNX; su función exacta continúa **NO SABEMOS**.

## Launcher y startup

`ConnStarter` contiene evidencia estática de:

- `/lib/systemd/system/`;
- DBus interface `org.GENIVI.AppL`;
- object path `/org/GENIVI/AppL`;
- literal `Start` próximo al bloque del launcher;
- señales `TaskStarted` y `TaskStopped`;
- formato `%s.service`;
- objeto propio `/com/harman/ConnStarter/ApplLauncher`.

También contiene rutas persistentes `/var/opt/conn`, `/var/opt/hbcom/persistence`, `/mnt/share/conn` y referencias `/proc/cmdline`.

Esto identifica el equivalente funcional de un application launcher, pero no autoriza su uso. El desensamblado confirma una llamada construida para el destino/path/interface `org.GENIVI.AppL`, pero el literal `Start` se utiliza en el mensaje de traza del bloque y no queda confirmado como miembro transmitido. Aún faltan el nombre exacto del miembro, unidades completas, contrato DBus, políticas y comportamiento en la HU live.

### Mapa estático adicional de servicios

El análisis de strings de `ConnStarter` recuperó estados de potencia y nombres candidatos que el launcher trata como unidades `%s.service`:

- estados: `StartUp`, `Ready2Run`, `Running`, `Prepare2Stop`, `Ready2Stop`, `Prepare2FastStop`, `ESOCStop`, `SWUpdateKisu`;
- servicios: `HBConnMoCCA`, `HBWiCoME`, `HBWiCoMEjpn`, `HBdnsmasq`, `HBDmsServerADDR`, `HBDmsServerPIM`, `HBBrowserBIN`, `HBBrowserBON`, `HBBrowserWID`, `HBSpeech`.

Estos nombres están **CONFIRMADOS EN EL ARTEFACTO**, pero su presencia y estado en nuestra HU live son todavía **INFERENCIA FUERTE**. No conocemos aún las unidades completas, dependencias, políticas ni argumentos.

### Delimitación de endpoints llamados “Diagnosis”

Dos candidatos inicialmente atractivos resultaron tener una función estrecha:

- `/com/harman/CDRVEntryNavDiagnosis`, interfaz `com.harman.CDRVEntryNavDiagnosis`, contiene `DeletePersonalData`, `GetStatusDeletionPersonalData` y `StatusDeletionPersonalDataChanged`; corresponde al borrado de datos personales.
- `/org/freedesktop/Tracker1/Diagnosis`, interfaz `org.freedesktop.Tracker1.Diagnosis`, contiene `ResetDB` y `ResetDBStatus`; corresponde a la base/indexador multimedia de `bullet-diagnosis`.

Por tanto, con la evidencia disponible, ninguno es una API de shell, debug o mantenimiento general. Esta conclusión negativa evita realizar llamadas live que podrían borrar datos o reiniciar índices sin acercarnos al objetivo.

### TTY y única llamada a `system()` observada

La tabla dinámica de `ConnStarter` importa `system@GLIBC_2.4`. El único callsite observado carga un comando constante:

```text
/bin/stty -F /dev/ttyHS1 raw -onlcr -echoe -echok -echoctl -echoke -clocal
```

El bloque está rodeado por `/tmp/libpal_bt.so`, `/opt/conn/WiCoME/subsystem/libpal_bt_csr.so` y mensajes `BTChip Type`; por ello, `/dev/ttyHS1` como enlace serie del subsistema Bluetooth es **INFERENCIA FUERTE**, no una consola confirmada.

En `Connectivity`, `/dev/ttyECM0` y `/dev/ttyWDM0` aparecen junto a adaptadores TCB ECM/eCall y manejo de comandos AT/IMSI, consistente con módem/eCall. Las palabras `busybox` y `telnet` encontradas en el árbol pertenecen al archivo de licencias HMI; por sí solas no prueban binarios ni servicios activos.

## Qué se consiguió y qué falta

### Conseguido

- árbol OEM parcial validado;
- ABI nativa y mínimo de kernel objetivo;
- rutas reales de instalación/persistencia;
- dependencias gráficas, audio, DLT, Apple/USB y vehículo;
- mecanismo estático GENIVI/systemd de lanzamiento.

### Falta

- kernel y rootfs completos;
- particiones y mount table;
- unidades systemd base;
- ejecutable/framework principal del HMI;
- toolchain reproducible probado;
- acceso live read-only;
- Programming Data BTLD/FLSL/SWFL completos.

## Próximo paso

La ruta de mayor valor es obtener legalmente BMW Programming Data mediante AOS/ISTA y localizar los nombres exactos devueltos por F-027. El portal oficial requiere cuenta/suscripción; no se encontraron copias públicas exactas de nuestras versiones y no se utilizarán fuentes piratas.

Mientras esos datos no estén disponibles, puede continuarse offline con análisis estático de `ConnStarter`, `Connectivity`, `vmostAuxInUSB` y las librerías recuperadas. No se necesita encender el carro para ello.
