# BMW `HU_ENTRYNAV` SSH 解锁与实车接入逆向研究备忘

> **文档定位**：本文汇总前期对 BMW F 系第一代 Magneti Marelli `HU_ENTRYNAV` 固件的离线静态取证结果，整理所有具备代码证据的 SSH 解锁候选路线、精确二进制地址/调用链、已排除的误区以及下一阶段逆向清单，供后续专门的逆向会话直接接手推进。
>
> **安全与合规边界**：
> - 全部结论均来自对固件二进制的**纯离线静态分析**，尚未连接实车、未发送诊断报文、未刷写或修改车辆编码。
> - 本文严格区分 **“已静态证实的固件机制”** 与 **“尚未验证的假设/待逆向方向”**，不提供未经验证的实车操作脚本。
> - **核心三关口原则**：在 `HU_ENTRYNAV` 上，**(1) 启动 `sshd` 服务**、**(2) 外部网络可达 TCP 22**、**(3) 通过 SSH 登录认证** 是三个完全独立的关口，必须分别闭合，不能混为一谈。

---

## 1. 目标平台与参考固件基线

- **目标硬件**：BMW F 系第一代 Magneti Marelli `HU_ENTRYNAV`（`HWEL 000019FB / 001.002.001`，`MED_CHI_20DF_27`）
- **双核架构**：
  - **应用处理器（Linux 侧）**：ARMv7 Cortex-A9（NVIDIA Tegra 2 ESoC3，无 NEON，仅 VFPv3-D16），Wind River Linux `3.1.10-WR3.0.2ax_standard`，`systemd` + `iptables` + `OpenSSH_5.2p1`。
  - **车身协控制器（MCU 侧）**：PowerPC VLE 架构（Gateway / Vehiclecontroller / Maincontroller）。
- **已离线分析的参考基线**（均不等同于目标实车现装版本 `010.012.001` / 控制器 `010.011.013`，跨版本函数地址会漂移，需按特征重定位）：

| 子系统 | 组件标识 | 旧版参考 | 新版参考 |
|---|---|---|---|
| Linux RootFS / AppFS / HMI | `SWFL 00002465 / 2466 / 246D / 225D` | `010.006.019` | `130.026.001` |
| Gateway（PPC VLE） | `SWFL 0000245C` | `010.006.018` | `130.026.001` |
| Vehiclecontroller（PPC VLE） | `SWFL 0000245D` | `010.006.018` | `130.026.001` |
| Maincontroller（PPC VLE） | `SWFL 0000245E` | `010.006.018` | `130.026.001` |
| 实车同版 CAFD | `cafd_00000ded.caf` | `003.012.025`（CMS 加密封装） | — |

---

## 2. 主机安全面、存储分区与内置调试设施（已证实事实）

### 2.1 Linux 内核安全配置
对解出的内核配置静检确认，EntryNav 的 Linux 3.1.10 内核未启用现代 Linux 强制完整性保护：
- **无 `dm-verity`**、**无 `IMA`**、**无 `SELinux / AppArmor / Smack`**（`CONFIG_DEFAULT_SECURITY=""`）。
- **无内核模块签名校验**（`CONFIG_MODULES=y`，无 `MODULE_SIG` 强制项）。
- 启用了 `CONFIG_DEVKMEM=y`、`CONFIG_UBIFS_FS=y`、`CONFIG_EXT4_FS=y`、`CONFIG_AUFS_FS=m`、`CONFIG_SQUASHFS=m`。
- 内核命令行包含 `console=ttyS0,57600n8`（注意 `CONFIG_TEGRA_DEBUG_UART_NONE=y`，需实机确认早期日志与 `getty` 状态）。

### 2.2 存储分区与挂载权限（直接影响写入落点与持久化）

