"""🎄 Solution for Day 1 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 01-astra.py
"""

from collections import Counter
from heapq import nsmallest
from math import prod
from sys import byteorder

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


def solve(inp, top):
    # Three digits and a newline fit in a single native word. Count
    # those directly and decode just the three winning entries.
    raw = inp.encode()
    packed = len(raw) % 4 == 0 and raw.count(10) == raw[3::4].count(10) == len(raw) // 4
    counts = Counter(memoryview(raw).cast("I") if packed else inp.splitlines())
    if top:
        keys = (key for key, _ in counts.most_common(3))
    else:
        # Keep the last occurrence in a frequency tie, as in most_common()[-3:].
        keys = nsmallest(3, reversed(counts), key=counts.get)
    if packed:
        return prod(int(key.to_bytes(4, byteorder)) for key in keys)
    return prod(map(int, keys))


def part1(inp):
    return solve(inp, True)


def part2(inp):
    return solve(inp, False)
