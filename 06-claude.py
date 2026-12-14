"""🎄 Solution for Day 6 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 06-claude.py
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

from math import isqrt

# Fast version of 06.py. Lights are numbered 1..N, so adjacency is a list indexed by number.


def parse(inp: str) -> list[list[int]]:
    # One C-level pass to ints: "a-b,c\nd-e" -> "-a,b,c,-d,e", so line heads come out negative.
    tokens = list(map(int, ("-" + inp.strip().replace("-", ",").replace("\n", ",-")).split(",")))
    adj: list[list[int]] = [[] for _ in range(max(max(tokens), -min(tokens)) + 1)]
    head = adj[0]
    a = 0
    for x in tokens:
        if x < 0:
            a = -x
            head = adj[a]
        else:
            head.append(x)
            adj[x].append(a)
    return adj


def part1(inp: str) -> str | int | None:
    # Peel every light with fewer than 4 connections, round by round; the last one standing wins.
    # Same as 06.py, but with degree counters instead of rebuilding sets every round.
    adj = parse(inp)
    degree = [len(x) for x in adj]
    removed = [False] * len(adj)
    frontier = [u for u in range(len(adj)) if 0 < degree[u] < 4]
    last = frontier
    while frontier:
        for u in frontier:
            removed[u] = True
        nxt = []
        for u in frontier:
            for v in adj[u]:
                if not removed[v]:
                    degree[v] -= 1
                    if degree[v] == 3:  # just dropped below 4: goes next round
                        nxt.append(v)
        last, frontier = frontier, nxt
    return str(last[0]) if len(last) == 1 else None


def bfs(adj: list[list[int]], start: int, wanted: set[int] | None = None) -> list[int]:
    dist = [-1] * len(adj)
    dist[start] = 0
    frontier = [start]
    d = 0
    remaining = set(wanted) if wanted else None
    while frontier:
        d += 1
        nxt = []
        for u in frontier:
            for v in adj[u]:
                if dist[v] < 0:
                    dist[v] = d
                    nxt.append(v)
        if remaining is not None:
            remaining.difference_update(nxt)
            if not remaining:
                break
        frontier = nxt
    return dist


def part2(inp: str) -> str | int | None:
    adj = parse(inp)
    lights = [u for u in range(len(adj)) if adj[u]]
    n = isqrt(len(lights))

    if 2026 in lights:
        correct_orientation = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
        needed_id = 2026
    else:  # the example
        correct_orientation = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
        needed_id = 7

    # The lights form an n x n grid. With corner A at (0, 0) and the neighbouring corner B at
    # (0, n-1), BFS distances give each light's position: dA = r + c and dB = r + (n-1-c).
    corners = [u for u in lights if len(adj[u]) == 2]
    a = corners[0]
    dist_a = bfs(adj, a)
    b = next(u for u in corners if dist_a[u] == n - 1)
    wanted = {*correct_orientation, needed_id}
    dist_b = bfs(adj, b, wanted)
    pos = {u: ((dist_a[u] + dist_b[u] - (n - 1)) // 2, (dist_a[u] - dist_b[u] + (n - 1)) // 2) for u in wanted}

    # All 8 rotations/flips of the grid; find the one that puts the known lights where they belong.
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
    (first, (er, ec)), *rest = correct_orientation.items()
    for t in transforms:
        tr, tc = t(*pos[first])
        dr, dc = er - tr, ec - tc
        if all(t(*pos[light]) == (r - dr, c - dc) for light, (r, c) in rest):
            r, c = t(*pos[needed_id])
            return f"{r + dr},{c + dc}"
    return None