| 挂载点 | 设备 / 来源 | 文件系统 | 挂载选项 | 逆向与部署注意 |
|---|---|---|---|---|
| `/` | Tegra NAND (`swfl_00002465.ubi`) | UBIFS | `rw`（fstab 声明） | 根目录存在 `/00_integrity/A-3.xmlf` 清单，需查清启动/升级校验逻辑 |
| `/opt` | `/aufs/opt`（可选叠层 `/aufs/kisu/active_area`） | bind / AUFS | **`ro`** | 由 `aufs-mounting.service` / `aufs-binding.service` 管理 |
| `/var` | `/dev/mmcblk0p1`（eMMC） | ext4 | **`rw,noexec,nosuid,nodev`** | **重要：`noexec`！** 存放 `/var/opt/firewall/switch` 等持久状态，但不能直接执行二进制 |
| `/home` | `/dev/mmcblk0p2`（eMMC） | ext4 | `ro,noexec,nosuid,nodev` | 只读持久化 |
| `/mnt/loopback` | `/dev/mmcblk0p3`（eMMC） | ext4 | `ro,noexec,nosuid,nodev` | 语音等 squashfs 镜像 |
| `/mnt/data/nav` | `/dev/mmcblk0p7`（eMMC） | ext4 | `ro,noexec,nosuid,nodev` | 地图数据 |
| `/tmp` | 内存 | tmpfs | `size=32M` | 重启清空，适合无风险临时试跑 |

### 2.3 内置 SSH、防火墙与调试管理器
1. **SSH 服务**：
   - `/usr/sbin/sshd` 版本标识为 `OpenSSH_5.2p1`（文件偏移 `0x5EE74`）。
   - `/lib/systemd/system/sshd.service`：`ExecStart=/usr/sbin/sshd -D`，`User=root`。
   - `/etc/ssh/sshd_config`：`Protocol 2`、`PasswordAuthentication yes`、`UsePAM yes`、`ChallengeResponseAuthentication no`、`UseDNS no`；`#PermitRootLogin yes` 为注释状态，最终是否允许 root 登录取决于 PAM、账号状态及默认行为。
2. **防火墙规则**：
   - `/etc/fw/fw-debug-mode-v4`：第 90 行将 `eth0` 导入 `debug-input-hsfz`（第 136 行放行 TCP 22）；第 91 行将 `usbDLink0` 导入 `debug-input-debug`（第 123 行放行 TCP 22）；IPv6 同理。
   - `field` 与 `field-hybrid` 规则样本中未见 TCP 22 放行。
3. **USB 调试网卡规则**：
   - `/etc/udev/rules.d/96-ethDLink.rules` 识别 `DUB-E100`（`2001:3c05` / `0b95:772b`），命名 `usbDLink0`，调用 `/lib/systemd/scripts/startNET.sh`（默认 IP `192.0.2.2`）并请求 `remote-login.target`（但镜像中缺少该 target 的实际 unit）。
   - `asix.ko` / `edimax_asix.ko` 存在于 AppFS，受管理器控制开关。
4. **原厂调试管理器 `/bin/debug_mode_manager`（`3.5.0` / 新版 `3.9.0`）**：
   - 带 ELF 符号与 DWARF，权限元数据为 `uid=0, gid=2002 (udsdiag), mode=104750`（setuid root，仅限 root 或 `udsdiag` 组执行）。
   - 开机由 `fw-debug-mode.service` 执行 `/bin/debug_mode_manager automatic`。
   - **debug 分支**（`do_debug_mode`）：调用 `check_and_set_sshd(1)` → `symlink` + `execv("/bin/systemctl", ["systemctl", "start", "sshd.service"])`，启用 `asix`/`edimax` 驱动，切换 `fw-debug-mode` 防火墙，写入持久状态 `/var/opt/firewall/switch`。
   - **`/var/opt/firewall/switch` 精确状态校验算法（已 65536 全空间验算）**：
     - `check_debug_mode()`（`0xAE60`）要求文件严格为 **2 字节大端无符号整数 `v`**：
       - 文件打开失败或长度 ≠ 2 → `UNKNOWN (2)`（回退 field）
       - `v == 541` → `OFF (1)`
       - `v != 541 && (v % 617) == 541` → **`ON (0)`（开机自动启 SSH + debug 防火墙！）**
       - 其他值 → `OFF (1)`
     - 写入函数（`0xAF68`）：debug 分支生成 `617 * (rand() % 105) + 541`（注意 `rand() % 105 == 0` 时恰为 541 的边界情况），field 分支生成 `617 * (rand() % 105) + 233`，写完 `chmod(0600)` 并 `sync()`。
     - **关键价值**：只要任意漏洞或离线写入能力能够向 `/var/opt/firewall/switch` 写入任意合法 2 字节大端值（例如 `617 * 1 + 541 = 1158 = 0x0486`），**下次重启时 `fw-debug-mode.service` 就会以原厂机制自动开启 `sshd` 并放行 `eth0` TCP 22**！

