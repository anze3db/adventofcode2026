"""🎄 Solution for Day 2 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 02-claude.py
"""

inp = """your input"""
part1_asserts = [
    ("obbvb", 16),
    ("roygbv", 11),
    ("vbgyor", 30),
    ("vvvvvv", 35),
]
part2_asserts = [
    ("rybryb", 32),
    ("vrvbvg", 33),
    ("groovyyoyo", 55),
    ("roygbvroygbvroygbv", 103),
]


ORDER = "roygbv"
# Every forward step a -> b along the ring (b after a). These never overlap themselves, so
# str.count gives exact numbers of occurrences.
ASCENTS = [a + b for i, a in enumerate(ORDER) for b in ORDER[i + 1 :]]


def part1(inp: str) -> str | int | None:
    # Moving from colour i to colour j costs (j - i) mod 6, with 0 counting as 6. Summed over the
    # walk, the (j - i) terms telescope to index(last) - index("r"), and every step that doesn't go
    # forward along the ring (j <= i) adds 6. Those are all steps minus the forward ones.
    s = "r" + inp.strip()
    forward = sum(map(s.count, ASCENTS))
    return ORDER.index(s[-1]) + 6 * (len(s) - 1 - forward)


def part2(inp: str) -> str | int | None:
    # The greedy in 02.py prefers staying put (6), then stepping back 1 (5), 2 (4), ... So it uses up
    # the current colour and then moves backwards to the nearest colour that is left. Every element
    # scores 6 minus the steps moved, and the steps add up to the backward distance from "r" to the
    # last colour visited.
    s = inp.strip()
    backwards = "rvbgyo"
    last = max(i for i, color in enumerate(backwards) if color in s)
    return 6 * len(s) - last
