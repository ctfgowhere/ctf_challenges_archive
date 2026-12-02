#!/usr/bin/env python3
"""Public weak-key construction for Residue of Trust."""

import hashlib
import math


PUBLIC_EXPONENT = 65537
ROCA_GENERATOR = 65537
UNKNOWN_CYCLE_BITS = 18


def primes_through(limit):
    result = []
    for candidate in range(2, limit + 1):
        if all(candidate % prime for prime in result if prime * prime <= candidate):
            result.append(candidate)
    return result


PROFILE_PRIMES = primes_through(167)
M = math.prod(PROFILE_PRIMES)


def multiplicative_order(base, modulus):
    value = 1
    for order in range(1, modulus):
        value = value * base % modulus
        if value == 1:
            return order
    raise ValueError("base is not a unit")


SUBGROUP_ORDER = math.lcm(
    *(multiplicative_order(ROCA_GENERATOR, prime) for prime in PROFILE_PRIMES)
)
SUBGROUP_RESIDUES = {
    prime: {
        pow(ROCA_GENERATOR, exponent, prime)
        for exponent in range(multiplicative_order(ROCA_GENERATOR, prime))
    }
    for prime in PROFILE_PRIMES
}


def has_legacy_fingerprint(modulus):
    return all(modulus % prime in SUBGROUP_RESIDUES[prime] for prime in PROFILE_PRIMES)


def legacy_prime(cofactor, cycle):
    """The retired accelerator generated candidate primes this way."""
    residue = pow(ROCA_GENERATOR, cycle, M)
    return cofactor * M + residue


def diagnostic_page(cycle):
    return cycle >> UNKNOWN_CYCLE_BITS


def parse_capsule(plaintext):
    if not plaintext.startswith(b"ROT2\x00") or len(plaintext) < 23:
        return None
    size = int.from_bytes(plaintext[5:7], "big")
    prefix = plaintext[: 7 + size]
    if len(plaintext) != len(prefix) + 16:
        return None
    if hashlib.sha256(prefix).digest()[:16] != plaintext[-16:]:
        return None
    return plaintext[7 : 7 + size].decode()


# fleet.json contains twenty 512-bit RSA moduli. Exactly two were generated
# with legacy_prime() for both factors. For every device, only six of its nine
# diagnostic CRT shards are correct; the other three residues are corrupted.
