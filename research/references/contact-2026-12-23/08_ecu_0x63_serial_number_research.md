# Candidate ECU 0x63 — ECU serial-number read

## Decisión

Seleccionar un solo DID candidato: `0xF18C`, cuyo nombre genérico en el mapa UDS preservado es `ECUSerialNumber`.

Su soporte en nuestra ECU no está confirmado.

## Clasificación de la evidencia

### CONFIRMADO EN NUESTRA HU

- `0x63` aparece en la lista configurada del VCM de nuestra unidad.
- `0x63` respondió directamente a `F197` y `F19E` con `7F 22 31`; por tanto, la dirección está activa y es enrutable en el estado observado.

### INFERENCIA FUERTE

- `F18C` es un candidato razonable para una tercera lectura de identificación porque el mapa UDS preservado lo denomina `ECUSerialNumber`, el cliente Klartext lo incluye en su secuencia fija y una sesión real independiente reportó `F18C` por ECU.
- Esa sesión fue de un BMW F25 con otra head unit, no de nuestra HU_ENTRYNAV. Por tanto, solamente justifica escoger el candidato; no confirma soporte ni identidad en nuestra unidad.

### HIPÓTESIS

- Si `0x63` soporta `F18C`, su valor podría aportar un identificador único correlacionable con etiqueta, dump u otra evidencia posterior.

### NO SABEMOS

- Si nuestra ECU `0x63` soporta `F18C`.
- Si el valor sería ASCII, binario o útil para asignar una variante exacta.
- Si `0x63` es HU_ENTRYNAV en nuestro vehículo.

## Por qué no F187/F188/F191 ahora

Los mapas genéricos asignan a esos DIDs significados de repuesto, software y hardware, pero no tenemos evidencia específica de cuál soporta nuestra generación. Probarlos secuencialmente sería un barrido. La evidencia del otro BMW hace que `F18C` sea el candidato individual menos arbitrario, sin convertirlo en hecho para EntryNav.

## Solicitud fija propuesta

```text
00 00 00 05 00 01 F4 63 22 F1 8C
```

Respuesta positiva esperada:

```text
62 F1 8C [serial-number bytes]
```

Respuesta negativa posible:

```text
7F 22 [NRC]
```

## Criterios antes de ejecutar

### Evidencia que la justifica

- **CONFIRMADO EN NUESTRA HU:** `0x63` está activa y responde mediante HSFZ.
- **INFERENCIA FUERTE:** `F18C` fue útil por ECU en otra sesión BMW, pero no de la misma plataforma.

### Qué confirmaría

Una respuesta `63 → F4: 62 F1 8C [bytes]` confirmaría únicamente que `0x63` soporta `F18C` en la sesión observada y entregaría esos bytes como valor. No confirmaría por sí sola que `0x63` sea HU_ENTRYNAV.

### Qué refutaría

Una respuesta `63 → F4: 7F 22 31` refutaría que `F18C` esté disponible en el estado/sesión observados. No demostraría que nunca esté disponible ni identificaría la ECU.

### Resultado inconcluso

Timeout, cierre de enlace, ausencia de ACK o pérdida de alimentación no confirmarían ni refutarían soporte de `F18C`.

## Controles de seguridad

`scripts/hsfz_read_0x63_serial_number.ps1` fixes target `0x63`, service `0x22` and DID `F18C`; accepts no caller-defined diagnostic bytes; restricts the gateway IP to IPv4 link-local; defaults to dry-run; and stops after the first final positive or negative response.

No se envía otro DID automáticamente. Una respuesta final positiva o negativa termina el experimento.

## Validación en nuestra unidad — 2026-09-20

Se ejecutó una sola vez mientras se grababa `captures/ethernet/ECU63_HSFZ_read_serial_number_01.pcapng`.

```text
F4 → 63: 22 F1 8C
63 → F4: 62 F1 8C 30 30 30 31 32 37 33 32 33 31
```

### CONFIRMADO EN NUESTRA HU

- `0x63` soportó `F18C` en la sesión observada.
- El valor contiene 10 bytes ASCII: `0001273231`.
- Hubo una sola solicitud de aplicación; no se ejecutó fallback.

### NO SABEMOS

- Si `0x63` es HU_ENTRYNAV.
- El significado o espacio de asignación del número `0001273231` más allá de ser el valor devuelto por `F18C`.

El análisis por frame está en `captures/ethernet/ECU63_HSFZ_read_serial_number_01_analysis.md`.
