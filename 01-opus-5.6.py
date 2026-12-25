"""🎄 Solution for Day 1 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 01-opus-5.6.py
"""

from collections import Counter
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

# Real inputs are all "ddd\n": exactly 4 bytes per number, so the whole input can be handled as one
# big int with a 4-byte lane per line instead of being split into 2000 strings.
_LANES = 4096
_DIGITS = int.from_bytes(b"\x0f\x0f\x0f\x00" * _LANES, "little")
_LOW = int.from_bytes(b"\xff\x00\x00\x00" * _LANES, "little")


def _count(inp: str) -> Counter:
    b = inp.encode()
    n = len(b) >> 2
    if byteorder == "big" or n > _LANES or len(b) & 3 or b[3::4] != b"\n" * n or b.count(b"\n") != n:
        return Counter(map(int, inp.split()))  # other widths, such as the example
    x = int.from_bytes(b, "little") & _DIGITS
    # Each lane becomes (d1 * 10 + d2) * 10 + d3. Python caches ints up to 1024, so tolist() doesn't
    # have to create any.
    x = ((x * 10 + (x >> 8)) & _LOW) * 10 + ((x >> 16) & _LOW)
    return Counter(memoryview(x.to_bytes(4 * n, "little")).cast("I").tolist())


def part1(inp: str) -> str | int | None:
    # Like most_common(3), but only looks at the numbers that share the highest few counts.
    counts = _count(inp)
    times = list(counts.values())
    top: list[int] = []
    limit = max(times) + 1
    while len(top) < 3 and limit > 1:
        limit = max(t for t in set(times) if t < limit)
        top += [x for x, t in counts.items() if t == limit]
    return prod(top[:3])


def part2(inp: str) -> str | int | None:
    counts = _count(inp)
    times = set(counts.values())
    rare: list[int] = []
    for t in sorted(times):
        rare += [x for x, k in reversed(counts.items()) if k == t]
        if len(rare) >= 3:
            break
    return prod(rare[:3])
