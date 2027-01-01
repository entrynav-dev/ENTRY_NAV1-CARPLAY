# Análisis profundo de PCAPs existentes

## Alcance

Se revisaron todas las capturas `.pcap` y `.pcapng` conservadas por el proyecto antes de proponer tráfico nuevo. El objetivo fue buscar comportamiento espontáneo, servicios anunciados y señales de mantenimiento, logging, actualización, aprovisionamiento o transferencia de archivos.

## Resultado observado

### Lear / gateway

- DHCP Discover con hostname `DIAGADR10BMWVIN...`; solicita router como opción DHCP.
- ARP probe/announcement para la dirección estable observada `203.0.113.104`.
- Tres broadcasts UDP `6811 → 7811` con el payload de identidad/discovery HSFZ ya correlacionado.
- Respuestas esperadas a ARP, ICMP, reconocimiento TCP y solicitudes HSFZ originadas por la laptop.

### Magneti Marelli

- DHCP Discover sin hostname, vendor class ni parameter request list observables.
- ARP probes/announcements antes de autoseleccionar direcciones link-local variables. Entre las capturas aparecen, por ejemplo, `203.0.113.5`, `203.0.113.140`, `203.0.113.129`, `203.0.113.102` y `203.0.113.131`.
- Respuestas esperadas a tráfico de reconocimiento originado por la laptop.

### Ausencias relevantes dentro de la visibilidad de las capturas

- No se observó ningún SYN TCP originado espontáneamente por Lear o Magneti Marelli.
- Al excluir ARP, DHCP, discovery Lear, ICMP y TCP de reconocimiento/respuesta, no quedaron otros protocolos originados por el vehículo.
- No se observaron tramas Ethernet unicast directas Lear ↔ Magneti Marelli.
- No apareció evidencia de logging, update, maintenance, debug, provisioning ni file transfer espontáneo.
- No existe una transición de sueño/despertar suficientemente completa para caracterizarla.

## Clasificación

- **CONFIRMADO EN NUESTRA HU/VEHÍCULO:** el tráfico enumerado está presente o ausente en el conjunto concreto de PCAPs analizado.
- **NO SABEMOS:** si existen canales internos no visibles desde el puerto ENET, servicios activados solo bajo otra condición, o comunicación Lear↔HU fuera del segmento observado.

Una ausencia en PCAP no prueba inexistencia funcional. Solo descarta que el comportamiento aparezca espontáneamente bajo las condiciones y visibilidad de estas capturas.

## Decisión

Las capturas actuales ya respondieron la pregunta de si había un canal espontáneo evidente hacia shell, mantenimiento o transferencia de archivos: no se observó. Repetir otra baseline equivalente tiene bajo valor. La siguiente captura debe acompañar una hipótesis dirigida —por ejemplo, una única lectura `ReadCurrentSVK`— o una transición de energía diseñada específicamente para estudiar boot/sleep.
