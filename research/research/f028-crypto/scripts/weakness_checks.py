#!/usr/bin/env python3
"""Weak-key checks for the five EntryNav1 BTLD RSA moduli.

Covers: Miller-Rabin, trial division to 2,000,000, pairwise GCD, perfect
powers, Fermat close-prime search, Pollard p-1 with B1=200000 and the exact
ROCA discrete-log fingerprint (primorial up to 167).
"""
from __future__ import annotations

import argparse
import math
import time
from pathlib import Path

from f028_verify import (
    BTLD_SHA256,
    DEFAULT_IMAGE,
    load_image,
    parse_public_key,
)

PRIMES_ROCA = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
    71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
    151, 157, 163, 167,
]


def sieve(limit: int) -> list[int]:
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if flags[i]:
            flags[i * i : limit + 1 : i] = b"\x00" * (((limit - i * i) // i) + 1)
    return [i for i, flag in enumerate(flags) if flag]


def is_probable_prime(n: int, bases: list[int] | None = None) -> bool:
    if n < 2:
        return False
    if bases is None:
        bases = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for p in small:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2
    for a in bases:
        if a >= n:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def perfect_power(n: int) -> tuple[int, int] | None:
    for k in range(2, 65):
        r = int(round(n ** (1.0 / k)))
        for candidate in range(max(2, r - 2), r + 3):
            if candidate ** k == n:
                return candidate, k
    return None


def fermat_factor(n: int, iterations: int) -> int | None:
    a = math.isqrt(n)
    if a * a < n:
        a += 1
    b2 = a * a - n
    for _ in range(iterations):
        b = math.isqrt(b2)
        if b * b == b2:
            p = a - b
            q = a + b
            if p > 1 and p * q == n:
                return p
        b2 += 2 * a + 1
        a += 1
    return None


def pollard_p_minus_1(n: int, primes: list[int], bound: int) -> int | None:
    a = 2
    for p in primes:
        if p > bound:
            break
        pk = p
        while pk * p <= bound:
            pk *= p
        a = pow(a, pk, n)
    g = math.gcd(a - 1, n)
    return g if 1 < g < n else None


def roca_dlog_fingerprint(n: int) -> bool:
    """Exact DlogFprint from the crocs-muni/roca detector (max_prime=167)."""
    modulus = 1
    phi = 1
    for p in PRIMES_ROCA:
        modulus *= p
        phi *= p - 1
    generator = 65537

    def factor_map(x: int) -> dict[int, int]:
        out: dict[int, int] = {}
        for p in PRIMES_ROCA:
            while x % p == 0:
                out[p] = out.get(p, 0) + 1
                x //= p
        return out

    # order of 65537 modulo the primorial
    if pow(generator, phi, modulus) != 1:
        return False
    order = phi
    for p, power in factor_map(phi).items():
        for _ in range(power):
            candidate = order // p
            if pow(generator, candidate, modulus) == 1:
                order = candidate
            else:
                break
    if pow(n % modulus, order, modulus) != 1:
        return False
    factors = factor_map(order)
    residues: list[int] = []
    moduli: list[int] = []
    for p, power in factors.items():
        p_power = p ** power
        div = order // p_power
        g_dash = pow(generator, div, modulus)
        h_dash = pow(n % modulus, div, modulus)
        found = False
        for i in range(p_power):
            if pow(g_dash, i, modulus) == h_dash:
                residues.append(i)
                moduli.append(p_power)
                found = True
                break
        if not found:
            return False
    product = 1
    for m in moduli:
        product *= m
    total = 0
    for m_i, r_i in zip(moduli, residues):
        part = product // m_i
        total += r_i * pow(part, -1, m_i) * part
    # Any CRT solution means the fingerprint is present.
    return pow(n % modulus, order, modulus) == 1 and bool(moduli)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, default=DEFAULT_IMAGE)
    parser.add_argument("--trial-limit", type=int, default=2_000_000)
    parser.add_argument("--fermat-iterations", type=int, default=50_000)
    parser.add_argument("--p1-bound", type=int, default=200_000)
    args = parser.parse_args()

    image = load_image(args.image)
    keys = [parse_public_key(image, i) for i in range(5)]
    print(f"BTLD 00001ABA 130_026_001  SHA-256 {BTLD_SHA256}")
    print(f"trial division up to {args.trial_limit}, Fermat {args.fermat_iterations} "
          f"iterations, Pollard p-1 B1={args.p1_bound}, ROCA primorial<=167")
    t0 = time.time()
    primes = sieve(args.trial_limit)
    print(f"sieve primes={len(primes)} ({time.time() - t0:.2f}s)")

    for key in keys:
        n = key.modulus
        t = time.time()
        small_factor = None
        for p in primes:
            if n % p == 0:
                small_factor = p
                break
        pp = perfect_power(n)
        fermat = fermat_factor(n, args.fermat_iterations)
        p1 = pollard_p_minus_1(n, primes, args.p1_bound)
        roca = roca_dlog_fingerprint(n)
        print(
            f"key[{key.index}] bits={n.bit_length()} odd={bool(n & 1)} "
            f"probable_prime={is_probable_prime(n)} small_factor<={args.trial_limit}:"
            f"{small_factor} perfect_power={pp} fermat={fermat} p-1={p1} "
            f"roca_dlog={roca} ({time.time() - t:.2f}s)"
        )
    for i in range(5):
        for j in range(i + 1, 5):
            g = math.gcd(keys[i].modulus, keys[j].modulus)
            print(f"gcd(key[{i}],key[{j}])={g if g != 1 else 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
