"""🎄 Solution for Day 4 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 04-claude.py

A barcode has period p iff, in every residue class mod p, all known colours
agree. Equivalently: no two *different* known colours sit at a distance that
is a multiple of p. Both parts are built on that "bad distance" view.
"""

inp = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""
part1_asserts = [
    (inp, 16),  # 16 (3 + 2 + 5 + 4 + 1 + 1)
]
inp2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""
part2_asserts = [
    (inp2, 16),  # remove new lines, solution is rrovbrgogryybvro
]

COLORS = b"rgbyov"

# ---------------------------------------------------------------- part 1
# Colour -> hex digit 1..6, '?' -> 0, newline -> tab (for expandtabs padding).
_HEX = bytes.maketrans(b"?" + COLORS + b"\n", b"0123456\t")
_PAD = bytes.maketrans(b" ", b"0")


def part1(inp: str) -> int:
    b = inp.encode().translate(_HEX)
    if b[-1] != 9:
        b += b"\t"
    n = b.count(b"\t")
    W = 8  # longest line in real inputs; widened below if needed
    s = b.expandtabs(W + 1)  # every line padded with '?' to exactly W+1 slots
    if len(s) != n * (W + 1):
        W = max(map(len, inp.split()))
        s = b.expandtabs(W + 1)
    s = s.translate(_PAD)
    # Transpose: C[j] holds char j of every line, one hex nibble per line.
    S1 = int.from_bytes(b"\x11" * ((n + 1) >> 1)) >> 4 * (n & 1)
    S7 = S1 * 7
    S8 = S1 << 3
    C = [int(s[j :: W + 1], 16) for j in range(W)]
    K = [(c + S7) & S8 for c in C]  # bit 3 of a nibble: char is a colour
    # B[d]: bit 3 of a line's nibble set iff the line has two different
    # colours at distance d.  (x ^ y) + 7 carries into bit 3 iff x != y.
    B = [0] * W
    for j in range(W - 1):
        cj, kj = C[j], K[j]
        for d in range(1, W - j):
            B[d] |= ((cj ^ C[j + d]) + S7) & kj & K[j + d]
    # p is invalid iff some multiple of p is a bad distance.  A line's answer
    # is 1 + (number of leading invalid p), summed via popcounts.
    P = 0
    for x in B:
        P |= x
    tot = n + P.bit_count()
    for p in range(2, W):
        inv = 0
        for m in range(p, W, p):
            inv |= B[m]
        P &= inv
        if not P:
            break
        tot += P.bit_count()
    return tot


# ---------------------------------------------------------------- part 2
_ONEHOT = bytes.maketrans(b"?" + COLORS, bytes([0, 1, 2, 4, 8, 16, 32]))
# For colour c: '1' where the char is a colour other than c, else '0'.
_NOT = [
    (c, bytes.maketrans(b"?" + COLORS, b"0" + bytes(48 + (o != c) for o in COLORS)))
    for c in COLORS
]


def _valid(s: bytes, oh: bytes, p: int) -> bool:
    """Full check: every residue class mod p holds at most one colour."""
    n = len(s)
    if p * p <= n:  # few classes: check each with a set
        for r in range(p):
            st = set(s[r::p])
            if len(st) > 2 or (len(st) == 2 and 63 not in st):  # 63 == '?'
                return False
        return True
    # Few rows: OR the one-hot rows together (one byte lane per class);
    # a lane with two or more bits set is a conflict (SWAR v & (v - 1)).
    V = 0
    for k in range(0, n, p):
        V |= int.from_bytes(oh[k : k + p], "little")
    H = int.from_bytes(b"\x80" * p, "little")
    return not V & ((V | H) - (H >> 7))


def part2(inp: str) -> int:
    s = inp.encode().translate(None, b"\n")
    n = len(s)
    oh = s.translate(_ONEHOT)
    lo, W = 1, 2048
    while True:  # search p in growing windows [lo, W)
        W = min(W, n + 1)
        r = s[W - 1 :: -1]  # reversed so bit j <-> s[j]
        notc = {c: int(r.translate(t), 2) for c, t in _NOT}
        # Sieve: each known colour near the start marks the distances to all
        # differing colours as bad; p equal to a bad distance is impossible.
        D = 0
        for i in range(min(n, 64)):
            c = s[i]
            if c != 63:
                D |= notc[c] >> i
        Z = ~D & ((1 << W) - (1 << lo))  # surviving candidates, low to high
        while Z:
            low = Z & -Z
            p = low.bit_length() - 1
            if _valid(s, oh, p):
                return p
            Z ^= low
        lo, W = W, 2 * W
