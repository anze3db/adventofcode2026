"""🎄 Solution for Day 2 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 02-astra.py
"""

from operator import ge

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


RING = "roygbv"
INDEX = bytes.maketrans(RING.encode(), bytes(range(6)))


def part1(inp):
    # The displacement telescopes. Each non-increasing step adds a lap.
    colors = inp.strip().encode().translate(INDEX)
    return colors[-1] + 6 * sum(map(ge, b"\0" + colors, colors)) if colors else 0


def part2(inp):
    colors = inp.strip()
    # Group equal colors and visit groups backwards, losing only the
    # distance to the furthest occupied group from red.
    for loss, c in enumerate("oygbv", 1):
        if c in colors:
            return 6 * len(colors) - (6 - loss)
    return 6 * len(colors)
