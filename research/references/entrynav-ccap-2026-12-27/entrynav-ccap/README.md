# entrynav-ccap

独立的 Apple CarPlay（AirPlay-CarPlay）接收端协议栈、iPhone 协议模拟器与可移植 C99 核心库，面向 **BMW HU_ENTRYNAV** 离线研发与验证，可单独构建、测试，也可与同级仓库 `entrynav-vdev` 联调挂载到 1280×480 OEM `HmiMain3D` 合成器。

> **开源与合规声明**：本仓库不包含任何 BMW 专有固件、私有镜像、Apple MFi 私钥或证书文件。所有协议与加密组件均基于公开规范、`valinet/nbt-android-auto`（GPL-3.0-only，详见 [NOTICE](NOTICE)）及独立净室实现。

---

## 架构总览

```text
+-------------------------------------------------------------------+
|  iPhone / entrynav_ccap.sim (CarPlaySimulator)                    |
|   - GET /info, POST /pair-setup (SRP-6a 3072-bit PIN 3939)        |
|   - POST /pair-verify (X25519 + Ed25519 -> ChaCha20-Poly1305)     |
|   - POST /auth-setup (X25519 + AES-128-CTR + MFi ACP)             |
|   - Screen 110 (H.264), Audio 100/101 (LPCM), Mic, Timing, Event  |
+-----------------------------+-------------------------------------+
                              | TCP / UDP (POSIX sockets)
                              v
+-------------------------------------------------------------------+
|  entrynav_ccap.receiver (CarPlayReceiver)                         |
|   - crypto.py       TLV8 / SRP-6a / X25519 / Ed25519 / AEAD / ACP |
|   - protocol.py     RTSP/1.0 / bplist / AVCC->Annex-B / iAP2      |
|   - audio.py        RTP LPCM rx + Mic tx + WAV/ALSA + CallPlan    |
|   - focus.py        独立 ClaimBook 优先级仲裁 (display/input/audio) |
|   - vdev_bridge.py  EVS1 SHM Ring / Compositor JSONL / ZBE Client |
+-----------------------------+-------------------------------------+
                              | 可选 ctypes 加速 / 同级联调
          +-------------------+-------------------+
          v                                       v
+-------------------------+     +-----------------------------------+
| core/ (C99)             |     | 兄弟仓库 entrynav-vdev (可选)       |
| - libcp_core.{so,dll}   |     | - hff_replay (1280x480 EGL-X11)   |
| - *_arm (QEMU static)   |     | - HmiMain3D OEM HMI + RVC 抢占    |
| - EntryNav dyn (<=2.15) |     | - p3r3_mock_imc (Kombi/HUD 0x82)  |
+-------------------------+     +-----------------------------------+
```

## 目录结构

