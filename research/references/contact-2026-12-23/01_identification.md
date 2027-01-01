# 01 — Identificación inequívoca

## Evidencia requerida antes de hablar de pinout

Tomar y conservar fotografías originales, sin reescalar:

1. Etiqueta completa, perpendicular y enfocada.
2. Detalle de todos los textos, códigos de barras y Data Matrix.
3. Vista de cada cara de la carcasa.
4. Vista frontal y oblicua de cada conector.
5. Fotografía que permita contar cavidades y observar llaves mecánicas.
6. Contexto del vehículo: modelo, plataforma, mes/año y opciones relevantes, sin publicar VIN completo.

Nombrado sugerido:

`YYYYMMDD_HU01_label_overview_001.jpg`

`YYYYMMDD_HU01_connector_rear_001.jpg`

## Control de evidencia

- Copiar los originales a `hardware/labels/` o `hardware/photos/`.
- No dibujar sobre los originales. Crear derivados anotados con sufijo `_annotated`.
- Calcular SHA-256 de originales y derivados.
- Transcribir la etiqueta literalmente en `hardware/part_numbers.txt`.
- Separar caracteres dudosos con una nota; no completar por intuición.

## Criterio para confirmar pinout

Un pinout se marcará **CONFIRMADO** únicamente si se cumple al menos una de estas condiciones:

- documentación fiable para el BMW PN y revisión exactos; o
- continuidad/medición eléctrica reproducible y coherente con el circuito; o
- dos fuentes independientes, compatibles y específicas de la misma revisión.

Un diagrama de otra revisión se mantendrá como **PROBABLE** o **HIPÓTESIS** y nunca autorizará alimentación en banco por sí solo.

## Primera entrega solicitada

Entregar la foto de etiqueta y conectores antes de energizar la unidad fuera del vehículo. Con esa evidencia se confeccionará una tabla por pin con: conector, cavidad, señal, dirección, nivel eléctrico, fuente, estado de confianza y método de verificación.

