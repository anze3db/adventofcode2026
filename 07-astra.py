"""🎄 Solution for Day 7 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 07-astra.py
"""

inp = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
part1_asserts = [
    (inp, "10185,13797"),
]
part2_asserts = []


def part1(inp):
    rules = dict(line.split(" is ") for line in inp.splitlines())
    known = {}

    def point(name):
        if name in known:
            return known[name]
        rule = rules[name]
        if rule.startswith("at "):
            x, y = map(int, rule[3:].split(","))
        elif rule.startswith("between "):
            a, b = rule[8:].split(" and ")
            x, y = point(a)
            u, v = point(b)
            x, y = (x + u) // 2, (y + v) // 2
        else:
            delta, a = rule.split(" from ")
            x, y = point(a)
            u, v = map(int, delta.split(","))
            x, y = x + u, y + v
        known[name] = x, y
        return x, y

    x, y = point("SHOVEL")
    return f"{x},{y}"


def part2(inp):
    # Sparse fraction-free elimination. Only reduce the leading variable
    # until a new pivot is found. Reduce X against the same basis last.
    pivots = {}
    for line in [*inp.splitlines(), None]:
        if line is None:
            row = {"X": 1}
            scale = 1
            x = y = 0
        else:
            name, rule = line.split(" is ")
            if rule.startswith("at "):
                row = {name: 1}
                x, y = map(int, rule[3:].split(","))
            elif rule.startswith("between "):
                a, b = rule[8:].split(" and ")
                row = {name: 2}
                row[a] = row.get(a, 0) - 1
                row[b] = row.get(b, 0) - 1
                x = y = 0
            else:
                delta, a = rule.split(" from ")
                row = {name: 1, a: -1}
                x, y = map(int, delta.split(","))
        while row:
            k = min(row)
            m = row.pop(k)
            if not m:
                continue
            if k not in pivots:
                if line is None:
                    raise ValueError("X is underdetermined")
                pivots[k] = m, row, x, y
                break
            n, other, u, v = pivots[k]
            if n != 1:
                row = {a: b * n for a, b in row.items()}
                if line is None:
                    scale *= n
            for a, b in other.items():
                row[a] = row.get(a, 0) - m * b
            x, y = x * n - m * u, y * n - m * v
    from fractions import Fraction

    return f"{Fraction(-x, scale)},{Fraction(-y, scale)}"