---

## 3. 候选解锁路线总览（优先级矩阵）

| 优先级 | 路线 | 类型 | 已证实进展 | 核心卡点 / 待逆向项 |
|---|---|---|---|---|
| **P0** | **路线 1A：编码改 `DID 3003` 门控位 + UDS `F028`** | 原厂机制 / 无损软件 | 完整内部调用链已闭合；门控位锁定为 `DID 3003 byte[6] bit 5`；SID 31 允许默认会话 `01`/安全态 `00` | 查清 `DID 3003 byte[6] bit 5` 对应的明文 CAFD 参数名及编码写入条件；实测 `F028` 响应与 SSH 认证凭据 |
| **P0** | **路线 2：KISU / SWUP 更新器 + `libarchive 2.8.4` 审计** | 潜在 USB 无拆机漏洞 | `kisuswagnt` 三处调 `archive_read_extract` 标志 `0xE7`（缺 `SECURE_SYMLINKS`）；二进制含 `"SWUP Signature verifcation is bypassed"` | 逆向签名绕过分支（`0xF0188`）、核对解包与验签先后顺序、追踪可控写入路径（可直写 `/var/opt/firewall/switch` 或 systemd） |
| **P1** | **路线 1C：`Diag_SetNbm_steurnCodingMmFactory` (`0x2DEF0`)** | 原厂工程入口 | `vmostcdcfb` 中确认调用 `/bin/SetMMFactoryCoding`，该工具会把 `DID 3003 byte[6]` 置为 `0x20` | 查清 `0x2DEF0` 的真实外部触发入口（非 60 项 RoutineControl 表）以及 Linux `/coding/` 与 MCU 缓存是否同步 |
| **P1** | **路线 3：`earlystarter::Startusbrecovery` (`0x9DB0`) 与其他服务面** | 残留恢复 / 攻击面拓展 | `0x9DB0` 内含加载 EHCI + 启动 `/usr/bin/sshd` 代码 | 完整反编译 `0x9DB0` 查清触发 U 盘文件及外部调用者；同步审计 `HBEngineeringServerApp`、`HBBrowser`、`mm_tracker` 等高权限面 |
| **P2** | **路线 1B：`Session 0x60` + `SecurityAccess 0x15` → `F028`** | 原厂安全访问 | 已追到 `0x1504B0`（seed 8B / key 132B）与接口表 `0x180C40` / 数据 `0x1FFE45` | 全部 38 份编程组件 XML 均不覆盖 `0x180C40`/`0x1FFE45`，需硬件 dump 或外部资料补全加密算法 |
| **保底** | **路线 4：二手台架硬件接入（UART + eMMC/NAND 读写）** | 硬件可控 / 100% 救砖 | 内核无 `dm-verity`/IMA/SELinux，eMMC 为普通 ext4，板载 `ttyS0` 定义存在 | 需收一台同型二手 `HU_ENTRYNAV` 上台架，先做完整镜像备份，直接注入 SSH 公钥并写 `switch` |

---

## 4. 路线详解与精确逆向证据

### 4.1 路线 1：原厂诊断例程 UDS `0x31` `F028`（内部链已完全闭合）

