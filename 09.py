"""🎄 Solution for Day 9 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 09.py
"""

inp1 = """F-7
|#|
L-J"""
inp2 = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""
inp3 = """...#..
......
F...F.
L..7..
......
...#.."""
part1_asserts = [
    (inp1, 50104),
    (inp2, 1853455),
]
part2_asserts = [
    (inp1, 50104),
    (inp2, 2663193),
    (inp3, 662985),
]

# Directions as bit flags, so a shape's connections fit in one small int.
UP, DOWN, LEFT, RIGHT = 1, 2, 4, 8
SHAPES = "|-F7LJ"
CONNECTIONS = {
    "|": UP | DOWN,
    "-": LEFT | RIGHT,
    "F": DOWN | RIGHT,
    "7": DOWN | LEFT,
    "L": UP | RIGHT,
    "J": UP | LEFT,
}
ALL_SHAPES = (1 << len(SHAPES)) - 1  # candidate set: bit k <=> SHAPES[k]


def _connection_tables() -> tuple[list[int], list[int], list[int]]:
    """Precompute lookups over every possible candidate set.

    CAN[c]:  directions that at least one shape in c connects to.
    MUST[c]: directions that every shape in c connects to.
    ALLOWED[required * 16 + forbidden]: the shapes that connect in every
    required direction and in no forbidden one.
    """
    can, must = [], []
    for c in range(ALL_SHAPES + 1):
        dirs = [CONNECTIONS[s] for k, s in enumerate(SHAPES) if c >> k & 1]
        if dirs:
            union, inter = 0, 15
            for d in dirs:
                union |= d
                inter &= d
            can.append(union)
            must.append(inter)
        else:  # contradiction: give neighbours no information
            can.append(15)
            must.append(0)
    allowed = [
        sum(
            1 << k
            for k, s in enumerate(SHAPES)
            if CONNECTIONS[s] & required == required and not CONNECTIONS[s] & forbidden
        )
        for required in range(16)
        for forbidden in range(16)
    ]
    return can, must, allowed


CAN, MUST, ALLOWED = _connection_tables()
TIME_TO_PRINT = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
    "#": 0,
    ".": 0,
}


def fill_damaged(grid: dict[tuple[int, int], str]) -> None:

    rows = 1 + max(r for r, _ in grid)
    cols = 1 + max(c for _, c in grid)
    w = cols + 2
    size = w * (rows + 2)

    cand = [0] * size
    can = [0] * size
    must = [0] * size
    damaged = bytearray(size)
    for (r, c), thing in grid.items():
        i = (r + 1) * w + c + 1
        if thing == ".":
            cand[i] = ALL_SHAPES
            damaged[i] = 1
        elif thing in CONNECTIONS:
            cand[i] = 1 << SHAPES.index(thing)
        else:
            continue
        can[i] = CAN[cand[i]]
        must[i] = MUST[cand[i]]

    todo = [i for i in range(size) if damaged[i]]
    queued = bytearray(damaged)
    while todo:
        i = todo.pop()
        queued[i] = 0
        c = cand[i]
        if c & (c - 1) == 0:
            continue
        up, down, left, right = i - w, i + w, i - 1, i + 1
        required = (
            (UP if must[up] & DOWN else 0)
            | (DOWN if must[down] & UP else 0)
            | (LEFT if must[left] & RIGHT else 0)
            | (RIGHT if must[right] & LEFT else 0)
        )
        forbidden = (
            (0 if can[up] & DOWN else UP)
            | (0 if can[down] & UP else DOWN)
            | (0 if can[left] & RIGHT else LEFT)
            | (0 if can[right] & LEFT else RIGHT)
        )
        new = c & ALLOWED[required * 16 + forbidden]
        if new == c:
            continue
        cand[i] = new
        can[i] = CAN[new]
        must[i] = MUST[new]
        for nb in (up, down, left, right):
            if damaged[nb] and not queued[nb]:
                queued[nb] = 1
                todo.append(nb)

    for (r, c), thing in grid.items():
        if thing == ".":
            new = cand[(r + 1) * w + c + 1]
            if new and new & (new - 1) == 0:
                grid[(r, c)] = SHAPES[new.bit_length() - 1]


