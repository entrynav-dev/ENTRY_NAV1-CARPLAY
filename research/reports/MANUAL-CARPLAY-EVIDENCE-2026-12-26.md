# Manual evidence: Apple auth chip, USB path, CarPlay scope (2026-12-26)

## Source and method

- Original `/workspace/tmp/entrynav-manual/manual.pdf`, SHA-256 `9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d` (matches input), 146 PDF pages, numbered 1/145 to 145/145.
- Identity: "BMW Entry Nav Head Unit RFQ", Magneti Marelli, Ref. BMW_LH_HU_Entry_Nav, 22/05/2015, header "Rev level: 1.00", revision history issue 6.00 ("Wi-Fi deleted", 22/05/2015). It is a preliminary proposal ("contents and solutions need to be checked and/or discussed with the BMW technical team", p8), not a production measurement.
- Method: text search of all 146 pages for Apple, iPod, iPhone, CarPlay, iAP, MFi, DRM, auth/authentication; native-resolution inspection of Table 5 (p16), Figure 35 (p39), ESoC3 figures (p55) and USB Figure 73 (p83). Printed and PDF page numbers are equal; p146 is empty.

## Direct hits

- p16, Table 5 row: `iPOD | DRM Chip | HU x | DB x | MB - | MMB - | PB - | HU_HWAPPLEAUTH: Apple Authentication-Chip`.
- p17 legend: "x = Base; o = Option; v = Variant; a = Alternative; HU = Head Unit; DB = Daughter board; MB = Main board; MMB = Multimedia board; PB = Power board".
- p39, Figure 35 "HU Block Diagram": green box "Apple aut. chip", bidirectional line "I2C" to "Logic core ESoC3". Legend: "The gray boxes are optional and are NOT present on the basis product offered." The Apple box is green, not gray.
- p96 "DRM_I-Q" is the Digital Radio Mondiale / HD Radio I/Q bus of the base radio schematic (Figure 88), not Apple DRM.
- No "CarPlay", "iPhone", "iAP1", "iAP2", "MFi", "AirPlay" or "FairPlay" in extractable text. "iPod" appears only in the p16 row. The only visual "Apple" label found is in Figure 35; the only extractable-text "Apple" hits are on p16. No other figure caption or text mentions Apple/iPod.

## What Table 5 and Figure 35 show

- Base vs optional: in this 2015 RFQ the Apple auth chip is BASE. Table 5 puts `x` (Base) in the HU and DB columns; Figure 35 draws it as a non-gray box. Two independent indicators agree.
- Name caveat: the row carries feature code `HU_HWAPPLEAUTH`. The `HU_HW...` prefix also appears on options (HU_HW2USB, HU_HW3USB, HU_HWNOFOT), so the name alone looks option-like. It is not an option row in this table. Since this is a proposal, not a BOM, verify the real board before treating base population as a fact.
- Attachment: I2C connects the chip block directly to the Logic core ESoC3 (nVIDIA ESoC3), not to the MPC5668G secondary microcontroller. No bus index, 7-bit address, part number, ACP version, driver name or firmware version is given. The generic ESoC3 diagram (Figure 47, p55) lists "I2C x4", but neither figure says which controller is used.
- Location: Table 5 marks the chip in the HU and DB columns, implying the daughter board. Figure 35 is a connection diagram without a PCB boundary on the I2C link, so the exact PCB side is not independently proven by the figure. The DB-MB connector carries two I2C lines (Table 46, p54), consistent with either an on-DB chip or a routed I2C.
- The manual is hardware-only in chapter 4; it contains no CarPlay/iAP protocol section and no statement that the chip is wired to a USB port.

## USB and iPod path

- Section 4.15, p83, Figure 73: the Logic Core Board provides up to three USB 2.0 host ports with integrated PHY. USB1 and USB2 go to external connectors through two MAX16943E transceivers; USB3 is only for NAD. Figure 35 shows USB1/USB2/USB3 each reaching the ESoC3 over USB.
- Table 5 and 4.1.9-4.1.11 (p37-38): USB1 customer port is base, USB2 optional (`HU_HW2USB`), USB3 optional for NAD (`HU_HW3USB`); 3x USB 2.0 host controller is base (HU and DB); connectors are on the main board.
- Table 46 note (p54): "when the Ethernet interface is used the USB2 interface is not available." Base 100 Mbit Ethernet and USB2 conflict at the architecture level. The DUB-E100/AX88772B bench uses USB1, not built-in Ethernet, so this does not directly break that setup; it does argue against assuming USB2 always coexists.
- The iPod/iPhone data path is a USB host port (USB1 on a base unit); authentication is a separate I2C Apple chip. The manual does not say which USB port the stock iPod stack uses, or whether the chip is required only for DRM/iAP or also for mass storage.
- ESoC3 context: Figure 47/48 (p55) shows dual Cortex-A9, H.264 1080p24 decode/encode and USB 2.0/USB OTG on the SoC. This is generic RFQ SoC data, a consistency check for H.264 assumptions, not a CarPlay proof.

