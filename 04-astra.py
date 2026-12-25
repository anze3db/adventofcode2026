"""🎄 Solution for Day 4 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 04-astra.py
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


def period(line):
    n = len(line)
    for p in range(1, n):
        pattern = line[:p]
        for j in range(p, n):
            c = line[j]
            if c == 63:
                continue
            k = j % p
            if pattern[k] == 63:
                pattern[k] = c
            elif pattern[k] != c:
                break
        else:
            return p
    return n


def part1(inp):
    # Compare all barcodes at once, with one bit per character.
    # A mismatch at distance d rules out every period dividing d.
    lines = inp.splitlines()
    if not lines:
        return 0
    width = max(map(len, lines))
    width = 1 << (width - 1).bit_length()
    if width > 32:
        return sum(map(period, bytearray(inp, "ascii").splitlines()))
    s = "".join(line.ljust(width, "?") for line in lines)
    known = int(s.translate(str.maketrans("roygbv?", "1111110")), 2)
    planes = [
        int(s.translate(str.maketrans("roygbv?", bits)), 2)
        for bits in ("0101010", "0011000", "0000110")
    ]
    starts = ((1 << len(s)) - 1) // ((1 << width) - 1)
    conflicts = [0]
    for d in range(1, width):
        bad = 0
        for plane in planes:
            bad |= plane ^ (plane >> d)
        bad &= known & (known >> d) & (starts * ((1 << (width - d)) - 1))
        step = 1
        while step < width - d:
            bad |= bad >> step
            step *= 2
        conflicts.append(bad & starts)
    total = len(lines)
    possible = starts
    for p in range(1, width):
        invalid = 0
        for d in range(p, width, p):
            invalid |= conflicts[d]
        possible &= invalid
        total += possible.bit_count()
    return total


def part2(inp):
    line = inp.replace("\n", "")
    # Compare a short prefix with every possible offset in parallel.
    # Bit p survives only if no known colors p places apart disagree.
    n = len(line)
    candidates = (1 << n) - 1
    conflicts = {
        c: int(
            line[::-1].translate(
                str.maketrans(
                    "roygbv?", "".join("0" if t in (c, "?") else "1" for t in "roygbv?")
                )
            )
            or "0",
            2,
        )
        for c in "roygbv"
    }
    for i, c in enumerate(line[:256]):
        if c != "?":
            candidates &= ~(conflicts[c] >> i)
    candidates &= ~1
    known = int(line[::-1].translate(str.maketrans("roygbv?", "1111110")) or "0", 2)
    while candidates:
        bit = candidates & -candidates
        p = bit.bit_length() - 1
        # Fold all copies of the period together by repeated doubling.
        used = 0
        for wrong in conflicts.values():
            color = known ^ wrong
            step = p
            while step < n:
                color |= color >> step
                step *= 2
            if used & color:
                break
            used |= color
        else:
            return p
        candidates ^= bit
    return n
