# Evaluación de SSH y primer análisis del subsistema Apple/USB

Fecha: 2026-10-22

## Respuesta corta

Podemos avanzar offline con las capturas, el árbol OEM parcial y los binarios ARM recuperados. No existe evidencia actual que permita afirmar que nuestra HU acepta SSH mediante ENET. Repetir ahora un escaneo genérico o intentar credenciales no está justificado.

## SSH sobre ENET

### Evidencia directa de nuestra HU

En `HU01_ENET_nmap_top1000_01.pcapng`:

- frame 263: la laptop `XX:XX:XX:XX:XX:XX`, IP `203.0.113.111`, envió un SYN desde TCP/50994 a `203.0.113.131:22`;
- frame 264: la MAC Marelli `XX:XX:XX:XX:XX:XX`, IP `203.0.113.131`, respondió desde TCP/22 con `RST/ACK` y longitud TCP cero.

SHA-256 de la captura:

```text
c4998f33ac215814e2c71ab9d5667fb91a6a2d5b82d88ac8cb87e99d714455b9
```

La salida Nmap correlacionada reportó los 1,000 puertos TCP probados como `closed (conn-refused)`.

**CONFIRMADO EN NUESTRA HU:** TCP/22 estaba cerrado en la IP link-local de Marelli durante esa prueba y estado del vehículo.

**NO SABEMOS:** si un modo de servicio/desarrollo, otra interfaz, una configuración persistente distinta o una fase temprana de arranque puede habilitar SSH.

### Evidencia del paquete parcial

Una búsqueda sobre el árbol `UPD07032_tree`, excluyendo el archivo de licencias, no encontró:

- `/usr/sbin/sshd`;
- `/etc/ssh` o `sshd_config`;
- Dropbear;
- `authorized_keys` o claves host;
- un banner `SSH-2.0`.

El archivo `hmi/data/ro/license.txt` menciona Portable OpenSSH. Esto sólo confirma que la imagen legal enumera ese software; no confirma que el paquete parcial contenga el ejecutable, que el servicio esté instalado o que escuche en ENET.

**NO SABEMOS:** si el root filesystem completo contiene OpenSSH u otro servidor que el paquete USB parcial no incluye.

### Criterio para una futura prueba activa

No se justifica repetir ahora la conexión a TCP/22 bajo la misma condición.

Una nueva prueba quedaría justificada por una evidencia nueva, por ejemplo:

- una unidad `sshd.service` o configuración equivalente en firmware/rootfs;
- una opción de mantenimiento confirmada específicamente para EntryNav;
- un estado de boot o desarrollo distinto documentado en nuestra HU.

Resultado confirmatorio: SYN/ACK y, en una lectura de banner sin autenticación, identificación SSH. Resultado refutatorio para esa condición: RST/ACK como el ya observado. Nunca se probarán contraseñas por fuerza bruta.

## Primer análisis REA de `vmostAuxInUSB`

Artefacto:

```text
analysis/firmware/UPD07032_tree/media/bin/vmostAuxInUSB
SHA-256 6529902238cfc8711d4c8f4a887d2ae9b96ce1ec85560d6bbe987fa371897a2e
```

La tabla dinámica ELF declara `libauxin-apple.so.1.6` como dependencia. Esa biblioteca no está incluida en el árbol parcial recuperado.

### Inicialización observada

REA/Ghidra identificó la función `loadModules` en `0xb5ae8`:

1. crea un serializer;
2. invoca `AP::CAbstractApplePlugin::create(500, gSerializer)`;
3. si el plugin se crea, inicializa el multimedia player;
4. después crea el content manager;
5. si falla, registra `Failed to initialize Apple plugin.`.

Evidence ID REA: `ev_98f55f20eb3c7e4e8600dbc9ba6ef404aa3fddc58aa613c119aaad56cf7a6126`.

REA/Ghidra identificó `CAppleDevice::initialize` en `0x153c84`. La función:

- inicializa primero la clase base;
- solicita un proxy al plugin Apple;
- conecta callbacks de dispositivo listo, dispositivo no soportado, error crítico y cambio de capacidades;
- conecta el proxy con `CSimAuxiliaryInput::connectToAppleProxy`;
- activa finalmente el dispositivo dentro del plugin.

Evidence ID REA: `ev_9bc8c8e56de1becdec863bbb11c8b8ae371bf3f7b9cbb53f46149ceeac88adba`.

### Búsquedas acotadas

Dentro del inventario de strings definido por Ghidra:

