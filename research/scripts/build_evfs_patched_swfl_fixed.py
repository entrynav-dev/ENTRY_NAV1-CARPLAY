#!/usr/bin/env python3
"""Build the patched EntryNav1 EVFS SWFL for the 130.026.001 debug bootstrap.

Input: the stock SWFL from PSdZData, e.g.
  swe/swfl/swfl_00002465.bin.130_026_001
The script:
  1. decompresses the LZMA UBI stream and parses the UBIFS volume;
  2. finds /bin/debug_mode_manager-3.9.0 (or the build's debug manager);
  3. applies the 8-byte check_debug_mode stub (mov r0,#0; bx lr) to the
     third 4096-byte LZO data block;
  4. updates the UBIFS node length and CRC in the same 2048-byte slot,
     leaving every index and the rest of the image intact;
  5. recompresses the patched UBI to the original LZMA stream length,
     sets the uncompressed-size field, pads with zeroes and appends the
     original 396-byte SWE descriptor.

The script does NOT flash.  Use the captured HSFZ/UDS flash sequence
(see REPORT.md / entrynav1_flash_evfs_patch.py) or a stock E-Sys recovery
image.  This is a bootstrap: after root, restore the original binary and
keep the 2-byte debug switch 04 86 in /var/opt/firewall/switch.

Requirements:
  python3 -m venv /tmp/ubienv
  /tmp/ubienv/bin/pip install ubi_reader python-lzo
  /tmp/ubienv/bin/python scripts/build_evfs_patched_swfl.py ...

The stock SWFL is not modified; the input file is read only.
"""
from __future__ import annotations

import argparse
import hashlib
import lzma
import os
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

try:
    import lzo
    from ubireader import settings
    from ubireader.ubi import ubi as ubi_obj
    from ubireader.ubi_io import leb_virtual_file, ubi_file
    from ubireader.ubifs import ubifs as ubifs_obj
    from ubireader.ubifs import walk
    from ubireader.ubifs import defines as ubifs_defines
    from ubireader.ubifs import nodes as ubifs_nodes
    from ubireader.ubifs.misc import process_reg_file
except ImportError as exc:  # pragma: no cover - CLI guard
    print("missing dependency: %s" % exc, file=sys.stderr)
    print("create a venv and install ubi_reader and python-lzo", file=sys.stderr)
    print("  python3 -m venv /tmp/ubienv", file=sys.stderr)
    print("  /tmp/ubienv/bin/pip install ubi_reader python-lzo", file=sys.stderr)
    raise SystemExit(2)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evfs_ssh_patch  # noqa: E402  (same directory)