#### 完整跨处理器调用链（参考版 `010.006.018 / 010.006.019`）
```text
UDS 请求 (SID 0x31, RID 0xF028)
  │
  ▼ [Maincontroller swfl_0000245E]
  • 服务配置表 0x1503E8 (SID 31): 00 31 00 00 00 15 3A 10 1F 7F 01 00 00 00 00 01
    - 安全状态掩码 0x1F (表 0x150498 步长 8): 允许 00, 01, 13, 15, 11（不含 17）
    - 诊断会话掩码 0x7F (表 0x150468 步长 6): 允许 01, 02, 03, 41, 42, 43, 60
    - 会话 03 附加检查: 0x153CA8（0x400094BC == 0x84 时拒绝并映射 NRC 0x22）
  • 0x153A10 -> 0x153B4E -> 0x4E3BC (Gateway 公共例程分发 0x4DBC0，表 0x4EE94，0x2A 项)
  │
  ▼ [Gateway swfl_0000245C]
  • 表项 0x4EF98 -> F028 处理函数 0xDDD70 (新版 130.026.001: 0x4D8E4 -> 0xDD990)
  • 检查子功能 (0x400094B6):
    - subfunc == 1 (StartRoutine): 要求不含 SID 的长度 == 4 (即 01 F0 28 <opt>)
    - subfunc == 3 (RequestRoutineResults): 要求不含 SID 的长度 == 3 (即 03 F0 28)
    - subfunc == 2 (StopRoutine): Gateway 不处理且 Linux 侧回调为空！
  • 两项核心门槛（全部通过才将内部结果由 4 置为 0，并调用 0x4DB10 转交下游）：
    1) 0xDAAB4(0x08, &byte) == 0 && byte != 0
       - 追至 0x72370：用 0x400090BD 索引 0x72FAA (步长 19) 第 7 字节；29 条中仅 ID 86 为 0，其余为 1/2
    2) 0xDAA48(0x003D, &u16) == 0 && u16 == 1
       - 路径 A (常规): 0x4A8EE 描述字 03 06 01 20 -> 块索引 03 (0x42AF4: DID 3003, RAM 偏移 0x01C5, 长 0x96)
                        -> (RAM[0x4000155F] & 0x20) >> 5，即 DID 3003 byte[6] bit 5
       - 路径 B (替代): 当前会话 (0x40060A88) == 0x60 && 当前安全状态 (0x40060A89) == 0x15 -> 直接输出 1
  • 注意陷阱：若门槛未过（内部结果仍为 4），Gateway 本地直接合成返回（查询 03 返回 00），不会触发 0x4DB10！
  • 通过后：0x4DB10 保存请求上下文至 0x4000866C -> 调用 0x76D18(task=0x0B, event=0x04)
  │
  ▼ [Vehiclecontroller swfl_0000245D]
  • Task 0x0B 入口 0x12A44C -> 0x12A4A4 检查事件位 0x04 -> 0x12B570
  • 0x12B58E 调 0x4DE8C 读上下文；检查全局状态 0x40008C16 == 1，且 0x12B510 能力记录含 F0 03
  • 0x12B4A0 封装 [2B handle (大端) + 1B SID + 服务数据]，经 0x171848 发往 VMOST FBlock 0xF0 / Inst 0x03 / Func 0x0200 / Op 0x06
  │
  ▼ [Linux /usr/bin/vmostcdcfb (ARM)]
  • 派生类 CCDCFBStub (vtable 0xC4488, vptr 0xC4490) 以 FBlock 0xF0 / Inst 0x03 / Func 0x0200 注册诊断 Channel
  • Channel 虚表 0xC4450 -> 0x145C0 -> 0x145A8 -> owner 虚表槽 0xC44B8 (0x15C44) -> 0x15EF8 调 SID 分发 0x15818
  • 模式检查：对象偏移 0x368 == 0 为普通模式（非零进入 Data Rescue 模式，不认 F028）
  • 例程表项 0xC7EB4 (F028, 回调数组 0xC4E40; 新版 130.026.001 为 0xA3B90 内联三回调):
    - StartRoutine  0x2E284 (新版 0x2AE14): option==1 -> execv("/bin/debug_mode_manager", [..., "start"])
                                            option==0 -> execv("/bin/debug_mode_manager", [..., "stop"])
    - RequestResult 0x2E588 (新版 0x2B118): 调 debug_mode_manager status -> 写 /tmp/CDC_IC_DebugStatus.txt 解析返回
    - StopRoutine   NULL
```