```text
entrynav-ccap/
├── core/                         # 可移植 C99 核心库（x86_64 / MinGW / ARMv7）
│   ├── Makefile                  # 支持 Linux/WSL2、Windows MinGW、ARMv7 交叉编译
│   ├── cp_acp_linux.{c,h}        # ACP Linux I2C 封装 (MIT)
│   ├── cp_hid.{c,h}              # ZBE / 方向盘 / 媒体 HID 报告映射 (MIT)
│   ├── cp_hw_tegra.{c,h}         # Tegra 硬件抽象与静态桩 (MIT)
│   ├── cp_kombi.{c,h}            # 54 项 Apple 导航动作 -> BMW Kombi 箭头 (MIT)
│   ├── cp_rhmi.{c,h}             # Etch-C 0xDEADBEEF 帧编解码与 OPTION 状态机 (MIT)
│   ├── entrynav_crt_start.c      # 实车 ARMv7 动态可执行文件最小 _start shim (MIT)
│   ├── nbt_screen_parse.{c,h}    # AVCC/Annex-B 屏幕流解析 (GPL-3.0-only)
│   ├── rx_core.{c,h}             # 流式接收缓冲与基础工具 (GPL-3.0-only)
│   ├── rx_screen.{c,h}           # 128B 帧头 + 增量解析器 (GPL-3.0-only)
│   ├── rx_screen_pipe.c          # CLI 与 libcp_core 共享库入口 (GPL-3.0-only)
│   └── tests/                    # parser_test / screen_tests / cp_unit_tests
├── src/entrynav_ccap/            # 零第三方 Python 依赖的独立包 (requires >=3.9)
│   ├── __init__.py
│   ├── focus.py                  # ClaimBook 资源仲裁（零 vdev 依赖）
│   ├── vdev_bridge.py            # VideoShmRing (EVS1) / NativeCompositorClient / ZbeClient
│   ├── crypto.py                 # cryptography 或系统 OpenSSL ctypes 自动回退
│   ├── protocol.py               # RTSP/1.0、/info bplist、HID、iAP2 0x5201/0x5202/0x4154
│   ├── audio.py                  # 加密 RTP LPCM 收发、WAV/ALSA Sink、CallPlanFocusManager
│   ├── receiver.py               # AirPlay-CarPlay 接收守护进程 (`python3 -m entrynav_ccap.receiver`)
│   ├── rhmi_xml.py               # BMW RHMI <pluginApps> XML / 清单生成与校验
│   ├── rhmi_etch.py              # Etch-C (0xDEADBEEF) RPC 客户端与 Mock HMI 服务端
│   ├── rhmi_app.py               # ConnectedDrive -> CarPlay RHMI 控制器与 OPTION 持久化
│   └── sim.py                    # 协议级 iPhone 模拟器与 wire vector 验证 (`python3 -m entrynav_ccap.sim`)
├── scripts/
│   ├── carplay-e2e.py            # 自动化 E2E 套件（`--mode protocol-only` / `--mode full`）
│   ├── carplay-live.sh           # WSL2/Linux 启动器
│   ├── carplay-live.cmd          # Windows 启动器（动态解析路径，无硬编码）
│   ├── rebuild.sh                # 一键构建 C99 x86_64/ARMv7 核心与运行测试
│   └── rebuild.cmd               # Windows -> WSL2 同步重建入口
├── tests/
│   ├── run_tests.py              # 标准库 unittest 运行器（输出 JSON 报告）
│   ├── test_carplay_crypto.py
│   ├── test_carplay_protocol.py
│   └── test_carplay_e2e_unit.py
├── pyproject.toml
├── LICENSE                       # GNU GPL v3.0
├── NOTICE                        # 第三方署名与 SPDX 许可汇总
├── .gitignore
└── .gitattributes
```

## 安全与离线 MFi 配置

- **默认无秘密模式**：仓库不附带任何 `.pk8` / `.p7b` / `.pem` / `.key` / `.der` 文件。未配置离线身份时自动回退至确定性 `MockAcpOracle`（用于离线协议测试）。
- **启用本地离线 MFi 身份（ECDSA P-256 / PKCS#7）**：
  1. 将 `certificate.p7b` 与 `identity.pk8` 放在仓库**外部**目录，例如同级目录 `../offline-mfi/`；
  2. 或设置环境变量 `ENTRYNAV_MFI_DIR=/path/to/offline-mfi`；
  3. 或在 CLI 参数中传入 `--mfi-dir /path/to/offline-mfi`。
- `FileMfiAcpOracle` 的 `repr()`、`metadata()` 与异常信息均不会输出私钥或原始证书字节。
- `.gitignore` 已严格排除 `offline-mfi/`、`*mfi*identity*` 及所有常见私钥/证书后缀。

## 快速开始

### 1. 安装（可选，editable）

```bash
python3 -m pip install -e .
```

也可无需安装，直接通过 `PYTHONPATH=src` 运行（零第三方依赖，仅需 Python ≥ 3.9，以及系统 OpenSSL `libcrypto` 或可选的 `cryptography` 包）。

### 2. 构建与测试 C99 核心库

**Linux / WSL2：**

