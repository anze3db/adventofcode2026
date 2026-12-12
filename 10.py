"""🎄 Solution for Day 10 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 10.py
"""

inp = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""
part1_asserts = [
    (inp, 48384),
]
part2_asserts = [
    (inp, 11424),
]

from collections import deque
from math import prod


def bfs(start, crystals, shelters):
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        (row, column), dist = queue.popleft()
        if (row, column) in shelters:
            return dist
        for nxt in (
            (row + 1, column),
            (row - 1, column),
            (row, column + 1),
            (row, column - 1),
        ):
            if nxt not in crystals and nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, dist + 1))


import heapq

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def dist_to_shelter(crystals, shelters):
    dist = {s: 0 for s in shelters}
    queue = deque(shelters)
    while queue:
        row, column = queue.popleft()
        for dr, dc in DIRS:
            nxt = (row + dr, column + dc)
            if nxt not in crystals and nxt not in dist:
                dist[nxt] = dist[(row, column)] + 1
                queue.append(nxt)
    return dist


def bfs2(start, crystals, shelters):
    dist = dist_to_shelter(crystals, shelters)

    def h(positions):
        return max(dist[p] for p in positions)

    best = {start: 0}
    heap = [(h(start), 0, start)]
    while heap:
        f, g, positions = heapq.heappop(heap)
        if g > best[positions]:
            continue
        if f == g:
            return g
        for dr, dc in DIRS:
            nxt = tuple(
                (row + dr, column + dc)
                if (row + dr, column + dc) not in crystals
                else (row, column)
                for row, column in positions
            )
            if g + 1 < best.get(nxt, float("inf")):
                best[nxt] = g + 1
                heapq.heappush(heap, (g + 1 + h(nxt), g + 1, nxt))


def part1(inp: str) -> str | int | None:
    totals = []
    for region in inp.strip().split("\n\n"):
        crystals = set()
        shelters = set()
        robots = set()
        for row, line in enumerate(region.splitlines()):
            for column, c in enumerate(line):
                match c:
                    case "#":
                        crystals.add((row, column))
                    case "S":
                        shelters.add((row, column))
                    case "@":
                        robots.add((row, column))

        cnt = 0
        for robot in robots:
            cnt += bfs(robot, crystals, shelters)
        totals.append(cnt)
    return prod(totals)


def part2(inp: str) -> str | int | None:
    totals = []
    for region in inp.strip().split("\n\n"):
        crystals = set()
        shelters = set()
        robots = list()
        for row, line in enumerate(region.splitlines()):
            for column, c in enumerate(line):
                match c:
                    case "#":
                        crystals.add((row, column))
                    case "S":
                        shelters.add((row, column))
                    case "@":
                        robots.append((row, column))

        cnt = 0
        cnt += bfs2(tuple(robots), crystals, shelters)
        totals.append(cnt)
    return prod(totals)
