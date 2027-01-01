# Apple-Authentifizierung aus den EntryNav-1-ELFs (UPD07041 / UPD07044)

Stand 2026-12-20. Rein statische Analyse der Original-ELFs aus den offiziellen Updates; nichts ausgeführt, keine Hardware beschrieben. Adressen sind ELF-VMAs (= Dateioffsets im ersten LOAD-Segment). Werkzeuge: `xcrun llvm-objdump` 17 (ARM-Decoder), `nm`, eigene ELF-/Literalpool-Auswertung in Python (stdlib); Capstone/pyelftools nicht vorhanden und nicht installiert. Ergebnis: **I²C-Slave-Adresse 0x10 ist im EntryNav-1-`libBMWiAP` instruktionsscharf belegt** (nicht aus EntryNav 2 übernommen); der Gerätepfad kommt aus der Config (`DRM_DEVICE`), die HID-Nummer aus einem CEConn-Plugin-Parameter.

## 1. Untersuchte Artefakte (SHA-256)

| Objekt | Größe | SHA-256 |
|---|---|---|
| UPD07041 `libBMWiAP.so.0.0.1` | 601.196 B | `a7169bd55c5aaf492419b4841719442eda57c41752f633802747b5e70475913e` |
| UPD07044 `libBMWiAP.so.0.0.1` | 601.196 B | `f01a2b1de28576b9705cf8901e6f8f890dfdc553144798083832745903d62d5d` |
| UPD07041 `libApple_plugin.so.0.0.1` | 206.732 B | `1a0f0000711c404b71f5faf8df860b9579b59fcb41d473ca8d2404ff69f04f6e` |
| UPD07044 `libApple_plugin.so.0.0.1` | 206.748 B | `40bc8a17773fa7bcf12c10dfee0f0bb1704895925a1f0cb2197fd837f38a4ecb` |
| UPD07041 `ceconn` | 1.170.800 B | `fa44d51ca38405e1cd103d4a475608aa46f4d8338672541a3fc9e3a6058d4e37` |
| UPD07044 `ceconn` | 1.174.896 B | `3b5b23f4d39df76c0cf82768900f7e08ef8e1a45e374be9435e820348b8b8256` |

Alle vier Plugins: ELF32 little-endian ARM, EABI5, `.ARM.attributes` Cortex-A9 / VFPv3-D16 mit `Tag_ABI_VFP_args=1` (AAPCS-VFP, „hard-float“); `e_flags=0x05000002`. Der untersuchte Code ist reiner 32-bit-ARM (kein Thumb), nur Integer-Register → ABI-Variante ändert die Registerzuordnung hier nicht. Frühere Hashes aus `references/bmw-official-updates/upd07041-analysis/README.md` stimmen überein.

## 2. Befund: I²C-Pfad und Adresse

### Belegt (Instruktionen + Strings)

- **`CAuthDevice::CAuthDevice(std::string)`**, UPD07041 `libBMWiAP` @ `0x42b20` (C1/C2 identisch, 0x1C8 B bis `0x42c88`):
  - `0x42b74`/`0x42b78`: Log `"CAuthDevice::CAuthDevice - Attempting to open I2C DRM device %s\n"` (String @ `0x7ba58`), `r3 = [r7]` = `std::string`-Datenptr.
  - `0x42b80`: `mov r1, #2` → `O_RDWR`; `0x42b84`: `bl 0x25a04` = `open(path, O_RDWR)`; `0x42b88`: `str r0, [r5,#4]` → `this->fd`.
  - **`0x42b8c`: `movw r1, #0x703` (`I2C_SLAVE`); `0x42b90`: `mov r2, #16` (0x10); `0x42b94`: `bl 0x257f4` = `ioctl(fd, I2C_SLAVE, 0x10)`.** `0x42b98`–`0x42b9c`: bei Ret < 0 Fehlerzweig (`0x42c18`, Log @ `0x7ba9c` „An error occured setting the I2C device %s“), sonst Log @ `0x7bae4` „Opened I2C DRM device“. Der Pfad wird also **aus dem Konstruktorargument gelesen**, die Slave-Adresse **0x10 ist hartcodiert**.
