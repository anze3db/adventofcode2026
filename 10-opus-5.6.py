"""🎄 Solution for Day 10 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 10-opus-5.6.py
"""

from collections import defaultdict
from math import prod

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

_OPEN = bytes.maketrans(b"#.@S\n", b"01110")
_ROBOTS = bytes.maketrans(b"#.@S\n", b"00100")
_SHELTERS = bytes.maketrans(b"#.@S\n", b"00010")


def _total_distance(region: str) -> int:
    """Flood the region from all shelters at once, with a big int that has a bit per cell."""
    text = region.encode() + b"\n"
    w = text.index(b"\n") + 1
    text = text[::-1]  # so that bit i is character i
    left = int(text.translate(_OPEN), 2)
    robots = int(text.translate(_ROBOTS), 2)
    front = int(text.translate(_SHELTERS), 2)
    # Openings below, above, to the right and to the left of each cell. The front moves by `step`.
    below, above, east, west = left >> w, left << w, left >> 1, left << 1
    step = 1

    # In these mazes everything happens in cells with an odd row and column, and the others are only
    # openings between those. Then the flood can go two cells at a time.
    if w % 2 == 0:
        row = ((1 << w) - 1) // 3 * 2
        odd = row * (((1 << len(text) // (2 * w) * 2 * w) - 1) // ((1 << 2 * w) - 1)) << w
        pillars = odd >> w - 1 | odd >> w + 1 | odd << w - 1 | odd << w + 1
        if not (left & pillars or (robots | front) & ~odd):
            step = 2
    down = step * w

    left ^= front
    total = distance = 0
    while robots and front:
        distance += step
        front = (
            (front & below) << down | (front & above) >> down | (front & east) << step | (front & west) >> step
        ) & left
        left ^= front
        found = front & robots
        if found:
            total += distance * found.bit_count()
            robots ^= found
    return total


def part1(inp: str) -> str | int | None:
    return prod(map(_total_distance, inp.strip().split("\n\n")))


class _Mazes:
    """A region with, for every cell, the distance and the first move to the shelter.

    The lower bound for the search uses that the mazes have no loops. Then there is one shortest path
    from every cell to the shelter, and whatever detours a robot makes, it has to be given the moves
    on that path, in that order. So commands that work for two robots contain both of their paths,
    and there are at least as many as in the shortest common supersequence of the two. Its length is

        len(a) + len(b) - (longest common subsequence of a and b)

    and the last part can be updated for one more step at the start of a with a few operations on
    ints (Hyyro's bit-parallel algorithm), so it's quick to find for every cell a robot gets to.
    """

    def __init__(self, region: str):
        self.w = w = region.index("\n") + 1
        self.grid = grid = region + "\n"
        self.moves = moves = (1, -1, w, -w)
        self.robots = [i for i, c in enumerate(grid) if c == "@"]
        self.closed = closed = [c in "#\n" for c in grid]
        self.distance = distance = [0] * len(grid)
        self.towards = towards = [0] * len(grid)
        self.shelters = [i for i, c in enumerate(grid) if c == "S"]
        seen = closed.copy()
        for i in self.shelters:
            seen[i] = True
        cells = self.shelters.copy()
        directions = tuple(enumerate(moves))
        for i in cells:
            d = distance[i] + 1
            for k, move in directions:
                j = i + move
                if not seen[j]:
                    seen[j] = True
                    distance[j] = d
                    towards[j] = k ^ 1
                    cells.append(j)
        # Without loops every cell but the shelters adds one connection. (Cells that can't be reached
        # don't matter, and neither does a missing "S" in one of the mazes: there's no answer then.)
        text = grid.encode()[::-1]
        opened = int(text.translate(_OPEN), 2)
        links = (opened & opened >> 1).bit_count() + (opened & opened >> w).bit_count()
        self.no_loops = links == len(cells) - len(self.shelters) and opened.bit_count() == len(cells)

    def path(self, i: int) -> tuple[list[int], list[int]]:
        """The moves from cell i to the shelter, and the cells on the way."""
        steps, cells = [], [i]
        while self.distance[i]:
            steps.append(self.towards[i])
            i += self.moves[steps[-1]]
            cells.append(i)
        return steps, cells

    def common(self, robot: int):
        """vector(i) & ahead(j) has a bit for every step on robot's path from j that can't be shared
        with the path from i. (If j isn't on the path that the robot started on, only the part from
        where it gets back to that is counted.)"""
        steps, cells = self.path(robot)
        full = (1 << len(steps)) - 1
        where = [0, 0, 0, 0]  # bits count from the shelter
        for bit, k in enumerate(reversed(steps)):
            where[k] |= 1 << bit
        distance, towards, moves = self.distance, self.towards, self.moves
        vectors: dict[int, int] = {}
        aheads = {i: full >> n for n, i in enumerate(cells)}

        def vector(i: int) -> int:
            todo = []
            while i not in vectors:
                if not distance[i]:
                    vectors[i] = full
                    break
                todo.append(i)
                i += moves[towards[i]]
            v = vectors[i]
            for i in reversed(todo):
                u = v & where[towards[i]]
                v = vectors[i] = ((v + u) | (v - u)) & full
            return v

        def ahead(i: int) -> int:
            todo = []
            while i not in aheads:
                todo.append(i)
                i += moves[towards[i]]
            for j in todo:
                aheads[j] = aheads[i]
            return aheads[i]

        return vector, vectors, ahead, aheads


# Both searches below are A*, with the states in buckets by the lowest total they could lead to. Every
# bucket is a stack, so states that are far along go first. The bound for a state only has to be
# exact when it stays in the current bucket: any other bucket up to the right one is fine.


def _search_two(mazes: _Mazes) -> int:
    n = len(mazes.grid)
    distance, closed, moves = mazes.distance, mazes.closed, mazes.moves
    a, b = mazes.robots
    vector_a, _, ahead_a, start_path_a = mazes.common(a)
    vector_b, _, ahead_b, start_path_b = mazes.common(b)
    start_path_a, start_path_b = set(start_path_a), set(start_path_b)

    # All there is to know about a robot in some cell, collected when it first gets there.
    cells_a: dict[int, tuple] = {}
    cells_b: dict[int, tuple] = {}

    def visit_a(i: int) -> tuple:
        after = tuple([i if closed[i + m] else i + m for m in moves])
        cells_a[i] = res = distance[i], vector_b(i), ahead_a(i), i in start_path_a, after
        return res

    def visit_b(i: int) -> tuple:
        after = tuple([i if closed[i + m] else i + m for m in moves])
        cells_b[i] = res = distance[i], vector_a(i), ahead_b(i), i in start_path_b, after
        return res

    start = a * n + b
    goal = mazes.path(a)[1][-1] * n + mazes.path(b)[1][-1]
    after_a, after_b = visit_a(a)[4], visit_b(b)[4]
    best = {start: 0}
    get_a, get_b, get_best = cells_a.get, cells_b.get, best.get
    buckets = defaultdict(list)
    total = distance[a] + (vector_b(a) & ahead_b(b)).bit_count()
    buckets[total].append((0, start, after_a, after_b))
    while True:
        stack = buckets.pop(total, [])
        pop, push = stack.pop, stack.append
        while stack:
            done, state, after_a, after_b = pop()
            if done > best[state]:
                continue
            if state == goal:
                return done
            done += 1
            left = total - done
            for i, j in zip(after_a, after_b):
                state = i * n + j
                if done < get_best(state, 1 << 30):
                    best[state] = done
                    da, va, aa, on_path_a, next_a = get_a(i) or visit_a(i)
                    db, vb, ab, on_path_b, next_b = get_b(j) or visit_b(j)
                    need = da + (va & ab).bit_count()
                    if need <= left and not (on_path_a and on_path_b):  # otherwise it's symmetric
                        need = db + (vb & aa).bit_count()
                    if need <= left:
                        push((done, state, next_a, next_b))
                    else:
                        buckets[done + need].append((done, state, next_a, next_b))
        total += 1


def _search(mazes: _Mazes) -> int:
    robots, moves, distance, closed = mazes.robots, mazes.moves, mazes.distance, mazes.closed
    n = len(closed)
    pairs = []
    if mazes.no_loops:
        common = [mazes.common(r) for r in robots]
        pairs = [(i, j, *common[i], *common[j]) for i in range(len(robots)) for j in range(i)]
    get_distance = distance.__getitem__

    def bound(state: tuple[int, ...], left: int) -> int:
        """0 if it could be done in `left` commands, otherwise a number that is certainly needed."""
        need = max(map(get_distance, state))
        if need > left:
            return need
        for k, (i, j, vector_i, vectors_i, ahead_i, aheads_i, vector_j, vectors_j, ahead_j, aheads_j) in enumerate(pairs):
            a = state[i]
            b = state[j]
            da = distance[a]
            db = distance[b]
            if da + db <= left:
                continue
            need = da + ((vectors_j.get(a) or vector_j(a)) & (aheads_j.get(b) or ahead_j(b))).bit_count()
            if need <= left:
                need = db + ((vectors_i.get(b) or vector_i(b)) & (aheads_i.get(a) or ahead_i(a))).bit_count()
            if need > left:
                if k:  # likely to be the most useful pair for the next state as well
                    pairs.insert(0, pairs.pop(k))
                return need
        return 0

    after = []
    for m in moves:
        table = list(range(n))
        for i in range(mazes.w, n - mazes.w):
            if not closed[i] and not closed[i + m]:
                table[i] = i + m
        after.append(table.__getitem__)

    start = tuple(robots)
    best = {start: 0}
    get_best = best.get
    buckets = defaultdict(list)
    total = 0
    while need := bound(start, total):
        total = need
    buckets[total].append((0, start))
    while True:
        stack = buckets.pop(total, [])
        pop, push = stack.pop, stack.append
        while stack:
            done, state = pop()
            if done > best[state]:
                continue
            if not any(map(get_distance, state)):
                return done
            done += 1
            left = total - done
            for move in after:
                state_ = tuple(map(move, state))
                if done < get_best(state_, 1 << 30):
                    best[state_] = done
                    need = bound(state_, left)
                    if need:
                        buckets[done + need].append((done, state_))
                    else:
                        push((done, state_))
        total += 1


def part2(inp: str) -> str | int | None:
    regions = map(_Mazes, inp.strip().split("\n\n"))
    return prod(_search_two(m) if len(m.robots) == 2 and m.no_loops else _search(m) for m in regions)
