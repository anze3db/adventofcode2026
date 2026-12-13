"""🎄 Solution for Day 12 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 12.py
"""

inp = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""
part1_asserts = [
    (inp, 19472200),
]
part2_asserts = []

from collections import deque


def bfs(
    open_cells: set[tuple[int, int]], start: tuple[int, int]
) -> dict[tuple[int, int], int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (r + dr, c + dc)
            if nxt in open_cells and nxt not in dist:
                dist[nxt] = dist[(r, c)] + 1
                queue.append(nxt)
    return dist


def door_distances(
    open_cells: set[tuple[int, int]], size: int
) -> dict[tuple[str, str], int]:
    mid = size // 2
    doors = {
        "N": (0, mid),
        "S": (size - 1, mid),
        "W": (mid, 0),
        "E": (mid, size - 1),
    }
    for name, pos in doors.items():
        assert pos in open_cells, f"door {name} at {pos} is a wall"

    result = {}
    for a, a_pos in doors.items():
        reach = bfs(open_cells, a_pos)
        for b, b_pos in doors.items():
            if a != b and b_pos in reach:
                result[(a, b)] = reach[b_pos]
    return result


import heapq

# When you leave a room through a door, which neighbour you land in and on which door.
STEP = {"N": (-1, 0, "S"), "S": (1, 0, "N"), "W": (0, -1, "E"), "E": (0, 1, "W")}


def shortest_crossing(
    grid: dict[tuple[int, int], str],
    dist: dict[str, dict[tuple[str, str], int]],
    starts: list[tuple[int, int, str]] | None = None,
    targets: set[tuple[int, int, str]] | None = None,
) -> int | None:
    """Fewest steps from any node in starts to any node in targets.

    Defaults: every W door in the leftmost column -> every E door in the rightmost column.
    """
    height = max(r for r, _ in grid) + 1
    width = max(c for _, c in grid) + 1
    if starts is None:
        starts = [(r, 0, "W") for r in range(height)]
    if targets is None:
        targets = {(r, width - 1, "E") for r in range(height)}

    best: dict[tuple[int, int, str], int] = {}
    heap: list[tuple[int, tuple[int, int, str]]] = []
    for start in starts:
        best[start] = 0
        heap.append((0, start))
    heapq.heapify(heap)

    while heap:
        d, (r, c, door) = heapq.heappop(heap)
        if d > best[(r, c, door)]:
            continue  # stale heap entry
        if (r, c, door) in targets:
            return d

        neighbours = []
        # Inside the room: to any other door this door can reach.
        for (a, b), w in dist[grid[(r, c)]].items():
            if a == door:
                neighbours.append(((r, c, b), w))
        # Through the door into the adjacent room: 1 step.
        dr, dc, other = STEP[door]
        nr, nc = r + dr, c + dc
        if 0 <= nr < height and 0 <= nc < width:
            neighbours.append(((nr, nc, other), 1))

        for node, w in neighbours:
            if d + w < best.get(node, float("inf")):
                best[node] = d + w
                heapq.heappush(heap, (d + w, node))

    return None


def expand(
    grid: dict[tuple[int, int], str],
    recursive: dict[str, dict[tuple[int, int], str]],
) -> dict[tuple[int, int], str]:
    """Replace every room name in grid with that room's recursive template."""
    new = {}
    for (r, c), name in grid.items():
        template = recursive[name]
        n = max(i for i, _ in template) + 1
        for (i, j), child in template.items():
            new[(r * n + i, c * n + j)] = child
    return new


def next_level(
    recursive: dict[str, dict[tuple[int, int], str]],
    dist: dict[str, dict[tuple[str, str], int]],
) -> dict[str, dict[tuple[str, str], int]]:
    """Middle-door distances for every room type one expansion level up.

    Each room type's block is its recursive template, with every cell behaving like a
    room described by the previous level's tables in `dist`.
    """
    new_dist = {}
    for room_id, template in recursive.items():
        n = max(r for r, _ in template) + 1
        mid = n // 2
        doors = {
            "N": (0, mid, "N"),
            "S": (n - 1, mid, "S"),
            "W": (mid, 0, "W"),
            "E": (mid, n - 1, "E"),
        }
        table = {}
        for a, a_node in doors.items():
            for b, b_node in doors.items():
                if a == b:
                    continue
                d = shortest_crossing(template, dist, [a_node], {b_node})
                if d is not None:
                    table[(a, b)] = d
        new_dist[room_id] = table
    return new_dist


def part1(inp: str, expansions: int = 8) -> str | int | None:
    inp = inp.strip()
    mundane = {}
    recursive = {}
    size = -1
    for room in inp.split("\n\n\n"):
        room_id, r, m = room.split("\n\n")
        room_id = room_id.replace('Room "', "").replace('":', "")
        mundane[room_id] = set()
        recursive[room_id] = {}
        size = len(m.splitlines())
        for row, line in enumerate(m.splitlines()):
            for column, c in enumerate(line):
                if c == ".":
                    mundane[room_id].add((row, column))

        for row, line in enumerate(r.splitlines()):
            for column, c in enumerate(line):
                recursive[room_id][(row, column)] = c

    dist = {room_id: door_distances(mundane[room_id], size) for room_id in mundane}

    for _ in range(expansions):
        dist = next_level(recursive, dist)

    return shortest_crossing(recursive["T"], dist)


def part2(inp: str) -> str | int | None:
    return None