PEB_SIZE = 131072
FILE_OFFSET = evfs_ssh_patch.FILE_OFFSET
STOCK_BYTES = evfs_ssh_patch.STOCK_BYTES
PATCH_BYTES = evfs_ssh_patch.PATCH_BYTES
BUILDS = evfs_ssh_patch.BUILDS
STOCK_SWFL_130_026_001 = (
    "6ed24c4891b730de4e983c248d303c4372e6995e2afb43524f2f000cae233eb7"
)
KNOWN_GOOD_PATCHED_SWFL = (
    "a44b39fb064cad42d995dd956989d62603fbc15b07bd5fc7f0c1e8aa0d82e7d5"
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def find_debug_manager(ubifs_obj, inodes: dict) -> tuple[str, int, dict, bytes]:
    """Return (path, inode number, inode dict, file bytes) for the debug manager."""
    found: list[tuple[str, int, dict, bytes]] = []

    def name_of(dent) -> str:
        name = dent.name
        if isinstance(name, bytes):
            return name.decode("utf-8", "replace")
        return str(name)

    def walk_path(inum: int, prefix: str) -> None:
        inode = inodes.get(inum)
        if not inode:
            return
        for dent in inode.get("dent", []):
            name = name_of(dent)
            path = prefix.rstrip("/") + "/" + name
            if dent.type == 0 and name.startswith("debug_mode_manager-"):
                child = inodes.get(dent.inum)
                if child and "ino" in child:
                    data = process_reg_file(ubifs_obj, child, path, inodes)
                    found.append((path, dent.inum, child, data))
            if dent.type == 1:
                walk_path(dent.inum, path)

    walk_path(1, "")
    if len(found) != 1:
        raise RuntimeError("expected one debug_mode_manager, found %d" % len(found))
    return found[0]


def find_index_branches(ubifs_obj, ino_num: int, khash: int,
                        target_lnum: int, target_offs: int,
                        target_len: int) -> list[tuple[int, int, int, int, int, int]]:
    """Find active TNC branches pointing at one data node.

    Returns tuples:
      (index_lnum, index_offs, branch_index, branch_size, branch_off, index_node_len)
    The branch_off is the byte offset of the branch inside the common-header
    node (the 4-byte child_cnt/level header is before the branches).
    """
    found: list[tuple[int, int, int, int, int, int]] = []
    seen: set[tuple[int, int]] = set()

    def read_node(lnum: int, offs: int):
        ubifs_obj.file.seek(lnum * ubifs_obj.leb_size + offs)
        chdr = ubifs_nodes.common_hdr(ubifs_obj.file.read(ubifs_defines.UBIFS_COMMON_HDR_SZ))
        body = ubifs_obj.file.read(chdr.len - ubifs_defines.UBIFS_COMMON_HDR_SZ)
        return chdr, body

    def visit(lnum: int, offs: int) -> None:
        if (lnum, offs) in seen:
            return
        seen.add((lnum, offs))
        chdr, body = read_node(lnum, offs)
        if chdr.node_type != ubifs_defines.UBIFS_IDX_NODE:
            return
        idx = ubifs_nodes.idx_node(body)
        branch_size = (chdr.len - ubifs_defines.UBIFS_COMMON_HDR_SZ - ubifs_defines.UBIFS_IDX_NODE_SZ) // idx.child_cnt
        for number, branch in enumerate(idx.branches):
            key = branch.key
            if (key["ino_num"] == ino_num and key["khash"] == khash
                    and branch.lnum == target_lnum and branch.offs == target_offs
                    and branch.len == target_len):
                branch_off = (ubifs_defines.UBIFS_COMMON_HDR_SZ +
                              ubifs_defines.UBIFS_IDX_NODE_SZ + number * branch_size)
                found.append((lnum, offs, number, branch_size, branch_off, chdr.len))
            if idx.level > 0:
                visit(branch.lnum, branch.offs)

    visit(ubifs_obj.master_node.root_lnum, ubifs_obj.master_node.root_offs)
    return found


def build(swfl_path: Path, out_path: Path, desc_len: int, preset: int,
          out_ubi: Path | None, out_elf: Path | None) -> dict:
    stock = swfl_path.read_bytes()
    if len(stock) < 8 + desc_len:
        raise RuntimeError("SWFL too short")
    if stock[:8] != b"48758784":
        raise RuntimeError("unexpected SWFL header %r" % stock[:8])
    header = stock[:8]
    stream_len = len(stock) - 8 - desc_len
    descriptor = stock[8 + stream_len:]
    stream = stock[8:8 + stream_len]
    ubi = bytearray(lzma.decompress(stream, format=lzma.FORMAT_ALONE))
    if len(ubi) != 48758784:
        raise RuntimeError("unexpected UBI size %d" % len(ubi))
    print("stock SWFL: %d bytes, sha256 %s" % (len(stock), sha256(stock)))
    print("ubi: %d bytes, sha256 %s" % (len(ubi), sha256(ubi)))
    print("stream: %d bytes, descriptor: %d bytes" % (stream_len, len(descriptor)))

    settings.logging_on = False
    settings.logging_on_verbose = False
    with tempfile.NamedTemporaryFile(prefix="evfs-stock-", suffix=".ubi", delete=False) as tmp:
        tmp.write(ubi)
        tmp_name = Path(tmp.name)
    try:
        u = ubi_obj(ubi_file(str(tmp_name), PEB_SIZE, 0, None))
        volume = u.images[0].volumes["ev_fs"]
        blocks = volume.get_blocks(u.blocks)
        ub = ubifs_obj(leb_virtual_file(u, blocks))
        inodes: dict = {}
        walk.index(ub, ub.master_node.root_lnum, ub.master_node.root_offs, inodes, [])
        path, inum, inode, stock_elf = find_debug_manager(ub, inodes)
        stock_elf_sha = sha256(stock_elf)
        if stock_elf_sha not in BUILDS:
            raise RuntimeError("unrecognised stock debug manager hash %s" % stock_elf_sha)
        label, expected_patched_sha = BUILDS[stock_elf_sha]
        print("debug manager: %s inode=%d size=%d build=%s" % (
            path, inum, len(stock_elf), label))
        print("stock ELF sha256: %s" % stock_elf_sha)
        if len(stock_elf) <= FILE_OFFSET + 8 or stock_elf[FILE_OFFSET:FILE_OFFSET + 8] != STOCK_BYTES:
            raise RuntimeError("unexpected bytes at ELF offset 0x%X" % FILE_OFFSET)
        patched_elf = (
            stock_elf[:FILE_OFFSET] + PATCH_BYTES +
            stock_elf[FILE_OFFSET + 8:]
        )
        if sha256(patched_elf) != expected_patched_sha:
            raise RuntimeError("patched ELF hash does not match the validated build")

        data_nodes = sorted(inode.get("data", []), key=lambda item: item.key["khash"])
        block_index = FILE_OFFSET // 4096
        if block_index >= len(data_nodes):
            raise RuntimeError("debug manager block not found")
        data = data_nodes[block_index]
        if data.size != 4096 or data.key["khash"] != data_nodes[0].key["khash"] + block_index:
            raise RuntimeError("unexpected data node layout")
        comp_len = data.compr_len
        old_len = 48 + comp_len
        # data.offset is in the logical UBIFS stream; get the bytes through the
        # virtual file so the LEB mapping is handled by ubireader.
        ub.file.seek(data.offset)
        compressed = ub.file.read(comp_len)
        block = lzo.decompress(compressed, False, 4096)
        patch_off = FILE_OFFSET % 4096
        if block[patch_off:patch_off + 8] != STOCK_BYTES:
            raise RuntimeError("unexpected block bytes at offset %d" % patch_off)
        new_block = (
            block[:patch_off] + PATCH_BYTES + block[patch_off + 8:]
        )
        new_compressed = lzo.compress(new_block, 9, False, algorithm="LZO1X")
        new_len = 48 + len(new_compressed)
        if new_len > 2048:
            raise RuntimeError("patched data node does not fit the 2048-byte slot")

        node_logical = data.offset - 48
        leb, inner = divmod(node_logical, ub.leb_size)
        peb = next((p for p, b in blocks.items() if b.leb_num == leb), None)
        if peb is None:
            raise RuntimeError("LEB %d has no PEB" % leb)
        data_start = PEB_SIZE - ub.leb_size
        raw = peb * PEB_SIZE + data_start + inner
        block_info = blocks[peb]
        if getattr(block_info, "data_crc", None) != 0xFFFFFFFF:
            raise RuntimeError("UBI block data_crc is not 0xffffffff")
        if ubi[raw:raw + 4] != bytes.fromhex("31181006"):
            raise RuntimeError("no UBIFS node magic at raw offset %d" % raw)

        node = bytearray(2048)
        node[:48] = ubi[raw:raw + 48]
        node[16:20] = struct.pack("<I", new_len)
        node[48:48 + len(new_compressed)] = new_compressed
        node[4:8] = struct.pack("<I", (~zlib.crc32(node[8:new_len])) & 0xFFFFFFFF)
        ubi[raw:raw + 2048] = node
        print("data node: logical=%d LEB=%d PEB=%d raw=%d" % (
            node_logical, leb, peb, raw))
        print("new compressed length: %d, node length: %d, stride: 2048" % (
            len(new_compressed), new_len))

        # The TNC index branch also stores the node length.  The kernel's
        # validate_data_node() rejects a data node whose ch.len differs from
        # zbr->len, so update the active index branch and its node CRC.
        branches = find_index_branches(ub, inum, data.key["khash"], leb, inner, old_len)
        if not branches:
            raise RuntimeError("no active TNC index branch for the data node")
        for idx_lnum, idx_offs, number, branch_size, branch_off, idx_len in branches:
            idx_peb = next((p for p, b in blocks.items() if b.leb_num == idx_lnum), None)
            if idx_peb is None:
                raise RuntimeError("index LEB %d has no PEB" % idx_lnum)
            idx_raw = idx_peb * PEB_SIZE + data_start + idx_offs
            if ubi[idx_raw:idx_raw + 4] != bytes.fromhex("31181006"):
                raise RuntimeError("no UBIFS node magic at index raw offset %d" % idx_raw)
            branch_abs = idx_raw + ubifs_defines.UBIFS_COMMON_HDR_SZ + ubifs_defines.UBIFS_IDX_NODE_SZ + number * branch_size
            old_branch_len = struct.unpack("<I", ubi[branch_abs + 8:branch_abs + 12])[0]
            if old_branch_len != old_len:
                raise RuntimeError("index branch length %d != old data node length %d" % (
                    old_branch_len, old_len))
            ubi[branch_abs + 8:branch_abs + 12] = struct.pack("<I", new_len)
            idx_node = bytearray(ubi[idx_raw:idx_raw + idx_len])
            idx_node[4:8] = struct.pack("<I", (~zlib.crc32(idx_node[8:idx_len])) & 0xFFFFFFFF)
            ubi[idx_raw:idx_raw + idx_len] = idx_node
            print("index branch: LEB=%d PEB=%d node_offs=%d branch=%d old_len=%d new_len=%d" % (
                idx_lnum, idx_peb, idx_offs, number, old_len, new_len))
        print("patched UBI sha256: %s" % sha256(ubi))
    finally:
        try:
            tmp_name.unlink()
        except OSError:
            pass

    # Verify by extracting the file from the patched UBI before recompressing.
    with tempfile.NamedTemporaryFile(prefix="evfs-patched-", suffix=".ubi", delete=False) as tmp:
        tmp.write(ubi)
        tmp_name = Path(tmp.name)
    try:
        u2 = ubi_obj(ubi_file(str(tmp_name), PEB_SIZE, 0, None))
        volume2 = u2.images[0].volumes["ev_fs"]
        blocks2 = volume2.get_blocks(u2.blocks)
        ub2 = ubifs_obj(leb_virtual_file(u2, blocks2))
        inodes2: dict = {}
        walk.index(ub2, ub2.master_node.root_lnum, ub2.master_node.root_offs, inodes2, [])
        _path2, _inum2, _inode2, got = find_debug_manager(ub2, inodes2)
        if sha256(got) != expected_patched_sha:
            raise RuntimeError("patched UBI verification failed: %s" % sha256(got))
        if got[FILE_OFFSET:FILE_OFFSET + 8] != PATCH_BYTES:
            raise RuntimeError("patched UBI does not contain the entry stub")
        # Confirm the active index branch now matches the data node length.
        branches2 = find_index_branches(ub2, inum, data.key["khash"], leb, inner, new_len)
        if len(branches2) != len(branches):
            raise RuntimeError("patched index branch verification failed")
        print("verified patched ELF in patched UBI: %s" % sha256(got))
    finally:
        try:
            tmp_name.unlink()
        except OSError:
            pass

    tool = Path(os.environ.get("LZMA1_NOEOS_TOOL",
                               str(Path(__file__).resolve().parent.parent / "tools" / "lzma1_noeos")))
    compressed = compress_known_size(bytes(ubi), preset, tool)
    if len(compressed) > stream_len:
        raise RuntimeError("new LZMA stream %d exceeds original %d" % (len(compressed), stream_len))
    padded = compressed + b"\x00" * (stream_len - len(compressed))
    dec = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE)
    check = dec.decompress(padded)
    if check != bytes(ubi) or not dec.eof:
        raise RuntimeError("LZMA stream does not round-trip after size/padding")
    if dec.unused_data != b"\x00" * (stream_len - len(compressed)):
        raise RuntimeError("unexpected trailing bytes after LZMA stream")
    patched_swfl = header + padded + descriptor
    if len(patched_swfl) != len(stock):
        raise RuntimeError("patched SWFL length changed")
    out_path.write_bytes(patched_swfl)
    if out_ubi is not None:
        out_ubi.write_bytes(bytes(ubi))
    if out_elf is not None:
        out_elf.write_bytes(patched_elf)
    print("patched SWFL: %s (%d bytes)" % (out_path, len(patched_swfl)))
    print("patched SWFL sha256: %s" % sha256(patched_swfl))
    print("known-good reference: %s" % KNOWN_GOOD_PATCHED_SWFL)
    print("lzma stream used: %d of %d bytes (padding %d)" % (
        len(compressed), stream_len, stream_len - len(compressed)))
    return {
        "patched_swfl_sha256": sha256(patched_swfl),
        "patched_ubi_sha256": sha256(ubi),
        "patched_elf_sha256": expected_patched_sha,
        "stock_elf_sha256": stock_elf_sha,
    }



