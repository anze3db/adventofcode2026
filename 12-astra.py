"""🎄 Solution for Day 12 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 12-astra.py
"""

from heapq import heappop, heappush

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


def distances(room):
    n = room.index("\n")
    stride = n + 1
    mid = n // 2
    doors = (mid, (n - 1) * stride + mid, mid * stride, mid * stride + n - 1)
    result = [[] for _ in doors]
    for k, start in enumerate(doors[:-1]):
        seen = bytearray(b"#" * stride + room.encode() + b"\n" + b"#" * stride)
        seen[start + stride] = 35
        queue = [(start + stride, 0)]
        for p, cost in queue:
            for q in (p + 1, p - 1, p + stride, p - stride):
                if seen[q] == 46:
                    seen[q] = 35
                    queue.append((q, cost + 1))
        reach = dict(queue)
        for j in range(k + 1, 4):
            if (cost := reach.get(doors[j] + stride)) is not None:
                result[k].append((j, cost))
                result[j].append((k, cost))
    return result


def part1(inp, expansions=8):
    rooms = {}
    tables = {}
    for block in inp.strip().split("\n\n\n"):
        label, layout, room = block.split("\n\n")
        key = label[6]
        rooms[key] = layout.splitlines()
        tables[key] = distances(room)
    n = len(rooms["T"])
    w = n + 2
    mid = n // 2 + 1
    doors = (w + mid, n * w + mid, mid * w + 1, mid * w + n)
    delta = (-w, w, -1, 1)
    # Enter the neighboring room immediately after reaching an exit.
    # A sentinel ring lets us detect arrivals outside the template.
    exits = {p + delta[k]: k for k, p in enumerate(doors)}
    layouts = {
        key: " " * w + "".join(" " + row + " " for row in rows) + " " * w
        for key, rows in rooms.items()
    }

    def search(grid, starts, goal):
        heap = starts
        seen = set()
        found = []
        while heap:
            cost, p, k = heappop(heap)
            if (p, k) in seen:
                continue
            seen.add((p, k))
            if not (room := grid[p]):
                if goal:
                    if p % w == w - 1:
                        return cost - 1
                elif p in exits:
                    found.append((exits[p], cost - 1))
                continue
            for j, d in room[k]:
                heappush(heap, (cost + d + 1, p + delta[j], j ^ 1))
        return None if goal else found

    def topology(tables):
        return {
            key: tuple(tuple(sorted(j for j, _ in options)) for options in table)
            for key, table in tables.items()
        }

    def routes(links):
        # A tree has a unique route between doors regardless of weights.
        # Save its sequence of crossings for all levels with this topology.
        result = []
        for key, layout in layouts.items():
            for k, start in enumerate(doors[:-1]):
                parent = {start: None}
                stack = [(start, k)]
                while stack:
                    p, entry = stack.pop()
                    name = layout[p]
                    for j in links[name][entry]:
                        q = p + delta[j]
                        if q in parent:
                            return None  # cyclic component: use Dijkstra
                        parent[q] = (p, (name, entry, j))
                        if layout[q] != " ":
                            stack.append((q, j ^ 1))
                        elif j > k and q in exits:
                            path = []
                            while q != start:
                                q, edge = parent[q]
                                path.append(edge)
                            result.append((key, k, j, path))
        return result

    previous = None
    for _ in range(expansions):
        links = topology(tables)
        if links != previous:
            paths = routes(links)
            previous = links
        updated = {key: [[], [], [], []] for key in rooms}
        if paths is not None:
            weights = {
                (key, k, j): d + 1
                for key, table in tables.items()
                for k, options in enumerate(table)
                for j, d in options
            }
            for key, k, j, path in paths:
                d = sum(map(weights.__getitem__, path)) - 1
                updated[key][k].append((j, d))
                updated[key][j].append((k, d))
        else:
            for key, layout in layouts.items():
                grid = list(map(tables.get, layout))
                for k, p in enumerate(doors[:-1]):
                    if not grid[p][k]:
                        continue
                    for j, d in search(grid, [(0, p, k)], False):
                        if j > k:
                            updated[key][k].append((j, d))
                            updated[key][j].append((k, d))
        tables = updated
    return search(
        list(map(tables.get, layouts["T"])),
        [(0, r * w + 1, 2) for r in range(1, n + 1)],
        True,
    )


def part2(inp):
    return None