## Comparison with existing claims

- `docs/hardware.md` and `references/fcc/README.md` say the Apple Authentication-Chip is in the base table: confirmed by p16 and the legend; Figure 35 adds a second base indicator.
- The same files say figures are missing from the text extract: true for the extract; the original PDF has Figure 35 as a raster JPEG on p39, now inspected. The FCC text file still has no figure content.
- "Chip/address/bus unmeasured on the concrete unit": still true. The manual now establishes the architecture-level bus (I2C to ESoC3); it gives no bus number, address, part or population measurement.
- UPD07041/44 findings (`libApple_plugin`/`libBMWiAP`, iAP1 lingos, `DRM_DEVICE=/dev/i2c-0`, `COMMAND_CHANNEL=hidraw`, `APPLE=YES`, tegra-ehci USB names): consistent with an ESoC3-hosted I2C Apple chip and ESoC3 USB host ports. The manual does not prove `/dev/i2c-0` maps to that chip, nor the address, nor that these 2018/2019 packages match the 2018 EU unit.
- UPD analysis (no CarPlay/iAP2/AirPlay/FairPlay strings; no CarPlay conclusion): still valid. This manual has no CarPlay, iAP or iPhone statement and does not strengthen an iAP2/CarPlay support claim.
- `carplay-en1/README.md` (HAL never run on a head unit; upstream EntryEvo ACP defaults to `/dev/i2c-0`, `0x10`): the topology is consistent with an i2c-0 style path; the `0x10` default comes from EntryEvo notes, not this manual. No address or ACP version is confirmed.

## New, and still unproven

- New: Figure 35 adds the missing hardware topology (Apple auth chip -> I2C -> nVIDIA ESoC3) as a base, non-gray block. This was absent from the FCC text extract and from project docs at figure level.
- New: Figure 73 adds external USB topology (USB1/USB2 via MAX16943E, USB3 NAD-only); Table 46 adds the Ethernet/USB2 coexistence caveat.
- New: the `HU_HWAPPLEAUTH` code vs `x=Base` tension is recorded as a verification item, not a reason to call the chip optional. Mixed document dates (2009-2015) and proposal status are recorded with the PDF hash.
- Unproven: population and board revision of the owner's 2018 EU unit; chip part/ACP generation; I2C bus number, 7-bit address, Linux node, driver ownership and permissions; whether the stock iPod stack, iAP1, iAP2 or CarPlay uses the chip; whether any CarPlay/iAP2 software exists on the unit.
- Unproven: simultaneous iPhone plus DUB-E100/AX88772B on available ports (USB1 base, USB2 optional, USB3 NAD-only); CarPlay display, audio, touch, OMX/H.264 and iAP2 on real EntryNav 1 hardware.

## Impact on bench, HUTR=0 and qemu tests

- Bench: the RFQ raises the prior that the Apple chip is present, so an ACP probe on a real unit is justified. Do not hardcode i2c-0/0x10: probe all I2C adapters read-only (upstream probes 0x10 and 0x11) and confirm topology with board inspection and dmesg. HUTR/FLIC is access-related and is not changed by this manual.
- Port planning: on a base unit only USB1 is a customer port; USB2 is optional and USB3 is NAD-only. Budget for a hub or verify a second customer port before assuming network adapter and iPhone can coexist. The built-in Ethernet/USB2 footnote is a separate mux caveat.
- qemu/host: no qemu run can validate the Apple chip path without a modelled chip; current tests correctly stop at missing `/dev/i2c-0` and prove startup, screen selection and expected auth failure only. `test_acp_host` remains a logic test against a fake chip. No installer or carplay-en1 code change follows; keep bus/address configurable (`--acp-bus`/`--acp-addr`) and treat the I2C topology as design evidence, not a unit measurement.
- CarPlay scope: nothing in this manual supports iAP2, AirPlay, FairPlay or CarPlay. The only Apple evidence is an iPod-era DRM/auth chip for the stock iPod path. CarPlay success still needs separate software and hardware proof on the owner's unit.

## Provenance limit

This is the 2015 Magneti Marelli RFQ for EN2/Entry Nav ("Technical_Specifications_EN2", 22/05/2015), a proposal with "preliminary issue" language, not a measurement, teardown or service record of the owner's 2018 EU F31 EntryNav 1. All statements about base/optional, bus attachment and chip presence are evidence about the proposal only until verified on the actual unit. This specification does not claim CarPlay or iAP2 support.
