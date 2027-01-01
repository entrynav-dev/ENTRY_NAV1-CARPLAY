# EVFS patch report — every PSdZData swfl_00002465 version

Built and SHA-256-verified offline on 2026-12-30 from the PSdZData files in
`C:\Data\psdzdata\swe\swfl`. No BMW firmware is in the repository.

## Version matrix

| EVFS version | Stock length | Stock SHA-256 | Patched SWFL SHA-256 |
|---|---:|---|---|
| `010_006_019` | 30,283,707 | `85163e65f72673da8e9843bedd43b39d06b74bd1060415de358100b8b9722227` | `f18c8bb9d6cc610edd8392f7543e9b37d4eccb9f1d6abbaf5a4e7ce782de18b6` |
| `130_016_001` | 30,241,524 | `7c822251f4b3c98ff290763cacee1ca439025ca37e69a5c72b4f354389f92023` | `bcdc06fba654505c7d6a5b5555b456de5a94a47a88123b26463d41c00f6dd870` |
| `130_026_001` | 30,223,722 | `6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7` | `a44b39fb064cad42d995dd956989d62603fbc15b07bd5fc7f0c1e8aa0d82e7d5` |

Only `130_026_001` has so far been booted on a bench unit with its patched image (the
original full SSH procedure was verified). The other two patched images are offline-built
and round-trip verified; they have not been flashed on hardware.

## Per-version construction details

| | `010_006_019` | `130_016_001` | `130_026_001` |
|---|---|---|---|
| expanded UBI length | 48,103,424 | 48,758,784 | 48,758,784 |
| LZMA stream slot | 30,283,303 | 30,241,120 | 30,223,318 |
| flat-UBI data node offset | `0x26F0D8` | `0x1C69E8` | `0x2D63208` |
| original UBIFS node len | 2,038 | 2,043 | 2,043 |
| aligned slot | 2,040 | 2,048 | 2,048 |
| LZO payload after patch | 1,992 | 1,998 | 1,998 |
| new UBIFS node len | 2,040 | 2,046 | 2,046 |
| patched stub (8 bytes) | `0000a0e30ef0a0e1` | `0000a0e31eff2fe1` | `0000a0e31eff2fe1` |
| stub disassembly | `mov r0,#0 ; mov pc,lr` | `mov r0,#0 ; bx lr` | `mov r0,#0 ; bx lr` |
| LZMA compression preset | 6 (8 MiB dict) | **7 (16 MiB dict)** | 6 (8 MiB dict) |
| debug manager file | `debug_mode_manager-3.5.0` | `debug_mode_manager-3.9.0` | `debug_mode_manager-3.9.0` |
| debug manager size | 210,524 | 29,052 | 29,052 |
| original manager SHA-256 | `2d0d20b739b6c3ca407f8caa775bac323fd3e92db5d504fc15e7b27994cd798b` | `b8a70cd18d61389da1b5873d3425a9d2aa85bd164055a6a472daf141a5be6f43` | `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4` |
| original manager MD5 | `c51acce2e54d48449e27d905a40a4202` | `3f03f804992181cc9375583cfdfaf353` | `4bf630dede9ac52c48c01191f41ec398` |
| patched manager SHA-256 | `d1ec73e37697cad52b66445ca55b394573457dd444f442496a02f87f60c3306c` | `aeeed917d1a3412e5275ce17c4503c36323f0c674517a39d3167cfe7cbaae966` | `0ed3d47b0b122ec6f271d3d07132130d5f6bb914bc630bcd943b6fc14b33a8c0` |
| patched manager MD5 | `9f893ddbe2702245284e3551163741c8` | `683565937105db708ec090429aab716b` | `0c2a961fd1a9165b6e412770daf05a4c` |

## Shared constants and method

- Original prologue bytes at `debug_mode_manager` file offset `0x2C20`:
  `f0 4f 2d e9 95 de 4d e2` (same in all three builds; exported symbol
  `_ZN16DebugModeManager16check_debug_modeEv` at vaddr `0xAC20`, size 836).
- The replacement returns 0 (debug) before the original prologue.
- UBIFS data block offset is 3,104 of the 4,096-byte block in every version.
- The original node is LZO (compr_type 1), 4,096-byte uncompressed block. New LZO packet is
  built with python-lzo level 9, no header. Header fields (24-byte common header + data-node
  fields) are preserved except the node length and CRC (`zlib.crc32(node[8:])`, recorded at
  node offset +4).
- The short aligned padding after the original node is replaced with `0xff` to the same
  alignment boundary; the next UBIFS node is not shifted.
- LZMA-alone stream: `lzma.compress(..., FORMAT_ALONE, preset=<per version>)`; bytes 5–12
  set to the expanded UBI length little-endian; zero-padded to the original fixed stream slot.
  Stock prefix `48758784` (010) / `48758784` (both 130) and original 396-byte SWE descriptor
  are preserved. The SWE descriptor/signature is intentionally not regenerated; CheckMemory
  returns `71 01 02 02 01` for the patched image.
- 3.5.0 needs `mov pc,lr` instead of `bx lr`: the LZO stream for the 8-byte canonical
  stub made a 2,041-byte node, one byte larger than its 2,040-byte aligned slot. The
  equivalent `mov pc,lr` stub produces exactly 2,040 bytes and fits.
- 130_016_001 default preset-6 LZMA is 30,243,420 bytes, larger than its 30,241,120-byte slot;
  preset 7 (16 MiB dictionary) gives 30,077,200 bytes and fits. This is standard LZMA and
  round-trip verified, but the 16 MiB dictionary has not been hardware-tested.

All three builder outputs are checked for exact hashes in `tests/test_evfs_builder.py` when the
stock files are available.
