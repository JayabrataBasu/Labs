"""Philox4x32-10 counter-based random numbers, the same function as `crates/lab-rng` (DR-003).

A draw is a pure function of (seed, stream, tick, subject, index), so results do not depend on the order in
which rules or firms are processed. Integer arithmetic only.
"""

M0 = 0xD2511F53
M1 = 0xCD9E8D57
W0 = 0x9E3779B9
W1 = 0xBB67AE85
MASK = 0xFFFFFFFF


def philox4x32_10(ctr, key):
    c0, c1, c2, c3 = ctr
    k0, k1 = key
    for rnd in range(10):
        if rnd > 0:
            k0 = (k0 + W0) & MASK
            k1 = (k1 + W1) & MASK
        p0 = M0 * c0
        p1 = M1 * c2
        c0, c1, c2, c3 = ((p1 >> 32) ^ c1 ^ k0) & MASK, p1 & MASK, ((p0 >> 32) ^ c3 ^ k1) & MASK, p0 & MASK
    return [c0, c1, c2, c3]


def draw(seed, stream, tick, subject, index):
    """Four 32-bit words for (tick, subject, index) under one rule stream; same layout as `RuleRng::draw`."""
    for name, value, bits in (("seed", seed, 64), ("stream", stream, 16), ("tick", tick, 32), ("subject", subject, 64), ("index", index, 16)):
        if not 0 <= value < 1 << bits:
            raise ValueError(f"{name} {value} does not fit in {bits} bits")
    return philox4x32_10([tick, subject & MASK, subject >> 32, (stream << 16) | index], [seed & MASK, seed >> 32])


def below(x, n):
    """Maps a 32-bit word to 0..n-1 without floats: floor(x * n / 2^32)."""
    if n <= 0:
        raise ValueError("below: n must be positive")
    return (x * n) >> 32
