"""🎄 Solution for Day 8 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 08-astra.py
"""

from math import isqrt

inp = """Seed: abcde
Password start: 60
Password length: 8"""
part1_asserts = [
    (inp, "dceacbed"),
]
part2_asserts = []


def solve(inp, offset):
    seed, start, length = inp.splitlines()
    seed = seed[6:]
    n = len(seed)

    def span(i, count):
        # Reflect the entire requested span inside its triangular block.
        reverse = False
        while i >= n:
            step = (isqrt(8 * (i - n) + 1) - 1) // 2
            j = i - n - step * (step + 1) // 2
            available = step + 1 - j
            if count > available:
                break
            i = 2 * step - j - count + 1
            reverse = not reverse
        if i < n:
            result = seed[i : i + count]
            available = n - i
        else:
            result = span(step, available)[::-1]
        if count > available:
            result += span(i + available, count - available)
        return result[::-1] if reverse else result

    return span(int(start[16:]) - 1 + offset, int(length[17:]))


def part1(inp):
    return solve(inp, 0)


def part2(inp):
    return solve(inp, 100_000_000_000_000)
