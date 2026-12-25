"""🎄 Solution for Day 4 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 04-opus-5.6.py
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

# ---- part 1: all barcodes at once, one hex digit per barcode ----
# "?" -> 0, colours -> 1..6. Newlines become tabs, so that expandtabs() pads every line.
_DIGIT = bytes.maketrans(b"?rgbyov\n", b"0123456\t")
_PAD = bytes.maketrans(b" ", b"0")


def part1(inp: str) -> str | int | None:
    b = inp.strip().encode().translate(_DIGIT) + b"\t"
    n = b.count(b"\t")
    size = 8  # longest line in real inputs
    table = b.expandtabs(size + 1)
    if len(table) != n * (size + 1):
        size = max(map(len, inp.split()))
        table = b.expandtabs(size + 1)
    table = table.translate(_PAD)

    ones = int(b"1" * n, 16)
    seven = ones * 7
    eight = ones << 3
    # chars[j]: character j of every barcode. known[j]: bit 3 of a digit is set if it is a colour.
    chars = [int(table[j :: size + 1], 16) for j in range(size)]
    known = [(c + seven) & eight for c in chars]

    # differ[d]: bit 3 is set if a barcode has two different colours at distance d.
    differ = [0] * size
    for j, (cj, kj) in enumerate(zip(chars, known)):
        for d in range(1, size - j):
            differ[d] |= ((cj ^ chars[j + d]) + seven) & kj & known[j + d]

    # A pattern length p fails if any multiple of p is such a distance. Each barcode scores 1 + the number of lengths that fail before the
    # first one that fits.
    failing = 0
    for x in differ:
        failing |= x
    total = n + failing.bit_count()  # p = 1
    for p in range(2, size):
        bad = differ[p]
        for m in range(2 * p, size, p):
            bad |= differ[m]
        failing &= bad
        if not failing:
            break
        total += failing.bit_count()
    return total


# ---- part 2: a single long barcode ----
_ONE_BIT = bytes.maketrans(b"?rgbyov", bytes([0, 1, 2, 4, 8, 16, 32]))
# The colours again as numbers 1..6, split into three planes of binary digits.
_PLANES = [
    bytes.maketrans(bytes([0, 1, 2, 4, 8, 16, 32]), bytes(48 + (c >> k & 1) for c in range(7)))
    for k in range(3)
]


def _fits(s: bytes, p: int) -> bool:
    """Does every position of a pattern of length p see at most one colour?"""
    if p * p <= len(s):
        return all(len(set(s[r::p]) - {0}) < 2 for r in range(p))
    seen = 0
    for k in range(0, len(s), p):
        seen |= int.from_bytes(s[k : k + p], "little")
    low = int.from_bytes(b"\x01" * p, "little")
    return not seen & ((seen | low << 7) - low)  # any byte with two bits set?


def part2(inp: str) -> str | int | None:
    s = inp.encode().translate(None, b"\n").translate(_ONE_BIT)
    n = len(s)
    lo, hi = 1, 2048
    while True:  # look for lengths in lo..hi-1, then in longer and longer windows
        hi = min(hi, n + 1)
        window = s[hi - 1 :: -1]  # reversed, so that bit i is character i
        b0, b1, b2 = (int(window.translate(t), 2) for t in _PLANES)
        known = b0 | b1 | b2
        other = {}  # one-bit colour -> where the known characters of a different colour are
        for c in range(1, 7):
            x = ~b0 if c & 1 else b0
            x |= ~b1 if c & 2 else b1
            x |= ~b2 if c & 4 else b2
            other[1 << c - 1] = x & known
        # Two different colours at distance p rule p out. The first few characters are enough to
        # rule out nearly everything, what's left gets the full check.
        bad = 0
        for i, c in enumerate(s[: min(n, 64)]):
            if c:
                bad |= other[c] >> i
        left = ~bad & ((1 << hi) - (1 << lo))
        while left:
            low = left & -left
            p = low.bit_length() - 1
            if _fits(s, p):
                return p
            left ^= low
        lo, hi = hi, 2 * hi
