# Manual Identity and Provenance 2026-12-26

**Verdict.** The PDF is the exact content-addressed file behind the project's fccid.io URL (SHA-256 matches the URL path) and the same document as the existing text extract. It is an **EN2-labeled Magneti Marelli RFQ/proposal**, content revision **6.00**, issue date **22/05/2015**, not a production specification. It is **not listed among the official FCC exhibits for RX2EN2**. It cannot establish the generation, hardware, options, Wi-Fi state or pinout of the owner's 2018 F31 EU unit.

## Artifact and metadata

| Field | Value |
|---|---|
| File | `/workspace/tmp/entrynav-manual/manual.pdf`, 3,668,500 bytes |
| SHA-256 | `9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d` |
| PDF | 1.6, 146 pages, 595 x 842 pt (A4), page numbering 1/145 to 145/145 |
| Title / author | `Technical_Specifications_EN2` / `nicola scartapacchio` |
| Creator / producer | `PDFCreator Version 1.6.1` / `GPL Ghostscript 9.06` |
| Creation / modification | 2015-06-10 19:07:30 +02:00 / 2015-08-19 18:07:44 -03:00 (XMP agrees) |
| Encryption | Standard V2 R3, 128-bit RC4, opens without password; `/P -60` restricts modify/copy/annotate |
| Structure | no PDF outline/TOC entries, no attachments, annotations or forms |
| Images | 270 placements / 123 unique images; 145 are the repeated header logo; 124 non-logo placements on pages 1-145 |
| Label data in PDF | no FCC ID, no RX2EN2, no product label; "EN2" only in the cover title; ANATEL image on p146 |

## Cover, title, revision and structure

- Running header (pages 1-138): `BMW Entry Nav Head Unit RFQ`, `Date: 22/05/15`, `Ref.: BMW_LH_HU_Entry_Nav`, `Rev level: 1.00`. Footer: Magneti Marelli property notice and `N/145`.
- Cover title: `BMW Entry Nav - Head Unit EN2`. Title block: `Filename: technical_specifications`, `Date of issue: Friday, 22rd May 2015` (typo in original), `Revision level: 6.00`, `Number of pages: 145`, `Document prepared by Magneti Marelli - HU core team`.
- Revision history p2: 1.00 19/06/09 preliminary; 2.00 30/10/09; 3.00 14/01/10; 4.00 01/02/10; 5.00 03/02/10; **6.00 22/05/2015 "Wi-Fi deleted"**. There is no later revision, withdrawal or supersession in the file.
- Two revision fields are printed: the title block and revision history say **6.00**; the running header says **1.00** on every page. Both are real; the header value is not reconciled in the document.
- Pages 139-145 carry an additional `Technical Proposal` header and `Date: 30/10/09` (the v2.00 date) while still showing `RFQ`, `Rev level: 1.00` and footers 139/145-145/145. This is an internal date/header inconsistency, not a second document.
- Table of contents pp3-6: 1 Introduction (p8), 2 Head Unit Architecture (p12), 3 Mechanical Description (p19), 4 Hardware Architecture (p28); chapter divider pages 7, 11, 18, 27. Section 4.32 EMC Concepts is on p144; p145 says `End of document`.
- RFQ/proposal status is explicit on p8: "Magneti Marelli Electronic Systems proposal to develop and industrialize..." and "intended to be considered as preliminary issue; contents and solutions need to be checked and/or discussed with the BMW technical team." Page 29: "the final pin assignment will be fixed upon agreement with customer." Page 28: no front bezel in this proposal. Page 8 notes NDA-restricted datasheets are not included.
- The property/anti-distribution footer appears on all 145 numbered pages. No FCC, RX2EN2, EN1 or revocation wording occurs in the text layer; `Wi-Fi` occurs only once, in the p2 revision history.

## Text extract compared with the PDF