#### 静态推导的应用层候选 UDS 负载（尚未实车验证）
- 启用调试模式与 SSH：`31 01 F0 28 01`
- 停用调试模式与 SSH：`31 01 F0 28 00`
- 查询调试状态：`31 03 F0 28`

#### 子方向 1A：突破 `DID 3003 byte[6] bit 5`（最现实的无损编码切入点）
- 控制器 6 个默认数据块与 Linux `/coding/default/` 文件已做**逐字节 SHA-256 完整匹配**：
  - `3000` → `HMI` (152 B)
  - `3001` → `ExBox` (151 B)
  - `3002` → `Audio_System` (150 B)
  - **`3003` → `Telefon_Telematik_Online` (150 B)**
  - `3004` → `System_Adjustment` (150 B)
  - `3005` → `APIX_CID` (150 B)
- 在旧版与新版固件中：
  - 普通 `/coding/Telefon_Telematik_Online` 与 `/coding/default/Telefon_Telematik_Online` 的 `byte[6]` 均为 `0x00`（Maincontroller 常量回退地址 `0x42612 + 0x01C5 + 6 = 0x427DD` 亦为 `0x00`）。
  - 工厂预设 `/coding/MMFactory/Telefon_Telematik_Online` 的 `byte[6]` 为 **`0x20`**（bit 5 = 1）！
- 相邻诊断写块逻辑（`DID 3000..37FE`）检查的是安全状态 `01`（常见于 E-Sys 常规 FDL 编码流程），而实车 `cafd_00000ded.caf.003_012_025` 为 RSA+AES-128-CBC 加密的 CMS EnvelopedData，离线未直接看到参数名。
- **下一会话突破思路**：
  1. 在 Linux 侧搜索所有读取 `coding` 组 `3`（`Telefon_Telematik_Online`）偏移 `0x06`、掩码 `0x20` 的调用方，反推出该 bit 在代码/日志中的真实功能名称；
  2. 结合标准 BMW E-Sys / BimmerCode 的 `HU_ENTRYNAV` (`CAFD_00000DED` 段 `3003`) 已知参数布局，核对 `byte[6] bit 5` 对应的 FDL 开关名（例如某些调试/在线/工厂通信位），确认能否直接通过常规 FDL 编码置 1 后再调 `31 01 F0 28 01`；
  3. 同步核查 Maincontroller 对 `DID 3000..37FE` 写操作及校验和/编码锁的具体逻辑。

#### 子方向 1B：`Session 0x60` + `SecurityAccess 0x15`（材料缺口记录）
- `SID 0x10`（`0x1526E8`）允许从会话 `01` 或 `60` 切到 `60`（经 Gateway 钩子），但仅切换会话不会置安全状态 `15`。
- `SID 0x27`（`0x152418`）通用会话掩码 `0x78`（仅允许 `41/42/43/60`）。状态 `15` 表项位于 `0x1504B0`（`15 03 13 88 03 08 84 00`）：**seed 8 字节，应答 132 字节**。
- **注意副作用**：申请 seed 会混合随机数与 16 字节持久状态并写回 NVM；失败响应会累计尝试计数并触发延时/锁定。
- 校验链 `0x153F9C → Gateway 0x4E940 → Maincontroller 0x147F7C → Gateway 0x4BB2C` 从 `0x433D8` 取接口表指针 **`0x180C40`**（offset 0 生成、offset 4 校验），并传入数据地址 **`0x1FFE45`**。
- 已核对 19 类组件共 38 份编程 XML（含 `btld_00001aba`、`swfl_00002251`、`swfl_00002462`、`swfl_0000245b..2461`），**均未覆盖 `0x180C40` 与 `0x1FFE45`**（高度疑似驻留于未随 SWFL 发布的 BootROM/片内安全区或别名映射段）。若无物理 dump 或外部资料，离线无法推演该算法，**建议降为低优先级**。