- **`CAuthDevice::i2cRead(unsigned char reg, unsigned char* buf, int len)`** @ `0x42ca4`: kopiert `reg` nach `buf[0]` (`0x42cb0`), baut zwei `struct i2c_msg` auf dem Stack und ruft `ioctl(fd, 0x0707 /*I2C_RDWR*/, &msgs)` (`0x42cf8` `movw r1,#0x707`, `0x42d0c`). `msg[0]`: `addr=0x10`, `flags=0x4000`, `len=1`, `buf=buf`; `msg[1]`: `addr=0x10`, `flags=1` (`I2C_M_RD`), `len=len`, `buf=buf`; `nmsgs=2`. Fehlerfall: `"CAuthDevice::i2cRead - ioctl error: %s\n"` (`0x7bb18`), Rückgabe 6.
- **`CAuthDevice::i2cWrite(unsigned char reg, const unsigned char* data, int len)`** @ `0x42e70`: prüft `len <= 128` (sonst Log @ `0x7bb88` „data_length (%d) > I2C_WRITE_BUFFER_SIZE (%d)“, Rückgabe 6); ein `i2c_msg`: `addr=0x10`, `flags=0`, `len=len+1`, Puffer `[reg, data…]`; `ioctl(fd, 0x0707, …)` (`0x42ef0`). Log @ `0x7bbe4`.
- **Register-API**: `CAuthDevice::OnReadRegister` @ `0x42db4`, `OnWriteRegister` @ `0x43010`, `OnGetDeviceinfo` @ `0x42a08`, `OnReadTargetversion` @ `0x42a28`, `OnReset` @ `0x42a30` (Strings @ `0x7bb40`, `0x7bc10`); Wrapper `CiAPAuthDevice::target_auth_device_*` @ `0x4da70`–`0x4db50`. → I²C-Transaktionen sind einfache Register-Reads/Writes an 0x10, keine HID-Report-IDs.
- **UPD07044**: Bytes `0x42b20–0x42ca4` (Konstruktor), `0x42ca4–0x42e70` (i2cRead), `0x42e70–0x43010` (i2cWrite), `0x3cf9c–0x3d274` (`libBMWiAP::InitDevice`), `0x41a84–0x41d7c` (`StartAuth`) und `0x501e4–0x50414` (`CiAP::InitDevice`) sind **byte-identisch** zu UPD07041. Die Adresse 0x10 gilt damit für beide EntryNav-1-Stände.

### Belegt: Woher der Pfad kommt (Aufrufkette)

1. `ceconn`: `C_Engine::ChoosePlugin` (ab `0x55854`) liest per `C_Configuration::GetDrmDevice(std::string&)` @ `0xdfbc8` (→ `C_ConfFile::GetString("DRM_DEVICE")`, Key @ `0x118f58`) die Config und ruft `plugin->AddParameter(1, wert)` (`0x561c4`–`0x561dc`). Weitere Parameter: 0 = Pfad-Token aus dem Geräte-Eintrag, 2 = AUDIO_IN, 3 = AUDIO_OUT (`0x5614c`–`0x56250`), 4 = LOGO_PATH, 5 = `"0"`/`"1"` aus `GetAppleAuthChipOnOff` @ `0xe0780` (Params 4/5 werden im Apple-Init nicht ausgewertet).
2. `libApple_plugin`: `C_ApplePlugin::Init` @ `0x17708` holt `GetParameter(1)` (Vtable-Slot +0x1c, d. h. `C_GenericPlugin::GetParameter`), prüft per `CheckDevice` (`0xedc0` = `open(path, O_RDONLY)`) und letztes Zeichen `== '0'` (`0x17990`; sonst Log „Check l_drm_path FAIL“ @ `0x29f3c`), und übergibt es an `libBMWiAP::InitDevice(deviceId, hidString, drmPath, fds)` (`0x17b90`).
3. `libBMWiAP::InitDevice(unsigned, std::string, std::string, int*)` @ `0x3cf9c`: `strtol` auf String 1 → `hid_device_id` (`0x3cff4`); String 2 → `CiAP::InitDevice(deviceId, hidId, drmPath)` @ `0x501e4` (`0x3d018`). Dort: Log `"CiAP::InitDevice - device_id = %d, hid_device_id = %d, drm_device = %s\n"` @ `0x7ffb8` (`0x50240`), `table[deviceId+48] = hid_device_id` (`0x5024c`), `table[deviceId+46].assign(drmPath)` (`0x50258`).
4. `libBMWiAP::StartAuth(unsigned, int)` @ `0x41a84`: kopiert `table[deviceId+46]` in ein `std::string` (`0x41aa8`), `operator new(8)` (`0x41ab8`), **`CAuthDevice::CAuthDevice(std::string)`** (`0x41ac4`, PLT `0x26bf8`), speichert Zeiger in `table[deviceId+40]`; danach `CiAP::HandleDeviceAttach(deviceId, arg2)` (`0x41af4`).
5. `libApple_plugin::Init`: `InitDevice` (`0x17b90`), `InitCommandThread` (`0x17bd8`), `TakeDRMLock` (`0x17bfc`), `StartAuth(deviceId=[this+0x18], arg2=[this+0x3e4])` (`0x17c0c`), `sem_timedwait` 10 s (`0x17c60`), bei Erfolg `ReleaseDRMLock`/`InitCommandQueues`/`FinishAuth`.

