"""🎄 Solution for Day 8 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 08-opus-5.6.py
"""

from math import isqrt

inp = """Seed: abcde
Password start: 60
Password length: 8"""
part1_asserts = [
    (inp, "dceacbed"),
]
part2_asserts = []

def _password(seed: str, lo: int, hi: int) -> str:
    """Characters lo..hi (inclusive, counted from 0) of the endless string.

    Step s appends characters 2s, 2s - 1, ..., s. So a range inside one step is an earlier range
    reversed, and every such jump takes the position down to about its square root.
    """
    n = len(seed)
    back = 1
    while lo >= n:
        s = (isqrt(8 * (lo - n) + 1) - 1) // 2
        t = 2 * s + n + s * (s + 1) // 2
        if hi > t - s:  # the range runs into the next step
            break
        lo, hi = t - hi, t - lo
        back = -back
    if hi < n:
        res = seed[lo : hi + 1]
    elif hi < 500:  # near the start: just build the string
        res = seed
        s = 0
        while len(res) <= hi:
            res += res[s : s + s + 1][::-1]
            s += 1
        res = res[lo : hi + 1]
    else:
        cut = t - s if lo >= n else n - 1
        res = _password(seed, lo, cut) + _password(seed, cut + 1, hi)
    return res[::back]


def part1(inp: str) -> str | int | None:
    _, seed, _, _, start, _, _, length = inp.split()
    first = int(start) - 1
    return _password(seed, first, first + int(length) - 1)


def part2(inp: str) -> str | int | None:
    _, seed, _, _, start, _, _, length = inp.split()
    first = int(start) + 99_999_999_999_999
    return _password(seed, first, first + int(length) - 1)