def complete_loop(grid: dict[tuple[int, int], str]) -> None:
    """Fill in every damaged trace so all traces form one closed loop.

    1. Give every tile exactly two connections, keeping the known traces.
       The board is a checkerboard and every connection joins a black tile
       to a white one, so this is bipartite matching (each tile matched
       twice). The result is usually several separate loops.
    2. Wherever two different loops run side by side across a 2x2 square,
       swap that pair of parallel edges for the other pair: that joins them.
    3. If loops are left that can't be joined, the smallest one can't be part
       of the answer as it is, so ban one of its edges and go back to 1.
       Try each edge in turn (backtracking) until everything joins up.
    """
    tiles = {p for p, t in grid.items() if t != "#"}
    steps = {UP: (-1, 0), DOWN: (1, 0), LEFT: (0, -1), RIGHT: (0, 1)}

    def neighbours(p):
        for d, (dr, dc) in steps.items():
            q = (p[0] + dr, p[1] + dc)
            if q in tiles:
                yield d, q

    def key(p, q):
        return (p, q) if p < q else (q, p)

    fixed = set()  # edges of the known traces
    for p, t in grid.items():
        if t in CONNECTIONS:
            for d, (dr, dc) in steps.items():
                if CONNECTIONS[t] & d:
                    q = (p[0] + dr, p[1] + dc)
                    if q not in tiles:
                        raise ValueError(f"trace at {p} leads into an obstruction")
                    fixed.add(key(p, q))

    links: dict[tuple[int, int], set] = {p: set() for p in tiles}  # current choice
    for p, q in fixed:
        links[p].add(q)
        links[q].add(p)
    if any(len(qs) > 2 for qs in links.values()):
        raise ValueError("a tile has more than two traces into it")

    def augment(s, banned, must):
        """Alternating-path search from black tile s (short of two links)
        to a white tile short of two links; flips the path if found."""
        prev = {s: None}
        frontier = [s]
        while frontier:
            nxt = []
            for v in frontier:  # black: leave along an unused, allowed edge
                for _, u in neighbours(v):
                    if u in prev or u in links[v] or key(u, v) in banned:
                        continue
                    prev[u] = v
                    if len(links[u]) < 2:
                        while u != s:  # flip the path back to s
                            p = prev[u]
                            if u in links[p]:
                                links[p].discard(u)
                                links[u].discard(p)
                            else:
                                links[p].add(u)
                                links[u].add(p)
                            u = p
                        return True
                    for x in links[u]:  # white: back along a used, free edge
                        if x not in prev and key(u, x) not in must:
                            prev[x] = u
                            nxt.append(x)
            frontier = nxt
        return False

    def match(banned, must):
        for p in tiles:
            for q in list(links[p]):
                if key(p, q) in banned:
                    links[p].discard(q)
                    links[q].discard(p)
        for p, q in must:
            if q not in links[p]:
                for x in (p, q):  # make room by dropping a movable link
                    if len(links[x]) == 2:
                        y = next((y for y in links[x] if key(x, y) not in must), None)
                        if y is None:
                            return False
                        links[x].discard(y)
                        links[y].discard(x)
                links[p].add(q)
                links[q].add(p)
        for p in tiles:
            while (p[0] + p[1]) % 2 == 0 and len(links[p]) < 2:
                if not augment(p, banned, must):
                    return False
        return True

    def loops():
        seen, result = set(), []
        for s in tiles:
            if s not in seen:
                loop, prev, p = [], None, s
                while p not in seen:
                    seen.add(p)
                    loop.append(p)
                    prev, p = p, next(q for q in links[p] if q != prev)
                result.append(loop)
        return result

    def merge(banned, must):
        """Join loops across 2x2 squares; returns the loops left over."""
        label = {p: i for i, loop in enumerate(loops()) for p in loop}
        parent = list(range(len(set(label.values()))))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        merged = True
        while merged:
            merged = False
            for a in tiles:
                b, c = (a[0], a[1] + 1), (a[0] + 1, a[1])
                d = (a[0] + 1, a[1] + 1)
                if not {b, c, d} <= tiles:
                    continue
                # a b      a b
                # c d  ->  | |   (or the other way round)
                for (p1, q1), (p2, q2), (r1, s1), (r2, s2) in (
                    ((a, b), (c, d), (a, c), (b, d)),
                    ((a, c), (b, d), (a, b), (c, d)),
                ):
                    if (
                        q1 in links[p1]
                        and q2 in links[p2]
                        and find(label[p1]) != find(label[p2])
                        and not {key(p1, q1), key(p2, q2)} & must
                        and not {key(r1, s1), key(r2, s2)} & banned
                    ):
                        for x, y in ((p1, q1), (p2, q2)):
                            links[x].discard(y)
                            links[y].discard(x)
                        for x, y in ((r1, s1), (r2, s2)):
                            links[x].add(y)
                            links[y].add(x)
                        parent[find(label[p1])] = find(label[p2])
                        merged = True
                        break
        return loops()

    def solve(banned, must):
        if not match(banned, must):
            return False
        left = merge(banned, must)
        if len(left) == 1:
            return True
        # Some edge of the smallest loop must go. Try banning each in turn,
        # keeping the ones already tried, so no case is searched twice.
        smallest = min(left, key=len)
        for p, q in zip(smallest, smallest[1:] + smallest[:1]):
            e = key(p, q)
            if e not in must:
                if solve(banned | {e}, must):
                    return True
                must = must | {e}
        return False

    if not solve(frozenset(), frozenset(fixed)):
        raise ValueError("no single loop fits this mainboard")

    shape_of = {dirs: s for s, dirs in CONNECTIONS.items()}
    for p in tiles:
        grid[p] = shape_of[sum(d for d, q in neighbours(p) if q in links[p])]


def parse(inp: str) -> dict[tuple[int, int], str]:
    return {
        (row, column): thing
        for row, line in enumerate(inp.splitlines())
        for column, thing in enumerate(line)
    }


def print_time(grid: dict[tuple[int, int], str]) -> int:
    return sum(
        TIME_TO_PRINT[thing] * (1 + row + 1000 * column)
        for (row, column), thing in grid.items()
    )


def part1(inp: str) -> str | int | None:
    grid = parse(inp)
    fill_damaged(grid)
    return print_time(grid)


def part2(inp: str) -> str | int | None:
    grid = parse(inp)
    complete_loop(grid)
    return print_time(grid)
