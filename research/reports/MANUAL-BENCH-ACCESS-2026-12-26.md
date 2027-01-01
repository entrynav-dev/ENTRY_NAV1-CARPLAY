# Manual bench/access findings - F31 EntryNav 1

Date: 2026-12-26. Task: task-18. Research only; no code, docs or hardware changed. ASCII output.

## Bottom line

- The manual is an RFQ/proposal, not a production harness drawing: "BMW Entry Nav Head Unit RFQ", 22/05/2015, ref. BMW_LH_HU_Entry_Nav Rev 1.00, 145 pages. Pin tables are explicitly proposals ("final pin assignment will be fixed upon agreement with customer"); fuses, termination and BOM items are repeatedly "to be confirmed for B Sample".
- The 40-pin Fakra proposal exposes KL30B (A12), KL31 (A16), CAN HS (A10/A13), RAD_ON (A9), Ethernet 100BASE-TX (C1/C2/C7/C8) and an optional debug UART (A11 RX, A14 TX). The UART goes to the secondary MPC5668G MCU through a MAX3221E RS-232 transceiver, not to the nVIDIA logic core.
- The Linux/logic-core side has 3 UARTs and 1 JTAG only on the internal 230-pin DB-MB (MXM 2.0) board-to-board connector. No pinout, header, test point or physical location is published. The logic core and the Apple authentication chip remain hidden in this manual.
- No real-hardware claim is made here. `[M]` manual proposal, `[P]` FCC internal photos (RX2EN2, 2015), `[X]` XanderSDK33 F31 report, `[D]` current project docs.

## Source and evidence status

- Supplied PDF: `/workspace/tmp/entrynav-manual/manual.pdf`, SHA-256 `9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d`, 146 PDF pages / 145 numbered pages. Text extract: `references/fcc/RX2EN2_Technical_Specifications_EN2.txt`. Renders: `/workspace/tmp/entrynav-manual/allpages/pNNN.png`. Document history: Rev 1.00 first issue 19/06/09; Rev 6.00 22/05/2015, "Wi-Fi deleted"; cover dated 22/05/15; every footer reads "Magneti Marelli property".
Sources for the tags: `[P]` `references/fcc/photos/README.md` (seen on p3/p6); `[X]` `docs/xander-sdk33-analyse-2026-12-24.md`; `[D]` `docs/hardware.md`, `docs/pruefplan.md`, `docs/flic-stock-2026-12-25.md`.

## Connector and pinout findings (proposal `[M]`)

### 40-pin Fakra radio connector (P1, Molex coding 0-1241768-2)

Manual pp. 28-30. The table has sides A (16 pins), B (12), C (12), 40 total. Access-relevant subset:

| Pin | Signal | Direction | Notes |
|---|---|---|---|
| A9 | RAD_ON | Output | High-side switched supply/mute, controlled by uC and timers; 500 mA max |
| A10 | HS CAN+ | I/O | High-speed CAN, differential + |
| A11 | UART_RX | Input | "Debug UART interface RX"; proposal only |
| A12 | KL30B | Input (I) | 12 V battery switched supply; off 1-30 min after engine off |
| A13 | HS CAN- | I/O | High-speed CAN, differential - |
| A14 | UART_TX | Output | "Debug UART interface TX"; proposal only |
| A15 | Not Used | - | Spare pin |
| A16 | KL31 | Ground | Main ground power |

- Side B: speaker outputs B1-B8, CVBS1/CVBS2, MIC1, Tel LF, Tel Mute. Side C: 100BASE-TX on C1 (TX+), C2 (RX+), C7 (TX-), C8 (RX-), C9 (100BASEt_OnOff), plus MIC2/AUX.
- The FOT is inserted inside this same 40-via Fakra connector and linked by pigtail to the optical transceiver on the Main Board (p. 31). FOT pinout: 1 FOT_TX, 2 FOT_RX.
- Mechanical position: Figure 20 (p. 28) shows the rear panel; the red 40-pin Fakra block sits centre-right between the black HSD connector stack (right) and the antenna/HSD connectors (left/centre). Figure 22 (p. 30) is a cavity view, not a harness drawing. No rear/underside photos, removed shields, schematic PDF or DB-MB pinout are in the manual; Figure 49 is only a connector drawing.

### Separate HSD connectors (all on Main Board)

USB pinout, Tables 32-34 (pp. 37-38): 1 GND, 2 Data-, 3 Vcc +5 V, 4 Data+, housing GND. 5 V/700 mA in these tables; Table 5 says 5 V/750 mA.
- USB1: coding B, white, base (`x`), customer port, MAX16943E protection.
- USB2: coding C, blue, option (`o`), HU_HW2USB, customer port, shares DB-MB path with Ethernet.
- USB3: coding E, green, option (`o`), HU_HW3USB, NAD / Combox-green communication only.

