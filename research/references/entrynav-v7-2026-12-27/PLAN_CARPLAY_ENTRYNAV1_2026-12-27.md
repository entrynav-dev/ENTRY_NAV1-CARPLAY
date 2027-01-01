# Plan CarPlay — BMW/MINI EntryNav1 (Magneti Marelli EN1, modelo MED)

**Fecha:** 2026-12-27 · **Unidad:** HU EntryNav1, EVFS/AppFS 130.008.003, HW 004.002.001, SW impreso F020-15-07-501 (2015-09-09, USA), BMW 9 399 433 índice 01.  
**Informe detallado:** `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md`, Anexo A.  
**Alcance:** decisión y ejecución práctica. No modifica firmware ni requiere root.

## Veredicto

**No es posible habilitar CarPlay OEM por software en esta HU.** El firmware exacto no contiene pila CarPlay/AirPlay ni unidad, binario o coding/FSC que la active. `HBCarPia` —que suena a CarPlay y está habilitado por defecto— es en realidad **PIA sobre MOST** (perfiles, agenda, navegación/radio). Tocar `HBCarPia`, el coding o el modo debug no añade CarPlay y puede romper funciones.

La vía práctica es **añadir una interfaz aftermarket específica para EntryNav1** que conserve la pantalla y los mandos originales. Alternativas: retrofit de HU (NBT EVO; EntryNav2 a validar) o un proyecto de I+D con root para portar CarPlay nativo a EN1, que hoy no tiene instalador funcional.

| Vía | Qué implica | Root/eMMC | Valoración |
|---|---|---|---|
| **Aftermarket MMI/LVDS para EntryNav1** | Caja + arnés; conserva pantalla, iDrive, audio/micrófono (según kit) | No | **Recomendada** para tener CarPlay ya |
| Retrofit NBT EVO (o EntryNav2 a validar) | Sustituir HU/pantalla/arnés, coding/FSC/protección de componentes | No para CarPlay; sí software de coding | Viable si se busca iDrive 5/6 OEM; coste alto |
| Port nativo EN1 (I+D) | Usar root + chip Apple + USB + vídeo/audio/input | Root necesario | Solo investigación; sin instalador hoy |
| CarPlay “por software” en la HU actual | Buscar 6CP/FSC/binario oculto | — | **No existe**; no insistir |

## 1. Plan recomendado: interfaz aftermarket (2–4 semanas)

### Paso 1 — Confirmar la unidad y el hardware (sin desmontar)

- Confirmar en el coche: menú iDrive de la generación EntryNav1 (lista, no mosaicos), pantalla de 6,5", existencia de cámara/PDC, micrófono/Siri, altavoces (Harman Kardon u otros), conectividad Bluetooth/USB.
- Tener a mano: VIN, referencia BMW **9 399 433**, PN Marelli **503551171949**, HW **004.002.001**, SW **F020-15-07-501**, foto de la etiqueta y del menú. No publicar el VIN completo.
- Confirmar que el coche no tiene CarPlay de fábrica (EntryNav1 no lo ofrecía; los proyectos públicos de CarPlay nativo son para EntryNav2).

### Paso 2 — Pedir confirmación escrita a 2–3 proveedores

Candidatos identificados en la investigación (verificar catálogo y envío a Guatemala):

- **Integrated Automotive (UK) — IMI-1000 / kit 800-302**, que declara compatibilidad con NBT/ENTRY/CHAMP2/**ENTRYNAV**/CIC-Hybrid; precio de referencia en su web: **£465** antes de instalación.
- **AZTON / Andream** u otras cajas MMI/LVDS para “NBT/EntryNav”; AZTON anuncia **$290** y pide confirmar menú principal; existen referencias de foros F30 de cajas tipo Andream.
- Descartar para EN1, salvo confirmación expresa: **Mr12Volt** (su catálogo BMW es CIC/CCC/EVO) y **Carlinkit** (su CPC200-CCPA exige HU Android + AutoKit; sus dongles no equivalen a una solución EN1).

Preguntas obligatorias al vendedor (pedir respuestas por escrito):

1. ¿Compatibilidad confirmada para **HU_ENTRYNAV 2015**, pantalla **6,5"** y esta referencia/PN? ¿Qué número de kit exacto?
2. ¿Conserva la pantalla original? ¿Cómo se conecta (LVDS/HSD, 4+2 pines)? ¿Exige pantalla táctil o funciona con controller iDrive?
3. ¿Funcionan audio (por AUX, Bluetooth o DSP), llamadas, micrófono/Siri, botones del volante, cámara/PDC y retorno al menú OEM?
4. ¿CarPlay cableado e inalámbrico? ¿Android Auto también?
5. ¿La instalación es plug-and-play sin cortar cables? ¿Incluye manual, arnés y soporte?
6. Precio final con envío/impuestos a Guatemala, garantía, devolución y actualizaciones.
7. ¿Hay instaladores recomendados o video/manual paso a paso? ¿Qué riesgos de batería/DTC/garantía?
8. ¿Se puede revertir completamente y conservar el equipo original?

### Paso 3 — Decisión con criterios de abandono