```bash
# 构建 host (cp_unit_tests, cp_screen_pipe, libcp_core.so, parser_test, screen_tests)
make -C core all
make -C core test

# 离线 QEMU 测试用 ARMv7 静态二进制 (*_arm: cp_unit_tests_arm / cp_screen_pipe_arm / cp_usb_switch_arm / cp_usb_ncm_test_arm)
# 仅用于主机/QEMU 单元测试与仿真，不用于实车 HU_ENTRYNAV
make -C core arm
make -C core arm-test

# 实车 HU_ENTRYNAV 动态链接二进制 (VFPv3-D16, 零 NEON, GLIBC <= 2.15, 动态链接 ENTRYNAV_SYSROOT)
# - libEntryNavCarPlay.so    (make -C core plugin-arm)
# - cp_usb_switch_entrynav   (make -C core usb-entrynav, 使用 core/entrynav_crt_start.c 自定义 _start)
ENTRYNAV_SYSROOT=/path/to/010_006_019/tree make -C core entrynav-arm
```

**Windows (MinGW)：**

```bat
mingw32-make -C core all
mingw32-make -C core test
```

**一键同步与重建（WSL2 / Windows）：**

```bash
bash scripts/rebuild.sh --sync --py-test
```

```bat
scripts\rebuild.cmd --py-test
```

### 3. 运行独立 Python 单元测试与协议 E2E

```bash
# 独立单元测试（无需 entrynav-vdev、QEMU 或 WSL）
python3 tests/run_tests.py

# 独立协议 E2E（Acts 1, 1b[可选], 4, 5, 6, 7）
PYTHONPATH=src python3 scripts/carplay-e2e.py --mode protocol-only
```

Windows 也可直接运行：

```bat
scripts\carplay-live.cmd e2e
```

### 4. 独立启动 Receiver / Simulator

```bash
# 终端 1：启动接收端
PYTHONPATH=src python3 -m entrynav_ccap.receiver --port 7000 --fps 60

# 终端 2：启动交互式模拟器
PYTHONPATH=src python3 -m entrynav_ccap.sim --host 127.0.0.1 --port 7000 --fps 60

# 或运行 valinet/nbt-aacp 字节级 wire vector 校验
PYTHONPATH=src python3 -m entrynav_ccap.sim --host 127.0.0.1 --port 7000 --mode nbt_vector
```

### 5. BMW `HU_ENTRYNAV` RHMI 菜单与 OPTION 设置

基于 `HmiMain3D` (`010_006_019`) 的 `TerminalUIApp` `<pluginApps>` XML 规范与 Apache Etch-C (`0xDEADBEEF`) 帧协议，提供 `ConnectedDrive -> CarPlay` 入口（Status 页面 `hmiState 10` / 视频 `terminalUI` 页面 `hmiState 20`）以及 7 项 OPTION 设置：

- **Start at boot**（`action 201`）：开关开机自启
- **Display mode**（`action 202`）：`1280x480` ↔ `800x480`（变更后触发 `needs_reboot` 提示）
- **Video decoder**（`action 203`）：`hw` ↔ `sw`（变更后触发 `needs_reboot` 提示）
- **Rounded corners**（`action 204`）：圆角开关
- **Drive side**（`action 205`）：`left` ↔ `right`
- **Restart service / Restart system**（`action 206` / `207`）：触发服务或系统重启回调

所有设置以原子 JSON（临时文件 + `os.replace`）持久化；C99 便携核心 `core/cp_rhmi.{h,c}` 同步提供 `0xDEADBEEF` 帧编解码与 OPTION 状态机（随 `libcp_core` 导出）。

```bash
# 导出 RHMI XML 与插件清单
PYTHONPATH=src python3 -m entrynav_ccap.rhmi_app --dump-xml
PYTHONPATH=src python3 -m entrynav_ccap.rhmi_app --dump-manifest

# 运行回环 TCP RHMI 自检（或已安装后使用 entrynav-ccap-rhmi）
PYTHONPATH=src python3 -m entrynav_ccap.rhmi_app --self-test

# 启动带嵌入式 Mock RHMI 服务器的接收端
PYTHONPATH=src python3 -m entrynav_ccap.receiver --port 7000 --rhmi-mock --rhmi-settings settings.json
```

