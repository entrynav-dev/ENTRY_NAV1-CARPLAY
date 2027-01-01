# PSdZData v4.63.11 verification and offline EVFS rebuild

**Date:** 2026-12-30  
**Source:** `F30-EntryNav1-PSdZData-v4.63.11`, a selective F30 EntryNav1 subset of
the v4.63.11 data set. It contains the EntryNav1 SWEs plus `psdzdata/security`,
not a complete global PSdZData tree.  
**Scope:** offline analysis only. Nothing was flashed or executed on a vehicle.

## Verified matches

- `swe/swfl/swfl_00002465.bin.130_026_001` exists at 30,223,722 bytes and has
  SHA-256
  `6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7`.
  This matches the developer's stock EVFS hash exactly.
- The SWFL wrapper is an 8-byte ASCII size header `48758784`, a
  30,223,318-byte LZMA-alone stream and a 396-byte SWE descriptor. The LZMA
  header uses properties `0x5d`, dictionary `0x800000`, known uncompressed size
  `48,758,784`; it decodes to a 48,758,784-byte UBI image with SHA-256
  `ea4edd7074745562469c4f5cd01464978afb049da6b68a18be80f865a11dc30b`.
- The UBI contains one dynamic volume, `ev_fs`: 372 PEBs total, 370 data LEBs,
  PEB size 131,072 and LEB size 126,976.
- `bin/debug_mode_manager-3.9.0` extracted from the stock UBIFS is 29,052
  bytes with SHA-256
  `85d94a165fa624a454a3de3e322c904ba3724e4cfba3a977825c4035ba609fc4`,
  matching the developer's stock manager. Its ELF is 32-bit little-endian ARM.
- The FIS database `/etc/fis/db/00003A.xml` contains the manager record:
  uid 0, gid 2002, mode `104750` (octal; setuid-root `-rwsr-x---`), action
  `/usr/sbin/default_action`, hash `S/Yw3t6axSxIwBGR9B7DmA==`. That hash decodes
  to the 16-byte MD5 of the stock manager (`4bf630dede9ac52c48c01191f41ec398`).
- The reported `check_debug_mode` bytes are present at file offset `0x2C20`
  (ELF virtual address `0xAC20`):
  `f0 4f 2d e9 95 de 4d e2`. Replacing the first eight bytes with
  `00 00 a0 e3 1e ff 2f e1` (`mov r0,#0; bx lr`) gives a 29,052-byte manager
  with SHA-256
  `0ed3d47b0b122ec6f271d3d07132130d5f6bb914bc630bcd943b6fc14b33a8c0`,
  matching the developer's patched temporary binary exactly.

These checks independently confirm the relevant EVFS/debug-manager build
matches the successful unit. Our separate 130.026.001 baseline also matches
HWEL/BTLD/CAFD/EVFS/AFS/APPKERN and all 18 SWFL versions.

## Offline image rebuild

The target UBIFS data node was located independently:

- UBIFS logical offset 45,847,048; LEB 361, intra-LEB offset 8,712.
- Physical UBI PEB 363 (VID header lnum 361), UBI data offset 4,096; the UBI
  image file offset of the node is 47,591,944.
- Stock data node: LZO-compressed, 4,096-byte plaintext, compressed length
  1,995, node length 2,043.
- The target function lies at byte 3,104 of the manager's third 4 KiB block.

The correct UBIFS node header layout has `len` at offset 16 (not 12). The
rebuilt node uses the new length 2,046, a 1,998-byte LZO stream from
`python-lzo` level 9, recomputed UBIFS CRC (`~crc32(node[8:len], 0)`) and zero
padding to the same 2,048-byte stride. `ubireader_extract_files` on the
resulting UBI extracts `debug_mode_manager-3.9.0` with SHA-256
`0ed3d47b…3a8c0`. That is the main functional validation of the file patch.

The second developer's builder also updates the active TNC index branch that
records the data-node length. In this exact stock image the branch is branch 2
of the 188-byte index node at PEB 370, intra-LEB offset 38,400 (raw UBI file
offset 48,539,136). Its entry for LEB 361 / offset 8,712 changes from 2,043 to
2,046, and the index-node CRC is recomputed.