- Note at p. 54: "when the Ethernet interface is used the USB2 interface is not available". Do not assume all three ports exist on a production unit.
- LVDS/CID connector P3 is a separate 6-pin Rosenberger HSD hybrid, coding D, bordeaux violet. Table 30 (p. 36) prints duplicate/contradictory signal names (SDOUT+ twice, SDIN- twice); it is not a verified display pinout. Pins 5/6 are Pwr CID+ / Pwr CID-.
- No front bezel connector in this proposal (p. 28).

### Internal DB-MB connector (logic core interface)

Manual pp. 54-57. The Daughter Board (DB, "Logic Core") is a separate PCB carrying CPU, RAM and NAND, connected to the Main Board by a 230-pin MXM 2.0 board-to-board connector (Figure 49). Signals listed at the connector:

`1 Video In (ITU656); 1 Video Out dRGB 24 bit; 3 I2S/I2S TDM; 3 SPI; 3 USB*; 2 I2C; 3 UART; 1 JTAG; 2 SDIO (SD-MMC 4/8 bits); 7 IRQ; 9 GPIO; 1 Ethernet*` (`*` Ethernet and USB2 mutually exclusive).

No pin number, signal assignment, test point or board coordinate is given for these 3 UARTs or the 1 JTAG.

### Ethernet, CAN, FOT

- Ethernet: 100 Mbit Fast Ethernet, base (`x`), IEEE 802.3u; 100BASE-TX differential pairs on Fakra side C; OnOff input C9. Proposal LAN filter is Delta LFE8505T, 16-pin (p. 81). The manual never uses "OABR" or "BroadR-Reach"; it describes TX/RX pairs with magnetics. Treat the forum "OABR" label in `docs/hardware.md` as a separate report, not a manual finding.
- CAN: CAN HS, base (`x`), up to 1 Mbit/s, NXP TJA1041 transceiver, CAN wake, default 120 Ohm termination to be agreed on B samples (pp. 65-66). CAN activity is a wake source.
- FOT: option/variant (`o/v`), HU_HWNOFOT; Tyco 5-09603284 pigtail, Avago ODIN_MOT4_02 FOX / ODIN_MOR4_02 FOR, 3V3 standby; FOX powered down in standby, FOR monitors status (pp. 71-74). Wake via MOST requires a populated FOT and an optical ring.

## Power, wake and startup findings

- Supply range (Table 36, p. 40): KL30B 6.5-16 V full operation; 6.5-18 V short overvoltage no damage; overvoltage recognition at 16 V (audio mute, RAD_ON off); undervoltage at 9 V (audio mute, MOST error storing); low-voltage release at 6.5 V; wake recovery at 7 V.
- Input protection: Minifuse in the main connector, typical 15 A (to be confirmed on B sample), absolute maximum current estimate 12.5 A at 12 V (pp. 40, 47-48).
- Current estimate (Table 42, p. 47): MB+MMB+DB max average at 6.5/9/12/14/16 V = 8/6/4.5/3.8/3.4 A; power amplifier max current = 0.3/6/8/7/6 A. Sum at 12 V = 12.5 A. These are estimates, include audio load and are not measurements.
- Wake (pp. 41-43, 48): after KL30B is on, wake sources in the proposal are CAN, MOST activity, or CD insertion. Buttons/eject are not managed by the proposal. Terminal R / Terminal 15 are not wired to the HU in this proposal; their state is expected over CAN or MOST. "No Terminal R nor Terminal 15 (KL15) are monitored by HU".
- Modes: Mode 0 Sleep (KL30B active at least 1 minute; wake blocks supplied); Mode 1 Wakeup; Mode 2 Master (Timer1 20 s default, Timer2 15 s default); Mode 3 Application; Mode 4 Clamp 30; Mode 5 telephone delay; Mode 7 PowerDown (mode 0 within 5 s, restart requires KL30B plus CAN/MOST terminal state); Mode 9 Sleep-Delay (p. 41-43).
- Sleep target: <=400 uA total at 25 degC/12 V, reached within 45 s after shutdown (pp. 48-49). Table 38 also says ">100 uA is necessary"; that wording is inconsistent with the <=400 uA target. Treat both as proposal text, not measured values.
- Startup sequence (pp. 56-57): (1) MB uC wakes from sleep or KL30B; after reset it enables Logic Core power (BIOS via SPI), enables/configures MOST and CAN, handles early gateway traffic; (2) main CPU boots from FLASH (BIOS NOR or DB NAND); (3) system awake, full OS and applications are loaded at runtime from DB NAND and/or MB managed NAND.
- DB power and reset are controlled by the Main Board: DB receives 5 V from MB; local rails are derived on the DB; all DB resets are OR-wired with a control signal from the MB uC (p. 56). A bench cannot assume the DB boots from a standalone 5 V feed.
- Functional timing requirements quoted from BMW DOC404 (p. 57): rear camera within 1 s, PDC audio 2 s, entertainment audio 5 s, MMI usable 8 s, navigation 10 s, telephone/online/iSpeech 15 s. These are requirements, not measured startup times.
- Fan/thermal: fan is controlled by the MB uC via PWM, speed measured by input capture; thermal sensor read by uC 10-bit ADC. Fan target is 12 V, 40x40x10 mm, up to 8000 rpm, 3-wire (red +, black -, blue speed). Thermal management can reduce fan speed/volume or shut unused blocks off (pp. 51-53, 61). Fan and thermal sensor are base (`x`) in Table 5.

