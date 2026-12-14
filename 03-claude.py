"""🎄 Solution for Day 3 of Advent of Code 2026 🎄

Count squares whose four corners are all trees: axis-aligned ones in part 1,
any orientation in part 2.

Speed trick: the grid is one big int (bit r*w + c = cell (r, c)), so checking a
square shape at *every* position at once is a couple of shifts + ANDs + a
bit_count. Wrap-around between rows is avoided by pre-masking the grid's
columns instead of padding it.

Usage:

uv run adventofcode run 03-claude.py
"""

inp0 = """...
#..
...
...
"""
inp1 = """#...#
.....
.....
.....
#...#"""
inp2 = """.#..#
.....
.....
.#..#
....."""
inp3 = """.....
.....
.##..
.##..
....."""
inp4 = """#.###
.##.#
##.##
.#.#.
.##.#"""
inp5 = """#..#
.##.
.##.
#..#"""
inp6 = """#...#
.....
..#.#
.....
#.#.#"""
inp7 = """#...#..
.......
..#...#
.......
#...#..
.......
..#...#"""
inp8 = """.##..
.##.#
.....
#.##.
..##."""
inp9 = """#.#.#
.....
#.#.#
.....
#.#.#"""
inp10 = """#####
#####
#####
#####
#####"""

part1_asserts = [
    (inp0, 0),
    (inp1, 1),
    (inp2, 1),
    (inp3, 1),
    (inp4, 1),
    (inp5, 2),
    (inp6, 2),
    (inp7, 2),
    (inp8, 2),
    (inp9, 5),
    (inp10, 30),
]
p2inp1 = """#...#
.....
.....
.....
#...#"""
p2inp2 = """.#...
....#
.....
#....
...#."""
p2inp3 = """..#..
.....
#...#
.....
..#.."""
p2inp4 = """....#..
.......
#......
.......
......#
.......
..#...."""
p2inp5 = """#..#..#
.......
.......
#..#..#
.......
.......
#..#..#"""
p2inp6 = """..#....
....#..
.#....#
...#...
#....#.
..#....
....#.."""
p2inp7 = """#.###
.##.#
##.##
.#.#.
.##.#"""
p2inp8 = """#######
#######
#######
#######
#######
#######
#######"""
part2_asserts = [
    (p2inp1, 1),
    (p2inp2, 1),
    (p2inp3, 1),
    (p2inp4, 1),
    (p2inp5, 6),
    (p2inp6, 6),
    (p2inp7, 5),
    (p2inp8, 196),
]

_TABLE = str.maketrans("#.", "10")


def _parse(inp):
    """Grid as an int with bit r*w + c set for a tree at (r, c), plus
    `ones`: every in-grid bit set, and `hi1`: every column except the last."""
    rows = inp.split()
    n, w = len(rows), len(rows[0])
    G = int("".join(rows)[::-1].translate(_TABLE), 2)
    ones = (1 << (n * w)) - 1
    hi1 = ones ^ (int(("0" * (w - 1) + "1") * n, 2) << (w - 1))
    return G, n, w, ones, hi1


def part1(inp: str) -> str | int | None:
    G, n, w, h, hi1 = _parse(inp)
    res = 0
    for s in range(1, min(n, w)):
        # column mask (columns <= w-1-s), trimmed to n-s rows as we go
        h = (h >> (w + 1)) & hi1
        # V: trees with a tree s rows below; X: ...and both have a tree s to
        # the right. Masking with h drops pairs that wrapped into the next row.
        V = G & (G >> (s * w))
        res += (V & (V >> s) & h).bit_count()
    return res


def part2(inp: str) -> str | int | None:
    # A square is q, q+(a,b), q+(b,-a), q+(a+b,b-a) with a >= 0, b >= 1
    # (each square counted once).  Pair map H marks q where q and q+u are both
    # trees; the square count is popcount(H & H shifted by the other side),
    # i.e. ~5 big-int ops per side vector instead of a loop over trees.
    # Pre-masking G's columns (hi[b] / lo[a]) makes the "natural" side choice
    # (the one with the smaller row offset) wrap-free. When the other side's
    # row offset is much bigger, H gets much smaller by using it instead, at
    # the price of one extra column mask on the (small) result.
    G, n, w, h, hi1 = _parse(inp)
    # HIM[k]: columns <= w-1-k, LOM[k]: columns >= k
    HIM = [h]
    for _ in range(1, w):
        h = (h >> 1) & hi1
        HIM.append(h)
    LOM = [m << k for k, m in enumerate(HIM)]
    n = min(n, w)  # squares must fit both dimensions
    hi = [G & m for m in HIM]  # trees in columns <= w-1-b
    lo = [G & m for m in LOM]  # trees in columns >= a
    res = 0
    for a in range(n - 1):
        aw = a * w
        La = lo[a]
        e = n - a
        # a > b: natural pairs are (q, q+(b,-a)); for large a use (a,b) + mask
        c = max(1, min(3 * a - n, e))
        for b in range(1, c):
            H = hi[b] & (G >> (aw + b))
            res += (H & (H >> (b * w - a)) & LOM[a - b]).bit_count()
        for b in range(c, min(a, e)):
            H = La & (G >> (b * w - a))
            res += (H & (H >> (aw + b))).bit_count()
        # a <= b: natural pairs are (q, q+(a,b)); for large b use (b,-a) + mask
        c = max(1, a, min((n + a) // 3 + 1, e))
        for b in range(max(1, a), c):
            H = hi[b] & (G >> (aw + b))
            res += (H & (H >> (b * w - a))).bit_count()
        for b in range(c, e):
            H = La & (G >> (b * w - a))
            res += (H & (H >> (aw + b)) & HIM[b - a]).bit_count()
    return res
