"""🎄 Solution for Day 2 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 02.py
"""

from collections import defaultdict, deque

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


def part1(inp: str) -> str | int | None:
    waypoints = {
        ("r", "o"): 1,
        ("r", "y"): 2,
        ("r", "g"): 3,
        ("r", "b"): 4,
        ("r", "v"): 5,
        ("r", "r"): 6,
        ("o", "y"): 1,
        ("o", "g"): 2,
        ("o", "b"): 3,
        ("o", "v"): 4,
        ("o", "r"): 5,
        ("o", "o"): 6,
        ("y", "g"): 1,
        ("y", "b"): 2,
        ("y", "v"): 3,
        ("y", "r"): 4,
        ("y", "o"): 5,
        ("y", "y"): 6,
        ("g", "b"): 1,
        ("g", "v"): 2,
        ("g", "r"): 3,
        ("g", "o"): 4,
        ("g", "y"): 5,
        ("g", "g"): 6,
        ("b", "v"): 1,
        ("b", "r"): 2,
        ("b", "o"): 3,
        ("b", "y"): 4,
        ("b", "g"): 5,
        ("b", "b"): 6,
        ("v", "r"): 1,
        ("v", "o"): 2,
        ("v", "y"): 3,
        ("v", "g"): 4,
        ("v", "b"): 5,
        ("v", "v"): 6,
    }
    res = 0
    pos = "r"
    for next_pos in inp.strip():
        res += waypoints[(pos, next_pos)]
        pos = next_pos

    return res


def part2(inp: str) -> str | int | None:
    possible = defaultdict(int)
    for color in inp.strip():
        possible[color] += 1

    initial = list("roygbv")
    order = {}
    for i, color in enumerate(initial):
        ring = initial[i:] + initial[:i]
        order[color] = [ring[0]] + ring[:0:-1]

    res = 0
    pos = "r"
    while True:
        for i, color in enumerate(order[pos]):
            if possible[color] > 0:
                possible[color] -= 1
                res += 6 - i
                pos = color
                break
        else:
            return res
