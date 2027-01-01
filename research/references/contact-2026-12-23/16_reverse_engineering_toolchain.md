# Toolchain local de reverse engineering

Fecha de instalación y verificación: 2026-10-12

## Alcance

Esta estación queda preparada para análisis **offline** de firmware, binarios ARM/Linux y capturas de red de HU_ENTRYNAV. Esta instalación no concede acceso live a la HU, no obtiene un dump y no autoriza ejecutar binarios desconocidos ni escribir en el vehículo.

BMW ISTA, E-Sys y sus paquetes de datos quedan deliberadamente pendientes hasta que el usuario proporcione medios legítimos. No se descargó software BMW desde fuentes no oficiales.

## Distribución de archivos

- Windows: `J:\Programas\Reverse-ING`
  - `installers`: paquetes originales conservados.
  - `tools`: aplicaciones portátiles extraídas.
  - `manifests`: copia del manifiesto de hashes.
  - `logs`: reservado para logs de Windows.
- WSL Ubuntu: `/home/tony/reverse-ING`
  - `tools`: Ghidra, REA, Binwalk y Unblob.
  - `runtimes`: Node fijado para REA.
  - `bin`: launchers estables.
  - `workspaces`: proyectos y muestras de trabajo.
  - `logs`: logs de análisis.
  - `downloads` y `manifests`: descargas auxiliares y manifiestos.

El árbol WSL ocupa aproximadamente `1.5 GiB`; el árbol de Windows en `J:` ocupa aproximadamente `1.70 GiB`.

## Herramientas principales verificadas

| Herramienta | Versión | Ubicación | Estado |
|---|---:|---|---|
| Ghidra | 12.1.4 | Windows: `J:\Programas\Reverse-ING\tools\ghidra_12.1.4_PUBLIC`; WSL: `/home/tony/reverse-ING/tools/ghidra_12.1.4_PUBLIC` | Verificada; análisis headless real completado |
| ImHex portable | 1.38.1 | `J:\Programas\Reverse-ING\tools\imhex-1.38.1` | SHA-256 verificado |
| REA | 6.4.0 | `/home/tony/reverse-ING/tools/rea-6.4.0` | REA–Ghidra y MCP verificados |
| Binwalk | 3.1.0 | `/home/tony/reverse-ING/tools/binwalk-3.1.0-src` | Compilado desde tag `v3.1.0` |
| Unblob | 26.6.4 | `/home/tony/reverse-ING/tools/unblob-26.6.4` | Todas las dependencias externas detectadas |
| Node.js | 24.21.0 | `/home/tony/reverse-ING/runtimes/node-v24.21.0-linux-x64` | Compatible con REA 6.4.0 |
| OpenJDK (WSL) | 21.0.12.1 | `/usr/lib/jvm/java-21-openjdk-amd64` | Compatible con Ghidra 12.1.4 |
| Rust | 1.99.0 | `/home/tony/.cargo` | Toolchain de compilación de Binwalk |

También quedaron instalados en WSL: `tshark`, `tcpdump`, `binutils-multiarch`, `gdb-multiarch`, `strace`, `ltrace`, `patchelf`, `sqlite3`, `ripgrep`, `yara`, `libarchive-tools`, `cabextract`, `squashfs-tools`, `u-boot-tools`, `mtd-utils`, `device-tree-compiler`, `qemu-user-static`, `hashdeep` y `exiftool`.

Herramientas Windows ya existentes y verificadas:

- Wireshark/TShark 4.6.8;
- Nmap 7.991;
- Temurin Java 21.0.7;
- Git y Python.

## Integración con Codex

REA instaló su skill versión `37` en `%USERPROFILE%\.agents\skills\reverse-engineer-anything` y quedó registrado como MCP mediante:

```text
wsl.exe -d Ubuntu -- /home/tony/reverse-ING/bin/rea --mcp
```

La prueba `rea mcp doctor --json` confirmó:

- servidor REA 6.4.0;
- protocolo MCP `2025-11-25`;
- 170 de 170 herramientas;
- 6 de 6 prompts;
- identidad y digest de catálogo coincidentes;
- flujo de solicitud funcional.

Codex debe reiniciarse para cargar un MCP agregado durante una sesión activa. Se guardó una copia de la configuración habilitada en `%USERPROFILE%\.codex\config.toml.rea-enabled.backup`.

REA informa Hopper e IDA como ausentes. Para este proyecto no son dependencias obligatorias: Ghidra es el proveedor configurado y saludable. No se instalará software comercial sin licencia.

## Prueba piloto sobre material del proyecto

Se analizó una copia de `ConnStarter` sin modificar el original.

- SHA-256: `54116f6b7ed80323b5f2441838109edfa149aebccfe250ae0ff9e74742f8c039`
- Formato observado: ELF de 32 bits, little-endian, ARM, EABI5.
- Intérprete declarado: `/lib/ld-linux.so.3`.
- Ghidra importó con su loader ELF y finalizó el análisis en aproximadamente 52 segundos.
- Proyecto: `/home/tony/reverse-ING/workspaces/ghidra/ConnStarterPilot`.
- Log: `/home/tony/reverse-ING/logs/ghidra-ConnStarter.log`.

**CONFIRMADO EN EL PAQUETE OEM APLICABLE:** los datos anteriores pertenecen al binario recuperado del paquete UPD07032 aplicable, no a un dump de nuestra HU.

**LIMITACIÓN CONFIRMADA:** Ghidra reportó relocaciones `R_ARM_COPY` no resueltas y 503 símbolos externos sin resolver porque todavía no se importaron todas las bibliotecas compartidas. El análisis piloto valida la instalación, pero no debe tratarse como reconstrucción completa del programa.

## Launchers

En `J:\Programas\Reverse-ING`:

- `Launch-Ghidra.cmd`
- `Launch-ImHex.cmd`
- `Open-Reverse-ING-WSL.cmd`

Dentro de WSL, los siguientes comandos están enlazados en `~/.local/bin`:

```bash
rea --version
binwalk --version
unblob --version
ghidra
analyzeHeadless
```

## Seguridad operativa

- `qemu-user-static` está instalado únicamente como preparación. No ejecutar binarios de firmware directamente en el host; primero se debe diseñar un entorno aislado y sin red.
- REA y Ghidra trabajan sobre copias en `workspaces`; preservar hashes del material original.
- No importar credenciales, certificados privados ni dumps con datos personales en servicios externos.
- Ninguna herramienta instalada cambia la política read-only del proyecto respecto del vehículo.

## Siguiente uso previsto

1. Reiniciar Codex para cargar REA MCP.
2. Construir un proyecto Ghidra con `ConnStarter`, `Connectivity` y las bibliotecas OEM recuperadas para reducir símbolos externos no resueltos.
3. Usar Binwalk/Unblob sobre cualquier contenedor de firmware nuevo, siempre conservando original, hash y provenance.
4. Cuando lleguen ISTA/E-Sys/Programming Data, inventariar y hashear primero; no iniciar medidas de programación ni conectar al vehículo para esta fase.