#### 子方向 1C：`/bin/SetMMFactoryCoding` 与 `vmostcdcfb` `0x2DEF0`
- `/bin/SetMMFactoryCoding`（`uid=0, gid=2002, mode=104750`，入口查调用者为 `root` 或 `udsdiag`）按 `true/false` 参数将 `/coding/MMFactory/` 或 `/coding/default/` 拷入 `/coding/` 并 `sync`。
- `vmostcdcfb` 内 `0x2DEF0` 附近存在日志 `Diag_SetNbm_steurnCodingMmFactory` 及对该程序的调用（数据指针 `0xC4BA8`），但它**未出现在 60 项 RoutineControl 数组中**。
- **下一会话突破思路**：交叉引用 `0x2DEF0` 的调用者，查清它是通过哪条 UDS 服务（如 `0x2E`/`0x2F`/`0x31` 扩展表）还是内部 VMOST/工程通道触发的，以及它是否会把 `MMFactory` 同步回 MCU 的 `3003` 缓存。

---

### 4.2 路线 2：KISU / SWUP 更新器与 `libarchive 2.8.4` 深度审计（高价值 USB 候选）

此前在 `kisuswagnt` 中发现了两个高度可疑的静态证据，**尚未完成深度反编译**，极值得在下一会话列为 P0：

1. **危险的 `libarchive` 解包标志**：
   - `kisuswagnt` 动态链接 `libarchive.so.2.8.4`，在 **`0x8F048`、`0x8F1C0`、`0x8F3AC`** 三处调用 `archive_read_extract` 时，参数 `r2`（flags）均固定设为 **`0xE7`**。
   - 对照 `libarchive 2.8.4` `archive.h`：`0xE7` 包含 owner/perm/time/acl/fflags/xattr，但**缺失 `ARCHIVE_EXTRACT_SECURE_SYMLINKS (0x100)` 与 `ARCHIVE_EXTRACT_SECURE_NODOTDOT (0x200)`**！
2. **显式的签名绕过字符串**：
   - `kisuconf.ini` 配置了 `SIGNVERIFYOPTION=1`；
   - 但在 `kisuswagnt` 偏移 **`0xF0188`** 处赫然存在日志字符串：**`"SWUP Signature verifcation is bypassed"`**（紧邻 `0xF0144` `"SWUP signature read failure"` 和 `0xF0160` `"Error while SWUP signature verification"`）！

#### 下一会话精确逆向任务
1. 反编译 `kisuswagnt` 中引用 `0xF0188`（`"SWUP Signature verifcation is bypassed"`）的分支：查清什么条件下会跳过 SWUP 验签（例如 `kisuconf.ini` 项、特定包类型、特定 header/manifest 字段、工程模式、或空签名边界 bug）。
2. 反编译三处 `archive_read_extract`（`0x8F048` / `0x8F1C0` / `0x8F3AC`）的调用上下文：
   - 确认解包是在**验签之前**还是**验签之后**发生（若先解压临时目录再验签/读 SWIP manifest，则即使验签最终失败，符号链接穿越也已经完成落盘！）；
   - 确认 `kisuswagnt` 的运行权限（是否 `root`，能否写入 `/var/opt/firewall/switch` 或 `/etc/systemd/system/`）；
   - 检查上层是否对 tar 成员路径、符号链接目标或 `..` 做了手工过滤；
   - 同步审计 `kisuswman`、Gracenote / 蓝牙补丁 / 语音 / USB 升级触发入口（`SWUpdateKisu.service`）是否存在免签或弱校验的 TAR/ZIP 解压通道。
3. **落点闭环思路**：一旦存在可控路径任意文件写入（哪怕只写 2 字节到 `/var/opt/firewall/switch`），结合前文 2.3 节已证伪无误的 `debug_mode_manager automatic` 机制，**无需覆写任何原厂程序或绕过 `/var` 的 `noexec`**，即可在下次重启时合法拉起 `sshd` + 放行 TCP 22！

---

### 4.3 路线 3：`earlystarter::Startusbrecovery` 与其他服务攻击面

