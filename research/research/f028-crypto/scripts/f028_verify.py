#!/usr/bin/env python3
"""Offline verifier for the EntryNav1 F028 SecurityAccess RSA response.

This script mirrors the BTLD verifier in BTLD 00001ABA 130.026.001:

  gateway 0x14C89C / 0x4D294 -> 0x140824 -> 0x4A308
  BTLD    0xC1378 -> 0xC12F8 -> 0xC1A00 -> 0xC1860 -> 0xC19BC

The 27 16 payload is a 132-byte bigint object:
  count (4 bytes, big endian) || count * uint32 limbs (big endian, LSF order)

The verifier hashes:
  MD5(request_4 || 00 00 1A BA || seed_8)
and requires:
  s^3 mod n == M
where M is the RSA result bigint, its normalized limb count is exactly 4,
and its four 32-bit limbs (LSF) equal the four 4-byte words of the MD5 digest
in the order produced by MD5.

Level 0x15 selects key index 3 (selector 5), modulus at flash 0xE4A18
(shadow 0x1FB018), exponent 3 at flash 0xE4A9C (shadow 0x1FB09C).
"""
from __future__ import annotations

import argparse
import hashlib
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_IMAGE = ROOT / "bin" / "btld_va.bin"

BTLD_FLASH_BASE = 0x40000
BTLD_FLASH_SIZE = 0x100000 - BTLD_FLASH_BASE
BTLD_SHA256 = "06b89541818f26f8cc3cfcd4ef96c7e35f7788e6d1a85b924d911c15988ca896"
BTLD_ID = bytes.fromhex("00001aba")
BTLD_ID_ADDR = 0xE9845          # flash address used via shadow 0x1FFE45
BTLD_ID_COPY_ADDR = 0xFFE45     # SWE description copy
KEY_TABLE_BASE = 0xE4900
KEY_OBJECT_STRIDE = 0x8C
MAX_KEY_LIMBS = 0x20

# selector -> key index (0..4).  c12F8 only implements selectors 3,4,5.
SELECTOR_TO_KEY_INDEX = {3: 0, 4: 1, 5: 2}
# gateway level byte -> selector, from 0x14C89C and 0x4D294.
LEVEL_TO_SELECTOR = {0x01: 3, 0x11: 3, 0x13: 4, 0x15: 5}


@dataclass(frozen=True)
class PublicKey:
    index: int
    selector: int | None
    modulus: int
    exponent: int
    modulus_flash: int
    exponent_flash: int


@dataclass(frozen=True)
class VerifyResult:
    ok: bool
    reason: str
    selector: int
    modulus_bits: int
    key_limb_count: int
    result_limb_count: int
    result_equals_expected: bool
    digest_hex: str
    expected_hex: str
    result_hex: str


def load_image(path: Path) -> bytes:
    """Load the padded 1 MiB BTLD image or the raw 786432-byte image."""
    data = path.read_bytes()
    if len(data) == BTLD_FLASH_SIZE:
        data = b"\x00" * BTLD_FLASH_BASE + data
    elif len(data) == 0x100000 and data[:BTLD_FLASH_BASE] == b"\x00" * BTLD_FLASH_BASE:
        pass
    else:
        raise ValueError(
            f"unexpected image size {len(data)}; expected {BTLD_FLASH_SIZE} or 0x100000"
        )
    sha = hashlib.sha256(data[BTLD_FLASH_BASE:]).hexdigest()
    if sha != BTLD_SHA256:
        raise ValueError(f"BTLD SHA-256 mismatch: {sha} != {BTLD_SHA256}")
    return data


def limb_count(value: int) -> int:
    return 0 if value == 0 else (value.bit_length() + 31) // 32


