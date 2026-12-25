"""🎄 Solution for Day 3 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 03-opus-5.6.py
"""

from itertools import repeat
from operator import and_, rshift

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

_BITS = bytes.maketrans(b"#.\n", b"100")


def _parse(inp: str) -> tuple[int, int, int]:
    """The grid as one big int, a bit per cell. The newline stays in as an empty last column, and the
    whole grid is rotated by 180 degrees (first cell = highest bit), which doesn't change any count."""
    b = inp.strip().encode()
    w = b.find(b"\n") + 1
    g = int(b.translate(_BITS), 2)
    return g << 1, w, (len(b) + 1) // w


def _columns(w: int, h: int) -> int:
    """Every column except the last. (cols & cols >> 1 then drops one more column each time.)"""
    return ((1 << w * h) - 1) // ((1 << w) - 1) * ((1 << w - 1) - 1)


def part1(inp: str) -> str | int | None:
    g, w, h = _parse(inp)
    cols = _columns(w, h)
    res = 0
    for s in range(1, min(h, w - 1)):
        v = g & (g >> s * w)  # both ends of a vertical side
        res += (v & (v >> s) & cols).bit_count()
        cols &= cols >> (w + 1)  # one column and one row less
    return res


def part2(inp: str) -> str | int | None:
    # Take a square whose bounding box is s x s. Going round, its corners are on the
    #   top side, a from the left    right side, a from the top
    #   bottom side, a from the right    left side, a from the bottom.
    # Seen from the box's top left corner p, "top" is p + a columns and "left" is p + (s - a) rows.
    # Seen from the bottom right corner q, "bottom" is q - a columns and "right" is q - (s - a) rows.
    # So with the grid shifted by every number of columns and of rows up front (4 x 140 shifts), the
    # boxes that have two of the corners are a plain AND, and the only shift left per (s, a) is the
    # one that lines up q with p. ANDs and popcounts are several times cheaper than shifts.
    #
    # The same works from the top right and bottom left corners, with a and s - a swapped. Always
    # using the larger of the two as the column distance means that boxes which wrap round the edge of
    # the grid never match, so no column masks are needed either.
    g, w, h = _parse(inp)
    full = (1 << w * h) - 1
    m = min(h, w - 1)
    east, west = [g], [g]  # cells with a tree a columns to one side / to the other
    cols = _columns(w, h)
    for a in range(1, m):
        east.append((g >> a) & cols)
        west.append((g & cols) << a)
        cols &= cols >> 1
    south = [g >> a * w for a in range(m)]
    north = [(g << a * w) & full for a in range(m)]
    count = int.bit_count
    res = 0
    for s in range(1, m):
        i, j, k = (s + 1) // 2, s // 2, s // 2 + 1
        rows_s, rows_n = south[j::-1], north[j::-1]
        q = map(rshift, map(and_, west[i : s + 1], rows_n), repeat(s * (w + 1)))
        res += sum(map(count, map(and_, map(and_, q, east[i : s + 1]), rows_s)))
        rows_s, rows_n = south[s - k : 0 : -1], north[s - k : 0 : -1]
        q = map(rshift, map(and_, east[k:s], rows_n), repeat(s * (w - 1)))
        res += sum(map(count, map(and_, map(and_, q, west[k:s]), rows_s)))
    return res