Config-Wert (07041 = 07044, `ceconn/etc/custom.conf` bzw. `platform.conf`): `# APPLE` → `DRM_DEVICE=/dev/i2c-0`, `AUDIO_OUT=/dev/snd/pcmC0D1p`, `COMMAND_CHANNEL=hidraw`, `APPLE=YES`, `APPLE_PATH=/opt/ceconn/lib/ceconn/plugins/libApple_plugin.so`, `DTC_APPLE_DRM_CODE=0xB7F8DA`. Der Pfad `/dev/i2c-0` steht **nicht** als String in den Plugins; er kommt zur Laufzeit aus der Config. Der String `CAuthDevice::CAuthDevice - Attempting to open I2C DRM device %s` ist nur das Logformat; geöffnet wird der übergebene Pfad.

## 3. HID-/Auth-Ablauf (belegt)

- `libBMWiAP::InitDevice` loggt `"libBMWiAP::InitDevice - Device %d using /dev/hidraw%d\n"` @ `0x3d078` (String @ `0x79dec`) mit `hid_device_id` aus `strtol(parameter0)`; `CDevice::Create` @ `0x44584` formatiert `sprintf(buf, "/dev/hidraw%d", hidIdx)` (`0x44618`, String @ `0x7c298`), öffnet mit `open(path, O_RDWR)` (`0x44658`), liest Report-Deskriptor per `ioctl(fd, 0x80044801 /*HIDIOCGRDESCSIZE*/, …)` (`0x44678`) und `ioctl(fd, 0x90044802 /*HIDIOCGRDESC*/, …)` (`0x446b0`), parst ihn mit `CHIDReports::ParseDescriptor` (`0x446d4`) und startet `appthreadfunc` (`0x4473c`). UPD07044 hat dieselben Ioctl-Werte (`0x44680`/`0x446a8`/`0x446bc`), der übrige Funktionsrumpf unterscheidet sich (Bytes nicht identisch; im Detail nicht diffed).
- Auth-Ablauf: `C_ApplePlugin::Init` wartet auf das Auth-Semaphor; `AuthThreadFunc` @ `0x5d800` (von `CLingoGeneral::JoinAuthThread` @ `0x5dd6c` verwaltet) stößt `GenerateAuthSignatureThreadFunc` an (`0x5d804`), verarbeitet `ACKDEVAUTHENTICATIONSTATUS` und `CDoAuth::SendDevAuthenticationInfo` (`0x5d930`); `CDoAuth::RetDevAuthenticationSignature` @ `0x48cfc`; `CiAP::CiAPGeneral::FinishAuth` @ `0x514f8`. `C_ApplePlugin::PostAuthInit` @ `0xedf4`: Log `m_device_id` (`0xee38`), `libBMWiAP::PostAuthInit` (`0xee4c`), `GetTrackIndex`/`GetFirmwareVersion`, dann `EVT_CONNECT_OK`.
- `CAuthDevice` ist damit der **I²C-DRM-Chip** (Adresse 0x10 an `/dev/i2c-0`); der iPod/iAP1-Datenverkehr läuft über `/dev/hidraw<strtol(param0)>` (`CDevice::Create`, Lingos `CLingoGeneral`, `CLingoExtendedInterface`, `CLingoDigitalAudio`, …). Auth und HID sind getrennte Transporte.

