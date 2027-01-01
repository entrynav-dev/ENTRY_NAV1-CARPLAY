# Corrección de plataforma: EntryNav original y Linux/GENIVI

## Hallazgo

BMW Group documentó en 2014 que la primera generación de su plataforma abierta de infotainment, presentada en 2013 y denominada **EntryNav**, estaba basada en el sistema operativo Linux.

- Fuente primaria: BMW Group, *BMW Group Supplier Innovation Award 2014*, attachment `T0194311EN/282979`.
- URL: <https://www.press.bmwgroup.com/global/article/attachment/T0194311EN/282979>

## Clasificación y alcance

- **CONFIRMADO POR FUENTE EXTERNA:** la primera plataforma EntryNav de BMW es Linux y se enmarca en el trabajo GENIVI descrito por BMW.
- **INFERENCIA FUERTE:** nuestra unidad, cuyo HMI muestra `EntryNav_3D1607_Release` y build 2016, pertenece a esa familia Linux.
- **NO SABEMOS:** kernel, distribución, versión, ABI, init, layout de particiones, filesystems, rutas, procesos, servicios y credenciales de nuestra unidad exacta.
- **HIPÓTESIS CONTRADICHA:** asumir QNX como sistema de EntryNav original sin evidencia directa. Material de NBT, NBT EVO, EntryNav2 o MGU no puede corregir esta fuente específica por extrapolación.

## Consecuencia práctica

La búsqueda inmediata cambia de `pidin`, `/proc/boot`, `qconn` y `dumpifs` asumidos a evidencia neutral o Linux-orientada:

- boot log y strings de kernel;
- cabeceras/formato real de BTLD, SWFL y FLSL;
- `/proc`, `mount`, procesos e init solo después de observar acceso o firmware;
- servicios GENIVI/BMW y aplicaciones HMI identificados en binarios/configuración reales;
- UART pasivo sin asumir baud, voltaje, consola ni login.

`dumpifs` solo se utilizará si un artefacto de nuestra unidad contiene una cabecera IFS identificable. No se descartará un componente heterogéneo únicamente por el sistema principal, pero QNX deja de ser la ruta por defecto.

## Verificación directa pendiente

La inferencia para nuestra unidad quedará confirmada cuando aparezca al menos una evidencia propia inequívoca: boot log, kernel Linux, árbol de filesystem, binario ELF con dependencias del runtime o metadatos de firmware exactos asociados a su SVK.
