"""🎄 Solution for Day 6 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 06-opus-5.6.py
"""

from sys import byteorder

inp = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
part1_asserts = [
    (inp, "6"),
]
part2_asserts = [
    (inp, "12,22"),
]

# The lights always form a square grid, so there's no need to peel it or to flood it: it's enough to
# walk along a few rows and columns. That leaves reading the input as most of the work.

_TABS = bytes.maketrans(b",-", b"\t\t")


def _connections(inp: str) -> list[list[int]]:
    """The neighbours of every light, by its number (at most 4 digits).

    The text is reversed, so that every number begins with its units, and expandtabs() then puts each
    of them in a cell of the same width. From there it's arithmetic on whole columns of digits, with
    one big int per column, which is much faster than calling int() 5000 times.
    """
    b = inp.strip()[::-1].replace("\n", "@\t").encode().translate(_TABS) + b"@"
    width = 6  # 4 digits, the "@" that marks the start of a line, and a gap
    b = b.expandtabs(width)
    b += b" " * (-len(b) % width)
    n = len(b) // width
    units, tens, hundreds, thousands, last = (int.from_bytes(b[i::width], "little") for i in range(5))
    ones = int.from_bytes(b"\x01" * n, "little")
    digit = ones * 15  # "0".."9" -> 0..9, " " and "@" -> 0
    first = (tens | hundreds | thousands | last) & ones << 6
    # 16 bits per number: the last two digits, the first two digits, and the top bit for "@"
    pairs = bytearray(2 * n)
    pairs[::2] = ((units & digit) + (tens & digit) * 10).to_bytes(n, "little")
    pairs[1::2] = ((hundreds & digit) + (thousands & digit) * 10 | first << 1).to_bytes(n, "little")
    x = int.from_bytes(pairs, "little")
    ones = int.from_bytes(b"\x01\x00" * n, "little")
    x = (x & ones * 0x80FF) + (x >> 8 & ones * 0x7F) * 100
    numbers = memoryview(x.to_bytes(2 * n, byteorder)).cast("H").tolist()
    if byteorder == "little":
        numbers.reverse()

    most = next(d for d in range(9, -1, -1) if b"%d" % d in b[3::width] or not d)
    near: list[list[int]] = [[] for _ in range(1000 * (most + 1))]
    light = 0
    row = near[0]
    for n in numbers:
        if n > 0x7FFF:
            light = n - 0x8000
            row = near[light]
        else:
            row.append(n)
            near[n].append(light)
    return near


def _ahead(near: list[list[int]], a: int, b: int) -> int | None:
    """The light after b when going straight on from a to b, None at the edge of the grid."""
    beside = near[a]
    for c in near[b]:
        if c != a:
            for d in near[c]:
                if d != b and d in beside:
                    break  # a, b, c and d are a square: c is a turn
            else:
                return c
    return None


def part1(inp: str) -> str | int | None:
    # Peeling takes one ring off the grid each round, so the last light is the one in the middle.
    near = _connections(inp)
    degree = list(map(len, near))
    a = degree.index(2)  # a corner
    b = near[a][0]
    edge = [a, b]
    while degree[b] == 3:
        a, b = b, next(c for c in near[b] if c != a and degree[c] < 4)
        edge.append(b)
    half, odd = divmod(len(edge), 2)
    if not odd:
        return None
    a = edge[half]
    b = next(c for c in near[a] if degree[c] == 4)
    for _ in range(half - 1):
        a, b = b, _ahead(near, a, b)
    return str(b)


def part2(inp: str) -> str | int | None:
    near = _connections(inp)
    if len(near) > 2026 and near[2026]:
        known = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
        wanted = 2026
    else:  # the example
        known = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
        wanted = 7

    # Use light 1 as the origin and give coordinates to everything in its row and column.
    origin, *others = known
    cross = {origin: (0, 0)}
    first = near[origin][0]
    for start in near[origin]:
        if start == first:
            dx, dy = 1, 0
        elif len(set(near[start]) & set(near[first])) == 1:
            dx, dy = -1, 0  # opposite the first one
        else:
            dx, dy = 0, 1 if (0, 1) not in cross.values() else -1
        a, b, steps = origin, start, 1
        while b is not None:
            cross[b] = (dx * steps, dy * steps)
            a, b = b, _ahead(near, a, b)
            steps += 1

    def locate(light: int) -> tuple[int, int]:
        if light in cross:
            return cross[light]
        x = y = None
        for b in near[light]:
            a = light
            while b is not None and b not in cross:
                a, b = b, _ahead(near, a, b)
            if b is not None:
                p, q = cross[b]
                if q:
                    y = q
                else:
                    x = p
                if x is not None and y is not None:
                    break
        return x, y

    # How the axes are turned or flipped follows from a second light, unless it is on a diagonal or
    # in the same row or column. Then the third one decides.
    r0, c0 = known[origin]
    turns = [
        (1, 0, 0, 1), (1, 0, 0, -1), (-1, 0, 0, 1), (-1, 0, 0, -1),
        (0, 1, 1, 0), (0, 1, -1, 0), (0, -1, 1, 0), (0, -1, -1, 0),
    ]  # fmt: skip
    for light in others:
        x, y = locate(light)
        r, c = known[light]
        turns = [t for t in turns if (t[0] * x + t[1] * y, t[2] * x + t[3] * y) == (r - r0, c - c0)]
        if len(turns) == 1:
            break
    x, y = locate(wanted)
    a, b, c, d = turns[0]
    return f"{r0 + a * x + b * y},{c0 + c * x + d * y}"
