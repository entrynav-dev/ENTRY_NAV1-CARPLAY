# Separación A4A/Apple y primer mapa multimedia offline

Fecha: 2026-10-22

## Alcance

Este informe usa únicamente el árbol parcial recuperado de `UPD07032` y análisis estático. No se conectó el vehículo y no se ejecutó código del firmware. El paquete aplica al `SWFL 00002466 / 130.008.003` observado en nuestra HU, pero sus archivos no equivalen a un dump byte-a-byte del sistema instalado.

Inventario analizado:

- 24 archivos en el árbol parcial;
- 17 archivos ELF;
- script reproducible: `scripts/offline_media_inventory.sh`.

## Corrección: A4A es la rama Android, no la rama Apple

`vmostAuxInUSB` contiene dos caminos separados.

En `CDeviceManager::on_device_attached` (`0x14ea98`), el selector de tipo crea:

- tipo `1`: `CAppleDevice`;
- tipo `9`: `CAndroidA4ADevice`.

Evidence REA: `ev_fac5bd79aed36057a6ffef5facaba4613f195bfd34263c256896940321f1c0b0`.

En `main` (`0xb600c`), el binario registra literalmente `ANDROID_A4A_SUPPORT enabled`. `ConnStarter` también contiene el nombre de coding `fA4A_ANDROID`.

Evidence REA de `main`: `ev_b416234debc75d3a63af3196825f6f06d3e2e361430dec43663f8ef8879bd027`.

**CONFIRMADO POR FUENTE EXTERNA:** en este artefacto OEM aplicable, `A4A` identifica una rama Android separada de `CAppleDevice` y del plugin `AP::CAbstractApplePlugin`.

Por tanto, los 25 imports `A4A_*` de sesión, transporte, registro, TUI y certificado no son evidencia de iAP, MFi ni CarPlay. La asociación anterior queda corregida.

## ABI A4A reconstruido

Los callers directos resueltos por Ghidra muestran que `CSimAuxiliaryInput` adapta peticiones MOST a la API externa A4A:

| Operación | Caller interno | Comportamiento observado | Evidence REA |
|---|---:|---|---|
| `A4A_Async_OpenSession` | `0x108da0` | obtiene el handle del dispositivo USB, abre por protocol ID y guarda una transacción | `ev_9388413298b1064b05cd70d84aea6d3cd0f9f13d912de710f8cba1eb065621ee` |
| `A4A_Async_RegisterProtocol` | `0x108480` | convierte el nombre de protocolo a UTF-8, registra y guarda una transacción | `ev_bbf86cb80c4cb8fff30b7c4187e5faab84733f57dc4775ef7e6e4989531d8a20` |
| `A4A_Async_Read` | `0x109148` | lee por session ID y conserva el transaction ID | `ev_bc9d37885332add5f6371ff9c20c1481b0dc720944f79cfc2b3153b2071aa1f0` |
| `A4A_Async_Write` | `0x10931c` | obtiene bytes y longitud de `CSvcStream`, calcula MD5 sólo para logging y escribe por session ID | `ev_0dd09717784cf81744e16cbe4d6687329219fea8a1df4242c282d08da6964900` |
| `A4A_Async_TUIGetCertificate` | `0x109b50` | solicita un certificado por ID | `ev_171c8ceb22796d073d938d52b39ed68b347eb10efbd53be1b8208417296566ef` |
| `A4A_Async_TUISetScreenInfo` | `0x10a034` | transmite ancho, alto, coordenadas, viewport, features y gamma | `ev_ceb036a04f8026f9d44be91bd8bb7d72fdf5ec3f8a89866d835922411e3d860b` |
| `A4A_Async_TUISetRotaryState` | `0x10ac00` | transmite delay, duración, estado, dirección y valor del rotary | `ev_c0d8f9097aa2f55f4bb17291169c322631c878f647b3096ee6075ae928b4a671` |

**CONFIRMADO POR FUENTE EXTERNA:** existe en el artefacto una interfaz bidireccional Android que cruza USB/dispositivo, MOST, sesiones de datos y Terminal UI.