- Reference extract: `references/fcc/RX2EN2_Technical_Specifications_EN2.txt`, 196,695 bytes, 3,678 lines, SHA-256 `53ce27cdd836842fb4bf208a222a07fbec061902eee15dc3a7741e7670ee1d7b`.
- It is the **same document**: Jina's `URL Source` is the same content-hash URL; all 145 page markers are present; every 80-character chunk of the PDF text layer on pages 1-145 was found in the extract; all 86 Figure and 27 Table caption references match. The extract's doubled heading characters (`BBM MW W...`) are Jina artifacts, not PDF content.
- Missing from the extract: **all graphics** (figures, block diagrams, connector and pinout drawings, mechanical/exploded views, plots, photos); captions exist but the image content does not. This includes the ESoC3/block-diagram, UART (MAX3221E) schematic and connector figures the project previously marked as not recovered.
- **Rasterized body text on p133-134:** section 4.21.4 `CDM-M10 Vibration` has body, test conditions and plots only as two large images (558x671 and 549x720 px). The text layer contains only the heading and boilerplate; the extract therefore also lacks this section's body. This is a text-layer gap, not a missing figure only.
- **p146:** image-only Portuguese ANATEL homologation notice after `End of document`. No text layer, no header/footer, not counted in 1/145-145/145. It shows the ANATEL logo, generic homologation text, placeholder code `XXXX-AA-FFFF`, barcode `(01) 07898381761060`, and no model/serial. It does not identify this unit or prove its homologation.
- Also absent from the extract: PDF metadata, encryption/permissions, the fact that only 145 of 146 pages are numbered, and the p133-134 raster issue. No substantive text-layer text of the 145 numbered pages is absent.

## Provenance: project URL vs FCC filing

- The project's URL `https://fccid.io/m/9f4f94e9196ea80229d33ede904fec45493c609d7cd897c88cb2ddf79da79a9d.pdf` is content-addressed by exactly this SHA-256; the workspace copy matches it. So this is genuinely the file the project notes reference. A Scribd mirror is `https://www.scribd.com/document/647946071/Manual-para-referencia-EN2`.
- Official RX2EN2 record: FCC ID `RX2EN2`, grantee Marelli Europe S.p.A., product code `EN2`, Equipment Class "Bluetooth Module" (Part 15 DSS), application 2015-07-14, grant/final action 2015-07-16, Original Equipment. The official FCC EAS exhibit summary lists **19 exhibits** (user manual 648,176 bytes; internal photos 3,983,906; test report 1,551,206; schematics 1,486,714; etc.). None is this 3,668,500-byte, 145-page `Technical_Specifications_EN2`; the listed user manual is not this file.
- Therefore the 145-page spec is an **fccid.io-hosted mirror**, not a document shown in the official RX2EN2 exhibit list. Its FCC-filing status is unverified. It should be cited as a Magneti Marelli EN2 RFQ (2015) reached through fccid.io, not as an FCC-certified exhibit.
- The official External Photo exhibit (Doc-ID 2678196) shows the 2014-11-18 label `ENTRY NAV USA 5.1.1`, `MAGNETI MARELLI 129/14/EMC`, `Headunit MAGNET_1408`. That is a US 2014 sample, not the EU 2018 target unit.
- **Status/revocation:** the FCC grant was issued 2015-07-16 and the official EAS pages reviewed show no revocation or withdrawal; third-party indexing also lists "Granted: Yes". This is a negative finding from the records checked, not an exhaustive legal status certificate. The PDF itself records no revocation/withdrawal; it is a preliminary RFQ whose later acceptance or supersession is unknown.

## EN1 / EN2 / EntryNav / EntryNav2 / RX2EN2

