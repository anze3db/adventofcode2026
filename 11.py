"""🎄 Solution for Day 11 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 11.py
"""

inp = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""
part1_asserts = [
    (inp, 3545),
]
part2_asserts = [
    (inp, 40),
]


def part1(inp: str) -> str | int | None:
    acc = 2026
    for line in inp.splitlines():
        line = line.replace("acc = ", "")
        expr, *cond = line.split(" if ")
        if cond and not eval(cond[0]):
            continue
        acc = eval(expr)
    return acc


INF = float("inf")


def parse(line):
    line = line.removeprefix("acc = ")
    expr, *cond = line.split(" if ")
    if expr.startswith("acc + "):
        sign, c = 1, int(expr[6:])
    else:
        sign, c = -1, int(expr.split(" - ")[0])

    lo, hi = -INF, INF
    if cond:
        _, op, k = cond[0].split()
        k = int(k)
        if op == "<":
            hi = k - 1
        else:
            lo = k + 1
    return sign, c, lo, hi


def merge(ranges):
    ranges.sort()
    out = []
    for a, b in ranges:
        if out and a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def part2(inp: str) -> str | int | None:
    targets = [[2026, 2026]]
    for line in reversed(inp.strip().splitlines()):
        sign, c, clo, chi = parse(line)
        prev = []
        for a, b in targets:
            if clo != -INF and a <= min(b, clo - 1):
                prev.append([a, min(b, clo - 1)])
            if chi != INF and max(a, chi + 1) <= b:
                prev.append([max(a, chi + 1), b])
            xa, xb = (a - c, b - c) if sign == 1 else (c - b, c - a)
            lo, hi = max(xa, clo), min(xb, chi)
            if lo <= hi:
                prev.append([lo, hi])
        targets = merge(prev)
    return sum(b - a + 1 for a, b in targets)