## Mechanical / exploded-view findings

- Figures 6-19 (pp. 19-26) are CAD illustrations, not photos. The HU is 1-DIN, no front panel, weight about 1.5 kg; outer dimensions follow BMW CAD PF17705; rear connectors are outside that volume.
- Exploded view Figure 8 (p. 20) labels: top cover, CD reader, central part, fan, CD slot guidance, power board, daughter board, multimedia board, mother board, silver box.
- Subassembly groups: A = silver box + mother board + daughter board (Figure 17); B = central part + fan + multimedia board + power board (Figure 18); C = A + B (Figure 19). The power board sits on the rear heat sink; the motherboard is the large floor PCB; the daughter board sits on the motherboard and carries the logic core; the multimedia board is a vertical optional board.
- Figure 12 (p. 22) shows the Fakra/HSD connector row along one motherboard edge and the smaller daughter board over the MB. Figure 35 (p. 39) places the Fakra edge connector on the left; the logic core (ESoC3) in the centre; the Apple auth chip, CD, GPS, BT, USB3/2/1, Ethernet, SD reader, accelerometers, CAN HS, RS232, RAD_ON, display power and main power around it.
- Figure 35: the Apple authentication chip is drawn on an I2C link to the logic core and is not shaded optional; Table 5 lists it as base (`x`) on HU and Main Board. No part number, bus address or physical placement is given. The Xander report has no Apple-chip location either. `[P]` photos p3/p6 show no Apple or MFi marking, only a covered area and an unreadable QFN.
- Logic core visibility: Figure 47/48 (p. 55) shows the ESoC3 block diagram (dual Cortex-A9, DDRII/DDR2, NAND, USB, UART, JTAG etc.), but no board layout. In the two 2015 FCC photos of the mainboard, two buckled metal shields cover the relevant area and were not opened. `[P]` No ESoC3, DDRII, NAND, eMMC or Apple chip is directly visible there. `[X]` reports a plug-in NVIDIA VCM under a heat spreader; its connection and pinout are not published.
- Schematic-only test points: the CAN application schematic (p. 66) names TP121/TP134/TP137/TP169/TP170/TP173/TP182/TP367/TP375 on nets such as CAN wake/STB/EN and CANH/CANL; the uC reset schematic (p. 61) shows PB1000 "DEBUG" / net DEBUG into the reset circuit. These are reference-schematic labels, not a PCB test-point map. No UART, JTAG or boot-recovery pad is shown in any mechanical or layout view.
- No rear/underside board photos, no removed shields, no schematic PDF and no connector pinout for the DB-MB are in the manual package. Figure 49 is only a connector drawing.

## Base vs optional at a glance (Table 5, pp. 16-17; legend x=base, o=option, v=variant, a=alternative)

| Function | Proposal status | Bench meaning |
|---|---|---|
| CAN HS, Ethernet 100 Mbit, USB1 customer, Apple auth chip, fan, thermal sensor | Base (`x`) | Expected access/feature set |
| MPU/secondary MCU MPC5668G, 512 MB SLC NAND on DB, 1 GB DDRII | Base (`x`) on DB | Logic-core contents, not directly exposed |
| UART interface (log/trace, MAX3221E at Fakra A11/A14) | Option (`o`), HU_HW? not named | Do not assume populated; RS-232 levels if fitted |
| USB2 customer HSD | Option (`o`), HU_HW2USB | May be absent; conflicts with Ethernet |
| USB3 / Combox-green NAD | Option (`o`), HU_HW3USB | Not a general customer USB port |
| MOST controller and FOT transceiver | Option/variant (`o/v`), HU_HWNOFOT | MOST wake/ring unavailable if FOT absent |
| Apple Authentication-Chip (HU_HWAPPLEAUTH) | Base (`x`) in Table 5; I2C to ESoC3 in Fig. 35 | Expected on MB, but not located by manual/photos |
| GPS receiver | Table 5 says base (`x`); section 4.1.5 says "optional GPS functions" | Resolve per actual unit; do not assume |

## Conflicts and gaps versus current docs