This builder difference is not as simple as “the index update is always
required.” The first developer's public
[BimmerSLO/entrynav1](https://github.com/BimmerSLO/entrynav1) builder
independently produces the bench-tested `a44b39…` image. Inspection shows that
image reports a 2,046-byte data node while its index branch remains 2,043, and
its LZMA stream uses EOS form with the known-size header rewritten. Its stored
data-node CRC (`0x1c125e6a`) is the plain CRC32 of the node body, while stock
and the second image store the inverted CRC32 (`0xe3eda195`); its two pad bytes
are `ff ff` where the second uses `00 00`. The node body and LZO payload are
otherwise identical. Both hardware-tested images booted their own units. The
exact UBIFS tolerance, CRC-encoding and compression differences that allow
this are unresolved. We use the second
developer's `2e575f98…` image because it is internally consistent and matches
the second-car tooling. Our earlier, separate `7cb624db…` candidate is
superseded and must not be used.

The stock container uses a known-size LZMA1 stream **without** an
end-of-payload marker. The helper [lzma1_noeos.c](../tools/lzma1_noeos.c) uses
liblzma's `LZMA1EXT` filter to reproduce that shape. With that helper and
`python-lzo`, this project's builder reproduces the second developer's output:

- patched UBI SHA-256
  `4ca5737b7bf913d0e171063ad4bcc33260137965f9cd5c25b0cae78158bf89bc`;
- patched manager SHA-256
  `0ed3d47b0b122ec6f271d3d07132130d5f6bb914bc630bcd943b6fc14b33a8c0`;
- final SWFL SHA-256
  `2e575f982bf8b8fefec95e281eeb349b870976d2b8a36bcec97061c99136eaf2`.

That final file is byte-identical to the image reported as flashed on the
second car in the
[second-car handoff assessment](evfs-second-car-handoff-2026-12-30.md). The
reproduction was performed locally against our verified stock image with the
compiled helper; the handoff's flash client was not executed here.

The builder is [tools/evfs_patch_builder.py](../tools/evfs_patch_builder.py).
It refuses a stock SWFL whose size/hash differ, verifies both UBIFS nodes and
their CRCs, checks the LZO round-trip and the known-size LZMA stream, and prints
the expected extracted-manager hash. It needs `python-lzo` and a built
`tools/lzma1_noeos` helper.

## L3 key extraction and validation

**Resolved:** the owner supplied the already-derived `l3_00001ABA.py` privately
after this verification pass. The developer client's captured-response
self-test reports `OK`, and an independent calculation reproduced the captured
signature hash. The key is RSA-1024 with `e=3`, `L3_MODLEN=128` bytes and a
134-byte `27 12` response. The key file is stored only in ignored private
storage with restricted permissions; it is not in Git or this document. Because
the derived key is available, the two E-Sys logo images are no longer needed
for our extraction.

The PSdZData security folder contains the files used by the public
[l3-extractor-gui](https://github.com/anauv/l3-extractor-gui) flow:

- `sec_auth_l3.xml` — contains the `btld-00001ABA-00.00.00` entry with
  `BMWSigVerify`/`md5` key data.
- `sec_security.lic` — PKCS#12-encrypted TLD private key.
- `sec_keyreference.xml` — RSA-encrypted session-key references.

For reference, deriving the L3 key from scratch would also require two E-Sys
resource images,
`bmw_logo.png` and `bmw_mini_logo.png`, extracted from E-Sys `resource.jar`.
They are not present in this PSdZData subset and were not present elsewhere on
the machine at the time of checking. The developer's evidence archive also
omitted them. Without those logo images (or the supplied derived key), the L3
private key could not be recovered from our PSdZData alone with the reviewed
public tool.

### Why the logo images are cryptographically necessary

The PSdZData security files do not contain the L3 key in plaintext:

1. `sec_security.lic` contains a base64 PKCS#12 archive holding the E-Sys/TLD
   private key, encrypted under a passphrase.
2. E-Sys does not store that passphrase as a normal text config. The exact
   `bmw_logo.png` and `bmw_mini_logo.png` images carry encrypted data in the
   low bits of their RGB pixels. In the reviewed extractor, the logo image
   yields an AES-encrypted XML block and the mini logo yields the AES key used
   to decrypt it. The resulting XML contains the passphrase.
3. `SHA1(passphrase)` (uppercase hex) is used as the PKCS#12 password. Opening
   the PKCS#12 gives the TLD private key.
4. That TLD private key RSA-decrypts the `refKey_AS_L3_*` session-key data in
   `sec_keyreference.xml`.
5. The recovered AES session key decrypts the `keyData` for
   `btld-00001ABA-00.00.00` in `sec_auth_l3.xml`. The plaintext DER is the
   BTLD `00001ABA` RSA private key (`L3_N`, `L3_D`, `L3_E`, `L3_MODLEN`).

In other words, the two images are E-Sys's obfuscated keystore unlock material,
not generic BMW artwork. The car never reads them and they are not needed for
the EVFS patch or flash. Ordinary BMW logo images copied from the web will not
work, because the exact pixel contents encode the encrypted passphrase/key.
If the passphrase/PKCS#12 password or the already-derived L3 key is available,
the logo images are no longer needed for this extraction.

The supplied key is the **BTLD 00001ABA L3 programming key**, not the L5/F028
debug key. It is sensitive and has not been committed or posted publicly.
If the key ever needs to be re-derived, the two logo images from a licensed
E-Sys `resource.jar` would provide that path.

## What remains

1. Reproduce the complete flow on our own bench unit or car: its own F15A,
   pre-flash NCD/CPS and `/coding` backup, flash, cleanup and restore.
2. Test stock-EVFS reflashing after the stable switch phase to restore
   SWE/CheckMemory container integrity while retaining `/var`. The second-car
   handoff prepared a recovery command but did not execute the recovery path.
   The [stock-restore method](evfs-stock-restore-2026-12-30.md) and its offline
   kit checker are now recorded; the bench execution remains open.
3. Confirm cold-power-loss persistence and re-check CheckMemory after the final
   manager/coding restore.
4. Resolve the remaining F101 `SWFL_00002465` `TYPE_46` placeholder via
   E-Sys/SVKManager; do not reflash for it. The coding helper archives the
   F101/SVK data but does not restore that entry.
5. Do not flash the daily car until the bench boot, coding restore and
   brick-recovery paths are proven.
