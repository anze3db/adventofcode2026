"""🎄 Solution for Day 8 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 08-claude.py
"""

from math import isqrt

inp = """Seed: abcde
Password start: 60
Password length: 8"""
part1_asserts = [
    (inp, "dceacbed"),
]
part2_asserts = []


def part1(inp: str) -> str | int | None:
    seed, start, length = inp.splitlines()
    seed = seed.replace("Seed: ", "")
    start = int(start.replace("Password start: ", ""))
    length = int(length.replace("Password length: ", ""))

    password = seed
    step = 0
    while len(password) < start + length:
        password = password + password[step : step + step + 1][::-1]
        step += 1
    return password[start - 1 : start + length - 1]


def char_at(i: int, seed: str) -> str:
    n0 = len(seed)
    while i >= n0:
        s = (isqrt(8 * (i - n0) + 1) - 1) // 2
        j = i - (n0 + s * (s + 1) // 2)
        i = 2 * s - j
    return seed[i]


def part2(inp: str) -> str | int | None:
    seed, start, length = inp.splitlines()
    seed = seed.replace("Seed: ", "")
    start = int(start.replace("Password start: ", "")) + 100_000_000_000_000
    length = int(length.replace("Password length: ", ""))
    first = start - 1
    return "".join(char_at(k, seed) for k in range(first, first + length))
