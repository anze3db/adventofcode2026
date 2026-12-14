"""🎄 Solution for Day 1 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 01-claude.py
"""

from collections import Counter
from math import prod

inp = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""
part1_asserts = [
    (inp, 186276),
]
part2_asserts = [
    (inp, 193050),
]


def part1(inp: str) -> str | int | None:
    return prod(int(x[0]) for x in Counter(inp.splitlines()).most_common(3))


def part2(inp: str) -> str | int | None:
    return prod(int(x[0]) for x in Counter(inp.splitlines()).most_common()[-3:])
