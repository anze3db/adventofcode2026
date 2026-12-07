"""🎄 Solution for Day 7 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 07.py
"""

from fractions import Fraction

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


class Direction:
    def __init__(self, line, directions):
        self.directions = directions
        self.point, rest = line.split(" is ")
        self.x, self.y = None, None
        self.between1, self.between2 = None, None
        self.relx, self.rely = None, None
        if "at" in rest:
            rest = rest.replace("at ", "")
            self.x, self.y = map(int, rest.split(","))
        elif "between" in rest:
            rest = rest.replace("between ", "")
            self.between1, self.between2 = rest.split(" and ")
        elif "from" in rest:
            xy, self.from_point = rest.split(" from ")
            self.relx, self.rely = map(int, xy.split(","))

        self.directions[self.point] = self

    def get_coords(self):
        if self.x is not None:
            return self.x, self.y
        if self.relx is not None:
            x, y = self.directions[self.from_point].get_coords()
            self.x, self.y = x + self.relx, y + self.rely
            return self.x, self.y
        if self.between1 is not None:
            x1, y1 = self.directions[self.between1].get_coords()
            x2, y2 = self.directions[self.between2].get_coords()
            self.x, self.y = (x1 + x2) // 2, (y1 + y2) // 2
            return self.x, self.y


def part1(inp: str) -> str | int | None:
    directions = {}
    for line in inp.splitlines():
        Direction(line, directions)

    shovel_x, shovel_y = directions["SHOVEL"].get_coords()
    return f"{shovel_x},{shovel_y}"


def solve_axis(equations, axis):
    """Gauss-Jordan elimination"""
    pivots = {}
    for coefs, const in equations:
        row, c = {k: Fraction(v) for k, v in coefs.items() if v}, Fraction(const[axis])
        for k in [k for k in row if k in pivots]:
            f = row.pop(k)
            prow, pc = pivots[k]
            for kk, vv in prow.items():
                if kk != k:
                    row[kk] = row.get(kk, 0) - f * vv
            c -= f * pc
        row = {k: v for k, v in row.items() if v}
        if not row:
            continue
        k = next(iter(row))
        f = row[k]
        row, c = {kk: vv / f for kk, vv in row.items()}, c / f
        for pk, (prow, pc) in pivots.items():
            if k in prow:
                g = prow.pop(k)
                for kk, vv in row.items():
                    if kk != k:
                        prow[kk] = prow.get(kk, 0) - g * vv
                pivots[pk] = ({kk: vv for kk, vv in prow.items() if vv}, pc - g * c)
        pivots[k] = (row, c)
    return {k: c for k, (row, c) in pivots.items() if len(row) == 1}


def part2(inp: str) -> str | int | None:
    # Every instruction is a linear equation, so solve them all at once: some
    # locations (like X) are only pinned down by several instructions together.
    equations = []
    for line in inp.splitlines():
        name, rest = line.split(" is ")
        if rest.startswith("at "):
            equations.append(({name: 1}, tuple(map(int, rest[3:].split(",")))))
        elif rest.startswith("between "):
            a, b = rest[8:].split(" and ")
            coefs = {name: 2}
            coefs[a] = coefs.get(a, 0) - 1
            coefs[b] = coefs.get(b, 0) - 1
            equations.append((coefs, (0, 0)))
        else:
            xy, other = rest.split(" from ")
            equations.append(({name: 1, other: -1}, tuple(map(int, xy.split(",")))))

    x, y = solve_axis(equations, 0)["X"], solve_axis(equations, 1)["X"]
    return f"{x},{y}"