1. **`earlystarter` 中的 `Startusbrecovery`（`0x9DB0`）**：
   - 已证实其函数体包含等待、检测文件、加载 EHCI 模块与执行 `/usr/bin/sshd` 的逻辑；
   - 此前扫描 `.text` 未见直接 `BL` 调用，但在动态符号表导出（存在被外部二进制、初始化脚本或 `dlopen` 间接调用的可能）；
   - **下一会话任务**：完整反编译 `0x9DB0`，提取它检查的确切路径/文件名/挂载点，并在全 rootfs（含 `init`、脚本、所有 `.so`）交叉引用 `Startusbrecovery` 及 `start_getty.sh` 缺失的来源。
2. **其他高权限服务攻击面（备选）**：
   - `HBEngineeringServerApp.service` / `HBEngineeringWrapper.service`（工程模式诊断/后门接口）
   - `ceconn.service`（以 `User=root` + `CAP_SYS_ADMIN` 运行，直接解析 USB/iAP/手机输入）
   - `mm_tracker` / `mm_MMP` / `mm_MSC`（自动扫描 U 盘媒体文件、元数据与文件系统标签）
   - `HBBrowserBIN` / `HBBrowserBON` / `HBConnectivity` / `HBWiCoME`（网络/蓝牙/浏览器解析器）
   - `vmostd` / `screenshotapp.service` / `eq_tool.service`

---

### 4.4 必查专题：SSH 认证关口（极易被忽视！）

即便通过 `F028` 或 `/var/opt/firewall/switch` 成功拉起 `sshd` 并放行了 TCP 22，**仍需要能够登录进去**。下一会话应第一时间完成以下离线静态核查（仅检查配置与逻辑，不要把提取到的凭据或密钥写入 Git 仓库）：
1. 检查 `/etc/ssh/sshd_config` 完整内容与 `/etc/pam.d/sshd`（以及 `common-auth`/`system-auth`），确认是否允许 `root` 密码登录、是否限定用户白名单（`AllowUsers`/`AllowGroups`）、是否支持公钥登录（`PubkeyAuthentication` 及 `AuthorizedKeysFile` 路径）。
2. 检查 `/etc/passwd` 与 `/etc/shadow` 的账号清单与锁定状态（哪些账号有交互式 shell、是否锁定 `!`/`*`、采用何种哈希算法如 DES/MD5/SHA-512）。
3. 检查 `/root/.ssh/` 及 `/home/*/.ssh/` 是否预置了原厂 `authorized_keys`（若有且存在任意文件写漏洞，可直接追加自己的公钥）。
4. 对比 `OpenSSH_5.2p1`（`/usr/sbin/sshd`）是否带有厂商自定义补丁或硬编码认证钩子。

---

### 4.5 路线 4（保底方案）：二手同型号主机台架硬件接入

若纯软件远程零拆机路径短期内无法闭合，最稳妥的工程兜底路径是收一台同型号二手 `HU_ENTRYNAV`（`HWEL 000019FB`）在桌面台架操作（绝不直接拿原车主机试错）：
1. **硬件备份优先**：通过 ISP 飞线或芯片编程器完整备份 eMMC（`mmcblk0`）与板载 NAND 镜像，确保 100% 可恢复。
2. **板载串口实测**：按 `console=ttyS0,57600n8` 寻找板载 UART 测试点（确认 1.8V/3.3V 电平），观察开机启动日志、HWVID 枚举以及是否存在可用串口登录提示。
3. **离线开启永久 SSH**：鉴于内核无 `dm-verity` / `IMA` / `SELinux`：
   - 在备份验证无误后，向 eMMC `mmcblk0p1`（`/var`）写入合法 2 字节 `/var/opt/firewall/switch`（例如 `0x04 0x86`）触发 `fw-debug-mode.service` 自动开 SSH 与防火墙；
   - 若账号受限，则在对应 rootfs/用户目录注入自己的 SSH 公钥（同时核实 `/00_integrity/A-3.xmlf` 的校验服务与触发时机，避免触发完整性告警或回滚）；
   - 后续开发全部通过 ENET 网线 SSH 传到 `/tmp` 零持久化试跑。

---

## 5. 已排除的死胡同（避免重复投入）

