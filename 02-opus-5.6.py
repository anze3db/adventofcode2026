"""🎄 Solution for Day 2 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 02-opus-5.6.py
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

_CODE = bytes.maketrans(b"roygbv", bytes(range(6)))
# Backwards round the ring from "r", furthest colour first.
_FURTHEST = ((5, "o"), (4, "y"), (3, "g"), (2, "b"), (1, "v"), (0, "r"))


def part1(inp: str) -> str | int | None:
    # Going from colour i to colour j costs (j - i) mod 6, with 0 counting as 6. The (j - i) terms
    # telescope to the index of the last colour ("r" is 0), and each step with j <= i adds 6.
    # Those steps are counted all at once, one byte lane per step: 0x7f + j - i has its top bit set
    # exactly when j > i.
    s = inp.strip().encode().translate(_CODE)
    n = len(s)
    x = int.from_bytes(s)
    forward = ((x + int.from_bytes(b"\x7f" * n) - (x >> 8)) & int.from_bytes(b"\x80" * n)).bit_count()
    return s[-1] + 6 * (n - forward)


def part2(inp: str) -> str | int | None:
    # The greedy uses up the current colour (6 points each) and then steps backwards to the nearest
    # colour that is left, losing a point per step. So the total loss is just the backward distance
    # from "r" to the furthest colour present.
    for lost, color in _FURTHEST:
        if color in inp:
            return 6 * len(inp.strip()) - lost
    return 0