## 与兄弟仓库 `entrynav-vdev` 联调（可选）

当同级目录存在 `../entrynav-vdev`（或设置环境变量 `ENTRYNAV_VDEV_DIR`）时，可启动完整的 1280×480 OEM `HmiMain3D` + CarPlay 叠层演示与 8-Act 全链路 E2E：

```bash
# WSL2 交互式全栈演示
bash scripts/carplay-live.sh start

# 自动化 8-Act 全链路 E2E（含 QEMU OEM HMI + GPU 合成器 + RVC 抢占）
bash scripts/carplay-live.sh e2e-full
```

```bat
scripts\carplay-live.cmd start
scripts\carplay-live.cmd e2e-full
```

也可显式指定环境变量：

- `ENTRYNAV_CCAP_DIR`：`entrynav-ccap` 仓库路径
- `ENTRYNAV_CCAP_ROOT`：WSL2 Linux ext4 工作目录（默认 `/root/entrynav-ccap`）
- `ENTRYNAV_VDEV_DIR`：`entrynav-vdev` 兄弟仓库路径
- `ENTRYNAV_MFI_DIR`：外部离线 MFi 身份目录
- `ENTRYNAV_STATE_DIR`：Lockdown 配对记录与 AirPlay 身份目录（默认 `<entrynav-ccap 的上级目录>/offline-state`，权限 0700/0600，位于 Git 仓库之外，绝不入库）

## 有线 USB CarPlay 真机链路

`entrynav-ccap` 提供一套协议核心（不依赖 avahi/usbmuxd/libusb/usbmuxd 守护进程），由三层组成：

1. **Layer 1 `entrynav_ccap.usb_wired`（Linux usbfs 0x52 / CDC‑NCM）**：解析 sysfs 原始描述符，选择 iPhone 专用 CarPlay 配置（USBMUX `ff/fe/02` + CDC‑NCM 控制 `02/0d` + 数据 `0a/00` altsetting 1，排除 Apple Ethernet `ff/fd/01`），发送 `0x52` 触发重枚举，通过 `USBDEVFS_SETCONFIGURATION` 选中该配置，拉起内核 `cdc_ncm` 网卡并读取 IPv6 link‑local；同结构的纯 C99 零 libusb 版本在 `core/cp_usb_ncm.{c,h}`、`core/cp_usb_switch.c`（离线 QEMU 测试版为静态 `cp_usb_switch_arm`；实车 `HU_ENTRYNAV` 版为动态链接 `ENTRYNAV_SYSROOT` 的 `cp_usb_switch_entrynav`，`VFPv3-D16` / 零 NEON / `GLIBC ≤ 2.15`）。
2. **Layer 2 `entrynav_ccap.mdns / usb_mux / lockdown / iap2_usb`**：内置 RFC 6762 mDNS（严格绑定 NCM 网卡）；usbmux v2 帧 + 最小 TCP 状态机（支持乱序重组/重传/包边界拆分）；Lockdown 配对（`SetValue/GetValue/Pair`，RSA‑2048 证书链，iPhone 上点“信任”）、`StartSession`（TLS via `ssl.MemoryBIO`）与 `StartService com.apple.carkit.service`；iAP2 识别（`USBHostTransport` + NCM 控制接口号）、MFi 3.0 认证（`certificate.p7b` + 预哈希 SHA‑256 P‑256 签名）、订阅与 `CarPlayStartSession (0x4301)`。
3. **Layer 3 `entrynav_ccap.protocol / receiver / audio / state`**：真机 `ios-wired` profile 的 `/info`、`/auth-setup`（MFi3 预哈希）、HID 键值映射、IPv6 link‑local RTSP/Timing/Audio 绑定、持久 AirPlay 身份；配对与身份存放于仓库外状态目录。

### 使用方式

