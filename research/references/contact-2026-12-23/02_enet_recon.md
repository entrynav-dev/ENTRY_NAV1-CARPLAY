# 02 — Reconocimiento ENET en vehículo

Esta fase mantiene la HU instalada y usa el cable ENET. El objetivo es observar y enumerar; no se codifica ni se programa.

## Riesgos y límites

- **READ-ONLY / PASIVO:** captura de paquetes, consulta del estado de adaptadores, tabla ARP y rutas.
- **READ-ONLY / ACTIVO LIGERO:** ICMP, conexión TCP y detección ligera de versión. Genera tráfico hacia la HU, aunque no pretende cambiar configuración.
- No ejecutar NSE, UDP scan amplio, brute force, fuzzing, DoIP routines, UDS write/control routines ni exploits.
- No asumir que una dirección observada pertenece a la HU: correlacionarla con MAC, tiempo de wake-up y tráfico.

## Preparación

1. Desactivar temporalmente otros adaptadores que puedan confundir el análisis solo si el operador lo decide manualmente; documentar el cambio en el PC.
2. Abrir Wireshark/dumpcap antes de despertar el vehículo.
3. Seleccionar la interfaz Ethernet física del ENET por nombre e índice.
4. Iniciar una captura sin filtro de captura. Aplicar filtros de visualización después.
5. Anotar hora local, zona horaria, estado del vehículo y cada evento físico.

El script `scripts/capture/Collect-EnetBaseline.ps1` toma un inventario read-only de Windows y, opcionalmente, lanza `dumpcap` para escribir un PCAPNG en el PC.

## Secuencia de captura recomendada

1. Captura iniciada, cable conectado, vehículo dormido si es posible.
2. Esperar 30–60 s de baseline.
3. Desbloquear/abrir vehículo y anotar la hora exacta.
4. Encender terminal 15/accesorios sin arrancar, si el procedimiento del vehículo lo permite.
5. Esperar la inicialización completa del iDrive.
6. Realizar una interacción simple y trazable: abrir un menú, esperar, volver.
7. Mantener 2–5 minutos de observación.
8. Detener captura desde el PC.
9. Calcular SHA-256 y conservar el PCAPNG original sin editar.

## Filtros de visualización iniciales

```text
arp or bootp or dhcp or icmp
```

Después:

```text
eth.addr == <MAC_CANDIDATA>
ip.addr == <IP_CANDIDATA>
tcp or udp
mdns or ssdp or llmnr
```

No usar `someip` como prueba de que la plataforma lo soporta: el dissector puede no reconocer tráfico propietario o encapsulado, y la ausencia de paquetes decodificados tampoco descarta el protocolo.

## Cómo atribuir una IP a la HU

Reunir al menos tres indicios:

- aparece inmediatamente al despertar la HU;
- MAC/OUI o patrón de capa 2 consistente;
- conversaciones con el PC/gateway que cambian con eventos controlados;
- puertos o nombres coherentes;
- desaparición tras sleep completo;
- confirmación posterior desde diagnóstico o consola de la propia HU.

Registrar candidatos, no conclusiones prematuras, en `captures/ethernet/session_log.md`.

## Enumeración activa mínima

Solo después de confirmar la IP candidata y guardar la captura pasiva:

```powershell
# READ-ONLY / ACTIVO LIGERO: envía conexiones y sondas de versión.
nmap -sT -sV --version-light -Pn --max-retries 1 --host-timeout 2m -oA <salida> <IP_HU>
```

Este comando no escribe deliberadamente configuración, pero sí interactúa con servicios. Si un servicio embebido es frágil, incluso una sonda puede afectarlo; observar estabilidad y detener ante resets o comportamiento anómalo.

## Resultado mínimo de la fase

- PCAPNG original + SHA-256.
- Salida de inventario Windows.
- Línea de tiempo de wake-up.
- Tabla de MAC/IP candidatas y justificación.
- Tabla TCP/UDP observada.
- Salida Nmap, si fue autorizada y ejecutada.
- Lista de hechos separados en CONFIRMADO, PROBABLE, HIPÓTESIS y NO VERIFICADO.

