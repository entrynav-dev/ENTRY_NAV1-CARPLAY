# Manual SoC/Tegra deep-dive - EntryNav 1 (2026-12-26)

Static document analysis only; no hardware executed, no code or existing docs changed. Primary input: [manual.pdf](/workspace/tmp/entrynav-manual/manual.pdf), SHA-256 `9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d`, printed pp. 54-56/145 (Figure 47/48 on p. 55; page images [p054.png](/workspace/tmp/entrynav-manual/allpages/p054.png), [p055.png](/workspace/tmp/entrynav-manual/allpages/p055.png), [p056.png](/workspace/tmp/entrynav-manual/allpages/p056.png)). The same text is in the [FCC text](/workspace/carplay-f31-entrynav/references/fcc/RX2EN2_Technical_Specifications_EN2.txt), but the figures exist only in the manual.

## Verdict

- **The figures support a dual-core Tegra 2-class SoC; they do not support a quad-core Tegra 3.** Figure 47 is the Tegra 2 Series block diagram and Figure 48 is a T20-era Tegra 2 feature list (1.0 GHz dual Cortex-A9, 1 MB L2, 1 GB LPDDR2/DDR2, H.264 1080p24, OpenGL ES 2.0, 12 MP ISP, dual display).
- **It is more than a generic "ESoC3" claim.** The label is backed by a Tegra 2 block diagram and Tegra 2 specifications; "ESoC3" has no public NVIDIA product meaning that could turn it into Tegra 3.
- "nVIDIA ESoC", "ESoC3" and "nVIDIA ESoC3" are used interchangeably in the manual (pp. 54-55). A web search on 2026-12-26 found no NVIDIA "ESoC3" part; the only public references found are the [EET China article (2020-06-14)](https://www.eet-china.com/mp/a19216.html), its [Eefocus mirror (2020-06-15)](https://www.eefocus.com/article/467746.html), and later copies/translations, which repeat the same "nVIDIA ESOC3" line. Treat ESoC3 as a Marelli/BMW internal designator.
- **Caveat:** this is a 2015 RFQ/proposal (the p. 15 variant table still offers "ESOC3 or Tunnel Creek + ConneXt"). It shows the intended/selected NVIDIA option, not a measurement of one unit; chip marking, die photo or RCM PID is still required.

## Transcription - Figure 47 (printed p. 55)

Caption: "Figure 47. - nVIDIA ESoC block diagram". Blocks/labels:

- CPU: two `Cortex-A9` cores, each `32KB + 32KB`; `BIU`; `L2 Cache 1MB`; `M`; `PCIe` (`64b`); `AHB DMA`; `ARM7 AVP` (`8KB`); `VCP2`; `VDE` + `BSE`; `IRAMs` / `IROM`; `ARM7 PDB`; `Register Bus`; `Semaphore`, `Interrupt Ctr`, `Timer`, `Clk`, `GPIO`, `....`; `B` bridge boxes.
- Video/display/memory: `VI`, `EPP`, `V_Enc`, `3D`, `2D`, `ISP`, `Display` x2; `Graphics Host`; `Memory Controller` (`128b`); `EMC` (`32b`); `CSI` x2; `TVO`, `DSI`, `HDMI`; `AHB`; `APB` x2.
- Peripherals: `I2S x2`, `AC97`, `S/PDIF`, `x5 DAPs`, `MIPI BB`, `UART x5`, `I2C x4`, `SPI x4`, `SPI Flash`, `Config`; `IDE`, `NAND Ctr`, `NOR Ctr`, `SD/HSMMC`, `SDIO/SD/MMC x3`, `USB`, `USB OTG`, `PHY`.
- This matches the [NVIDIA Tegra 2 TRM (2011)](https://www.chiark.greenend.org.uk/~theom/riscos/docs/Tegra2_TRM_DP04508001v01p.pdf) Figure 1 (p. 8) in every material block: 2x Cortex-A9, 1MB L2, ARM7 AVP, VCP2, VDE/BSE, two display controllers, ISP, EPP, VI, 32-bit EMC, 128-bit memory controller, HDMI/TVO/DSI, IDE/NAND/NOR/USB/SD/SPI/UART/I2C. TRM glossary (pp. 11-12): VCP2 = Vector Co-Processor v2; VDE = Video Decode Engine; AVP = Audio-Video Processor; BSEA = Bit Stream Engine for Audio.
- Nothing in Figure 47 indicates quad-core, companion core, vSMP, 12-core GPU, DDR3 or 2 GB.

## Transcription - Figure 48 (printed p. 55)

Caption: "Figure 48. - nVIDIA ESoC3 main features". Bullets verbatim:

- `1.0 GHz ARM Falcon Cortex-A9 Dual-Core SMP w/ 1MB L2 Cache`
- `Up to 1 GB, x16 or x32 300-333MHz LP-DDR2 or 400MHz DDR2`
- `OpenGL ES 1.1/2.0 3D core with NPOT and full shader programmability`
- `H.264 1080p24 decode/encode`
- `MPEG4 720p30 decode/encode`
- `VC-1 720p30 decode (MPEG2 D1 dec)`
- `12 MPixel Image Signal Processor`
- `ULP audio acceleration - AAC, AMR, WMA, MP3, PCM, SBC, Real, MIDI decode. AAC, AMR, PCM, SBC encode`
- `Dual display (HDMI 1.3, TV-out, LCD)`
- `Peripheral IF : NAND, NOR, USB 2.0, HSI, SPI, UART, SDIO/SD/MMC, , HS-MMC/CE-ATA, EIDE (ATA-5), PCIe, DAP (I2S, AC97), S/PDIF, I2C` (the doubled comma is in the original)
- `AES Crypto`

## Transcription - manual text (printed pp. 54-56)

- p. 54: Daughter Board = main CPU + system FLASH + SDRAM, linked to the Main Board via MXM 2.0 (230 pins). Main features: CPU `nVIDIA ESOC3`; RAM `1 GB DDRII SDRAM`; FLASH `512 MB SLC RAW NAND FLASH`.
- p. 54 Table 46 DB-MB signals: Video In (ITU656) x1; Video Out dRGB 24 bit x1; I2S/I2S TDM x3; SPI x3; USB x3; I2C x2; UART x3; JTAG x1; SDIO (SD-MMC 4/8 bits) x2; IRQ x7; GPIO x9; Ethernet x1. Footnote: when Ethernet is used, USB2 is unavailable.
- p. 56: `1 GByte of DDRII type SDRAM with a bus width of 16 bit`, eight chips of `64 Mb x16 (128 MB)`, Micron DDRII such as `MT47H64M16` in FBGA84. Dedicated high-speed NAND, minimum `512 MByte`, for fast startup. Start-up: uC enables DB power and BIOS via SPI; main CPU boots from FLASH (BIOS NOR or DB NAND).
- p. 15 variant table: CPU `ESOC3 or Tunnel Creek + ConneXt`; DDRII `Total of 1 GB`; NAND `Fast Boot, 512 MB`. The 16 GB managed NAND (Micron MTFC16GEK, pp. 63-64) is separate NAV/data storage, already known.
- Power/reset and thermal paragraphs on p. 56 add no SoC identity information.

## Comparison with known NVIDIA Tegra 2 / Tegra 3 facts

Reference values: [NVIDIA Tegra 2 TRM (2011)](https://www.chiark.greenend.org.uk/~theom/riscos/docs/Tegra2_TRM_DP04508001v01p.pdf); [NVIDIA archived Tegra 2/3 page (2012-05-08)](https://web.archive.org/web/20120508013454/http://www.nvidia.com/object/tegra-superchip.html); [NVIDIA archived Tegra 3 page (2012-05-10)](https://web.archive.org/web/20120510033051/http://www.nvidia.com/object/tegra-3-processor.html); [NVIDIA Tegra 3 launch release (2011-11-09)](https://nvidianews.nvidia.com/news/nvidia-quad-core-tegra-3-chip-sets-new-standards-of-mobile-computing-performance-energy-efficiency); [AnandTech Tegra 3 launch (2011-11-09)](https://anandtech.lostweb.net/show/5072/); [NVIDIA-BMW announcement (2011-01-04)](https://nvidianews.nvidia.com/news/nvidia-gpus-to-be-the-infotainment-centerpiece-across-bmw-s-next-generation-of-cars) (confirms BMW/NVIDIA infotainment, no SoC model).

| Item | Manual (Fig 48) | Tegra 2 (T20/AP20H class) | Tegra 3 (T30 class) |
|---|---|---|---|
| CPU | 1.0 GHz dual-core Cortex-A9 SMP; 1MB L2 | Dual Cortex-A9; original T20 1.0 GHz, 1MB L2; later NVIDIA page lists up to 1.2 GHz | Quad Cortex-A9 + 5th 500 MHz companion (4-PLUS-1); 1.3-1.4 GHz at launch, 1MB L2 |
| Memory | up to 1 GB; x16/x32 300-333MHz LPDDR2 or 400MHz DDR2 | up to 1 GB; DDR2/LPDDR2; later page DDR2-760/LPDDR2-733 | DDR3-L 1500 / LPDDR2-1066; up to 2 GB |
| GPU | OpenGL ES 1.1/2.0, NPOT, shader programmability; core count not stated | 8-core ULP GeForce; OpenGL ES 2.0 | 12-core GeForce; OpenGL ES 2.0; 3x Tegra 2 |
| Video | H.264 1080p24 dec/enc; MPEG4 720p30 dec/enc; VC-1 720p30 dec; MPEG2 D1 dec | 1080p decode/encode; H.264/VC-1/MPEG-4 | 1080p HP at 40 Mbps; H.264/VC-1/MPEG-4; new video engines |
| ISP | 12 MPixel | Primary camera 12 MP; 150 Mpixel/s | Primary camera 32 MP; 300 Mpixel/s |
| Display | Dual display (HDMI 1.3, TV-out, LCD) | 2 simultaneous controllers; HDMI 1920x1080; LCD 1680x1050; CRT 1600x1200 | 2 simultaneous; HDMI 1920x1080; LCD 2048x1536; CRT 1920x1200 |
| NEON | not mentioned | Tegra 2 lacked NEON (AnandTech 2011-11-09); TRM does not mention NEON | Full NEON/MPE on each core |
| Fit | matches T20-era feature set | 1.0 GHz / 400MHz matches original T20 | no: 4+1 cores, 12-core GPU, 2 GB and 32 MP are absent |

## Project production evidence (static; under [extract/](/workspace/carplay-f31-entrynav/extract/))

- [zImage](/workspace/carplay-f31-entrynav/extract/kernel_extract/zImage) from [kernel_130_026_001.img](/workspace/carplay-f31-entrynav/extract/kernel_130_026_001.img): Linux `3.1.10-WR3.0.2ax_standard`; strings include `tegra2_init_sku_limits` x1, `tegra20_i2s` x1, `board_p852` x1, `fuse.tegra_chip_rev`; `tegra3` = 0 and `tegra30` = 0. AFS contains only [snd-soc-tegra20-spdif.ko](/workspace/carplay-f31-entrynav/extract/afs_root/1410191851/app_fs/system/lib/modules/3.1.10-WR3.0.2ax_standard/kernel/sound/soc/tegra/snd-soc-tegra20-spdif.ko).
- `TEGRA_R19064A` is a build-tree prefix in every binary (`/builds/TEGRA_R19064A-2019-02-07_09-41`; 76 string lines in zImage, 2224 matches across extract), not a chip ID. XanderSDK33's Tegra 3 claim rests on this string and the NVIDIA OUI (see [analysis](/workspace/carplay-f31-entrynav/docs/xander-sdk33-analyse-2026-12-24.md)); the NVIDIA OUI only identifies NVIDIA, and the PMC addresses `0x7000E400`/`0x7000E450` are shared by T20/T30.
- EVFS 010_006_019, 130_016_001 and 130_026_001 all contain [libTegra2Renderer.so](/workspace/carplay-f31-entrynav/extract/evfs_root/1608752697/ev_fs/usr/lib/layermanager/renderer/libTegra2Renderer.so). [earlystarter](/workspace/carplay-f31-entrynav/extract/evfs_root/1608752697/ev_fs/bin/earlystarter) loads it; [HmiMain3D](/workspace/carplay-f31-entrynav/extract/appdirs/hmi/bin/HmiMain3D) contains `Candera::Tegra2OesFrameBufferObject`, `...ImageSource`, `...RenderTarget`. No `libTegra3Renderer` was found.
- Official ELFs (66 in UPD07041/44/52; see [hardware.md](/workspace/carplay-f31-entrynav/docs/hardware.md)) are ARMv7-A Cortex-A9, VFPv3-D16, no NEON tag. This is consistent with T20 (AnandTech: Tegra 2 lacked NEON; Tegra 3 added MPE), but absence of a NEON tag alone is not proof.
- The owner's F31 reports SW 130.026.001; these reference extracts are 130_026_001. This report did not inspect the physical unit.

## New vs already known

- Already known: the FCC text named `nVIDIA ESoC3`, 1 GB DDRII, 512 MB SLC raw NAND, eight `MT47H64M16`, optional 16 GB `MTFC16GEK`, and the `Tunnel Creek + ConneXt` alternative, but its figures were missing; zImage/EVFS showed T20 strings and `libTegra2Renderer`; XanderSDK33 asserted Tegra 3; the Chinese teardown repeated "nVIDIA ESOC3".
- New from this PDF: Figure 47 is the Tegra 2 block diagram; Figure 48 gives explicit cores/clock/cache (1.0 GHz dual-core, 1 MB L2), memory options, codec ceilings, 12 MP ISP, dual display, AES, and the full peripheral list; Table 46 gives DB-MB signal counts. Storage capacities are not new.
- Combined result: the RFQ figure and the production T20 strings agree. The "ESoC3 vs Tegra 3" conflict is resolved in favor of a dual-core Tegra 2-class part; the remaining question is the exact SKU/bin, not the core count.

## Open items

- Chip marking/die photo under the VCM heatspreader, or RCM USB PID: `0955:7820` = T20 vs T30-family `0955:70xx/73xx` (the T20 path is not a classic Fusee-Gelee target, so a recovery attempt has different risk). Exact SKU remains open: T20 vs T25 vs AP20H; Figure 48's 1.0 GHz/400MHz points to original T20 class.
- Whether this specific target unit matches the RFQ and 130_026_001 reference (owner F31 reports 130.026.001; physical RAM/NAND and chip are unmeasured). Production/BOM revisions and the alternative Tunnel Creek option are not excluded by one RFQ.
- No public NVIDIA definition of "ESoC3" was found; the manual is internally inconsistent (header Rev 1.00 vs cover Revision 6.00; ESoC vs ESoC3).
- Actual H.264 profile/level/frame-rate support on this unit, OpenMAX integration, memory bandwidth and display-layer integration are unproven; the advertised 1080p24 does not guarantee 1080p30/720p60.
- No public board reference ties EntryNav HWEL variants to a specific SoC; the field evidence includes 4 GB eMMC units while the RFQ's 16 GB NAV eMMC is separate, so memory/BOM variants remain possible.

## Implications for H.264 decode / display / CarPlay

- Hardware H.264 decode is advertised at 1080p24 and the stock stack ships NVIDIA OpenMAX H.264 plus a GStreamer adapter (per project static analysis). VDE offload means the dual 1 GHz A9 should not have to decode in software; this is favorable for CarPlay.
- Do not assume 1080p60, 720p60, HEVC/VP9 or 4K. The printed ceiling is 1080p24 H.264; a 720p30-class CarPlay stream fits, but negotiate conservatively and measure. Profile/level and high-frame-rate behavior need a bench test.
- Display: two controllers and HDMI 1.3/TV-out/LCD are SoC capabilities, not extra car ports. EntryNav uses one 24-bit dRGB link to the APiX2 serializer (per project) and the HUD via SPC5668/MOST; CarPlay must be composed into the existing CID through X11/EGL/ILM. `libTegra2Renderer.so` and the `Tegra2OesFrameBuffer` classes are the concrete integration surface. GLES 2.0 is enough for scaling/overlay; no GLES 3.
- Constraints: 2 x 1.0 GHz A9, 1 MB L2, 1 GB RAM, 16-bit DDR2 and (per public Tegra 2 vs Tegra 3 comparison) no NEON. Use hardware decode, keep buffers small and avoid software decode. 1 GB RAM and 16-bit memory bandwidth are the main concurrency risks for stock HMI + CarPlay.
- ISP/CSI and MPEG4/VC-1 decode are present but irrelevant to CarPlay; AAC/PCM audio acceleration is sufficient; the Apple authentication chip is an external I2C part, not part of this SoC.
- Target the T20 baseline. If a unit proves to be Tegra 3/T30, it would have more CPU/GPU headroom, but the production evidence (T20 strings plus `libTegra2Renderer`) supports planning for any EntryNav 1 CarPlay path around the dual-core Tegra 2-class SoC.
