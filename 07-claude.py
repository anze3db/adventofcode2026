"""🎄 Solution for Day 7 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 07-claude.py
"""

inp = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
part1_asserts = [
    (inp, "10185,13797"),
]
part2_asserts = []

P = 1_000_000_007  # all exact arithmetic for part 2 is done in GF(P)
# Precomputed inverses of the coefficients that show up nearly every time
# (2, -1, 1/2, ...), so pow(f, -1, P) is only needed a handful of times.
INV = {v % P: pow(v, -1, P) for v in (1, -1, 2, -2, 3, -3, 4, -4)}
H = pow(2, -1, P)
INV[pow(2, -1, P)] = 2
INV[P - pow(2, -1, P)] = P - 2


def part1(inp: str) -> str | int | None:
    # name -> definition (the last definition wins, like the original), built by
    # turning " is " into a line break and pairing up lines -- all in C.
    it = iter(inp.replace(" is ", "\n").splitlines())
    defs = dict(zip(it, it))
    memo = {}

    def get(n):
        r = memo.get(n)
        if r is None:
            s = defs[n]
            if s[0] == "a":
                x, y = s[3:].split(",")
                r = int(x), int(y)
            elif s[0] == "b":
                a, b = s[8:].split(" and ")
                (x1, y1), (x2, y2) = get(a), get(b)
                r = (x1 + x2) // 2, (y1 + y2) // 2
            else:
                xy, o = s.split(" from ")
                x, y = xy.split(",")
                ox, oy = get(o)
                r = ox + int(x), oy + int(y)
            memo[n] = r
        return r

    x, y = get("SHOVEL")
    return f"{x},{y}"


def part2(inp: str) -> str | int | None:
    # Every line is a linear equation. "at"/"from" lines are just fixed offsets,
    # so a weighted union-find collapses them (root "" is the origin), leaving
    # only the "between" equations 2N - A - B = c over component roots. Those
    # are solved by sparse online Gaussian elimination mod a prime (exact, no
    # Fractions), never pivoting on X's root: X is determined exactly when some
    # reduced row contains X alone.
    par = {}  # name -> (parent, dx, dy): name = parent + (dx, dy)

    def find(a):
        p, dx, dy = par[a]
        if p in par:
            r, ex, ey = find(p)
            dx += ex
            dy += ey
            par[a] = (r, dx, dy)
            return r, dx, dy
        return p, dx, dy

    # Normalise every line to exactly 4 tokens, then tokenise in one C call:
    #   "N at x y" / "N dx dy O" / "N between A B"
    toks = (
        inp.replace(" is ", " ")
        .replace(",", " ")
        .replace(" and ", " ")
        .replace(" from ", " ")
        .split()
    )
    it = iter(toks)
    bet = []
    for n, k, a, b in zip(it, it, it, it):
        if k == "between":
            bet.append((n, a, b))
            continue
        if k == "at":
            x, y, ro, ox, oy = a, b, "", 0, 0
        else:
            x, y = k, a
            ro, ox, oy = find(b) if b in par else (b, 0, 0)
        rn, nx, ny = find(n) if n in par else (n, 0, 0)
        if rn != ro:
            dx = ox + int(x) - nx
            dy = oy + int(y) - ny
            if rn:
                par[rn] = (ro, dx, dy)
            else:  # keep the origin a root
                par[ro] = (rn, -dx, -dy)
    for k in par:  # flatten: every entry now points straight at its root
        find(k)
    g = par.get
    rx, Xx, Xy = g("X") or ("X", 0, 0)
    if not rx:
        return f"{Xx},{Xy}"

    # piv[k] = (row, cx, cy): k = c + sum(row[j] * j). Rows reference only vars
    # that were free when created, so substitution chains always terminate.
    piv = {}
    pg = piv.get
    for n, a, b in bet:
        rn, nx, ny = g(n) or (n, 0, 0)
        ra, ax, ay = g(a) or (a, 0, 0)
        rb, bx, by = g(b) or (b, 0, 0)
        cx = ax + bx - 2 * nx
        cy = ay + by - 2 * ny
        if (
            rn not in piv and ra not in piv and rb not in piv
            and rn and ra and rb and rn != rx
            and ra != rb and rn != ra and rn != rb
        ):  # fast path: fresh equation, pivot on N = (A + B + c) / 2
            piv[rn] = ({ra: H, rb: H}, cx * H % P, cy * H % P)
            continue
        row = {}
        todo = None
        for k, f in ((rn, 2), (ra, -1), (rb, -1)):
            p = pg(k)
            if p is None:
                if k:  # the origin is 0
                    row[k] = row.get(k, 0) + f
            else:
                prow, px, py = p
                cx -= f * px
                cy -= f * py
                if prow:
                    if todo is None:
                        todo = []
                    for j, v in prow.items():
                        todo.append((j, f * v))
        if todo:  # substitute pivots until only free vars remain
            for k, f in todo:
                p = pg(k)
                if p is None:
                    row[k] = row.get(k, 0) + f
                else:
                    prow, px, py = p
                    cx -= f * px
                    cy -= f * py
                    for j, v in prow.items():
                        todo.append((j, f * v % P))
        if todo or len(row) < 3:
            row = {k: v for k, v in row.items() if v % P}
            if not row:
                continue
        if rx in row and len(row) == 1:
            inv = pow(row[rx], -1, P)
            x = (cx * inv + Xx) % P
            y = (cy * inv + Xy) % P
            return f"{x - P if x > P // 2 else x},{y - P if y > P // 2 else y}"
        for k in row:
            if k != rx:
                break
        f = row.pop(k) % P
        inv = INV.get(f) or pow(f, -1, P)
        piv[k] = ({j: -v * inv % P for j, v in row.items()}, cx * inv % P, cy * inv % P)
    return None