def compress_known_size(ubi: bytes, preset: int, tool: Path) -> bytes:
    """Encode a .lzma stream with a known size and no end-of-payload marker.

    Python's lzma.compress(FORMAT_ALONE) always writes an EOPM and an unknown
    size. Rewriting its header to a known size makes the stream invalid. The
    EntryNav1 bootloader expects a stock-style known-size stream, so use
    liblzma's LZMA1EXT encoder (ext_flags=0) for the raw LZMA1 payload.
    """
    if not tool.is_file():
        raise RuntimeError("LZMA1EXT encoder not found: %s" % tool)
    with tempfile.TemporaryDirectory(prefix="evfs-lzma-") as td:
        src = Path(td) / "input.ubi"
        dst = Path(td) / "output.lzma"
        src.write_bytes(ubi)
        proc = subprocess.run([str(tool), str(src), str(dst), str(preset)],
                              capture_output=True, text=True, timeout=600)
        if proc.returncode != 0:
            raise RuntimeError("LZMA1EXT encoder failed: %s" % (proc.stderr or proc.stdout))
        if proc.stderr.strip():
            print(proc.stderr.strip())
        compressed = dst.read_bytes()
    expected = (bytes([0x5D]) + (8 << 20).to_bytes(4, "little")
                + len(ubi).to_bytes(8, "little"))
    if len(compressed) < 13 or compressed[:13] != expected:
        raise RuntimeError("LZMA1EXT encoder returned an unexpected header")
    return compressed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--swfl", type=Path, required=True,
                        help="stock SWFL, e.g. swfl_00002465.bin.130_026_001")
    parser.add_argument("--out", type=Path, required=True, help="patched SWFL output")
    parser.add_argument("--desc-len", type=int, default=396, help="SWE descriptor length (default 396)")
    parser.add_argument("--preset", type=int, default=6, help="LZMA preset (default 6)")
    parser.add_argument("--out-ubi", type=Path, help="also write the patched UBI image")
    parser.add_argument("--out-elf", type=Path, help="also write the patched debug manager ELF")
    args = parser.parse_args(argv)
    if sha256(args.swfl.read_bytes()) == STOCK_SWFL_130_026_001:
        print("input matches the validated 130.026.001 EVFS")
    else:
        print("warning: input is not the known 130.026.001 EVFS; continuing only if the build is in evfs_ssh_patch.BUILDS")
    result = build(args.swfl, args.out, args.desc_len, args.preset, args.out_ubi, args.out_elf)
    if result["patched_swfl_sha256"] == KNOWN_GOOD_PATCHED_SWFL:
        print("patched SWFL matches the known-good reference hash")
    else:
        print("note: patched SWFL hash differs from the external known-good reference")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