def limbs_to_int(body: bytes) -> int:
    """Decode bigint limbs stored least-significant limb first, each BE32."""
    if len(body) % 4:
        raise ValueError("limb body length is not a multiple of 4")
    value = 0
    for i in range(0, len(body), 4):
        value |= int.from_bytes(body[i : i + 4], "big") << (32 * (i // 4))
    return value


def int_to_limbs(value: int, count: int) -> bytes:
    if value < 0 or value >= 1 << (32 * count):
        raise ValueError(f"value does not fit in {count} limbs")
    return b"".join(
        ((value >> (32 * i)) & 0xFFFFFFFF).to_bytes(4, "big") for i in range(count)
    )


def parse_public_key(image: bytes, index: int) -> PublicKey:
    base = KEY_TABLE_BASE + index * KEY_OBJECT_STRIDE
    count = int.from_bytes(image[base : base + 4], "big")
    if count != 0x20:
        raise ValueError(f"key {index}: unexpected modulus limb count {count}")
    modulus = limbs_to_int(image[base + 4 : base + 4 + 4 * count])
    exp_count = int.from_bytes(image[base + 132 : base + 136], "big")
    if exp_count != 1:
        raise ValueError(f"key {index}: unexpected exponent limb count {exp_count}")
    exponent = int.from_bytes(image[base + 136 : base + 140], "big")
    return PublicKey(
        index=index,
        selector=next((s for s, i in SELECTOR_TO_KEY_INDEX.items() if i == index), None),
        modulus=modulus,
        exponent=exponent,
        modulus_flash=base,
        exponent_flash=base + 132,
    )


def public_key_for_selector(image: bytes, selector: int) -> PublicKey:
    if selector not in SELECTOR_TO_KEY_INDEX:
        raise ValueError(f"selector {selector} is not implemented in 0xC12F8")
    return parse_public_key(image, SELECTOR_TO_KEY_INDEX[selector])


def btld_id(image: bytes) -> bytes:
    ident = image[BTLD_ID_ADDR : BTLD_ID_ADDR + 4]
    copy = image[BTLD_ID_COPY_ADDR : BTLD_ID_COPY_ADDR + 4]
    if ident != BTLD_ID or copy != BTLD_ID:
        raise ValueError(
            f"BTLD ID mismatch: at {BTLD_ID_ADDR:#x}={ident.hex()} "
            f"at {BTLD_ID_COPY_ADDR:#x}={copy.hex()}"
        )
    return ident


def compute_digest(request: bytes, seed: bytes, ident: bytes = BTLD_ID) -> bytes:
    if len(request) != 4:
        raise ValueError("request must be 4 bytes")
    if len(seed) != 8:
        raise ValueError("seed must be 8 bytes")
    if len(ident) != 4:
        raise ValueError("BTLD ID must be 4 bytes")
    return hashlib.md5(request + ident + seed).digest()


def digest_to_expected_int(digest: bytes) -> int:
    """c19BC compares result limb[i] to digest[4*i:4*i+4]; limbs are LSF."""
    if len(digest) != 16:
        raise ValueError("digest must be 16 bytes")
    return sum(
        int.from_bytes(digest[4 * i : 4 * i + 4], "big") << (32 * i) for i in range(4)
    )


def expected_to_word_reversed_bytes(expected: int) -> bytes:
    """The 16-byte big-endian representation of the value c19BC expects."""
    return expected.to_bytes(16, "big")


def decode_key_payload(payload: bytes) -> tuple[int, int]:
    """Decode the 132-byte 27 16 payload; returns (count, signature value)."""
    if len(payload) != 132:
        raise ValueError(f"key payload must be 132 bytes, got {len(payload)}")
    count = int.from_bytes(payload[:4], "big")
    if count > MAX_KEY_LIMBS:
        raise ValueError(f"key limb count {count} > {MAX_KEY_LIMBS}")
    body = payload[4 : 4 + 4 * count]
    return count, limbs_to_int(body)


def encode_key_payload(signature: int, count: int = 0x20) -> bytes:
    if count > MAX_KEY_LIMBS:
        raise ValueError("count > 32")
    return count.to_bytes(4, "big") + int_to_limbs(signature, count)


def verify_signature(
    image: bytes,
    request: bytes,
    seed: bytes,
    key_payload: bytes,
    selector: int,
) -> VerifyResult:
    key = public_key_for_selector(image, selector)
    ident = btld_id(image)
    digest = compute_digest(request, seed, ident)
    expected = digest_to_expected_int(digest)
    count, signature = decode_key_payload(key_payload)
    result = pow(signature, key.exponent, key.modulus)
    result_count = limb_count(result)
    equals = result == expected
    ok = result_count == 4 and equals
    if result_count != 4:
        reason = f"result limb count {result_count} != 4 (c1A00 rejects before compare)"
    elif not equals:
        reason = "result does not equal the word-ordered MD5 digest (c19BC returns 4)"
    else:
        reason = "result count 4 and full 16-byte compare matches"
    return VerifyResult(
        ok=ok,
        reason=reason,
        selector=selector,
        modulus_bits=key.modulus.bit_length(),
        key_limb_count=count,
        result_limb_count=result_count,
        result_equals_expected=equals,
        digest_hex=digest.hex(),
        expected_hex=f"0x{expected:032x}",
        result_hex=f"0x{result:032x}" if result.bit_length() <= 128 else f"0x{result:x}",
    )


def read_key_arg(value: str) -> bytes:
    """Accept 132 raw bytes in a file, or 264 hex chars with optional whitespace."""
    compact = "".join(value.split())
    if compact.startswith("0x") or compact.startswith("0X"):
        compact = compact[2:]
    if len(compact) == 264 and all(c in "0123456789abcdefABCDEF" for c in compact):
        return bytes.fromhex(compact)
    path = Path(value)
    try:
        is_file = path.is_file()
    except OSError:
        is_file = False
    if is_file:
        raw = path.read_bytes()
        if len(raw) == 132:
            return raw
        text = raw.decode("ascii", errors="ignore")
        hexstr = "".join(text.split())
        if hexstr.startswith("0x") or hexstr.startswith("0X"):
            hexstr = hexstr[2:]
        if len(hexstr) == 264 and all(c in "0123456789abcdefABCDEF" for c in hexstr):
            return bytes.fromhex(hexstr)
        raise ValueError(f"key file {path} is neither 132 raw bytes nor 264 hex chars")
    raise ValueError(
        "key must be 264 hex chars (132 bytes) or a path to a 132-byte/hex file"
    )


def cmd_extract(args: argparse.Namespace) -> int:
    image = load_image(args.image)
    print(f"BTLD 00001ABA 130_026_001  SHA-256 {BTLD_SHA256}")
    print(f"ID constant at flash {BTLD_ID_ADDR:#x} (shadow 0x1FFE45): {btld_id(image).hex()}")
    print("level byte -> selector: " + ", ".join(
        f"{lvl:#04x}->{sel}" for lvl, sel in LEVEL_TO_SELECTOR.items()
    ))
    for idx in range(5):
        key = parse_public_key(image, idx)
        sel = key.selector if key.selector is not None else "-"
        print(
            f"key[{idx}] selector={sel} modulus_flash={key.modulus_flash:#x} "
            f"exponent_flash={key.exponent_flash:#x} bits={key.modulus.bit_length()} "
            f"e={key.exponent}"
        )
        print(f"  n = {key.modulus:0256x}")
    return 0


def cmd_digest(args: argparse.Namespace) -> int:
    request = bytes.fromhex(args.request)
    seed = bytes.fromhex(args.seed)
    image = load_image(args.image)
    ident = btld_id(image)
    digest = compute_digest(request, seed, ident)
    expected = digest_to_expected_int(digest)
    print(f"request  = {request.hex()}")
    print(f"ident    = {ident.hex()}")
    print(f"seed     = {seed.hex()}")
    print(f"MD5      = {digest.hex()}")
    print(f"expected = 0x{expected:032x} (word-reversed 4 x BE32 limbs)")
    print(f"word-order bytes = {expected_to_word_reversed_bytes(expected).hex()}")
    print(f"standard BE MD5  = 0x{int.from_bytes(digest, 'big'):032x}")
    print(f"expected limb count = {limb_count(expected)} (c1A00 requires 4)")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    image = load_image(args.image)
    level = int(args.level, 0)
    if level not in LEVEL_TO_SELECTOR:
        raise SystemExit(f"level {level:#x} has no selector mapping in 0x14C89C/0x4D294")
    selector = LEVEL_TO_SELECTOR[level]
    request = bytes.fromhex(args.request)
    seed = bytes.fromhex(args.seed)
    payload = read_key_arg(args.key)
    result = verify_signature(image, request, seed, payload, selector)
    print(f"level={level:#04x} selector={selector} key_index={SELECTOR_TO_KEY_INDEX[selector]}")
    print(f"digest={result.digest_hex}")
    print(f"expected={result.expected_hex}")
    print(f"result={result.result_hex}")
    print(f"key_limb_count={result.key_limb_count} result_limb_count={result.result_limb_count}")
    print(f"result_equals_expected={result.result_equals_expected}")
    print(f"VERDICT: {'ACCEPT' if result.ok else 'REJECT'} - {result.reason}")
    return 0 if result.ok else 1


def cmd_attempt(args: argparse.Namespace) -> int:
    image = load_image(args.image)
    selector = 5 if args.level is None else LEVEL_TO_SELECTOR[int(args.level, 0)]
    key = public_key_for_selector(image, selector)
    ident = btld_id(image)
    request = bytes.fromhex(args.request)
    seed = bytes.fromhex(args.seed)
    digest = compute_digest(request, seed, ident)
    expected = digest_to_expected_int(digest)
    print(f"selector={selector} n_bits={key.modulus.bit_length()} e={key.exponent}")
    print(f"digest={digest.hex()} expected=0x{expected:032x}")
    candidates: list[tuple[str, int]] = [("0", 0), ("1", 1), ("n-1", key.modulus - 1)]
    for s in range(2, 1001):
        candidates.append((str(s), s))
    accepted = []
    for label, s in candidates:
        result = pow(s, key.exponent, key.modulus)
        rc = limb_count(result)
        if rc == 4 and result == expected:
            accepted.append((label, s))
            print(f"ACCEPT trivial signature {label}: s={s}")
    # The only e=3 shortcut for a fixed small message is a perfect cube.
    r = round(expected ** (1 / 3))
    cube = any(x * x * x == expected for x in range(max(0, r - 2), r + 3))
    print(f"perfect cube (integer): {cube}")
    print(f"trivial candidates accepted: {len(accepted)}")
    if not accepted:
        print("no trivial signature accepted (result limb count fails for 0/1; "
              "all other tested values miss the 16-byte digest)")
    return 0


def cmd_selftest(args: argparse.Namespace) -> int:
    image = load_image(args.image)
    # Validate the real image data is parsed correctly.
    ident = btld_id(image)
    assert ident == bytes.fromhex("00001aba")
    key = public_key_for_selector(image, 5)
    assert key.index == 2 and key.exponent == 3 and key.modulus.bit_length() == 1024
    print(f"real key[2]: flash {key.modulus_flash:#x}, bits {key.modulus.bit_length()}, e=3")
    try:
        from cryptography.hazmat.primitives.asymmetric import rsa
    except Exception as exc:
        print(f"selftest SKIPPED: cryptography not available: {exc}")
        return 2
    toy = rsa.generate_private_key(public_exponent=3, key_size=1024)
    nums = toy.private_numbers()
    n, e, d = (
        toy.public_key().public_numbers().n,
        toy.public_key().public_numbers().e,
        nums.d,
    )
    request = bytes.fromhex("11223344")
    seed = bytes.fromhex("0102030405060708")
    digest = compute_digest(request, seed)
    expected = digest_to_expected_int(digest)
    # Sign the word-ordered 128-bit value; c1A00 requires count 4.
    signature = pow(expected, d, n)
    payload = encode_key_payload(signature, 0x20)
    result = pow(signature, e, n)
    ok = limb_count(result) == 4 and result == expected
    print(f"toy digest={digest.hex()} expected=0x{expected:032x}")
    print(f"toy signature payload bytes={len(payload)} result_count={limb_count(result)}")
    print(f"toy verify with word-ordered digest: {'PASS' if ok else 'FAIL'}")
    if not ok:
        return 1
    # The standard big-endian MD5 interpretation must NOT verify with this signature.
    standard = int.from_bytes(digest, "big")
    standard_ok = pow(signature, e, n) == standard
    print(f"toy verify with standard BE MD5: {'PASS (unexpected)' if standard_ok else 'rejected (expected)'}")
    if standard_ok:
        return 1
    # A neighboring signature must fail.
    bad = pow((signature + 1) % n, e, n)
    print(f"toy tampered signature: {'REJECTED (expected)' if bad != expected else 'ACCEPTED (bad)'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, default=DEFAULT_IMAGE,
                        help="BTLD flash image (raw 786432 bytes or padded 1 MiB)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_extract = sub.add_parser("extract", help="print ID, level map and five keys")
    p_extract.set_defaults(func=cmd_extract)

    p_digest = sub.add_parser("digest", help="compute the verifier digest")
    p_digest.add_argument("--request", required=True, help="4-byte 27 15 request, hex")
    p_digest.add_argument("--seed", required=True, help="8-byte seed, hex")
    p_digest.set_defaults(func=cmd_digest)

    p_verify = sub.add_parser("verify", help="verify a 132-byte response")
    p_verify.add_argument("--level", default="0x15", help="SecurityAccess level, default 0x15")
    p_verify.add_argument("--request", required=True, help="4-byte request, hex")
    p_verify.add_argument("--seed", required=True, help="8-byte seed, hex")
    p_verify.add_argument("--key", required=True, help="132 bytes as hex, or a file")
    p_verify.set_defaults(func=cmd_verify)

    p_attempt = sub.add_parser("attempt", help="try trivial signatures against the target digest")
    p_attempt.add_argument("--level", default="0x15")
    p_attempt.add_argument("--request", default="00000000")
    p_attempt.add_argument("--seed", default="0000000000000000")
    p_attempt.set_defaults(func=cmd_attempt)

    p_selftest = sub.add_parser("selftest", help="validate the format with a toy RSA-1024 e=3 key")
    p_selftest.set_defaults(func=cmd_selftest)
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