```bash
# 1) 仅接收端（真实 iPhone，经本机原生 Linux USB）
bash scripts/carplay-live.sh receiver --usb-wired --mfi-dir ../offline-mfi

# 2) 虚拟车机 HMI + 真实 iPhone（entrynav-vdev 合成器 / ZBE / RHMI 插件不变）
bash scripts/carplay-live.sh usb

# 3) 等价底层工具
PYTHONPATH=src python3 -m entrynav_ccap.usb_wired list
PYTHONPATH=src python3 -m entrynav_ccap.usb_wired bringup
```

首次连接需在 iPhone 上解锁并点击“信任此电脑”；配对记录保存在 `$ENTRYNAV_STATE_DIR/lockdown`（默认 `../offline-state`，0600），AirPlay 身份保存在同目录 `airplay/`，均不在任何 Git 仓库中。

### WSL2 / Windows A1 路径（推荐，真机已验证）

Windows 无法把 iPhone 透传进 WSL（见下节），因此 WSL2 下采用 **Windows 薄 Layer 1 + WSL2 mirrored 跑 Layer 2/3**，与 WinPlay 的做法对齐：

1. **Windows 侧准备（仅需一次，之后每次重新插拔/需要重切时再执行）**：
   - `%USERPROFILE%\.wslconfig` 配置 `[wsl2]` `networkingMode=mirrored`（WSL 重启生效，Windows 的 UsbNcm 网卡会镜像为同名 MAC/IPv6 的 Linux 网卡）。
   - 以**管理员**运行 `scripts/windows/prepare-usb.cmd`（强制重切用 `prepare-usb.cmd force`）。它按 WinPlay `prepare-ncm.ps1` 的顺序临时写 4 个注册表值：父设备 `LowerFilters` 去掉 `AppleLowerFilter`、父设备软件键 `Control\Class\{driver}\0004` 上的 `EnumeratorClass=020000`（启用 usbccgp CDC interface-collection 枚举，子设备硬件 ID 变为 `...&REV_xxxx&CDC_0D&MI_02`，从而让 inbox `usbccgp`/`UsbNcm` 命中）、`OriginalConfigurationValue`/`AltConfigurationValue`；经 hub cycle-port + Apple 兼容接口发 `0x52` mode 4 切到 Config 5，校验媒体配置后**立即回滚全部注册表值（不粘滞）**，再等待 Windows `UsbNcm` 绑定并报告适配器（`NetCfgInstanceId` 匹配、MAC/IPv6）。需要本机已安装 Apple Mobile Device Support 驱动栈，且 iPhone 已信任该 Windows 主机（运行过 WinPlay 或 Apple Devices 即可）。
   - 只读状态查询：`python scripts\windows\entrynav_usb_prepare.py status`。
2. **WSL 侧启动**：`bash scripts/carplay-live.sh usb`。`entrynav_ccap.win_wired` 自动调用上面的 helper；`win_wired.select_ncm_adapter/find_mirrored_ncm_iface` 按 PnP（含 `&CDC_0D&MI_02`）/ MAC / IPv6 link-local 找到镜像网卡；`win_carkit.open_windows_carkit_bridge` 在 Windows 上经一小段 stdio 桥（`scripts/windows/entrynav_carkit_bridge.py`，用 Apple 已安装的 `MobileDevice.dll` 调 `AMDeviceSecureStartService("com.apple.carkit.service")`，与 WinPlay `WinPlay.CarKit.exe` 同款 API）取得 CarKit 原始字节流；iAP2 识别、MFi 3.0 预哈希签名、CarPlayStartSession(0x4301) 与 AirPlay 仍全部由本仓库实现。
3. **环境变量**：`ENTRYNAV_USB_TRANSPORT=usbfs|windows` 强制后端（默认 WSL 自动选 windows）；`ENTRYNAV_WIN_USB_TRANSPORT=win_carkit_bridge|apple_usbmuxd` 选择 Windows 控制面（默认 `win_carkit_bridge`；`apple_usbmuxd` 为直接经 Apple Mobile Device Service 27015 走 lockdown 的旧路径，在当前 Apple 服务上 `StartSession` 后 TLS 升级会被立即断开，仅保留作回退/参考）。

### usbipd‑win 透传为何不再使用（记录）

