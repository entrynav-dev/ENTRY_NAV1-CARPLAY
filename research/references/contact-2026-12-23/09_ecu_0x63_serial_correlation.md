# Correlación offline — ECU 0x63 / F18C `0001273231`

> Estado histórico: este informe precede a la lectura positiva `F101 ReadCurrentSVK`. La identidad de `0x63` fue confirmada posteriormente mediante el inventario exacto documentado en F-027 y `captures/ethernet/ECU63_HSFZ_read_current_svk_01_analysis.md`. El significado de `0001273231` continúa desconocido.

Fecha de investigación: 2026-09-20.

## Preguntas

1. ¿Aparece `0001273231` en otra evidencia local o en una fuente pública BMW/HU_ENTRYNAV?
2. ¿La asociación de la dirección diagnóstica `0x63` con HU_ENTRYNAV está respaldada específicamente para esa plataforma?
3. ¿El formato decimal de diez caracteres permite deducir fabricante, pieza o variante?

## Evidencia local

### CONFIRMADO EN NUESTRA HU

- El valor exacto aparece como payload ASCII de la respuesta positiva `62 F1 8C` de la ECU `0x63`, frames 35–37 de `captures/ethernet/ECU63_HSFZ_read_serial_number_01.pcapng`.
- La búsqueda exacta en todo el proyecto solo encontró el PCAP y documentos derivados de esa misma captura; no apareció una segunda fuente independiente.
- `hardware/part_numbers.txt` continúa sin transcripción y `hardware/labels/` no contiene una fotografía de la etiqueta física. Las fotografías disponibles son únicamente pantallas HMI.

Por tanto, todavía no existe correlación local independiente entre `0001273231` y una etiqueta, número de pieza o dump.

## Fuentes externas específicas de HU_ENTRYNAV

### CONFIRMADO POR FUENTE EXTERNA

- Registros E-Sys/TAL publicados para HU_ENTRYNAV muestran explícitamente `baseVariantName="HU_ENTRYNAV"` y `diagnosticAddress="0x63"` / `ECUId:HU_ENTRYNAV_0x63`:
  - https://cartechnology.co.uk/showthread.php?tid=35419
  - https://cartechnology.co.uk/printthread.php?tid=35419
- Otras salidas E-Sys publicadas muestran `HU_ENTRYNAV[DiagAddress=99(0x63)]`:
  - https://www.bmwfaq.org/threads/problemas-al-extraer-el-fichero-1b-hex-con-esys.1068431/
  - https://www.f30-forum.de/forum/thread/13788-nach-tausch-der-hu-entrynav-geht-spracherkennung-nicht-mehr/
- La propuesta técnica de Magneti Marelli para BMW Entry Nav confirma una plataforma Entry Nav de ese proveedor y época, pero no menciona `F18C`, `0001273231` ni un formato de serial:
  - https://fccid.io/ANATEL/03360-15-05386/Manual-para-referencia_EN2/9454709D-0D95-429A-BE72-0901636EA11D/PDF

Estas fuentes confirman que `0x63` se utiliza para HU_ENTRYNAV en vehículos/documentos externos; no prueban directamente la identidad de la ECU de nuestra unidad.

## Búsqueda del valor exacto

Se buscaron las variantes:

```text
"0001273231" BMW
"0001273231" ECU
"0001273231" Magneti Marelli
"1273231" "Magneti Marelli" BMW
"001273231" BMW ECU serial
```

Los resultados exactos encontrados pertenecen a identificadores no automotrices sin relación con BMW. Se descartaron. No se encontró una coincidencia BMW, Magneti Marelli o HU_ENTRYNAV verificable.

La ausencia de resultados públicos no prueba que el serial no exista en una base privada, etiqueta o sistema de fabricación.

## Interpretación

### INFERENCIA FUERTE

La ECU `0x63` de nuestra unidad probablemente es HU_ENTRYNAV porque:

1. nuestra HMI muestra `EntryNav_3D1607_Release`;
2. nuestra VCM incluye `0x63` y esa dirección responde activamente;
3. fuentes externas específicas de HU_ENTRYNAV asignan esa plataforma a `0x63`.

La conclusión continúa siendo inferencial porque aún no existe una respuesta de identificación inequívoca, etiqueta correlacionada o dump que vincule directamente nuestra `0x63` con el nombre HU_ENTRYNAV.

### HIPÓTESIS

El formato `0001273231` podría ser un contador o serial decimal de ancho fijo asignado por el proveedor. Los ceros iniciales son compatibles con esa explicación, pero no la demuestran.

### NO SABEMOS

- El esquema de asignación de `0001273231`.
- Si el valor está impreso o codificado en la etiqueta física.
- Si pertenece al fabricante de la HU, a BMW o a otro componente lógico dentro de la ECU.
- Si permite obtener número de pieza, fecha, variante o revisión.

No debe tratarse como BMW PN, Magneti Marelli PN, VIN parcial, fecha ni dirección de memoria.

## Resultado de la correlación

La investigación fortalece la atribución funcional `0x63 → HU_ENTRYNAV`, pero no descifra ni correlaciona externamente el serial `0001273231`.

## Siguiente evidencia mínima

La comprobación de mayor valor ya no es otra lectura activa: es una fotografía nítida de la etiqueta física de nuestra HU, incluyendo todos los números y códigos 1D/2D. Debe conservarse el original, transcribirse literalmente en `hardware/part_numbers.txt` y compararse con `0001273231` sin asumir cuál campo es el serial.

Cuando exista un dump, una búsqueda exacta del ASCII `0001273231` sería una segunda correlación independiente.
