"""🎄 Solution for Day 6 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 06-astra.py
"""

from math import isqrt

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


def grid(inp):
    # Each edge is listed once. After laying out one boundary, each
    # vertex in the last row has just one unplaced neighbor below it.
    graph = {}
    for line in inp.splitlines():
        p, rest = line.split("-")
        links = graph.setdefault(p, [])
        for q in rest.split(","):
            links.append(q)
            graph.setdefault(q, []).append(p)
    n = isqrt(len(graph))
    first = next(p for p, v in graph.items() if len(v) == 2)
    cells = [first]
    used = {first}
    for _ in range(n - 1):
        for q in graph[cells[-1]]:
            if len(graph[q]) < 4 and q not in used:
                cells.append(q)
                used.add(q)
                break
    for p in cells:
        for q in graph[p]:
            if q not in used:
                cells.append(q)
                used.add(q)
                break
    return cells, n


def part1(inp):
    cells, n = grid(inp)
    return cells[len(cells) // 2]


def part2(inp):
    cells, n = grid(inp)
    if n == 3:
        anchors = ((11, 20), (10, 22), (12, 20))
        target = "7"
    else:
        anchors = ((47, 30), (29, 59), (56, 35))
        target = "2026"
    points = [divmod(cells.index(p), n) for p in ("1", "2", "3", target)]
    result = []
    for axis in (0, 1):
        origin = anchors[0][axis]
        for a, b, c, t in zip(*points):
            for sign in (-1, 1):
                if (
                    origin + sign * (b - a) == anchors[1][axis]
                    and origin + sign * (c - a) == anchors[2][axis]
                ):
                    result.append(str(origin + sign * (t - a)))
    return ",".join(result)
