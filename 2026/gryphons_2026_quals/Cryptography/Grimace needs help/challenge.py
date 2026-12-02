#!/usr/bin/env python3
"""The encryption used by Grimace's evil twin."""

import json
import secrets

P = (1 << 127) - 1


def mul(x, y, p):
    """Multiply two pairs using the rule from the problem statement."""
    return ((x[0] * y[0]) % p, (x[0] * y[1] + x[1] * y[0]) % p)


def power(x, n, p):
    out = (1, 0)
    while n:
        if n & 1:
            out = mul(out, x, p)
        x = mul(x, x, p)
        n >>= 1
    return out


def generate(flag, rng):
    g = (rng.randrange(2, P), rng.randrange(1, P))
    secret = rng.randrange(2, P)
    public = power(g, secret, P)
    ciphertext = []
    for offset in range(0, len(flag), 15):
        raw = flag[offset:offset + 15]
        message = int.from_bytes(raw, "big")
        k = rng.randrange(2, P)
        c1 = power(g, k, P)
        shared = power(public, k, P)
        ciphertext.append({"c1": c1, "c2": message * shared[0] % P, "length": len(raw)})
    return {"p": P, "base": g, "public": public, "ciphertext": ciphertext}


def main():
    from secret import FLAG
    print(json.dumps(generate(FLAG, secrets.SystemRandom()), indent=2))


if __name__ == "__main__":
    main()