- **EntryNav 1** is the BMW family `HU_ENTRYNAV` with ROUTE maps. **EntryNav 2 / EntryEvo** is `HU_ENTRYNAV2` with WAY maps and different hardware/OS/HMI (the EntryNav2-CarPlay maintainer calls it an Alpine HU_ENTRYNAV2 platform; the project docs also note TI Jacinto 6).
- **EN1, EN2 and EN2/MED are supplier labels**, not BMW generation names. EN1 is printed on a 10/2015 F31 330d EU `NAV ECE 01DF` unit (Issue #68); EN2/MED is reported on a 2014 F30 retrofit Basic Media unit cited with FCC RX2EN2 (Issue #15). The project docs explicitly warn that these labels are not synonymous with EntryNav2.
- This PDF is the **EN2-labeled** head-unit RFQ; it contains no `EN1` string and no `EntryNav2` string. The Issue #15 author calls the EN2/MED F30 a first-generation `HU_ENTRYNAV` (not EntryNav2) and cites this PDF; the EntryNav2 maintainer nonetheless treats the requested first-generation unit as out of scope. The label question is not settled by this document.
- **RX2EN2** is an FCC ID for a Marelli **Bluetooth module** (product code EN2, 2015), not a head-unit generation name. The spec is associated with that FCC record by product code and fccid.io hosting, but the 145-page spec is not an official exhibit of that record.

## Applicability to the owner's 2018 F31 EU unit

- **Can prove:** the content and design intent of this specific EN2 RFQ on 22/05/2015; its options and feature table; that its v6.00 revision deleted Wi-Fi; that it proposed ESoC3, 1 GB DDRII, 512 MB SLC NAND plus 16 GB managed NAND for the NAV variant, an Apple Authentication Chip listed in the base table, three USB host controllers, 100 Mbit Ethernet, UART at the MPC5668/RS-232 (Fakra pins 11/14, proposal pinning), SAF7741HV audio DSP and Spartan-3E FPGA. It is primary evidence for what was proposed, not for what was built in any serial unit.
- **Cannot prove:** that the owner's unit is EN1, EN2 or any particular EntryNav generation; its board revision, SoC, memory capacity, fitted options, Apple chip, UART availability or Wi-Fi status; its serial-production pinout; its software; or any FCC/ANATEL compliance. The feature table itself lists options and the RFQ has no unit serial/HWEL/SWFL identifier.
- The target is a 2018 EU F31 316d. This RFQ predates it by three years; the FCC external-photo sample is a US 2014 unit. Project docs already flag that 2018 production is atypical for EntryNav1 (catalogue says EntryNav until Jul 2017, EntryNav2 from Jul 2017); the target's own ROUTE/WAY map display and HWEL/SWFL remain the deciding measurement. The project's AGENTS.md records the target as HU_ENTRYNAV ROUTE SW 130.026.001; this PDF contains none of those identifiers and cannot confirm them.
- **Wi-Fi:** the only document statement is the v6.00 revision-history entry `Wi-Fi deleted`; the body has no Wi-Fi section. This says the May 2015 EN2 RFQ variant had Wi-Fi removed. It says nothing provable about the owner's 2018 unit.
- **Contradictions with project notes:** project text previously called this "FCC-ID RX2EN2 ... FCC-Einreichung" while the official exhibit list does not contain it; earlier notes used "Rev 1.00" while the title block/history say 6.00; pages 139-145 carry the 2009 proposal date inside a 2015 RFQ; the 32 GB eMMC repair report remains unresolved against the RFQ's 16 GB managed NAND. The Apple-chip/base-table and UART-at-MPC5668 claims in docs/hardware.md are supported by the full PDF (and UART figure), but remain RFQ-level evidence.

## Provenance value

- **Adds value:** exact file integrity (SHA-256 = URL hash), full text-layer verification, all figures now recoverable, p133-134 raster text and p146 ANATEL page now identified. It is the best available primary source for the 2015 EN2 RFQ's own statements.
- **Does not add value:** no evidence that the RFQ was an official FCC exhibit, was accepted, or describes the owner's 2018 EU F31. Keep it as an EN2 RFQ mirror, not as FCC certification or target-unit proof.

Sources checked: `docs/hardware.md`, `docs/quellen.md`, `references/fcc/README.md`, `docs/export-anfrage.md`, `docs/runde-2026-12-20-nachtrag.md`, `references/fcc/photos/README.md`, `references/web-snapshots/issue-15-entrynav1-out-of-scope.md`, `references/web-snapshots/issue-68-entrynav1-porting.md`, `references/SimonRenggli1-entrynav1-carplay/HARDWARE.md`; FCC EAS exhibit summary and grant form for RX2EN2; fccid.io/RX2EN2; fccid.io/m/<sha256>.pdf.
