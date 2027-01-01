# Adquisición legítima de Programming Data

Fecha de verificación: 2026-09-20

## Objetivo

Obtener, sin conectar ni programar el vehículo, datos BMW que puedan contener los BTLD/FLSL/SWFL/IBAD/CAFD identificados por la respuesta `ReadCurrentSVK F101` de nuestra ECU `0x63`.

Esta fase es de adquisición y análisis offline. No autoriza iniciar una medida ISTA, calcular TAL de escritura ni programar la HU.

## Fuente oficial confirmada

BMW documenta que, antes de iniciar ISTA, el usuario debe descargar e instalar por separado:

1. ISTA Client;
2. ISTA Programming data.

La documentación oficial también dirige a usuarios fuera de Estados Unidos/Canadá a:

- `https://aos.bmwgroup.com/`

Fuentes primarias consultadas:

- BMW, *ISTA Installation and Application Start*: `https://bmwtechinfo.bmwgroup.com/assets/site_information.pdf`
- BMW Aftersales Online System: `https://aos.bmwgroup.com/`

El portal requiere cuenta/suscripción para acceder a las descargas. Crear una cuenta, aceptar términos o efectuar un pago requiere acción expresa del usuario; no se intentará automatizar ni solicitar contraseñas.

## Alcance de la evidencia

- **CONFIRMADO POR FUENTE EXTERNA:** BMW distribuye un paquete separado llamado `ISTA Programming data` mediante su ecosistema AOS/TIS.
- **NO SABEMOS:** si el Programming Data actualmente ofrecido conserva todas las versiones históricas exactas instaladas en nuestra HU de 2016.
- **Criterio de confirmación:** después de obtener el paquete legítimo, buscar exactamente cada SGBMID y versión de la tabla inferior, además de metadatos de base variant `HU_ENTRYNAV`.
- **Criterio de refutación:** si el paquete contiene sólo versiones objetivo más recientes y ninguno de los SGBMID/versiones actuales, no sirve como copia exacta de nuestro software instalado, aunque todavía puede aportar bootloader, layout y metadatos de la familia.

## Identificadores de búsqueda obligatorios

| Clase | SGBMID | Versión instalada |
|---|---|---|
| HWEL | `000019F8` | `4.2.1` |
| FLSL | `0000246E` | `130.8.3` |
| BTLD | `00001ABA` | `130.8.1` |
| SWFL | `0000245C` | `130.8.1` |
| SWFL | `0000245D` | `130.8.1` |
| SWFL | `0000245E` | `130.8.1` |
| SWFL | `0000245B` | `130.8.1` |
| SWFL | `0000245F` | `130.8.1` |
| SWFL | `00002460` | `130.8.1` |
| SWFL | `00002461` | `130.8.1` |
| SWFL | `00002462` | `130.8.1` |
| SWFL | `00002250` | `130.8.1` |
| SWFL | `00002251` | `130.8.1` |
| SWFL | `0000246D` | `130.8.3` |
| SWFL | `00002465` | `130.8.3` |
| SWFL | `00002466` | `130.8.3` |
| SWFL | `0000225D` | `130.8.3` |
| SWFL | `0000225F` | `130.8.3` |
| SWFL | `000022C4` | `130.8.1` |
| SWFL | `00002467` | `130.8.3` |
| SWFL | `00002469` | `130.8.3` |
| IBAD | `0000246A` | `130.8.3` |
| CAFD | `00000DED` | `3.15.28` |

No se buscarán sólo nombres intuitivos: la aceptación exige correlación por clase, SGBMID, versión y variante.

## Preparación local comprobada

- **CONFIRMADO EN ESTA LAPTOP:** la unidad `C:` tiene aproximadamente `555.1 GiB` libres.
- **CONFIRMADO POR FUENTE EXTERNA:** la guía BMW publicada solicita al menos `250 GB` libres en `C:`; el almacenamiento cumple.
- **CONFIRMADO EN ESTA LAPTOP:** Windows reporta `Windows 10 Home`.
- **CONFIRMADO POR FUENTE EXTERNA:** la guía BMW vigente enumera Windows 10/11 `Professional/Enterprise` de 64 bits.
- **HIPÓTESIS:** la edición Home podría impedir o dejar fuera de soporte la instalación del cliente. No se asumirá compatibilidad hasta que el portal/instalador la valide.

## Próximo paso con intervención del usuario

1. El usuario abre `https://aos.bmwgroup.com/` y revisa registro, elegibilidad regional, términos y coste.
2. El usuario no comparte contraseña, códigos ni datos de pago con Codex.
3. Si decide legítimamente obtener `ISTA Programming data`, descarga el paquete sin conectar el vehículo.
4. Una vez disponible localmente, Codex calcula hashes, inventaría el paquete y busca los 23 identificadores anteriores antes de ejecutar o instalar componentes innecesarios.

Hasta ese punto, el carro puede permanecer apagado y el ENET desconectado.
