# Acceso inicial: cadena F028, versión e interfaces

Fecha: 2026-10-29. Investigación offline sobre capturas y archivos ya adquiridos. No hubo conexión al vehículo, escaneo nuevo, ejecución de firmware, cambio de sesión, autenticación, activación debug, instalación o flasheo.

**Seguimiento posterior:** [28a](28a_uds_session_security_fields_proof.md) cierra las incógnitas de esta nota sobre la asociación SID10/SID27 y demuestra los escritores/representaciones de los campos. Esta nota conserva el estado de la pasada27; no debe leerse su inferencia de sesión/seguridad como la conclusión más reciente.

La cadena lógica condicional hasta el gestor se consolidó después en [28](28_f028_chain_and_state_proof.md), con tramosMCU/IMC/Linux y condiciones. Los huecos de unión descritos más abajo son el estado histórico de la pasada27. Continúan pendientes compatibilidad130.008 y observación runtime.

## Conclusión concreta

**Todavía no tenemos una ruta de acceso Linux demostrada y aplicable a nuestra130.008.*.** Sí hay una cadena de referencia mucho más concreta y una barrera anterior a Linux que cambia la interpretación de F028. No se necesita conectar el carro para completar las comparaciones de archivos y los eslabones estáticos que siguen abiertos.

- **CONFIRMADO EN NUESTRA HU:** ENET/HSFZ llega a0x63; F101 identifica23registros y versiones precisas. TCP22 fue rechazado por el endpoint candidato en la sesión capturada. No se obtuvo login ni ejecución propia.
- **CONFIRMADO POR FUENTE EXTERNA — exclusivamente130.026.001:** el dispatcher Linux trata F028 como RID de RoutineControl0x31 y puede invocar el gestor que controla SSH. Antes hay un callback en Gateway interno de la HU que condiciona la activación a dos campos y produce un rechazo si no coinciden.
- **INFERENCIA FUERTE:** los campos exigidos0x60/0x15 son sesión actual y nivel de seguridad desbloqueado. Se siguieron sus lectores y un escritor posterior a verificación de key, pero falta el registro exterior inequívoco de los handlers y la política completa.
- **NO SABEMOS:** presencia y condiciones del mecanismo en130.008, valores runtime, credencial válida de login, puente completo evento/VMOST y asociación entre interfaz Linux y MAC/IP observadas porENET.

## Las cinco preguntas de esta pasada

| Pregunta | Resultado y cobertura | Evidencia |
|---|---|---|
|Quién invoca F028 y qué lo controla|Despacho Linux resuelto; tabla/callback y control upstream reconstruidos selectivamente. Falta registro exterior, consumidor de evento y política completa.|[27a](27a_f028_linux_dispatch_and_permissions.md), [27d](27d_entrynav_mcu_f028_dispatch_gate.md)|
|Diferencias130.026 frente a130.008|No se pueden declarar diferencias de esos archivos sin sus contrapartes exactas. Se separó rigurosamente código de referencia de UPD aplicables y metadatos.|[27b](27b_f101_exact_version_correlation.md)|
|SGBMID de nuestroF101|23registros revalidados del PCAP, coincidentes en orden y con23filas KIS exactas. Sólo CAFD tiene payload de identidad/versión coincidente; no valores FDL live.|[27b](27b_f101_exact_version_correlation.md)|
|Interfaz de mantenimiento frente aENET|ifgw/internal PHY y ifdeb/dongles son distintos. Caller real de startGW y listeners condicionales resueltos. Exposición de login porENET no demostrada.|[27c](27c_entrynav_network_exposure.md)|
|HmiMain3D después del acceso|Binario/unidad preservados; no se profundizó enHMI en esta pasada.|docs/26c; siguiente objetivo posterior al acceso|

## Cadena que sí se reconstruyó

**CONFIRMADO POR FUENTE EXTERNA — tramos observados en código130.026.001:**

```text
Maincontroller: handler de rutina
  → Gateway interno HU: wrapper y tabla RID
  → F028 / callback0xDDBC0
  → comprueba subfunción, longitud y estado para activación
  → marca petición/evento mediante0x4C480

  [falta unir consumidor del evento y productor VMOST extremo a extremo]

Linux vmostcdcfb: método VMOST diagnóstico
  → receptor CCFB / Diag_HandleSidReq
  → SID0x31 / DIAG_ServiceRtnCtrlExec
  → tabla F028: Start y Results; Stop sin callback
  → debug_mode_manager
  → servicios SSH, reglas, módulos y estado persistente
```

La ruta **laptopENET → gateway externoLear → HSFZ/UDS0x63** está confirmada en captura. El dibujo no pretende demostrar que todos los tramos anteriores estén conectados en nuestra versión o que una solicitud externa pase todos sus controles.

