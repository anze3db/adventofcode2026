"""🎄 Solution for Day 3 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 03-astra.py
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


def squares(inp, tilted):
    rows = inp.splitlines()
    w = len(rows[0])
    h = len(rows)
    trees = int("".join(rows).replace(".", "0").replace("#", "1"), 2)
    total = 0
    # Anchor at the left vertex. The other vertices lie a and b
    # columns away and the opposite corner lies a+b columns away.
    mask = ((1 << (w * h)) - 1) // ((1 << w) - 1)
    columns = 0
    for size in range(1, min(w, h)):
        columns = (columns << 1) | mask
        left = trees & ~(columns << (w - size))
        # Reading the grid backwards rotates it by 180 degrees.
        pairs = trees & (trees >> (size * w))
        total += (left & pairs & (pairs >> size)).bit_count()
        if tilted:
            for a in range(1, size):
                b = size - a
                pairs = trees & (trees >> (b * w + a))
                total += (((left & pairs) >> (a * w - b)) & pairs).bit_count()
    return total


def part1(inp):
    return squares(inp, False)


def part2(inp):
    return squares(inp, True)
