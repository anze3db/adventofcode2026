"""🎄 Solution for Day 11 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 11-astra.py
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


def part1(inp):
    acc = 2026
    for line in inp.splitlines():
        expr, _, test = line[6:].partition(" if acc ")
        if test and not (
            acc < int(test[2:]) if test[0] == "<" else acc > int(test[2:])
        ):
            continue
        acc = acc + int(expr[6:]) if expr[0] == "a" else int(expr[:-6]) - acc
    return acc


def part2(inp):
    # Store each preimage as a count function: rank(t) counts solutions
    # strictly below t. Reflections exchange a prefix with a suffix.

    layers = []

    def rank(i, t):
        if i < 0:
            return int(t > 2026)
        sign, c, pivot, base, cut, total, lo, hi = layers[i]
        if t <= lo:
            return 0
        if t >= hi:
            return total + cut
        if pivot is not None:
            if (t <= pivot) == base:
                return rank(i - 1, t) + (0 if base else cut)
        if sign == 1:
            value = rank(i - 1, t + c)
        else:
            value = total - rank(i - 1, c + 1 - t)
        return value + (cut if base else 0)

    total = 1
    lo, hi = 2026, 2027
    for i, line in enumerate(reversed(inp.splitlines())):
        expr, _, test = line[6:].partition(" if acc ")
        sign, c = (1, int(expr[6:])) if expr[0] == "a" else (-1, int(expr[:-6]))
        base = False
        pivot = None
        cut = 0
        a, b = (lo - c, hi - c) if sign == 1 else (c - hi + 1, c - lo + 1)
        if test:
            base = test[0] == ">"
            pivot = int(test[2:]) + base
            fixed = rank(i - 1, pivot)
            moved = (
                rank(i - 1, pivot + c)
                if sign == 1
                else total - rank(i - 1, c + 1 - pivot)
            )
            cut = fixed - moved if base else moved - fixed
            if base:
                lo = lo if fixed else max(a, pivot)
                hi = b if moved < total else min(hi, pivot)
            else:
                lo = a if moved else max(lo, pivot)
                hi = hi if fixed < total else min(b, pivot)
        else:
            lo, hi = a, b
        layers.append((sign, c, pivot, base, cut, total, lo, hi))
        total += cut
    return total
