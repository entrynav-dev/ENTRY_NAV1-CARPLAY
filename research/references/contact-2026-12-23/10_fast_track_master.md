# Fast track HU_ENTRYNAV

## Objetivo prioritario

```text
HU_ENTRYNAV
→ identificación inequívoca
→ mantenimiento/debug
→ Linux/GENIVI exacto
→ procesos y filesystem
→ dump reproducible
→ binario nativo propio
```

La dirección de producto posterior conserva Linux/GENIVI+iDrive OEM e incorpora binarios nativos, diagnóstico avanzado y CarPlay cableado. No se pretende sustituir el sistema OEM por otra distribución.

La corrección de ruta se apoya en una fuente primaria de BMW que identifica la primera plataforma EntryNav como basada en Linux. Para nuestra unidad exacta, Linux sigue siendo **INFERENCIA FUERTE** hasta observar boot log, kernel o filesystem propio. Véase `docs/12_entrynav_linux_genivi_research.md`.

## Recursos no disponibles actualmente

- E-Sys, EDIABAS e ISTA;
- PSdZData, SVT/TAL exportado, PRG/SGBD y ODX BMW local;
- fotografía de la etiqueta física.

Ninguno de estos recursos bloquea la investigación offline, el análisis de PCAPs o pruebas read-only justificadas. La etiqueta queda como evidencia opcional futura.

## Prioridad de trabajo

1. Confirmar `0x63 = HU_ENTRYNAV` con mínimo esfuerzo.
2. Investigar mecanismos específicos de mantenimiento/debug de HU_ENTRYNAV original.
3. Buscar la ruta más corta hacia boot log mediante UART exclusivamente pasivo al inicio.
4. Investigar USB de servicio/update/recovery sin extrapolar desde NBT EVO o EntryNav2.
5. Preparar adquisición y análisis legítimo de BTLD/SWFL/FLSL cuando exista firmware.
6. Buscar artefactos Linux/GENIVI, acceso read-only, listado de filesystem y dump. Solo investigar IFS/QNX si un artefacto de nuestra unidad presenta una firma real que lo justifique.

## Tracks

- **A — identidad:** fuentes específicas, TAL/SVT/logs y una sola lectura `0x22` únicamente si aporta identificación necesaria.
- **B — investigación pública:** Linux/GENIVI, Tegra/ESoC, shell, servicios, recuperación y documentación técnica de HU_ENTRYNAV original.
- **C — PCAP:** tráfico espontáneo, endpoints, broadcasts, UDP, HSFZ, despertar/dormir y posibles protocolos de mantenimiento.
- **D — diagnóstico dirigido:** mantenimiento/debug/update/log extraction; sin enumeración genérica de DIDs.
- **E — UART:** localizar pines y nivel; primero HU TX → analizador RX y GND, HU RX desconectado.
- **F — USB:** montaje, paquetes, firmas, recovery, service y canales read-only.
- **G — firmware:** localizar componentes BMW, preservar hashes y analizar copias offline con herramientas de reversing elegidas por las firmas reales del artefacto.
- **H — criterio:** después de cada bloque preguntar si acerca a boot log, shell, ejecución, lectura de archivos, listado o extracción.

## Operaciones actualmente fuera de autonomía

- cambios de sesión diagnóstica fuera de default;
- SecurityAccess, autenticación o desbloqueos;
- escrituras, borrados, resets o rutinas con efectos;
- RequestDownload/TransferData y RequestUpload no comprendido;
- coding, programming, flashing y cambios de filesystem/startup/bootloader;
- brute force, fuzzing o explotación;
- transmisión UART hacia RX de la HU.

La política completa de evidencia y pruebas está en `docs/00_anti_hallucination_policy.md`.