在 Windows 11 + WSL2 上使用 `usbipd-win 5.3.0` 透传 iPhone 时，前两步（`0x52` 重枚举、读取 6 个配置描述符、拉起 NCM）可以完成，但 **`SET_CONFIGURATION(5)` 会被 usbipd 后端拒绝**：usbipd 将请求转发给 `VBoxUsb` 驱动的 `SUPUSB_IOCTL.USB_SET_CONFIG`，而 VirtualBox `VBoxUsbRt.h` 中 `VBOXUSBRT_MAX_CFGS = 4`，只缓存前 4 个配置描述符（bConfigurationValue 1–4），且写缓存时对 bNumConfigurations=6 的 iPhone 越界；查找配置值 5/6 失败返回 `STATUS_INVALID_PARAMETER`（Windows 事件日志 `Win32Exception (87)`），随后 usbipd 断开连接，WSL 侧表现为 `set_configuration(5)` 超时/`ENODEV`。实测 `SET_CONFIGURATION(4)` 成功而 `SET_CONFIGURATION(5)` 必失败。

- **真机 HU_ENTRYNAV（Linux 3.1.10）或裸机 Linux** 使用内核原生 USB，不存在该问题；
- WSL2 走 A1 路径（Windows 原生 Apple 驱动栈 + `UsbNcm` + mirrored）即可，无需修改/重签 `VBoxUsb.sys`。

### 联调窗口快捷键

| 按键 | 功能 |
| :--- | :--- |
| `Left` / `Right` | 旋转 iDrive ZBE 旋钮（切换 CarPlay 焦点或 OEM 菜单） |
| `Up` / `Down` | iDrive ZBE 上下倾斜 |
| `Enter` / `Space` | 按下 iDrive ZBE 确认键 |
| `Esc` / `BackSpace` / `B` | iDrive BACK 返回 |
| `M` | OEM Menu（从 CarPlay 切回 OEM 菜单） |
| `N` / `P` / `S` / `T` | CarPlay 下一曲 / 播放暂停 / Siri / 电话（CarPlay 模式） |
| `R` | OEM Radio 硬键（OEM HMI 模式，不被劫持） |
| `V` / `F2` | 切换 OEM `HmiMain3D` (`0x80000000`) ↔ CarPlay (`0x800A0000`) |
| `F3` | 切换倒车影像抢占 (`0x80010000`) |
| `G` / `F4` | 注入 Kombi/HUD 转向导航 (`0x5201`/`0x5202` → `0x82.00`) |
| `C` / `F5` | 注入来电抢占测试（`PRIO_CALL` + Mic RTP 上行） |
| `F12` | 保存截图 |
| `Q` | 退出（OEM HMI 模式） |

## 实车状态与免责声明

- 本项目当前所有验证均在 **离线主机 / WSL2 / QEMU ARMv7 仿真环境** 中完成，**尚未在 BMW HU_ENTRYNAV 实车硬件上完成上车验证**。
- 涉及真实 iPhone 的无线连接、原车 USB/Wi-Fi 驱动、Tegra 硬件视频解码 (`cp_hw_tegra`)、ALSA 混音路由 (`dev_es_usb` / `dev_a4a_mix`) 及实车 MOST/CAN 报文时序仍需进一步台架与实车验证；有线 USB 链路已在原生 usbfs 协议层与当前笔记本 WSL2 A1（Windows `UsbNcm` + mirrored + MobileDevice CarKit 桥）上完成真机连通验证（iAP2/MFi3 → CarPlayStartSession → AirPlay SETUP/RECORD → 1280×480 视频帧在 vdev HMI 呈现），尚需在 HU_ENTRYNAV 实车硬件上验证。
- 使用本软件时请严格遵守当地道路交通安全法规与相关知识产权法律；作者不对任何车辆损坏或安全事故承担责任。

## 许可证

整体项目以 **GNU GPL v3.0**（`GPL-3.0-only`）发布，详见 [LICENSE](LICENSE)。各独立文件的 SPDX 许可标识及上游署名汇总见 [NOTICE](NOTICE)。
