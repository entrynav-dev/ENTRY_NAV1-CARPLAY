# 03 — Dirección de producto y matriz de investigación

## Decisión de arquitectura

El objetivo preferido es conservar Linux/GENIVI+iDrive OEM y añadir binarios nativos propios. No se pretende instalar una distribución Linux genérica ni reemplazar el HMI. Wayland, GStreamer completo, ALSA o PipeWire solo se considerarían si aparecen realmente en el sistema OEM; no se asumirán por las dependencias de LIVI.

El orden de validación será:

1. dump y mapa reproducible del sistema;
2. toolchain/ABI y ejecución controlada de un binario mínimo;
3. aplicación `Developer Test` sin autostart;
4. mecanismo reversible de lanzamiento;
5. integración HMI mínima;
6. acceso read-only a información interna;
7. evaluación separada de vídeo, audio, USB/MFi e input;
8. prototipo de CarPlay cableado solo si todas las dependencias críticas son viables.

No habilitar autostart en la primera ejecución de un binario desconocido. La aplicación debe poder finalizarse y retirarse sin alterar el arranque OEM.

## Objetivo de la primera aplicación

`Developer Test` debe comenzar con información de bajo riesgo:

- versión del sistema operativo;
- arquitectura/ABI;
- RAM total y disponible;
- identificación de HU obtenida de APIs o archivos ya descubiertos;
- logging local controlado.

Mostrar datos en CID es una fase posterior a demostrar que el proceso puede ejecutarse y finalizar limpiamente. Autostart e integración de menú se validan por separado.

## CarPlay cableado

Prioridad: **wired CarPlay**. Wireless CarPlay queda fuera del primer alcance.

Arquitectura conceptual:

```text
Referencia LIVI / documentación autorizada
                 ↓
          núcleo de sesión CarPlay
                 ↓
       capa de abstracción EntryNav
        ├── USB/iAP2/MFi
        ├── H.264/video
        ├── audio/micrófono
        ├── gráficos/compositor
        └── input iDrive
                 ↓
       BMW/Linux/GENIVI APIs
```

LIVI se considera **REFERENCIA EXTERNA**, no un port directo. El repositorio declara actualmente una arquitectura Linux/macOS con dependencias como GStreamer, Wayland, Node/Rust y OpenGL ES 3.x. También declara que CarPlay requiere autenticación MFi mediante coprocesador u otro método autorizado. Nada de esto prueba que EntryNav posea las APIs, recursos o credenciales necesarios.

### Puertas de viabilidad

CarPlay no debe comenzar como un único port monolítico. Deben resolverse por separado:

| Puerta | Evidencia mínima requerida | Estado |
|---|---|---|
| USB host/device y routing al iPhone | drivers, descriptores, proceso propietario, captura | NO VERIFICADO |
| iAP2 | binarios/librerías/IPC y sesión observada | NO VERIFICADO |
| MFi | IC identificado, bus, servicio y uso autorizado | NO VERIFICADO |
| H.264 | decoder, driver, API y prueba de surface | NO VERIFICADO |
| Gráficos | compositor/surface API y ownership del CID | NO VERIFICADO |
| Audio playback | servicio, formato y ruta al amplificador | NO VERIFICADO |
| Micrófono uplink | capture API, routing y arbitraje OEM | NO VERIFICADO |
| Input iDrive | eventos/IPC y método de consumo no invasivo | NO VERIFICADO |
| CPU/RAM/storage | mediciones en runtime y presupuesto | NO VERIFICADO |

La presencia de soporte iPod/iPhone o de un Authentication IC no demuestra por sí sola que pueda utilizarse para CarPlay. Deben confirmarse el modelo del IC, su conexión, el servicio propietario y las condiciones de autenticación/licencia. No se intentará extraer secretos ni eludir autenticación.

### Licencia de referencia

El repositorio LIVI se presenta como GPL-3.0. Cualquier código copiado o derivado debe registrarse por archivo/commit y revisarse antes de combinarlo o distribuirlo con componentes propios. El análisis arquitectónico no autoriza a tratar el código como dominio público. También deben respetarse los acuerdos y requisitos aplicables de Apple/MFi.

## Hipótesis preliminares de hardware

Las siguientes afirmaciones están registradas únicamente como **HIPÓTESIS** hasta identificar la unidad y el PCB:

- NVIDIA ESoC3;
- 1 GB DDR2;
- aproximadamente 512 MB de SLC NAND para sistema/fast boot;
- aproximadamente 16 GB de managed NAND;
- USB 2.0, Fast Ethernet, CAN, UART, I2C;
- hardware de audio/vídeo;
- Apple Authentication IC.

No inferir espacio libre a partir de la capacidad nominal. Tras obtener acceso read-only se recopilarán `mount`, `df`, dispositivos de bloque, geometría, particiones, RAM y filesystem layout.

## Cadena H.264 que debe demostrarse

```text
SoC con capacidad H.264
    ↓
driver disponible y cargado
    ↓
servicio/librería BMW/Linux accesible
    ↓
surface/compositor compatible con CID
    ↓
aplicación propia con presupuesto suficiente
```

Encontrar una string `h264` o un bloque de hardware no completa la cadena. Cada flecha requiere evidencia ejecutable o estática correlacionada.

## Equivalentes funcionales a localizar

Las referencias de NBT EVO no se extrapolan por ruta o nombre. En EntryNav se buscarán funciones equivalentes:

1. filesystem donde viven aplicaciones;
2. ejecutable/framework principal del HMI;
3. mecanismo de startup/autostart;
4. servicio BMW de comunicación con el vehículo.

Rutas como `/fs/sda0/` y nombres como `HmiMain3d` permanecen **NO VERIFICADOS PARA ENTRYNAV**.

## Diagnóstico del vehículo

### Nivel 1 — pasivo

- CAN RX/listen-only;
- correlación de RPM, velocidad, puertas, luces y estados;
- ninguna transmisión deliberada.

### Nivel 2 — diagnóstico read-only

- identificación de ECUs;
- UDS/ISO-TP;
- `ReadDTCInformation` (`0x19`);
- `ReadDataByIdentifier` (`0x22`).

Inicialmente quedan excluidos `ClearDiagnosticInformation`, `WriteDataByIdentifier`, `SecurityAccess`, `ECUReset`, coding y programming. Antes de implementar UDS propio, se investigará si BMW expone un servicio interno reutilizable y cómo arbitra el bus.

## Índice prioritario para el análisis del dump

Buscar nombres y strings es solo una técnica de descubrimiento. Cada candidato deberá relacionarse con formato, arquitectura, imports/exports, dependencias, proceso, IPC y hardware.

Grupos iniciales:

- SoC/vídeo: `nvidia`, `tegra`, `esoc`, `h264`, `avc`, `video`, `egl`, `opengl`, `framebuffer`;
- Apple/USB: `usb`, `apple`, `mfi`, `iap`, `iap2`, `auth`, `i2c`;
- vehículo: `can`, `kcan`, `uds`, `isotp`, `diag`, `diagnostic`, `gateway`;
- plataforma/HMI: `hmi`, `launcher`, `startup`.

Los resultados de strings no se marcarán como soporte funcional sin confirmar referencias de código, configuración activa, procesos o comportamiento observable.

## Principio de reversibilidad

No se realizará ninguna modificación persistente antes de contar con backups verificados y un procedimiento de recuperación aplicable a la revisión exacta. Incluso después, cada función nueva debe poder deshabilitarse sin impedir el arranque y sin eliminar la ruta OEM.