**Corrección importante:** el consumidor Gateway usa registros `{puntero32,RID16,reservado16}`. F028 apunta a0xDDBC0;0xDD990 esA048. La asociación preliminar por proximidad de bytes queda refutada y no se usa para decidir una prueba.

**CONFIRMADO POR FUENTE EXTERNA:** el callback F028 correcto compara dos campos con0x60/0x15 cuando la activación vale1; el estado interno de rechazoF5 se traduce a0x7E. En Results esas comparaciones no están en ese callback, pero Linux crea un archivo temporal y ejecuta `status`. No se probó ninguna rama. No se convierte el hallazgo en una autorización de cambio de sesión o SecurityAccess.

## Qué falta exactamente para comprobar aplicabilidad

| Evidencia faltante | Por qué resuelve un bloqueo concreto |
|---|---|
|**SWFL00002465 /130.008.003**, o archivos propios inequívocamente derivados|Comparar earlystarter, vmostcdcfb/tablaF028, manager, sshd, configuración/PAM y unidades. Hoy son130.026.001.|
|**SWFL00002466 /130.008.003** base|Comparar reglas y scripts de red/firewall. Un UPD aplicable no entrega automáticamente esos archivos de la base.|
|**SWFL0000245C y0000245E /130.008.001**|Comprobar tabla/callback y las condiciones previas en Gateway/Maincontroller.245D de la misma versión puede ayudar a cerrar transporte/eventos.|
|Registro exterior y consumidor de evento|Definir de forma inequívoca sesión/seguridad/cliente/transporte antes de VMOST y unir los dos tramos de la cadena. Parte de esto aún se puede investigar en la referencia local.|
|Lectura propia o evidencia exacta de estado/login/interfaz|Relacionar MAC/IP con eth0/ifgw, confirmar listeners/rutas y política de autenticación. Habilitar sshd no aporta una credencial.|
|Para mantenimiento: **FLSL0000246E /130.008.003** y selección de modo|Comparar recovery real y efectos de entrada antes de usarUSB/maintenance. El instalador130.026 escribe recovery; no es un lector.|

**NO SABEMOS:** si las versiones antiguas son iguales, más permisivas o más restrictivas. Metadatos KIS existentes no son los binarios faltantes. El contraste UPD/130.026 encontró archivos idénticos y distintos, pero ninguno resuelve la igualdad del earlystarter/manager/sshd/firewall de130.008.

## Decisión ENET, USB o UART/bench

1. **ENET:** primera opción para seguir investigando acceso normal por la cadena F028 específica de EntryNav. Hay transporte propio demostrado y código de referencia concreto; faltan compatibilidad y condiciones. Repetir los1000puertos o asumir que UDS es una shell no resuelve esos puntos.
2. **USB/maintenance:** referencia útil para reconstruir red/diagnóstico. No se justifica insertar un activador o arrancar el instalador: éste modifica recovery, Telnet requiere login y su exposición porENET no está demostrada. ifdeb no se identifica con OBD.
3. **UART/bench:** alternativa de adquisición pasiva de boot log/identificación si no aparece firmware exacto o una ruta documentada. Pinout, niveles y punto de conexión de nuestra placa siguen sin confirmar. No se propone transmitir aRX ni desmontar/conectar hardware sin resolverlos.

No se prescribe una prueba activa en este informe. Una futura lectura F028Results sería una **hipótesis de prueba**, con efecto temporal conocido sólo en la referencia; no prueba que la activación esté autorizada o que las dos versiones sean iguales. Antes de proponerla hay que cerrar alcance, bytes, criterios y efectos conforme a docs/00. Un negativo se registraría porNRC/estado, sin encadenar cambios de sesión o desbloqueos.

## Conservación y validación

Capturas y firmware originales conservados. Se verificaron hash/mappings de los dos análisis de tablas, releyeron los23registros F101 y se preservaron los pseudocódigos/instrucciones de la referencia. La recuperación Gateway/FADO/Main añadió sólo segmentos pequeños y una imagen de1.25MiB; no requirió extraer los300GiB del paquete.

La sesión REA Linux se cerró guardando snapshot. Los análisis MCU usan script Ghidra propio con `vle=1`; se conservó y descartó explícitamente el intento inicial de decodificación inválida. No hubo validación runtime, comprobación criptográfica de firma BMW o auditoría completa del firmware.

`HmiMain3D` y `HMI.service` continúan preservados como referencia, con análisis de multimedia/AppL previo intacto. El siguiente hito de producto sigue siendo acceso al sistema o `Hello EntryNav`; la integración HMI se retoma después.
