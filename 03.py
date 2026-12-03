"""🎄 Solution for Day 3 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 03.py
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


def part1(inp: str) -> str | int | None:
    trees = set()
    for i, row in enumerate(inp.splitlines()):
        for j, column in enumerate(row):
            if column == "#":
                trees.add((i, j))
    max_size = len(inp.splitlines())
    res = 0
    for tree_x, tree_y in trees:
        for size in range(1, max_size + 1):
            for candidate_x, candidate_y in ((0, size), (size, 0), (size, size)):
                if (candidate_x + tree_x, candidate_y + tree_y) not in trees:
                    break
            else:
                res += 1

    return res


def part2(inp: str) -> str | int | None:
    trees = set()
    for i, row in enumerate(inp.splitlines()):
        for j, column in enumerate(row):
            if column == "#":
                trees.add((i, j))
    max_size = len(inp.splitlines())
    res = 0
    for tree_x, tree_y in trees:
        for size in range(1, max_size + 1):
            for rotation in range(size):
                a, b = rotation, size - rotation
                for candidate_x, candidate_y in ((a, b), (-b, a), (a - b, a + b)):
                    if (candidate_x + tree_x, candidate_y + tree_y) not in trees:
                        break
                else:
                    res += 1

    return res
