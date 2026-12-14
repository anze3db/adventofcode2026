"""🎄 Solution for Day 12 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 12-claude.py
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

# Fast version of 12.py: same middle-door idea (every expanded block behaves like a room
# with 4 doors), but each block's graph is simplified once and then only re-weighted per level.
#
# 1. Mundane rooms: BFS between the 4 doors. Connectivity is transitive, so a room has 0, 1, 3 or 6
#    connected door pairs.
# 2. A block = its 19x19 template of child rooms. Graph nodes are the borders between cells. A
#    child that connects 3 doors is a 3-point metric, which is always a tree metric, so it becomes a
#    star (centre + 3 arms) instead of a triangle. All weights are doubled so the arms stay integers.
# 3. Dead ends are pruned and corridor chains (degree-2 nodes) are merged. What remains is ~50
#    nodes per block, and each merged edge is just a list of "atoms" (child type, pair or arm).
# 4. Connectivity never depends on the actual distances, so this structure is built once and reused
#    for every level: a level is just summing atoms and a few tiny Dijkstras.

from heapq import heappop, heappush

N, E, S, W = 0, 1, 2, 3
PAIRS = ((N, E), (N, S), (N, W), (E, S), (E, W), (S, W))
ATOMS = 10  # per room type: 6 pair atoms + 4 star-arm atoms


def mundane_distances(maze: str, n: int) -> list[int | None]:
    """Distance between each door pair (in PAIRS order) of a mundane room, None if unreachable."""
    w = n + 1
    grid = "#" * n + "\n" + maze + "\n" + "#" * n  # wall rows above and below
    mid = n // 2
    doors = (w + mid, w + mid * w + n - 1, w + (n - 1) * w + mid, w + mid * w)
    dist: list[int | None] = [None] * 6
    for s in range(3):
        targets = {doors[j]: j for j in range(s + 1, 4)}
        seen = {doors[s]}
        frontier = [doors[s]]
        steps = 0
        while frontier and targets:
            steps += 1
            nxt = []
            for p in frontier:
                for q in (p - 1, p + 1, p - w, p + w):
                    if grid[q] == "." and q not in seen:
                        seen.add(q)
                        nxt.append(q)
                        if q in targets:
                            dist[PAIRS.index((s, targets.pop(q)))] = steps
            frontier = nxt
    return dist


def atom_values(dist: list[list[int | None]]) -> list[int]:
    """Doubled edge weights for every room type, including the +1 step through a door."""
    values = [0] * (ATOMS * len(dist))
    for t, d in enumerate(dist):
        base = t * ATOMS
        for p in range(6):
            if d[p] is not None:
                values[base + p] = 2 * d[p] + 2
        connected = [p for p in range(6) if d[p] is not None]
        if len(connected) == 3:  # star arms: x_a = d(a,b) + d(a,c) - d(b,c), doubled
            doors = {door for p in connected for door in PAIRS[p]}
            for a in doors:
                b, c = (x for x in doors if x != a)
                x = (d[PAIRS.index(tuple(sorted((a, b))))] + d[PAIRS.index(tuple(sorted((a, c))))]
                     - d[PAIRS.index(tuple(sorted((b, c))))])
                values[base + 6 + a] = x + 1
    return values


def edge_pattern(t: int, shape: tuple) -> list[tuple[int, int, int]]:
    """Edges a room of type t adds inside its cell: (door, door, atom). Door 4 is the star centre."""
    pairs, star = shape
    base = t * ATOMS
    if star:
        return [(a, 4, base + 6 + a) for a in star]
    return [(*PAIRS[p], base + p) for p in pairs]


def compile_block(template: list[list[int]], patterns: list[list], terminals: list[int], n: int):
    """Reduce a block's border graph to (number of nodes, adjacency, atom lists per edge).

    Nodes 0..len(terminals)-1 are the terminals, in the order given.
    """
    H = (n + 1) * n  # horizontal borders are 0..H-1, vertical ones H..2H-1, star centres after
    total = 2 * H + n * n
    incident: list[list[int]] = [[] for _ in range(total)]
    eu, ev, ea = [], [], []
    for r in range(n):
        row = template[r]
        for c in range(n):
            pattern = patterns[row[c]]
            if pattern:
                west = H + r * (n + 1) + c
                slots = (r * n + c, west + 1, (r + 1) * n + c, west, 2 * H + r * n + c)
                for a, b, atom in pattern:
                    u = slots[a]
                    v = slots[b]
                    incident[u].append(len(eu))
                    incident[v].append(len(eu))
                    eu.append(u)
                    ev.append(v)
                    ea.append(atom)

    # Outer border slots that aren't terminals only touch one cell, so they are pruned as dead ends
    # (or, next to a 4-door room, can only form detours that are never shorter).
    degree = [len(x) for x in incident]
    is_terminal = [False] * total
    for t in terminals:
        is_terminal[t] = True
    alive = [True] * len(eu)

    # Prune dead ends: they can never be on a shortest path between two terminals.
    stack = [u for u in range(total) if degree[u] == 1 and not is_terminal[u]]
    while stack:
        u = stack.pop()
        for i in incident[u]:
            if alive[i]:
                alive[i] = False
                other = ev[i] if eu[i] == u else eu[i]
                degree[u] -= 1
                degree[other] -= 1
                if degree[other] == 1 and not is_terminal[other]:
                    stack.append(other)

    # Merge corridors: walk from every junction/terminal through degree-2 nodes.
    label = [-1] * total
    order = list(terminals)
    for i, u in enumerate(terminals):
        label[u] = i
    for u in range(total):
        if degree[u] > 2 and label[u] < 0:
            label[u] = len(order)
            order.append(u)
    adjacency: list[list[tuple[int, int]]] = [[] for _ in order]
    atoms: list[list[int]] = []
    used = [False] * len(eu)
    for s_label, start in enumerate(order):
        for i in incident[start]:
            if not alive[i] or used[i]:
                continue
            chain = []
            u = start
            while True:
                used[i] = True
                chain.append(ea[i])
                u = ev[i] if eu[i] == u else eu[i]
                if label[u] >= 0:
                    break
                for j in incident[u]:  # the other live edge of this degree-2 node
                    if alive[j] and not used[j]:
                        i = j
                        break
            if u != start:
                e = len(atoms)
                atoms.append(chain)
                adjacency[s_label].append((label[u], e))
                adjacency[label[u]].append((s_label, e))
    return len(order), adjacency, atoms


def chain_weights(block, values: list[int]) -> list[int]:
    get = values.__getitem__
    return [sum(map(get, chain)) for chain in block[2]]


def dijkstra(block, weights: list[int], sources: list[int], targets: set[int], first: bool = False) -> dict[int, int]:
    """Shortest doubled distance from the sources to each reachable target node."""
    count, adjacency, _ = block
    best = [1 << 62] * count
    heap = []
    for s in sources:
        best[s] = 0
        heap.append((0, s))
    found = {}
    remaining = 1 if first else len(targets)
    while heap:
        d, u = heappop(heap)
        if d > best[u]:
            continue
        if u in targets:
            found[u] = d
            remaining -= 1
            if not remaining:
                break
        for v, e in adjacency[u]:
            nd = d + weights[e]
            if nd < best[v]:
                best[v] = nd
                heappush(heap, (nd, v))
    return found


def shape(d: list[int | None]) -> tuple:
    """Which door pairs are connected, and the star doors if exactly three doors are connected."""
    pairs = tuple(p for p in range(6) if d[p] is not None)
    star = tuple(sorted({x for p in pairs for x in PAIRS[p]})) if len(pairs) == 3 else ()
    return pairs, star


def part1(inp: str, expansions: int = 8) -> str | int | None:
    names, templates, mazes = [], [], []
    for block in inp.strip().split("\n\n\n"):
        header, template, maze = block.strip().split("\n\n")
        names.append(header[6:-2])
        templates.append(template.split("\n"))
        mazes.append(maze)
    index = {name: i for i, name in enumerate(names)}
    templates = [[[index[ch] for ch in row] for row in t] for t in templates]
    n = len(templates[0])
    mid = n // 2
    H = (n + 1) * n
    # Middle doors of a block, as border slots: N, E, S, W.
    middles = [mid, H + mid * (n + 1) + n, n * n + mid, H + mid * (n + 1)]

    dist = [mundane_distances(m, n) for m in mazes]
    blocks = None
    shapes = None
    for _ in range(expansions):
        new_shapes = [shape(d) for d in dist]
        if new_shapes != shapes:  # connectivity changed: (re)build the reduced block graphs
            shapes = new_shapes
            patterns = [edge_pattern(t, sh) for t, sh in enumerate(shapes)]
            blocks = [compile_block(t, patterns, middles, n) for t in templates]
        values = atom_values(dist)
        new_dist = []
        for block in blocks:
            weights = chain_weights(block, values)
            d: list[int | None] = [None] * 6
            for a in (N, E, S):  # undirected, so 3 sources cover all 6 pairs
                for b, doubled in dijkstra(block, weights, [a], set(range(a + 1, 4))).items():
                    d[PAIRS.index((a, b))] = doubled // 2 - 1
            new_dist.append(d)
        dist = new_dist

    # Final crossing of the top-level room: any W door on the left to any E door on the right.
    patterns = [edge_pattern(t, shape(d)) for t, d in enumerate(dist)]
    left = [H + r * (n + 1) for r in range(n)]
    right = [H + r * (n + 1) + n for r in range(n)]
    block = compile_block(templates[index["T"]], patterns, left + right, n)
    weights = chain_weights(block, atom_values(dist))
    # Multi-source Dijkstra stops at the first right-hand door it reaches, which is the closest.
    found = dijkstra(block, weights, list(range(n)), set(range(n, 2 * n)), first=True)
    return min(found.values()) // 2 - 1 if found else None


def part2(inp: str) -> str | int | None:
    return None
