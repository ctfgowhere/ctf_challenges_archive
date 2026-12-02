#!/usr/bin/env python3
"""Public Boolean construction used by the Facet 97 oracle.

This is a bespoke low-degree Boolean function, not a named block or stream
cipher. A facet sweep is a higher-order derivative (cube sum) of the hidden
primitive. The service evaluates that expensive sum virtually.
"""


KEY_BITS = 96
LOW_BANK_BITS = 64
HIGH_BANK_BITS = 32
LANES = 4


def parity(value):
    return value.bit_count() & 1


def cube_sum(primitive, key, base, cube_bits, lane):
    """Definition of the value returned by one facet and one output lane."""
    result = 0
    for vertex in range(1 << len(cube_bits)):
        public_input = base
        for index, bit in enumerate(cube_bits):
            if vertex >> index & 1:
                public_input ^= 1 << bit
        result ^= primitive(key, public_input) >> lane & 1
    return result


def evaluate_superpolynomial(config, key):
    """Equivalent low-degree forms used internally after taking a cube sum.

    Coefficient masks and the production key are private. Training queries let
    players evaluate these forms at chosen 96-bit keys.
    """
    result = config["constant"]
    kind = config["kind"]
    if kind in {"affine", "quadratic"}:
        result ^= parity(key & int(config["linear"], 16))
    if kind == "quadratic":
        first, second = (int(value, 16) for value in config["factors"])
        result ^= parity(key & first) & parity(key & second)
    elif kind == "conditional":
        result ^= parity(key & int(config["low_linear"], 16))
        result ^= parity(key & int(config["high_linear"], 16))
        result ^= parity(key & int(config["gate_low"], 16)) & parity(
            key & int(config["gate_high"], 16)
        )
    return result


# facets.json publishes each cube's base and bit positions. The TCP interface:
#   {"op":"train",  "facet":"F-0123", "key":"12-byte hex"}
#   {"op":"target", "facet":"F-0123"}
#   {"op":"redeem", "key":"12-byte hex"}
# Each sweep returns four cube sums packed into the low nibble of `sums`.