- `CarPlay`: 0 coincidencias — `ev_a656df13c51741f0c665a8b246ff17769e3b165e0e52605a221a0fd851fb87b2`;
- `iAP2`: 0 coincidencias — `ev_d800902ed952733847de06675e3b85acd5df5ea2bb31cfb96fc1b1e92a6b0777`;
- `MFi` con mayúsculas exactas: 0 coincidencias — `ev_ec945e6e83a7f3fab10430cc89679a8528a2c297cc3e93c4029dc3989507978b`;
- `SSH`: 0 coincidencias — `ev_5135cb16373384cd01389021866ec00b0493419b378d4d952f214a7ef8beeaa3`;
- `libauxin-apple.so.1.6`: 1 coincidencia — `ev_b5c0e40a4caeafb6b7fcfea7d554283bd5be8d71f6262f66904d86278873a0eb`;
- `apple://`: 1 coincidencia — `ev_e7bdfb9a43b6ee44bbde5cad0a17b3c4bc76fbe4d9d5164a329995836b78c8fc`;
- `CAppleDevice`: 160 coincidencias — `ev_9c31378c9c2fda4a1512b37da40107e529ff72a22dd893c0768eadab110332e5`.

Las apariciones en símbolos de `boost::_mfi` pertenecen a *member function invocation* de Boost y no son evidencia del programa Apple MFi.

El binario contiene una superficie `A4A_*` extensa, incluyendo nombres de sesión, protocolos, información de pantalla y estado del rotary controller. El análisis posterior separó esta superficie de la rama Apple: `main` registra `ANDROID_A4A_SUPPORT enabled`, y `CDeviceManager::on_device_attached` crea `CAndroidA4ADevice` para el tipo 9 y `CAppleDevice` para el tipo 1.

La tabla de símbolos dinámicos delimita 25 funciones `A4A_*` importadas y no definidas por `vmostAuxInUSB`. Se agrupan así:

- ciclo de sesión: `OpenSession`, `CloseSession`, `SessionRequest`, `SessionTermination`;
- transporte: `Read`, `Write`;
- registro: `RegisterApp`, `RegisterProtocol`, `UnregisterApps`, `UnregisterProtocols`;
- estado/capacidades: `GetCaps`, `SetState`, `RegEvt_Caps`, `RegEvt_State`, `SetAccessoryModeStatus`;
- terminal UI: `TUISetScreenInfo`, `TUISetRotaryOptions`, `TUISetRotaryState`, `TUISetButtonState`, `TUISetOptions`, `TUISetTerminalState`, `TUISetVBIData` y eventos relacionados;
- certificado: `TUIGetCertificate`.

Esto es **CONFIRMADO POR FUENTE EXTERNA** como superficie importada de la rama Android del artefacto aplicable. No sabemos todavía qué biblioteca define cada símbolo, qué protocolo Android transporta, qué certificado recupera ni si corresponde a Android Auto u otra integración Android. No es evidencia de iAP, MFi ni CarPlay.

### Clasificación

- **CONFIRMADO POR FUENTE EXTERNA:** existe una arquitectura de plugin Apple, proxy de dispositivo, media player y content manager en el binario del paquete OEM aplicable.
- **INFERENCIA FUERTE:** BMW separó parte de la implementación Apple detrás de `libauxin-apple.so.1.6`; recuperar esa biblioteca elevaría mucho el valor del análisis.
- **NO SABEMOS:** si esa biblioteca implementa iAP clásico, iAP2, autenticación MFi, proyección de pantalla o sólo reproducción/control de medios.
- **NO SABEMOS:** si esos componentes son byte-a-byte idénticos a los instalados actualmente en nuestra HU.

La ausencia de strings exactos es una búsqueda negativa acotada al inventario definido por Ghidra; no demuestra ausencia funcional global.

Snapshot REA preservado:

```text
analysis/rea/vmostAuxInUSB_rea_snapshot.json
```

## Orden de trabajo recomendado

1. Reconstruir offline las interfaces importadas de `libauxin-apple.so.1.6` desde `vmostAuxInUSB`.
2. Delimitar el subsistema de 25 imports `A4A_*`, especialmente sesión, transporte, certificado, TUI/screen y rotary input.
3. Analizar las rutas de H.264/EGL/GLES y el compositor disponibles en los demás artefactos.
4. Correlacionar esos resultados con `Connectivity`, DBus/GENIVI y el launcher.
5. Reconectar al vehículo sólo para una captura con hipótesis clara, preferentemente un cold boot/link-cycle pasivo completo; no para repetir el barrido TCP ni para probar credenciales SSH.

La corrección A4A/Apple y el primer mapa multimedia se documentan en `docs/18_a4a_and_multimedia_pipeline.md`.

