"""🎄 Solution for Day 10 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 10-claude.py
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

from collections import defaultdict
from math import prod

_BITS = str.maketrans("#.@S\n", "01110")
_SHELTER = str.maketrans("#.@S\n", "00010")
_ROBOT = str.maketrans("#.@S\n", "00100")


def part1(inp: str) -> str | int | None:
    # Multi-source BFS from all shelters on big-int bitmasks (bit i = char i
    # of the region); a robot first hit in layer d contributes d.
    totals = []
    for region in inp.strip().split("\n\n"):
        W = region.find("\n") + 1
        s = region[::-1]
        front = int(s.translate(_SHELTER), 2)
        avail = int(s.translate(_BITS), 2) ^ front
        robots = int(s.translate(_ROBOT), 2)
        left = robots.bit_count()
        total = d = 0
        while left and front:
            d += 1
            front = ((front << 1) | (front >> 1) | (front << W) | (front >> W)) & avail
            avail ^= front
            hit = front & robots
            if hit:
                hit = hit.bit_count()
                total += d * hit
                left -= hit
        totals.append(total)
    return prod(totals)


def _find_all(g, c):
    out = []
    i = g.find(c)
    while i >= 0:
        out.append(i)
        i = g.find(c, i + 1)
    return out


def solve2(region):
    W = region.find("\n") + 1
    g = region.encode() + b"\n"
    D = (1, -1, W, -W)
    n = len(g)

    # BFS from the shelters: dist[] = distance to the nearest shelter.
    dist = [-1] * n
    shelters = front = _find_all(g, b"S")
    for p in front:
        dist[p] = 0
    d = 0
    reached = len(front)
    while front:
        d += 1
        nf = []
        for p in front:
            for q in (p + 1, p - 1, p + W, p - W):
                if g[q] != 35 and dist[q] < 0:
                    dist[q] = d
                    nf.append(q)
        reached += len(nf)
        front = nf
    robots = _find_all(g, b"@")
    k_rob = len(robots)

    # The SCS bound below needs every maze to be a tree holding exactly one
    # shelter (true for the puzzle input): #edges == #cells - #shelters.
    free = int(region[::-1].translate(_BITS), 2)
    edges = (free & (free >> 1)).bit_count() + (free & (free >> W)).bit_count()
    tree = edges == free.bit_count() - len(shelters) == reached - len(shelters)

    def up(q):
        # direction index k such that q + D[k] is q's parent (towards shelter)
        dq = dist[q] - 1
        for k in range(4):
            if dist[q + D[k]] == dq:
                return k

    # In a tree the robot's remaining path to its shelter must appear (in
    # order) as a subsequence of the commands, so for any pair of robots the
    # shortest common supersequence of their paths is a lower bound:
    # |SCS(A, B)| = |A| + #(B suffix bits set in the Hyyro LCS bit-vector).
    # Vs[j][q]: bit-parallel LCS vector of path(q -> shelter) against robot
    # j's start path, built lazily outwards from the shelter (one step per
    # tree edge). MKs[j][q]: mask of the suffix of j's start path still
    # ahead of a robot at q (q's branch point on that path).
    Vs = []
    MKs = []
    for r in robots:
        path = []
        cells = []
        p = r
        dp = dist[p]
        while dp:
            dp -= 1
            cells.append(p)
            for k in range(4):
                if dist[p + D[k]] == dp:
                    break
            path.append(k)
            p += D[k]
        cells.append(p)
        m = len(path)
        full = (1 << m) - 1
        M = [0, 0, 0, 0]
        for i, k in enumerate(reversed(path)):
            M[k] |= 1 << i
        Vs.append(({t: full for t in shelters}, M, full))
        MKs.append({c: (1 << (m - i)) - 1 for i, c in enumerate(cells)})

    def getV(j, q):
        V, M, full = Vs[j]
        stack = []
        while q not in V:
            k = up(q)
            stack.append(k)
            q += D[k]
        v = V[q]
        while stack:
            k = stack.pop()
            q -= D[k]
            u = v & M[k]
            v = ((v + u) | (v - u)) & full
            V[q] = v
        return v

    def getMK(j, q):
        MK = MKs[j]
        stack = []
        while q not in MK:
            stack.append(q)
            q += D[up(q)]
        v = MK[q]
        for c in stack:
            MK[c] = v
        return v

    if k_rob == 2 and tree:
        return solve_pair(g, D, dist, robots, Vs, MKs, getV, getMK)

    pairs = [
        (i, j, Vs[i][0], MKs[i], Vs[j][0], MKs[j])
        for i in range(k_rob)
        for j in range(i + 1, k_rob)
    ] if tree else []
    dget = dist.__getitem__

    def bound(st, need):
        # Lower bound on the remaining moves, but only computed until it
        # exceeds `need` (that is enough to file the node in a later bucket).
        x = max(map(dget, st))
        if x > need:
            return x
        for idx, (i, j, Vi, MKi, Vj, MKj) in enumerate(pairs):
            qi = st[i]
            qj = st[j]
            da = dist[qi]
            db = dist[qj]
            if da + db <= need:  # SCS <= |A| + |B|
                continue
            x = da + ((Vj.get(qi) or getV(j, qi)) & (MKj.get(qj) or getMK(j, qj))).bit_count()
            if x <= need:
                x = db + ((Vi.get(qj) or getV(i, qj)) & (MKi.get(qi) or getMK(i, qi))).bit_count()
            if x > need:
                if idx:  # move the useful pair to the front
                    pairs.insert(0, pairs.pop(idx))
                return x
        return 0

    # per-direction move tables (cell -> cell after the move)
    mv = []
    for dd in D:
        t = list(range(n))
        for p in range(W, n - W):
            if g[p] != 35 and g[p + dd] != 35:
                t[p] = p + dd
        mv.append(t.__getitem__)

    # A* over joint states with a bucket queue on f (LIFO inside a bucket,
    # so the deepest node goes first). Children whose bound fits the current
    # f stay in this bucket, the others are filed under g + bound.
    start = tuple(robots)
    best = {start: 0}
    buckets = defaultdict(list)
    F = 0
    while x := bound(start, F):  # full bound of the start state
        F = x
    buckets[F].append((0, start))
    while True:
        stack = buckets.pop(F, [])
        pop = stack.pop
        push = stack.append
        while stack:
            g_, st = pop()
            if g_ > best[st]:
                continue
            if not max(map(dget, st)):
                return g_
            g1 = g_ + 1
            need = F - g1
            for m in mv:
                ns = tuple(map(m, st))
                if g1 < best.get(ns, 1 << 30):
                    best[ns] = g1
                    x = bound(ns, need)
                    if x:
                        buckets[g1 + x].append((g1, ns))
                    else:
                        push((g1, ns))
        F += 1


def solve_pair(g, D, dist, robots, Vs, MKs, getV, getMK):
    # Same search specialised for two robots (state key = a * n + b); here
    # the full bound (both SCS orientations) pays off.
    n = len(g)
    a, b = robots
    V0, V1 = Vs[0][0], Vs[1][0]
    MK0, MK1 = MKs
    P0, P1 = set(MK0), set(MK1)  # cells of the start paths
    best = {a * n + b: 0}
    buckets = defaultdict(list)
    F = max(
        dist[a],
        dist[a] + (getV(1, a) & MK1[b]).bit_count(),
        dist[b] + (getV(0, b) & MK0[a]).bit_count(),
    )
    buckets[F].append((0, a, b))
    while True:
        stack = buckets.pop(F, [])
        pop = stack.pop
        push = stack.append
        while stack:
            g_, a, b = pop()
            if g_ > best[a * n + b]:
                continue
            if dist[a] == 0 == dist[b]:
                return g_
            g1 = g_ + 1
            need = F - g1
            for dd in D:
                na = a + dd
                if g[na] == 35:
                    na = a
                nb = b + dd
                if g[nb] == 35:
                    nb = b
                key = na * n + nb
                if g1 < best.get(key, 1 << 30):
                    best[key] = g1
                    da = dist[na]
                    db = dist[nb]
                    x = da if da > db else db
                    y = da + ((V1.get(na) or getV(1, na)) & (MK1.get(nb) or getMK(1, nb))).bit_count()
                    if y > x:
                        x = y
                    # the other orientation only differs if a robot is
                    # off its start path (otherwise SCS is symmetric)
                    if na not in P0 or nb not in P1:
                        y = db + ((V0.get(nb) or getV(0, nb)) & (MK0.get(na) or getMK(0, na))).bit_count()
                        if y > x:
                            x = y
                    if x <= need:
                        push((g1, na, nb))
                    else:
                        buckets[g1 + x].append((g1, na, nb))
        F += 1


def part2(inp: str) -> str | int | None:
    return prod(solve2(region) for region in inp.strip().split("\n\n"))