以下方向已通过静态证据证实不可行或属误报，下一会话无需重复排查：
- **HU Tools 2.6 的 NBT `UPD01234.bin`**：内含 `EM_386` QNX `libsrm.so`（调 `/bin/pfctl -d` 与 `/bin/sshd -p 31`），依赖 NBT 专有 `/opt/sys/srm.cfg`；EntryNav 为 ARM/Linux + `iptables` + `/usr/sbin/sshd`，`srmd.service` 仅为 GENIVI 资源监控守护进程，架构与加载器完全不匹配。
- **HU Tools 2.6 的 EVO ARM 载荷（偏移 `0x2A779E`）**：虽为 `EM_ARM`，但链接 QNX `libc.so.3`、引用 `/dev/shmem/debugon.sh` 和 `ksh`，不适用于 EntryNav Linux。
- **Linux `debug_mode_manager` 的 `get_coding_flags()`（`System_Adjustment` offset `0x0B`）**：在 `field` 分支下仅影响网卡驱动与防火墙子规则，对 `set_sshd` 恒传 `false`，不是 SSH 开关。
- **插入 D-Link USB 网卡自动开 SSH**：`96-ethDLink.rules` 请求的 `remote-login.target` 在两版参考镜像中均缺失 unit 定义，且 `asix.ko` 自身受调试模式管控。
- **UDS `F028` 子功能 `02`（StopRoutine）与本地查询 `00`**：StopRoutine 在 Gateway 与 Linux 侧均未实现（停用靠 `31 01 F0 28 00`）；Gateway 未通过门槛时查询 `31 03 F0 28` 会在本地直接合成返回 `00`，不能误判为 Linux 侧执行成功。
- **全盘关键词误报**：`bootwart.conf`、`taskset`（帮助示例）、`ByPassHdmiDll` 及语音/证书数据中的偶合字符串均与 SSH 无关。

---

## 6. 交付给下一逆向会话的执行清单

建议按以下顺序直接推进（均可在纯离线本地参考固件上完成）：

1. **[P0] 审计 `kisuswagnt` 签名绕过与 `libarchive` 解包时序**
   - 反编译 `0xF0188`（`"SWUP Signature verifcation is bypassed"`）附近全部控制流；
   - 反编译 `0x8F048` / `0x8F1C0` / `0x8F3AC` 三处 `archive_read_extract(flags=0xE7)`，判定是否满足“验签前解包”或“可控符号链接写 `/var/opt/firewall/switch`”。
2. **[P0] 完整审计 EntryNav SSH 认证关口**
   - 检查 `/etc/ssh/sshd_config`、`/etc/pam.d/*`、`/etc/passwd`、`/etc/shadow` 策略与 `/usr/sbin/sshd` 定制补丁，明确打开 TCP 22 后还差什么才能成功拿到 root shell。
3. **[P1] 闭环 `DID 3003 byte[6] bit 5` 与 `Diag_SetNbm_steurnCodingMmFactory` (`0x2DEF0`)**
   - 在 Linux 侧检索读取 `Telefon_Telematik_Online`（组 3）`offset=6, mask=0x20` 的所有符号与日志，反推 FDL 参数名；
   - 追踪 `vmostcdcfb` `0x2DEF0` 的全部上游调用路径；
   - 追踪 Maincontroller 对 `DID 3000..37FE` 写操作的安全等级与 NVM 持久化逻辑。
4. **[P1] 完整反编译 `earlystarter::Startusbrecovery` (`0x9DB0`)**
   - 查明它等待的设备、检测的 U 盘路径/文件名、执行 `/usr/bin/sshd` 的前条件，以及全系统内的所有间接引用。
5. **[P2] 查清 `/00_integrity/A-3.xmlf` 校验机制与备选高权限服务**
   - 检索全系统引用 `00_integrity` 或 `A-3.xmlf` 的进程，明确后续部署或硬件修改时哪些路径受完整性校验、哪些路径安全可写；
   - 若以上路径均无法无拆机闭合，拓展审计 `HBEngineeringServerApp`、`ceconn`、`mm_tracker` 或转入二手主机台架硬件方案。