## 4. Plausibel / Hypothese (nicht belegt)

- **Plausibel:** 0x10 ist die 7-Bit-Slave-Adresse des Apple-Authentication-Coprocessors (0x10 ist die übliche MFi-Auth-Adresse); `I2C_SLAVE` erwartet die 7-Bit-Adresse, d. h. auf dem Bus erscheint 0x20 (Write) / 0x21 (Read). Statisch belegt ist nur der Wert `0x10` als ioctl-Argument und `addr`-Feld.
- **Plausibel:** `parameter0` („PLUGIN_APPLE_IPOD_DEVICE“) ist ein String, dessen Präfix vor dem ersten Leerzeichen die HID-Nummer liefert (`strtol`); die genaue Herkunft/Bedeutung von `t_resolution_table_item+0x10` in `ChoosePlugin` (`0x55ffc`, `0x56020` `find(" ")`) wurde nicht bis zur Geräteerkennung zurückverfolgt.
- **Hypothese:** Der Chip sitzt auf dem Tegra-I²C-Bus 0 (`/dev/i2c-0`, Config) und wird von `ceconn`/`libApple_plugin` nur bei `APPLE=YES` und `GetAppleAuthChipOnOff` initialisiert; welche Adresse die Firmware/der Bootloader vorab nutzt, ist offen.
- **Hypothese:** Die Config `COMMAND_CHANNEL=hidraw` wird vom Apple-Plugin-Pfad nicht direkt ausgewertet: `C_Configuration::GetIpodCmdChannel` (`0xdfe60`, liest `COMMAND_CHANNEL`) hat im UPD07041-`ceconn`-Text **keinen Aufrufer** (Grep über die Gesamtdisassembly); `hidraw` erscheint in `ceconn` nur als udev-Subsystem-Filter (`DetectDevices` @ `0x6366c`). Der HID-Pfad im Plugin ist fest `/dev/hidraw%d`.

## 5. Null-/Negativbefunde

- Kein String `0x11`, `0x48`, `0x10` als I²C-Adresse, kein `/dev/i2c-1` o. Ä. in den Apple-Plugins; nur `DRM_DEVICE=/dev/i2c-0` in der Config und `0x10` als Immediate.
- Keine HID-Report-IDs für den Auth-Vorgang gefunden: `CAuthDevice` nutzt ausschließlich I²C-Register; HID-Reports betreffen den iAP1-Datenpfad (`CHIDReports` parst den Deskriptor zur Laufzeit, keine festen Report-IDs im Auth-Code). `0x10` ist **keine** HID-Report-ID.
- Kein dynamischer `dlsym`-Aufruf für die Adresse, kein `ioctl`-Wrapper mit variablem Slave; `I2C_SLAVE`/`I2C_RDWR` erscheinen als Literale 0x0703/0x0707 nur in `CAuthDevice`.
- `.gnu_debuglink` in `libApple_plugin` verweist auf `libApple_plugin.so.0.0.1.debug` (nicht im Update enthalten); keine Debug-Symbole. `libBMWiAP` ist stripped, nur dynamische Symbole.
- `UPD07052` enthält kein Apple-Plugin/Payload (vgl. Analyse-README); hier nicht erneut geprüft.

## 6. Offene Punkte

1. Hardware-Verifikation: Ist `/dev/i2c-0` auf der konkreten EntryNav-1-Unit vorhanden, und antwortet 0x10 (z. B. Read Register 0x00/0x01)? Nur read-only messen, nichts schreiben.
2. Herkunft von `parameter0`/`t_resolution_table_item+0x10` (HID-Nummer) vollständig zurückverfolgen; `hid_device_id` ist im Statikpfad nur als `strtol`-Ergebnis belegt.
3. Verhalten von `CAuthDevice::OnReset`/`OnGetDeviceinfo`/`OnReadTargetversion` (Registerfolge, Timing) vollständig dekodieren; hier nur symbolisch/adressiert belegt.
4. UPD07044-Diff in `CDevice::Create` und `C_ApplePlugin::Init` (gleiche Ioctl-/Adresspfade, abweichende Bytes vermutlich String-/Literaltabellen) abschließend prüfen.
