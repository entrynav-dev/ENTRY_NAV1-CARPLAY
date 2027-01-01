# Prueba dirigida — ReadCurrentSVK de ECU 0x63

## Pregunta

¿La ECU `0x63` devuelve su SVK actual y, con ello, los identificadores exactos de hardware/bootloader/software necesarios para confirmar identidad y localizar firmware offline?

## Evidencia que la justifica

- **CONFIRMADO EN NUESTRA HU:** `0x63` responde UDS y `F18C` devolvió un valor positivo.
- **CONFIRMADO POR FUENTE EXTERNA:** definiciones BMW F-series identifican `22 F1 01` como `ReadCurrentSVK`/`SVKCurrent`.
- **CONFIRMADO POR FUENTE EXTERNA:** TAL/SVT públicos de HU_ENTRYNAV colocan la variante en `0x63` y muestran clases `HWEL`, `BTLD`, `FLSL`, `SWFL`, `IBAD` y `CAFD`.
- **INFERENCIA FUERTE:** el SVK de nuestra `0x63` aportará identificadores directamente utilizables para buscar sus Programming Data.

## Solicitud fija

```text
HSFZ length: 00 00 00 05
HSFZ control: 00 01
source:       F4
target:       63
UDS:          22 F1 01

Trama completa:
00 00 00 05 00 01 F4 63 22 F1 01
```

Es una única operación UDS `ReadDataByIdentifier` en sesión default. No solicita sesión, autenticación, rutina, reset, descarga, escritura ni cambio persistente.

## Criterios

- **Confirma soporte:** respuesta `63 → F4` que comience `62 F1 01` y contenga el SVK actual.
- **Apoya identidad:** los SGBMID se correlacionan específicamente con catálogos/TAL de HU_ENTRYNAV.
- **Refuta identidad:** el SVK se mapea inequívocamente a otra variante ECU.
- **Inconcluso:** NRC, timeout, cierre, respuesta truncada o SGBMID todavía sin mapear. Un NRC no refuta por sí mismo que `0x63` sea la HU.

## Riesgo y control

Riesgo funcional bajo por tratarse de una lectura. El riesgo técnico principal es una respuesta larga o fragmentada. El script fija destino, SID y DID, restringe la IP a `203.0.113.1/16`, realiza una sola transmisión y por defecto funciona en dry-run.

## Orden posterior

1. Preservar PCAP y salida raw.
2. Decodificar el SVK offline sin adivinar campos.
3. Buscar solamente los SGBMID exactos por una fuente legítima de Programming Data.
4. Trabajar sobre copias y hashes.
5. Identificar formato/compresión por cabecera; no aplicar herramientas QNX si no existe evidencia IFS.

## Resultado ejecutado — 2026-09-20

La prueba se ejecutó una sola vez durante una captura. La ECU respondió positivamente:

```text
62 F1 01 [201 bytes de valor]
```

El valor declara `0x17` (23) registros y se segmenta coherentemente en un encabezado de 17 bytes seguido por 23 registros de 8 bytes. La tabla completa y los límites de interpretación están en `captures/ethernet/ECU63_HSFZ_read_current_svk_01_analysis.md`.

Los componentes observados incluyen:

- `HWEL 000019F8` versión `04.02.01`;
- `FLSL 0000246E` versión `130.08.03`;
- `BTLD 00001ABA` versión `130.08.01`;
- 18 registros `SWFL`, entre ellos `00002466` y `0000225D` versión `130.08.03`;
- `IBAD 0000246A` versión `130.08.03`;
- `CAFD 00000DED` versión `03.15.28`.

Las etiquetas de clase provienen de la estructura TAL/SVT externa específica de HU_ENTRYNAV; los bytes, IDs y versiones provienen directamente de nuestra ECU `0x63`. La coincidencia de variante, dirección y conjunto de componentes satisface los milestones de identidad de `0x63` e inventario HW/SW útil.
