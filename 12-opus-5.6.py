"""🎄 Solution for Day 12 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 12-opus-5.6.py
"""

from heapq import heappop, heappush
from operator import itemgetter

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

# Both the mazes and the recursive rooms turn out to be trees: there is only one way from one middle
# door to another. So the route through every type of room is the same at every level of expansion,
# and only has to be found once. After that a level is just adding up the rooms on each route.
#
# Finding the routes is done for all types of room at once, with big ints that have a bit for every
# cell of every room.

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
_OPEN = bytes.maketrans(b"#.\n", b"010")
OPPOSITE = {NORTH: SOUTH, SOUTH: NORTH, EAST: WEST, WEST: EAST}


class NotATree(Exception):
    """The shortcuts don't apply."""


def _repeat(bits: int, period: int, count: int) -> int:
    return bits * (((1 << period * count) - 1) // ((1 << period) - 1))


def _maze_distances(mazes: list[str], n: int) -> list[list[tuple[int, int]]]:
    """For every maze, its connected pairs of doors as (door | door, distance).

    In these mazes every cell with an odd row and an odd column is open and every cell with both even
    is a wall, so all of them can be flooded two cells at a time, looking only at the odd ones.
    """
    if n % 4 != 3:
        raise NotATree
    w = (n + 1) // 2  # one bit per two characters, including the newline
    board = w * (n + 1)
    count = len(mazes)
    text = ("\n".join([m + "\n" + "#" * n for m in mazes]) + "\n").encode()
    if len(text) != count * (n + 1) ** 2:
        raise NotATree
    text = text.translate(_OPEN)[::-1]
    down = int(text[0::2], 2)  # odd columns: the odd cells and the openings above and below them
    side = int(text[1::2], 2)  # even columns: the openings to their left and right
    odd = _repeat(_repeat((1 << w - 1) - 1, 2 * w, n // 2) << w, board, count)
    if down & odd != odd or side & (odd >> w | odd << w):
        raise NotATree

    middle = n // 4
    near = {  # the odd cell next to each door
        NORTH: w + middle,
        SOUTH: (n - 2) * w + middle,
        WEST: n // 2 * w,
        EAST: n // 2 * w + w - 2,
    }
    openings = 1 << middle | 1 << (n - 1) * w + middle, 1 << n // 2 * w | 1 << n // 2 * w + w - 1
    for have, need in zip((down, side), openings):
        need = _repeat(need, board, count)
        if have & need != need:
            raise NotATree  # a door is walled up

    # Three copies, one for each door to start from, with only the doors after it as targets.
    size = board * count
    go_down = down >> w & odd
    go_up = down << w & odd
    go_right = side >> 1 & odd
    go_left = side & odd
    copies = 1 | 1 << size | 1 << 2 * size
    odd *= copies
    go_down *= copies
    go_up *= copies
    go_right *= copies
    go_left *= copies
    doors = (NORTH, EAST, SOUTH, WEST)
    front = targets = 0
    pair = {}
    for i in range(3):
        front |= 1 << near[doors[i]] + i * size
        for d in doors[i + 1 :]:
            targets |= 1 << near[d] + i * size
            pair[i, near[d]] = doors[i] | d
    front = _repeat(front, board, count)
    targets = _repeat(targets, board, count)

    found: list[list[tuple[int, int]]] = [[] for _ in mazes]
    left = odd
    distance = 2  # from a door to the odd cell next to it, and the same at the other end
    while front:
        left ^= front
        hits = front & targets
        while hits:
            i = hits.bit_length() - 1
            hits ^= 1 << i
            copy, i = divmod(i, size)
            maze, i = divmod(i, board)
            found[maze].append((pair[copy, i], distance))
        front = (
            (front & go_down) << 2 * w | (front & go_up) >> 2 * w | (front & go_right) << 1 | (front & go_left) >> 1
        ) & left
        distance += 2
    return found


def _routes(rooms: list[str], doors: dict[str, int], n: int, top: int):
    """The rooms on the way between the outer doors of every recursive room.

    Returns for every room a list of (door | door, route), and the same for crossing room number
    `top` from any door on the left to any door on the right. A route is a list of room * 16 + the
    two doors that are used, as an index for a table of distances.
    """
    w = n + 1
    board = w * w
    middle = n // 2
    count = len(rooms) + 1
    text = ("\n".join([r + "\n" + " " * n for r in [*rooms, rooms[top]]]) + "\n").encode()
    if len(text) != count * board:
        raise NotATree
    back = text[::-1]
    size = len(text)

    # For each direction: the cells with a door there, and the doors that lead out of the big room.
    planes = []
    for d in (NORTH, EAST, SOUTH, WEST):
        table = bytearray(b"0" * 256)
        for name, mask in doors.items():
            if mask & d:
                table[ord(name)] = 49
        planes.append(int(back.translate(table), 2))
    north, east, south, west = planes
    start = {NORTH: middle, EAST: middle * w + n - 1, SOUTH: (n - 1) * w + middle, WEST: middle * w}
    out_n, out_e, out_s, out_w = (_repeat(1 << start[d], board, count - 1) for d in (NORTH, EAST, SOUTH, WEST))
    column = _repeat(1, w, n) << board * (count - 1)
    out_w |= column
    out_e |= column << n - 1

    # Close every door without one on the other side, and every room with fewer than two doors left,
    # until only the routes between outer doors remain.
    while True:
        before = north, east, south, west
        through = north & south | east & west | (north | south) & (east | west)
        north &= through
        east &= through
        south &= through
        west &= through
        north &= south << w | out_n
        south &= north >> w | out_s
        east &= west >> 1 | out_e
        west &= east << 1 | out_w
        if (north, east, south, west) == before:
            break

    # One byte per cell with the doors that are still open.
    x = 0
    ones = int.from_bytes(b"\x01" * size)
    for plane, d in ((north, NORTH), (east, EAST), (south, SOUTH), (west, WEST)):
        x |= (int.from_bytes(format(plane, f"0{size}b").encode()) & ones) * d
    live = x.to_bytes(size, "little")

    move = {NORTH: (-w, SOUTH), EAST: (1, WEST), SOUTH: (w, NORTH), WEST: (-1, EAST)}
    calls = 0
    found: list[tuple[int, list[int]]] = []

    def walk(cell: int, door: int, forks: int = 0) -> list[tuple[int, list[int]]]:
        """Follow the route that enters a cell by a door. Returns the outer doors it leads to."""
        nonlocal calls
        calls += 1
        if calls > size or forks > 100:
            raise NotATree  # going round in circles
        route = []
        while True:
            here = live[cell]
            step = move.get(here ^ door)
            if step is None:
                break
            route.append(text[cell] << 4 | here)
            other = here ^ door
            cell += step[0]
            door = step[1]
            if not live[cell] & door:
                return [(other, route)]
        # A fork: also combine the branches with each other.
        room = text[cell] << 4
        res = []
        branches = []
        for d in (NORTH, EAST, SOUTH, WEST):
            if here & d and d != door:
                branch = walk(cell + move[d][0], move[d][1], forks + 1) if live[cell + move[d][0]] & move[d][1] else [(d, [])]
                for end, rest in branch:
                    res.append((end, [*route, room | door | d, *rest]))
                    for d2, end2, rest2 in branches:
                        found.append((end | end2, [*rest, room | d | d2, *rest2]))
                branches += [(d, end, rest) for end, rest in branch]
        return res

    result = []
    for i, room in enumerate(rooms):
        found = []
        for d in (NORTH, EAST, SOUTH, WEST):
            cell = i * board + start[d]
            if live[cell] & d:
                found += [(d | end, route) for end, route in walk(cell, d)]
                break
        result.append(found)

    crossings = []
    for cell in range((count - 1) * board, size - w, w):
        if live[cell] & WEST:
            found = []
            crossings += [route for end, route in walk(cell, WEST) if end == EAST]
    return result, crossings


def _fast(names: list[str], rooms: list[str], mazes: list[str], expansions: int) -> int | None:
    n = mazes[0].index("\n")
    distances = _maze_distances(mazes, n)
    table = [0] * 2048
    doors = {}
    for name, pairs in zip(names, distances):
        mask = 0
        for pair, distance in pairs:
            table[ord(name) << 4 | pair] = distance
            mask |= pair
        if len(pairs) != (0, 0, 1, 3, 6)[mask.bit_count()]:
            raise NotATree  # separate parts
        doors[name] = mask

    routes, crossings = _routes(rooms, doors, n, names.index("T"))
    keys = []
    sums = []
    for name, distance, found in zip(names, distances, routes):
        if sorted(p for p, _ in distance) != sorted(p for p, _ in found):
            raise NotATree  # expanding a room changes which doors are connected
        for pair, route in found:
            keys.append(ord(name) << 4 | pair)
            sums.append((itemgetter(*route), len(route) - 1))  # one step from each room to the next
    for _ in range(expansions):
        for key, distance in zip(keys, [sum(get(table)) + steps for get, steps in sums]):
            table[key] = distance
    return min([sum([table[i] for i in route]) + len(route) - 1 for route in crossings], default=None)


# ---- without any assumptions about the rooms ----


def _shortest(rooms: list[str], tables: dict[str, dict[tuple[int, int], int]], starts, ends) -> int | None:
    """Dijkstra from door to door. Nodes are (row, column, door)."""
    n = len(rooms)
    best = dict.fromkeys(starts, 0)
    heap = [(0, node) for node in starts]
    while heap:
        distance, node = heappop(heap)
        if distance > best[node]:
            continue
        if node in ends:
            return distance
        r, c, door = node
        steps = [((r, c, b), d) for (a, b), d in tables[rooms[r][c]].items() if a == door]
        r += (door == SOUTH) - (door == NORTH)
        c += (door == EAST) - (door == WEST)
        if 0 <= r < n and 0 <= c < n:
            steps.append(((r, c, OPPOSITE[door]), 1))
        for node, d in steps:
            if distance + d < best.get(node, distance + d + 1):
                best[node] = distance + d
                heappush(heap, (distance + d, node))
    return None


def _general(names: list[str], rooms: list[str], mazes: list[str], expansions: int) -> int | None:
    grids = {name: room.split("\n") for name, room in zip(names, rooms)}
    n = len(grids["T"])
    m = n // 2
    middle = {NORTH: (0, m), EAST: (m, n - 1), SOUTH: (n - 1, m), WEST: (m, 0)}
    tables: dict[str, dict[tuple[int, int], int]] = {}
    for name, maze in zip(names, mazes):
        cells = {(r, c) for r, line in enumerate(maze.split("\n")) for c, x in enumerate(line) if x == "."}
        tables[name] = {}
        for a, start in middle.items():
            seen = {start: 0}
            todo = [start]
            for r, c in todo:
                for cell in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if cell in cells and cell not in seen:
                        seen[cell] = seen[r, c] + 1
                        todo.append(cell)
            tables[name] |= {(a, b): seen[end] for b, end in middle.items() if a != b and end in seen}
    for _ in range(expansions):
        tables = {
            name: {
                (a, b): d
                for a in middle
                for b in middle
                if a != b and (d := _shortest(grid, tables, [(*middle[a], a)], {(*middle[b], b)})) is not None
            }
            for name, grid in grids.items()
        }
    return _shortest(
        grids["T"], tables, [(r, 0, WEST) for r in range(n)], {(r, n - 1, EAST) for r in range(n)}
    )


def part1(inp: str, expansions: int = 8) -> str | int | None:
    parts = inp.strip().split("\n\n")
    names = [x[-3] for x in parts[::3]]  # Room "X":
    rooms, mazes = parts[1::3], parts[2::3]
    try:
        return _fast(names, rooms, mazes, expansions)
    except NotATree:
        return _general(names, rooms, mazes, expansions)


def part2(inp: str) -> str | int | None:
    return None
