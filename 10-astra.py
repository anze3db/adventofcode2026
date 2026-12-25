"""🎄 Solution for Day 10 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 10-astra.py
"""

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


def region_distance(region):
    w = region.index("\n") + 1
    cells = region.encode()
    starts = tuple(i for i, c in enumerate(cells) if c == 64)
    queue = [i for i, c in enumerate(cells) if c == 83]
    dist = [-1] * len(cells)
    for i in queue:
        dist[i] = 0
    moves = [None] * len(cells)
    for i in queue:
        steps = []
        for j in (i + w, i + 1, i - w, i - 1):
            if cells[j] == 35:
                steps.append(i)
            else:
                steps.append(j)
                if dist[j] < 0:
                    dist[j] = dist[i] + 1
                    queue.append(j)
        moves[i] = steps
    # In a tree with one exit the path to it must be a subsequence
    # of any successful command sequence. Fall back to the distance
    # bound if there is an alternative path or a second exit.
    parent = [0] * len(cells)
    direction = [0] * len(cells)
    unique = True
    for i in queue:
        for k, j in enumerate(moves[i]):
            if j == i:
                continue
            if dist[j] == dist[i] or (dist[j] < dist[i] and parent[i]):
                unique = False
            if dist[j] < dist[i]:
                parent[i] = j
                direction[i] = k

    # For the longest starting path, store a bit-parallel longest common
    # subsequence (LCS) row for every cell. Read both paths backwards,
    # from the shelter. A detour still requires the shared prefix.
    if unique:
        starts = tuple(sorted(starts, key=dist.__getitem__))
        b = starts[-1]
        masks = [0] * 4
        prefix = [0] * len(cells)
        while dist[b]:
            masks[direction[b]] |= 1 << (dist[b] - 1)
            prefix[b] = dist[b]
            b = parent[b]
        lcs = [0] * len(cells)
        bits = [0] * len(cells)
        for i in queue:
            if not prefix[i]:
                prefix[i] = prefix[parent[i]]
            if dist[i]:
                x = lcs[parent[i]]
                union = x | masks[direction[i]]
                lcs[i] = union & ~(union - ((x << 1) | 1))
                bits[i] = (1 << prefix[i]) - 1

    # A* with integer priority buckets. Two paths need at least
    # len(A) + len(B) - LCS(A,B) commands, even with perfect sharing.
    bound = 0
    buckets = [[(starts, 0)]]
    best = {starts: 0}
    if unique and len(starts) == 2:
        # Avoid constructing a variable-length state for every pair.
        while bound < len(buckets):
            if not buckets[bound]:
                bound += 1
                continue
            state, g = buckets[bound].pop()
            if best[state] < g:
                continue
            a, b = state
            if dist[a] == dist[b] == 0:
                return g
            g += 1
            for pair in zip(moves[a], moves[b]):
                if pair in best and best[pair] <= g:
                    continue
                best[pair] = g
                i, j = pair
                h = max(dist[j], dist[i] + prefix[j] - (lcs[i] & bits[j]).bit_count())
                f = g + h
                if f >= len(buckets):
                    buckets.extend([] for _ in range(f - len(buckets) + 1))
                buckets[f].append((pair, g))
        raise ValueError("No common route")
    while True:
        while bound < len(buckets) and not buckets[bound]:
            bound += 1
        if bound == len(buckets):
            raise ValueError("No common route")
        positions, g = buckets[bound].pop()
        if best[positions] < g:
            continue
        if not any(map(dist.__getitem__, positions)):
            return g
        g += 1
        for state in zip(*map(moves.__getitem__, positions)):
            if state not in best or best[state] > g:
                best[state] = g
                h = max(map(dist.__getitem__, state))
                if unique:
                    b = state[-1]
                    for a in state:
                        if dist[a] + prefix[b] > h:
                            d = dist[a] + prefix[b] - (lcs[a] & bits[b]).bit_count()
                            if d > h:
                                h = d
                f = max(bound, g + h)
                if f >= len(buckets):
                    buckets.extend([] for _ in range(f - len(buckets) + 1))
                buckets[f].append((state, g))


def distances(region):
    # Flood from all exits in parallel. Each unreached robot contributes
    # one step per layer until the wave reaches its starting square.
    w = region.index("\n") + 1

    def mask(chars):
        return int(region.translate({ord(c): 48 + (c in chars) for c in "#.S@\n"}), 2)

    open_cells = mask(".@S")
    starts = mask("@")
    reached = mask("S")
    total = 0
    while starts:
        total += starts.bit_count()
        previous = reached
        reached |= open_cells & (
            (reached << 1) | (reached >> 1) | (reached << w) | (reached >> w)
        )
        if previous == reached:
            raise ValueError("Unreachable shelter")
        starts &= ~reached
    return total


def part1(inp):
    return prod(map(distances, inp.strip().split("\n\n")))


def part2(inp):
    return prod(map(region_distance, inp.strip().split("\n\n")))
