"""🎄 Solution for Day 9 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 09-astra.py
"""

import re
from itertools import combinations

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

SHAPES = "|-F7LJ"
COST = (2, 3, 5, 7, 11, 13)


def board(inp):
    rows = inp.splitlines()
    w = len(rows[0]) + 1
    s = "".join(row + "#" for row in rows)[::-1]

    def mask(chars):
        return int(s.translate({ord(c): 48 + (c in chars) for c in SHAPES + ".#"}), 2)

    tiles = mask(SHAPES + ".")
    free = mask(".")
    right = mask("-FL") | (mask("-7J") >> 1)
    down = mask("|F7") | (mask("|LJ") >> w)
    horizontal = free & (free >> 1)
    vertical = free & (free >> w)
    return w, tiles, right, down, horizontal, vertical


def two(a, b, c, d):
    return (a & b) | (c & d) | ((a | b) & (c | d))


def propagate(w, tiles, r, d, h, v):
    # Every tile needs two edges. Force the remaining edges when
    # only two are possible, and discard extras once two are fixed.
    while True:
        full = two(r, r << 1, d, d << w)
        x, y = r | h, d | v
        need = tiles & two(~x, ~(x << 1), ~y, ~(y << w))
        h1 = h & ~(full | (full >> 1))
        v1 = v & ~(full | (full >> w))
        r |= h1 & (need | (need >> 1))
        d |= v1 & (need | (need >> w))
        h1 &= ~r
        v1 &= ~d
        if h1 == h and v1 == v:
            return r, d, h, v
        h, v = h1, v1


def score(w, tiles, r, d):
    # Sum coordinate weights one binary place at a time.
    rows = (tiles.bit_length() + w - 1) // w
    repeat = ((1 << (rows * w)) - 1) // ((1 << w) - 1)
    masks = []
    for size, unit, mult in ((w, 1, 1000), (rows, w, 1)):
        bit = 1
        while bit < size:
            m = (1 << (unit * bit)) - 1
            m <<= unit * bit
            period = 2 * bit
            while period < size:
                m |= m << (period * unit)
                period *= 2
            if unit == 1:
                m = (m & ((1 << w) - 1)) * repeat
            masks.append((m, bit * mult))
            bit *= 2
    left, u = r << 1, d << w
    total = 0
    for shape, cost in zip((u & d, left & r, d & r, d & left, u & r, u & left), COST):
        total += cost * (
            shape.bit_count() + sum((shape & m).bit_count() * k for m, k in masks)
        )
    return total


def part1(inp):
    w, tiles, *edges = board(inp)
    r, d, h, v = propagate(w, tiles, *edges)
    return score(w, tiles, r, d)


def complete(w, tiles, r, d, h, v):
    # Contract each fixed path to a pair of endpoints. An edge joining
    # those endpoints would close a smaller loop, so it must wait.
    n = tiles.bit_length()

    def bits(x):
        return f"{x:0{n}b}"[::-1].encode()

    right, down = bits(r), bits(d)
    maybe = bits(h | v | (h << 1) | (v << w))
    horizontal, vertical = bits(h), bits(v)
    ends = list(range(n))
    choices = {}
    needed = {}
    for match in re.finditer(b"1", maybe):
        i = match.start()
        opts = set()
        if horizontal[i] == 49:
            opts.add(i + 1)
        if i and horizontal[i - 1] == 49:
            opts.add(i - 1)
        if vertical[i] == 49:
            opts.add(i + w)
        if i >= w and vertical[i - w] == 49:
            opts.add(i - w)
        choices[i] = opts
        needed[i] = 2
        if ends[i] != i:
            needed[i] = 1
            continue
        prev = -1
        p = i
        while True:
            if right[p] == 49 and p + 1 != prev:
                q = p + 1
            elif p and right[p - 1] == 49 and p - 1 != prev:
                q = p - 1
            elif down[p] == 49 and p + w != prev:
                q = p + w
            elif p >= w and down[p - w] == 49 and p - w != prev:
                q = p - w
            else:
                break
            prev, p = p, q
        if p != i:
            ends[i] = p
            ends[p] = i
            needed[i] = 1
    remaining = tiles.bit_count() - r.bit_count() - d.bit_count()

    def solve(choices, needed, ends, remaining, r, d, queue):
        while queue:
            i = queue.pop()
            opts = choices[i]
            k = needed[i]
            if k and remaining > 1 and ends[i] in opts:
                q = ends[i]
                opts.remove(q)
                choices[q].remove(i)
                queue.append(q)
            if len(opts) < k:
                return None
            if k and len(opts) > k:
                continue
            while opts:
                q = opts.pop()
                choices[q].remove(i)
                queue.append(q)
                if not k:
                    continue
                if not needed[q] or (ends[i] == q and remaining > 1):
                    return None
                a, b = ends[i], ends[q]
                ends[a] = b
                ends[b] = a
                remaining -= 1
                needed[q] -= 1
                needed[i] -= 1
                if needed[a]:
                    queue.append(a)
                if needed[b]:
                    queue.append(b)
                if abs(i - q) == 1:
                    r |= 1 << min(i, q)
                else:
                    d |= 1 << min(i, q)
        if not remaining:
            return r, d
        # Branch on the full set of links at one unfinished vertex.
        i = min((i for i, k in needed.items() if k), key=lambda p: len(choices[p]))
        for keep in combinations(choices[i], needed[i]):
            other = {p: o.copy() for p, o in choices.items()}
            for j in choices[i].difference(keep):
                other[j].remove(i)
            other[i] = set(keep)
            result = solve(
                other, needed.copy(), ends.copy(), remaining, r, d, list(choices)
            )
            if result:
                return result

    return solve(choices, needed, ends, remaining, r, d, list(choices))


def part2(inp):
    w, tiles, *edges = board(inp)
    r, d = complete(w, tiles, *propagate(w, tiles, *edges))
    return score(w, tiles, r, d)
