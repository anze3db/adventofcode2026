"""🎄 Solution for Day 6 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 06.py
"""

inp = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
part1_asserts = [
    (inp, "6"),
]
part2_asserts = [
    (inp, "12,22"),
]

from collections import defaultdict
from math import isqrt


def part1(inp: str) -> str | int | None:
    conn = defaultdict(set)
    light = None
    for line in inp.splitlines():
        light, connections = line.split("-")
        connections = connections.split(",")
        conn[light].update(connections)
        for connection in connections:
            conn[connection].add(light)
    while len(conn) > 1:
        to_remove = set()

        for light, connections in conn.items():
            if len(connections) < 4:
                to_remove.add(light)

        for light in to_remove:
            del conn[light]
        for light, connections in conn.items():
            connections -= to_remove

    for i in conn:
        return i


run = 0


def part2(inp: str) -> str | int | None:
    global run
    conn = defaultdict(set)
    for line in inp.splitlines():
        light, connections = line.split("-")
        connections = connections.split(",")
        conn[light].update(connections)
        for connection in connections:
            conn[connection].add(light)

    grid = {}
    in_grid = set()

    starting_corner = next(l for l in conn if len(conn[l]) == 2)

    grid[(0, 0)] = starting_corner
    in_grid.add(starting_corner)

    n = isqrt(len(conn))

    for i in range(1, n):
        prev = grid[0, i - 1]
        to_set = next(n for n in conn[prev] if n not in in_grid and len(conn[n]) < 4)

        grid[0, i] = to_set
        in_grid.add(to_set)

    for i in range(1, n):
        for j in range(n):
            above = grid[(i - 1, j)]
            (below,) = [c for c in conn[above] if c not in in_grid]
            grid[(i, j)] = below
            in_grid.add(below)

    # all possible rotations:
    # (r, c), (c, n-1−r), (n-1−r, n-1−c), (n-1−c, r): the 4 rotations
    # (c, r), (r, n-1−c), (n-1−r, c), (n-1−c, n-1−r): the 4 flipped versions
    transforms = [
        lambda r, c: (r, c),
        lambda r, c: (c, n - 1 - r),
        lambda r, c: (n - 1 - r, n - 1 - c),
        lambda r, c: (n - 1 - c, r),
        lambda r, c: (c, r),
        lambda r, c: (r, n - 1 - c),
        lambda r, c: (n - 1 - r, c),
        lambda r, c: (n - 1 - c, n - 1 - r),
    ]
    if run == 0:
        run += 1
        correct_orientation = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
        needed_id = 7
    else:
        correct_orientation = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
        needed_id = 2026

    pos = {int(light): rc for rc, light in grid.items()}

    def fit(t):
        (first, (er, ec)), *rest = correct_orientation.items()
        tr, tc = t(*pos[first])
        dr, dc = er - tr, ec - tc
        if all(t(*pos[l]) == (r - dr, c - dc) for l, (r, c) in rest):
            return dr, dc
        return None

    matches = [(t, off) for t in transforms if (off := fit(t)) is not None]
    t, (dr, dc) = matches[0]

    r, c = t(*pos[needed_id])
    return f"{r + dr},{c + dc}"
