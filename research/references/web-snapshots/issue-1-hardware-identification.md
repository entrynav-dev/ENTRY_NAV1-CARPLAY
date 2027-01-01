# SimonRenggli1/entrynav1-carplay #1: EntryNav1 ROUTE – Hardware identification from BMW F30 (HWEL 000019FA)

- State: open
- Created: 2026-12-19T18:36:04Z
- Author: tyrhrdfnvf-beep
- URL: https://github.com/SimonRenggli1/entrynav1-carplay/issues/1

## Body

Hi Simon,

I'm following your EntryNav1-CarPlay project and would like to contribute some hardware information from my BMW F30 (2015).

I successfully connected to my original HU_ENTRYNAV using an Intel Mac and an ENET cable, and retrieved the following information using read-only BMW diagnostics:

HWEL: 000019FA – 004.002.001

BTLD: 00001ABA – 130.020.001

SWFL: 0000245C – 130.020.001

CAFD: 00000DED – 003.015.039

Navigation software: RL_EntryNav_Nav_I16293A

Navigation maps: EUROPE WEST ROUTE 2025

Display: Original BMW 8.8-inch display, retrofitted and coded

I obtained this information through HSFZ/UDS diagnostics over ENET, without modifying or flashing the head unit.

I noticed that your project targets the same navigation software family, and that your roadmap includes hardware identification.

Would any additional read-only diagnostic information from my vehicle help your development?

I'd be happy to assist with safe testing and share redacted diagnostic results.

Thanks for your work!
