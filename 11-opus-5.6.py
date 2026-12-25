"""🎄 Solution for Day 11 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 11-opus-5.6.py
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
        # "acc = acc + 48 if acc < 460" or "acc = 1538 - acc"
        value, _, condition = line.partition(" if ")
        if condition:
            limit = int(condition[6:])
            if acc >= limit if condition[4] == "<" else acc <= limit:
                continue
        acc = acc + int(value[12:]) if value[6] == "a" else int(value[6:-6]) - acc
    return acc


def _parse(line: str) -> tuple[int, int, str, int]:
    """(1 or -1 for the sign of acc, the number added to that, "<" or ">" or "", limit)"""
    value, _, condition = line.partition(" if ")
    if value[6] == "a":
        sign, add = 1, int(value[12:])
    else:
        sign, add = -1, int(value[6:-6])
    if condition:
        return sign, add, condition[4], int(condition[6:])
    return sign, add, "", 0


def _before(a: int, b: int, step: tuple[int, int, str, int]) -> list[tuple[int, int]]:
    """The numbers that a conditional step turns into one of a..b, as one or two ranges."""
    sign, add, op, limit = step
    x, y = (a - add, b - add) if sign > 0 else (add - b, add - a)
    if op == "<":
        low, high = (x, min(y, limit - 1)), (max(a, limit), b)
    else:
        low, high = (a, min(b, limit)), (max(x, limit + 1), y)
    if low[1] + 1 == high[0] and low[0] <= low[1] and high[0] <= high[1]:
        return [(low[0], high[1])]
    return [r for r in (low, high) if r[0] <= r[1]]


def _after(low: int, jumps: list[tuple[int, int]], step: tuple[int, int, str, int]) -> tuple[int, list]:
    """How many starting numbers have ended up on each number, after one more step.

    That count is a step function: `low` far below zero, changing by d at p for every (p, d) in jumps.
    """
    sign, add, op, limit = step
    if op == ">":
        limit += 1  # now the split is always between limit - 1 and limit
    if op:
        left = [j for j in jumps if j[0] < limit]
        right = [j for j in jumps if j[0] >= limit]
        here = low + sum([d for _, d in left])
        left.append((limit, -here))
        right.append((limit, here))
        if op == "<":
            stay, move, stay_low, move_low = right, left, 0, low
        else:
            stay, move, stay_low, move_low = left, right, low, 0
    else:
        stay, move, stay_low, move_low = [], jumps, 0, low
    if sign > 0:
        return stay_low + move_low, stay + [(p + add, d) for p, d in move]
    move_high = move_low + sum([d for _, d in move])
    return stay_low + move_high, stay + [(add + 1 - p, -d) for p, d in move]


def part2(inp: str) -> str | int | None:
    # Going backwards from 2026, the numbers that lead there are a single range for a long time, but
    # then each step can double the number of ranges, up to 100 000s. Going forwards from all numbers
    # at once, the count of starting numbers per result only gets two more jumps per step. So go
    # backwards until the ranges start to multiply, forwards for the rest, and combine the two.
    lines = inp.splitlines()
    a = b = 2026
    targets: list[tuple[int, int]] = []
    while lines:
        step = sign, add, op, limit = _parse(lines.pop())
        x, y = (a - add, b - add) if sign > 0 else (add - b, add - a)
        if not op or (b < limit and y < limit if op == "<" else a > limit and x > limit):
            a, b = x, y  # by far the most common case
        else:
            targets = _before(a, b, step)
            if not targets:
                return 0
            if len(targets) > 1:
                break
            a, b = targets.pop()
    else:
        targets = [(a, b)]

    low = 1
    jumps: list[tuple[int, int]] = []
    for line in lines:
        low, jumps = _after(low, jumps, _parse(line))
    res = 0
    for a, b in targets:
        res += low * (b - a + 1)
        for p, d in jumps:
            if p <= b:
                res += d * (b - p + 1 if p > a else b - a + 1)
    return res