Elegir solo si: confirma la referencia exacta, no exige cortar/soldar, conserva pantalla y iDrive, el audio/micrófono están cubiertos, la cámara/PDC tiene prioridad, hay garantía y devolución, y el coste total (kit + envío + instalación) está dentro de presupuesto.  
**Abortar** si: no confirma 6,5"/EntryNav1 por escrito, obliga a sustituir la pantalla, “suena pero no hay micrófono”, no garantiza cámara/PDC, o el proveedor no acepta devolución.

### Paso 4 — Instalación y pruebas (en parado)

- Instalador profesional con documentación fotográfica del antes/después; conservar embalaje, arnés y piezas originales. Preferir instalación sin cortes; documentar cualquier conexión.
- Probar en parado y con el vehículo detenido: arranque, CarPlay cableado e inalámbrico, emparejamiento, audio y volumen, llamadas y micrófono, Siri, botones del volante y controller, cámara y PDC, retorno al menú OEM, varios ciclos de encendido/apagado, consumo en reposo y DTC.
- **Rollback:** retirar la caja y restaurar las conexiones originales; conservar la codificación original si se tocó algo.

## 2. Alternativa: retrofit de HU (si se busca iDrive 5/6 OEM)

- **NBT EVO ID5/ID6** es la ruta OEM conocida para CarPlay: requiere HU NBT EVO (preferible 4 GB), pantalla APIX2 (8,8" táctil en la mayoría de casos), adaptador Quadlock/OABR, a veces chip GPS, coding/VIN, FSC/activación de CarPlay y retirada de protección de componentes. Foros manejan ~1.000–1.500 (moneda no precisada) más mano de obra; confirmar con un instalador.
- **EntryNav2 (EntryEvo)**: existe CarPlay nativo open source para `HU_ENTRYNAV2` (`oguzkarcan/EntryNav2-CarPlay`), pero requiere **SSH root ya abierto** y un cable ENET; no está documentado como retrofit para esta EntryNav1 de 2015 y no se asume compatibilidad de arnés/pantalla.
- Esta vía no “instala CarPlay en la HU actual”: sustituye la HU. Es más cara y con más riesgo de garantía/protección de componentes. Solo si se valora iDrive 5/6 y se presupuesta con un taller especializado.

## 3. I+D: CarPlay nativo en EntryNav1 con root (no recomendado para el coche diario)

- Los proyectos públicos `SimonRenggli1/entrynav1-carplay`, `mahmoodali-01/entrynav1-carplay` y `brobaini/entrynav1-carplay-lab` son **investigación offline sin instalador**; el primero declara que nada funciona aún en una HU EntryNav1 y que su gate G1 es conseguir ejecución de código. Nuestro exploit HFS+ precisamente abre esa puerta, pero **no completa** la viabilidad.
- Trabajo pendiente: identificar chip Apple/MFi y su bus, USB host/usbfs, obtener vídeo H.264 compatible con el decoder Tegra2, ceder pantalla (X11/LayerManager), audio/micrófono, input iDrive y recuperación ante fallos. Son meses de banco y riesgo alto.
- **Kill criteria:** el chip Apple no responde o no es apto; el vídeo no se decodifica/cede; el iPhone no entra o no permanece en modo CarPlay; audio/micrófono no se pueden arbitrar; fallos de cámara/PDC o reinicios; o hay que eludir autenticación MFi/extraer secretos. En ese caso, detener.
- No tocar `HBCarPia` ni habilitar debug como “solución CarPlay”. El root sirve para diagnóstico y para esta I+D, no para crear una pila CarPlay inexistente.

## 4. Qué no hacer

- No pagar “activaciones CarPlay” o FSC 6CP para EntryNav1: no hay soporte en el firmware.
- No modificar `HBCarPia`, el coding ni el modo debug creyendo que habilita CarPlay.
- No extraer claves/certificados Apple ni emular otro chip/identidad: queda fuera del alcance y no es una vía legítima.
- No conectar la USB de la investigación a la HU sin coordinación: la HU puede estar en bucle y la USB de prueba contiene el exploit HFS+. Retirada y estado de la HU pendientes de confirmar.

## 5. Próximas acciones concretas

1. Confirmar que la USB está fuera de la HU y que la HU está estable (y cerrar el estado de root según el informe maestro §6–§7).
2. Reunir fotos/etiqueta/menú y datos de la unidad; pedir presupuesto y confirmación escrita a 2–3 proveedores.
3. Decidir entre aftermarket (recomendado) o retrofit NBT EVO; si es aftermarket, agendar instalación profesional y pruebas.
4. Si se opta por I+D, primero root efímero, diagnóstico read-only y banco; no en el coche diario.

**Referencias principales:** `INFORME_MAESTRO_ENTRYNAV_ROOT_SSH_CARPLAY_2026-12-27.md` (Anexo A); `analysis_carplay_draft.md`; `CLAUDE/09_entrynav2_comparativa.md`; `docs/17_ssh_and_apple_plugin_assessment.md`; `CLAUDE/keenlab/swfl_225d_130_008_003/inventory.json`; `oguzkarcan/EntryNav2-CarPlay`; `SimonRenggli1/entrynav1-carplay`; `mahmoodali-01/entrynav1-carplay`; Integrated Automotive IMI-1000. Precios y compatibilidades comerciales son declaraciones de los vendedores y deben confirmarse antes de comprar.
