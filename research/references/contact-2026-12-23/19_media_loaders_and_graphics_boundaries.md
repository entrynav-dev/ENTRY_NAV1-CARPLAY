# Cargadores multimedia y límites gráficos observados

Fecha: 2026-10-22. Trabajo exclusivamente offline mediante REA/Ghidra y binutils.

## Alcance y preguntas

Se analizó el paquete BMW aplicable `UPD07032`, no un dump de nuestra HU. Todas las direcciones siguientes son estáticas, nunca direcciones runtime ni offsets para parchar.

| Pregunta | Resultado |
|---|---|
| ¿Quién exporta `createMediaPlayer` y `createContentManager`? | Respondida: biblioteca recuperada `libauxin-generic.so.0.0.1`. |
| ¿Qué implementaciones cargan? | Respondida: tres módulos y export `create`, detallados debajo. |
| ¿Qué proporciona WAL? | Parcial: `libwal2d.so` es dependencia explícita y candidato fuerte; falta para verificar sus exports. |
| ¿Cómo usa WAL `Connectivity`? | Parcial: llamadas ARM confirmadas y contexto de sprites/cursor en strings. |
| ¿Existe un contrato DBus completo para gráficos/audio? | Pendiente; no se deduce de dependencias ni strings. |
| ¿Tenemos H.264 o presentación de una app propia en el CID? | NO SABEMOS. |

## Cargadores multimedia

Artefacto `analysis/firmware/UPD07032_tree/media/lib/libauxin-generic.so.0.0.1`, 489532 bytes, SHA-256:

```text
5630eca6f9d9317697556bf5305aae7f9378b0fe0505cf2409d898467359d5a8
```

**CONFIRMADO POR FUENTE EXTERNA:** el código de esta biblioteca del paquete BMW carga los siguientes módulos y resuelve `create`:

| Factory | Dirección Ghidra | Valor ELF / file offset de entrada | Módulo solicitado | Argumentos observados en pseudocódigo |
|---|---|---|---|---|
| `createMediaPlayer` | `0x5f45c` | `0x4f45c` | `libauxin-player.so.0` | vector de tipos de dispositivo, `0` |
| `createContentManager` | `0x5f554` | `0x4f554` | `libauxin-mcm.so.0` | sin argumentos explícitos |
| `createSerializer` | `0x5f640` | `0x4f640` | `libauxin-serializer.so.0` | dato extraído del argumento string |

Evidencias REA de las tres funciones, respectivamente:

```text
ev_cbbac2dd82fd4c93ca358c9298d6e8320c81e3aae5772a88a673c3a8e11bddae
ev_b83f432c8dbeaab4903e564ab6718f83bc223595272fa83634964bba74a3d1d3
ev_72fb35d9819568668c24b14fa273a014636845b02479c93ff43b34a768d79de5
```

Los mappings a file offset fueron comprobados con `address_to_file_offset`:

```text
ev_d8ffb21b420b136304f0c8657e3a14467a06beb66a8ecdd5e2300853762f96a0
ev_4f0d152818be627b889a36001f92c1c87d44a33d5e9cf860c2841a1ab3bd006e
ev_98ce32524295d703db9a7635559bb20a571c70ec7cd8c7101cd284325769217a
```

Esta distinción importa: Ghidra cargó esta biblioteca ET_DYN con base adicional `0x10000`. Consultar directamente su valor ELF como dirección Ghidra devolvió inicialmente una función XML distinta. Esas dos consultas se preservan como historial, pero no respaldan las conclusiones sobre factories. Las consultas por símbolo y mapping anteriores resuelven la diferencia de coordenadas.

`CLoadLibrary`, dirección Ghidra `0x5ef18`, llama `g_module_open(nombre, 1)`, guarda el handle y termina con `exit(-1)` si la apertura falla. Evidence `ev_8d04d809e0013fa6f010f028588b024f9847cde0c32b8f6c7b5d4ced1f28951a`.

`CLoadFunction`, `0x5f090`, llama `g_module_symbol` y maneja su resultado; en la ruta de error cierra el módulo y termina. Evidence `ev_5a9567b44a74bd9ea41eafebc20a4949fbe7ae0fcf250f744a319fbc7eae5105`. El pseudocódigo no recupera todos los argumentos en esa llamada importada; no constituye un header compilable.

**NO SABEMOS:** las rutas absolutas de resolución en la HU, la ABI completa de los objetos retornados o la implementación de cada backend. Los nombres de módulo no especifican directorios. Estos tres módulos faltan en el árbol extraído.

## Gráficos en `Connectivity`

SHA-256 `194b079b9d55dad5ddc04bb25a4a702c4e77700251a105972281dfd1f741e0ce`.

**CONFIRMADO POR FUENTE EXTERNA:** su tabla `DT_NEEDED` contiene `libwal2d.so`, `libgraphics_cximage.so`, `libEGL.so`, `libGLESv2.so` y `libasound.so.2`.

**INFERENCIA FUERTE:** `libwal2d.so` provee la API WAL. Aún no verificamos su tabla de exports porque la biblioteca no está incluida. Una dependencia ELF no asigna por sí sola cada símbolo a un proveedor; los mecanismos de resolución/interposición también quedan pendientes.

`objdump` confirma instrucciones ARM `bl` hacia los siguientes stubs PLT:

| Dirección enlazada | Llamada |
|---|---|
| `0x8bf740`, `0x8bf850` | `eglMakeCurrent` |
| `0x8bf7c4` | `eglSwapBuffers` |
| `0x8c0244` | `walSurfaceSetVisibility` |
| `0x8c024c`, `0x8c0354`, `0x8c0474`, `0x8c0590` | `walLayerCommitChanges` |
| `0x8c0548` | `walLayerAddSurface` |
| `0x8c0630` | `walSurfaceDestroy` |
| `0x8c0928` | `walSurfaceCreate` |

Strings del mismo artefacto identifican `CMouseWalLayerManagerAdapter`, `createSprite`, `assignSpriteToWindow`, `reorderSurfaces`, `makeSpriteContextCurrent`, `swapSpriteBuffer` y manejo de shaders. File offsets de strings: `0xee6ed0` a `0xee7dba`.

**INFERENCIA FUERTE:** el bloque de llamadas sirve al adaptador de sprites/cursor. El contexto de strings es consistente con el grupo de llamadas, pero falta una reconstrucción completa de referencias y argumentos para atribuir cada instrucción a un método exacto.

**NO SABEMOS:** ID de layer para una app propia, creación del contexto EGL, políticas de ownership/foco, endpoint del compositor o forma de presentar una superficie propia en el CID.

El binario también contiene `/lib/graphics/omap5430` en file offset `0xf0d964`. Esto es un literal del artefacto: no confirma hardware OMAP en nuestra HU y no cambia el baseline observado `TEGRA_J16064A`.

## Pistas de IPC y navegador

**CONFIRMADO POR FUENTE EXTERNA:** `CDeviceManager::initialize` en `vmostAuxInUSB`, dirección `0x14e624`, construye este proxy sobre `gSystemBus`:

```text
bus name:  com.magnetimarelli.EntryNav.CEConn
path:      /com/magnetimarelli/EntryNav/CEConn/devInfo
interface: com.magnetimarelli.EntryNav.CEConn.devInfo
signals:   DeviceAttached, DeviceDetached, EventNotification
```

Evidence `ev_78659d8b579c1c38023972ebce6a66762badc8d2957ca0f9adaa1bfc75932458`. El helper `0x14bf28` llama a `dbus_g_proxy_begin_call` con miembro literal `Info_GetConnectedDevices`, sin argumentos de entrada explícitos antes del terminador: evidence `ev_dc40f395c1ec2455731a190f0708b259c820f8986df9b7a824d8a455eca2c0fe`.

Esto permite relacionar `CEConn.devInfo → señal DeviceAttached → CDeviceManager::on_device_attached → clases CAppleDevice/CAndroidA4ADevice` usando el análisis anterior. **NO SABEMOS:** firma wire completa de las respuestas, políticas DBus, UID, disponibilidad actual ni transporte accesible desde ENET. No se propone invocar el servicio todavía.

`Connectivity` declara dependencias Colibry/DSI/Servicebroker: `libsys_colibry.so.4`, `libsys_colibry_net.so.4`, `libsys_dsi_colibry.so.3` y `libsys_dsi_servicebroker.so.2`. En la tabla dinámica no se observaron imports directos `dbus_*`; `vmostAuxInUSB` sí los importa.

**CONFIRMADO POR FUENTE EXTERNA:** esa diferencia existe en las dependencias/imports. **NO SABEMOS:** si `Connectivity` accede a DBus indirectamente, ni el contrato completo de sus servicios. No debe forzarse una arquitectura exclusivamente DBus a partir de lo visto en `ConnStarter`.

Strings de `Connectivity` mencionan `PresCtrlCallbacks_Cinemo_CinemoGStreamerEnable`, `MainBrowserPresCtrl`, `requestSetPreferences`, `useMediaPlayer` y `useNativeVideoPlayer`, en offsets `0xeeaa19` a `0xeeaba1`. **HIPÓTESIS:** existe selección de backend multimedia para el navegador. Falta analizar el callback para confirmar flujo, argumentos y disponibilidad; no es evidencia de H.264.

## Lista priorizada para recuperar

| Artefacto exacto solicitado | Pregunta que resolvería |
|---|---|
| `libauxin-apple.so.1.6` | implementación Apple, imports/exports, autenticación y protocolo |
| `libauxin-player.so.0` | backend multimedia y módulos/códecs utilizados |
| `libauxin-mcm.so.0` | gestor de contenido y relación con reproducción |
| `libauxin-serializer.so.0` | serialización/IPC usada por los objetos multimedia |
| `libwal2d.so` | implementación de surfaces/layers y resolución de símbolos |
| `libgraphics_cximage.so` | carga/conversión de imágenes |
| `libceconn.so.0` | conexiones de dispositivo y posible proveedor A4A; esto último es HIPÓTESIS |
| plugins Tegra/GStreamer/OpenMAX, nombres aún desconocidos | factories/caps que permitan confirmar H.264 |

La búsqueda de nombres, incluyendo sufijos de versión, dio cero archivos para los siete nombres exactos de biblioteca anteriores dentro del árbol parcial. Este resultado no se extrapola al sistema completo.

Scripts reproducibles: `scripts/connectivity_boundaries.sh`, `scripts/offline_media_inventory.sh`. Snapshots: `analysis/rea/libauxin_generic_rea_snapshot_01.json` y `analysis/rea/vmostAuxInUSB_ceconn_snapshot_02.json`.