- Manual `docs/hardware.md` already records the RFQ status and UART finding. This pass adds: exact 40-pin A/B/C pin map, Ethernet 100BASE-TX pair mapping and OnOff pin, USB HSD pinout/coding, DB-MB 230-pin MXM 2.0 and its 3 UART/1 JTAG count, startup sequence, wake constraints, current ranges, fan/thermal behavior, and CAD board locations. The manual does not state a UART baud rate, console login, JTAG voltage, debug protocol, RCM strap, boot mode pin or PCB test-point coordinates; such values require measurement.
- Proposal vs observed hardware: LAN filter manual Delta LFE8505T, `[P]` p5 Pulse HX1188NL, `[X]` Pulse HM11PNL; secondary MCU manual MPC5668G vs `[X]` SPC5668GVMG; managed NAND manual 16 GB MTFC16GEK for NAV vs `[X]` ~4 GB Toshiba eMMC; Apple chip base in proposal/I2C in Fig. 35 but unlocated in photos; logic core DB vs `[X]` removable VCM. None of the manual part numbers is a production BOM fact; read capacity/revision from the actual unit.

## Practical bench checklist additions (beyond existing docs)

1. Before power: record the unit's HWEL/SWFL/part label; assume everything in this manual is proposal until that unit confirms it. Do not power from the vehicle harness while probing.
2. Build or buy a labelled 40-pin Fakra breakout. Verify cavity sides A/B/C against Figure 22 and follow the proposal table only as a hypothesis. Label A11/A14 as "optional RS-232 debug, TTL adapter forbidden"; label A12 12 V and A16 GND. Check continuity unpowered before connecting a PSU.
3. Power supply: regulated 12.0 V, current-limited; wire KL31/GND first, then KL30B. Budget 5 A continuous for a headless baseline (4.5 A MB/MMB/DB estimate) and up to 12.5 A peak only if audio loads are connected. Protect with the connector's minifuse. Verify voltage at the HU pins, not only at the PSU.
4. Wake path: KL30B alone is not sufficient for full boot. Plan a CAN source (TJA1041, CAN HS, 120 Ohm termination if the bench is the end node) and, if FOT is fitted, a MOST ring. Terminal R/15 must be supplied as CAN/MOST messages; there is no KL15 wire in this proposal. No button wake.
5. UART: first verify RS-232 presence/levels at A11/A14. If fitted, use a USB-RS232 adapter (cross TX/RX, common ground), not a bare 3.3 V USB-TTL adapter. Expect MPC5668G log/trace, not Linux. Sweep common baud rates only after proving the transceiver and pin mapping. If only TTL is available, measure and level-shift before connecting.
6. Internal access: do not probe the DB-MB connector without a pinout. If opening the unit, document shield screws and take high-resolution photos before/after; use ESD protection. DB-MB carries 3 UART and 1 JTAG, but probing the 230-pin connector live risks shorting the logic core. No boot-recovery header or UART test point is documented.
7. Apple chip: expect it on the Main Board/I2C path per proposal, but do not assume an address or bus. A blind I2C probe should wait for a controlled boot and a recovery plan. Record all readings as hypotheses until correlated with `libApple_plugin`/I2C tests.
8. Ethernet: treat it as 100BASE-TX with magnetics on Fakra side C, not OABR, until the unit proves otherwise. C9 (Ethernet OnOff) may need a defined level. USB2 and Ethernet are mutually exclusive at the DB-MB interface, so test USB1 for the DUB-E100/AX88772B path and do not expect USB2 to coexist.
9. Fan/sheath and instrumentation: keep the fan and thermal path intact for runs longer than a brief boot. The 8000 rpm fan is 12 V/3-wire and controlled by the uC; missing fan/tach can trigger thermal throttling or source audio mute. Log KL30B voltage/current, CAN frames, UART (if fitted) and time from KL30B to first CAN/display/audio milestones. The 1/2/5/8/10/15 s figures are requirements, not measurements; Mode 2 timers are 20 s/15 s and sleep target allows 45 s.
10. Cold/start/sleep cycles: test KL30B off/on, CAN wake, CD insertion (if drive present), and (if FOT) optical ring interruption. Confirm that removing CAN/MOST returns the unit to a low-current state; never leave an open MOST ring or floating CAN bus unattended. Document every deviation between this RFQ and the physical unit in the bench log.

## Explicitly still hidden

- Logic core board: known only as the CAD daughter board above the motherboard; no production photo of the bare board, no shield-off view, no DB-MB pinout. Apple chip: base in the proposal and I2C-linked to the logic core, but not physically located or identified on any board photo; no address or access procedure. Linux UART/JTAG: present only as signal counts at the internal 230-pin MXM connector; no pin number, header, test point or documented debug access. Boot recovery / RCM strap / UART boot mode: absent from this manual; any Tegra RCM path is external report-based inference, not a manual finding.
