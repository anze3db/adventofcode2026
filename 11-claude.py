"""🎄 Solution for Day 11 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 11.py
"""

inp = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""
part1_asserts = [
    (inp, 3545),
]
part2_asserts = [
    (inp, 40),
]


# Every line is "acc = acc + C" or "acc = C - acc", optionally "if acc < K" /
# "if acc > K".  As a map: x -> s*x + c on a half-line, identity elsewhere.


def part1(inp: str) -> str | int | None:
    acc = 2026
    for line in inp.splitlines():
        t = line.split()
        if len(t) > 5:
            k = int(t[8])
            if (acc >= k) if t[7] == "<" else (acc <= k):
                continue
        acc = acc + int(t[4]) if t[2] == "acc" else int(t[2]) - acc
    return acc


# Part 2 counts integers x that end at 2026, by pulling {2026} backwards
# through the maps.  The preimage set explodes into ~10^5 intervals, but it is
# hugely self-similar: preimage(T) = (T outside R) U g^-1(T inside g(R)), and
# both halves are copies of (pieces of) T.  So T is kept as a DAG with shared
# subtrees instead of a flat interval list.  A reference to a set is
#   (lo, hi, count, s, c, node)   = { s*p + c : p in node }, bounds [lo, hi]
# where node is None (the interval [lo, hi] itself) or a pair (X, Y) of
# references with X entirely left of Y.  Transforms compose on the reference,
# so applying g^-1 is O(1).  The two halves of every union are separated by the
# cut point, so cutting a set at k walks a single path (path copying).


def affine(s, c, r):
    """Image of reference r under p -> s*p + c."""
    lo, hi, n, s2, c2, node = r
    if s == 1:
        return (lo + c, hi + c, n, s2, c2 + c, node)
    return (c - hi, c - lo, n, -s2, c - c2, node)


def union(x, y):
    if x is None:
        return y
    if y is None:
        return x
    if x[0] > y[0]:
        x, y = y, x
    return (x[0], y[1], x[2] + y[2], 1, 0, (x, y))


def cut(r, k, up):
    """Points of r that are >= k (up=True) or <= k (up=False).

    Descend the single straddling path, tracking k in local coordinates and the
    local->absolute transform (S, C); siblings kept whole are collected and the
    path is rebuilt directly in absolute coordinates.
    """
    S, C = 1, 0
    sibs = []
    push = sibs.append
    while True:
        lo, hi, n, s, c, node = r
        if up:
            if lo >= k:
                break  # entirely kept
            if hi < k:
                r = None  # entirely dropped
                break
        else:
            if hi <= k:
                break
            if lo > k:
                r = None
                break
        if node is None:
            if up:
                lo = k
            else:
                hi = k
            r = (lo, hi, hi - lo + 1, 1, 0, None)
            break
        # step into the node's own coordinates
        C += S * c
        if s == 1:
            k -= c
        else:
            S, k, up = -S, c - k, not up
        x, y = node
        # descend into the child straddling k; the other is kept whole or dropped
        if up:
            if y[0] >= k:
                push((S, C, y))
                r = x
            else:
                r = y
        elif x[1] <= k:
            push((S, C, x))
            r = y
        else:
            r = x
    if r is not None and (S != 1 or C):
        r = affine(S, C, r)
    for S, C, x in reversed(sibs):
        x = affine(S, C, x) if S != 1 or C else x
        if r is None:
            r = x
        elif r[0] < x[0]:
            r = (r[0], x[1], r[2] + x[2], 1, 0, (r, x))
        else:
            r = (x[0], r[1], r[2] + x[2], 1, 0, (x, r))
    return r


def part2(inp: str) -> str | int | None:
    t = (2026, 2026, 1, 1, 0, None)
    for line in reversed(inp.split("\n")):
        w = line.split()
        if not w:
            continue
        if w[2] == "acc":
            s, c = 1, int(w[4])
        else:
            s, c = -1, int(w[2])
        # g(x) = s*x + c, so g^-1(y) = s*y - s*c
        if len(w) == 5:
            t = affine(s, -s * c, t)
            continue
        k = int(w[8])
        if w[7] == "<":  # R = (-inf, k-1]
            keep = cut(t, k, True)
            # g(R) is (-inf, k-1+c] for s=1, [c-k+1, inf) for s=-1
            moved = cut(t, k - 1 + c, False) if s == 1 else cut(t, c - k + 1, True)
        else:  # R = [k+1, inf)
            keep = cut(t, k, False)
            moved = cut(t, k + 1 + c, True) if s == 1 else cut(t, c - k - 1, False)
        if moved is not None:
            moved = affine(s, -s * c, moved)
        t = union(keep, moved)
    return t[2] if t else 0