**NO SABEMOS:** el protocolo Android exacto que transporta, el formato de los payloads, la biblioteca que define cada símbolo A4A o el propósito exacto del certificado. El nombre `A4A` no se convierte automáticamente en Android Auto.

## Rama Apple separada

`loadModules` (`0xb5ae8`) crea un serializer y llama a `AP::CAbstractApplePlugin::create(500, gSerializer)`. Sólo si el plugin existe crea el media player y el content manager. `CAppleDevice::initialize` obtiene un proxy Apple, conecta callbacks y activa el dispositivo.

La dependencia ELF `libauxin-apple.so.1.6` está declarada pero la biblioteca no aparece en el árbol parcial.

**CONFIRMADO POR FUENTE EXTERNA:** existe una capa Apple separada por plugin.

**NO SABEMOS:** si implementa iAP clásico, iAP2, autenticación MFi o alguna forma de proyección. En `vmostAuxInUSB` no hay strings Ghidra exactos `CarPlay`, `iAP2` ni `MFi`.

## Pipeline multimedia y gráficos

En `main`, antes de inicializar GLib/DBus, `vmostAuxInUSB` ejecuta:

```text
PHONON_GST_VIDEOMODE=xwindow
TEGRA_GST_OPENMAX=1
DISPLAY=:0
```

La licencia OEM enumera GStreamer FFmpeg Plugin, GstOpenMAX y Khronos OpenMAX. La licencia por sí sola no demuestra que todos esos binarios estén en el runtime, pero el uso efectivo de `TEGRA_GST_OPENMAX` dentro del ejecutable sí demuestra que la aplicación configura una ruta Tegra/GStreamer/OpenMAX.

`Connectivity` enlaza dinámicamente con:

- `libEGL.so`;
- `libGLESv2.so`;
- `libasound.so.2`.

También importa `eglMakeCurrent`, `eglSwapBuffers`, funciones OpenGL ES y una familia `walSurface*`/`walLayer*` para crear superficies, añadirlas a capas, cambiar rectángulos origen/destino, visibilidad y orden de render.

Hashes:

```text
vmostAuxInUSB  6529902238cfc8711d4c8f4a887d2ae9b96ce1ec85560d6bbe987fa371897a2e
Connectivity   194b079b9d55dad5ddc04bb25a4a702c4e77700251a105972281dfd1f741e0ce
license.txt    3083e85ce1a1e52af6a6c5e13bf73a9ab311a28950bbc335a7751127ae82e2fd
```

**CONFIRMADO POR FUENTE EXTERNA:** el software aplicable contiene una ruta de vídeo basada en X11/Phonon/GStreamer con OpenMAX Tegra habilitado, y otro componente usa EGL/GLES, audio ALSA y superficies/capas WAL.

**INFERENCIA FUERTE:** hay piezas OEM reutilizables para reproducción acelerada y composición visual; son candidatas mejores que portar GStreamer/Wayland/ALSA completos.

**NO SABEMOS:** qué codec concreto expone el backend OpenMAX, si H.264 está disponible, qué proceso posee el compositor, cómo se asigna una surface al CID ni si estas APIs aceptan vídeo externo en tiempo real. No se encontró una referencia inequívoca a `H.264`/`AVC` en los 24 archivos fuera de la licencia.

## Próximo paso offline

1. Obtener `libauxin-apple.so.1.6` y las bibliotecas que implementan `createMediaPlayer`, `createContentManager` y WAL desde Programming Data/rootfs legítimos.
2. Localizar los plugins GStreamer/OpenMAX Tegra y enumerar factories/caps para confirmar o refutar H.264 sin ejecutar nada en la HU.
3. Reconstruir el contrato DBus/GENIVI de `Connectivity` y del compositor a partir de esos binarios.
4. Mantener cualquier futura prueba en vehículo pasiva o read-only y sólo después de que un artefacto señale un endpoint concreto.
