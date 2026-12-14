"""🎄 Solution for Day 5 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 05.py
"""

inp = """[9] [*9] [/2] [1->9] [oct] [bksp]"""
part1_asserts = [
    (inp, 4268),
]
part2_asserts = [
    (inp, 35332647),
]


def _parse(inp):
    digits, repl, muls, divs = [], [], [], []
    octb = bksp = False
    for b in inp.split():
        if b == "[bksp]":
            bksp = True
        elif b == "[oct]":
            octb = True
        elif "->" in b:
            a, c = int(b[1]), int(b[4])
            if a != c:
                repl.append((a, c))
        elif b[1] == "/":
            divs.append(int(b[2]))
        elif b[1] == "*":
            muls.append(int(b[2]))
        else:
            digits.append(int(b[1]))
    return digits, repl, muls, divs, octb, bksp


def part1(inp: str) -> str | int | None:
    # Only 3 presses: a tiny sparse BFS over display strings is fastest.  Each
    # level applies every button to the whole frontier at once (str.join +
    # replace/split, comprehensions) instead of one lambda call per state.
    digits, repl, muls, divs, octb, bksp = _parse(inp)
    digits = [str(d) for d in digits]
    repl = [(str(a), str(c)) for a, c in repl]
    seen = set()
    front = ["0"]
    for _ in range(3):
        cand = []
        ext = cand.extend
        if repl:
            joined = "\n".join(front)
            for a, c in repl:
                ext(joined.replace(a, c).split("\n"))
        if digits:
            short = [s for s in front if len(s) < 4 and s != "0"]
            zero = "0" in front
            for d in digits:
                if short:
                    ext((d + "\n").join(short).__add__(d).split("\n"))
                if zero:
                    cand.append(d)
        if bksp:
            ext([s[:-1] if len(s) > 1 else "0" for s in front])
        if muls or divs or octb:
            ints = list(map(int, front))
            for k in divs:
                ext(map(str, {x // k for x in ints}))
            for k in muls:
                ext([str(x * k) for x in ints if x * k < 10000])
            if octb:
                ext(["%o" % x for x in ints if x < 4096])
        new = set(cand)
        new -= seen
        if not new:
            break
        seen |= new
        front = new
    return sum(map(int, seen))


# ---------------------------------------------------------------------------
# Part 2: dense fixpoint on bitsets.
#
# Every display string (1-4 digits, leading zeros allowed) gets an index
#   idx(s) = OFF[len(s)] + int(s),  OFF = 0, 10, 110, 1110   (11110 states)
# with the property idx(s + d) = 10 * idx(s) + 10 + d.  A set of states is a
# Python int with bit idx set, so a button applied to *all* states at once is a
# handful of big-int ops:
#   append d  -> spread bits i -> 10i, then shift by 10 + d
#   backspace -> OR each 10-bit block, contract bits 10t -> t
#   a->b      -> per digit position: mask, shift by (b - a) * 10**p
#   *k, /k    -> on the value set (bit v = some string with int value v):
#                spread i -> k*i / block-OR + contract k*t -> t
#   oct       -> move octal digit blocks o*8**p -> o*10**p
# "Spread"/"contract" by k move bits one index-bit at a time (log2 steps, each a
# mask & shift), with all masks precomputed at import (input independent).
N = 11110
OFF = (0, 10, 110, 1110)


def _rep(period, count, r=1):
    # `count` copies of bit pattern r at 0, period, 2*period, ... (by doubling)
    n = 1
    while n < count:
        r |= r << period * n
        n *= 2
    return r & ((1 << period * count) - 1)


def _spread_steps(k, nbits):
    # i -> k*i for i < 2**nbits; process index bits high to low.
    steps = []
    for j in reversed(range(nbits)):
        period = k << (j + 1)
        run = ((1 << (1 << j)) - 1) << (1 << j)
        steps.append((_rep(period, (1 << (nbits - j - 1)) + 1, run), (k - 1) << j))
    return steps


def _contract_steps(k, nbits):
    # k*i -> i for i < 2**nbits; process index bits low to high.
    steps = []
    for j in range(nbits):
        period = k << (j + 1)
        run = ((1 << (1 << j)) - 1) << (k << j)
        steps.append((_rep(period, (1 << (nbits - j - 1)) + 1, run), (k - 1) << j))
    return steps


SPREAD = {k: _spread_steps(k, (9999 // k).bit_length()) for k in range(2, 10)}
SPREAD[10] = _spread_steps(10, (1110).bit_length())
CONTRACT = {k: _contract_steps(k, (11110 // k).bit_length()) for k in range(2, 11)}
MULT = {k: _rep(k, 11110 // k + 1) & ((1 << N) - 1) for k in range(2, 11)}

# DIGIT[p][a]: states whose p-th digit from the right is `a`.
DIGIT = [
    [
        sum(
            _rep(10 ** (p + 1), 10 ** (L - 1 - p), ((1 << 10**p) - 1) << (a * 10**p)) << OFF[L - 1]
            for L in range(p + 1, 5)
        )
        for a in range(10)
    ]
    for p in range(4)
]


def _oct_steps():
    # v -> int(oct(v)) for v < 4096: octal digit o at position p moves from
    # o*8**p to o*10**p.  Highest digit first; one (mask, shift) per digit value.
    steps = []
    for p in (3, 2, 1):
        size = 8**p
        moves = []
        for o in range(8):
            run = ((1 << size) - 1) << (o * size)
            moves.append((_rep(10 ** (p + 1), 10 ** (3 - p), run), o * (10**p - size)))
        steps.append(moves)
    return steps


OCT_STEPS = _oct_steps()


def part2(inp: str) -> str | int | None:
    digits, repl, muls, divs, octb, bksp = _parse(inp)
    repl_moves = [[(DIGIT[p][a], (c - a) * 10**p) for p in range(4)] for a, c in repl]
    digmul = sum(1 << (10 + d) for d in digits)
    digzero = sum(1 << d for d in digits)
    valops = divs or muls or octb
    sp10 = SPREAD[10]
    c10 = CONTRACT[10]
    m10 = MULT[10]
    low1110 = (1 << 1110) - 2  # states that can grow, minus "0" itself

    seen = 1  # just "0"
    front = 1
    while front:
        # Gauss-Seidel style: each button group also sees states found by the
        # groups before it in the same round, so fewer rounds are needed.
        x = front
        new = 0
        if digits:
            y = x & low1110
            for m, s in sp10:
                t = y & m
                if t:
                    y ^= t
                    y |= t << s
            new = y * digmul  # every digit at once: disjoint shifts, no carries
            if x & 1:
                new |= digzero
        if bksp:
            y = x >> 10
            y |= y >> 1
            y |= y >> 2
            y |= y >> 4
            y |= y >> 2  # bit 10t: OR of bits 10t..10t+9 of x >> 10
            y &= m10
            for m, s in c10:
                t = y & m
                if t:
                    y ^= t
                    y |= t >> s
            new |= y
            if x & 1023:
                new |= 1
        x |= new & ~seen
        for moves in repl_moves:
            y = x
            for m, s in moves:
                t = y & m
                if t:
                    y ^= t
                    y |= t << s if s > 0 else t >> -s
            x |= y
        if valops:
            # value set: bit v set if any string with int value v is present
            v = (x & 1023) | (x >> 10) & ((1 << 100) - 1) | (x >> 110) & ((1 << 1000) - 1) | x >> 1110
            w = 0
            for k in divs:
                if k == 1:
                    w |= v
                    continue
                y = v
                cov = 1
                while cov * 2 <= k:
                    y |= y >> cov
                    cov *= 2
                if cov < k:
                    y |= y >> (k - cov)
                y &= MULT[k]
                for m, s in CONTRACT[k]:
                    t = y & m
                    if t:
                        y ^= t
                        y |= t >> s
                w |= y
            for k in muls:
                if k < 2:
                    w |= v if k else (1 if v else 0)
                    continue
                y = v & ((1 << 9999 // k + 1) - 1)
                for m, s in SPREAD[k]:
                    t = y & m
                    if t:
                        y ^= t
                        y |= t << s
                w |= y
            if octb:
                y = v & ((1 << 4096) - 1)
                for moves in OCT_STEPS:
                    z = 0
                    for m, s in moves:
                        z |= (y & m) << s
                    y = z
                w |= y
            # canonical string of value w lives at OFF[len] + w
            x |= (w & 1023) | (w & ((1 << 100) - 1024)) << 10 | (w & ((1 << 1000) - (1 << 100))) << 110 | (w >> 1000 << 1000) << 1110
        front = x & ~seen
        seen |= front
    # sum of int(s): sum over positions p, digits a of a * 10**p * count
    return sum(a * 10**p * (seen & DIGIT[p][a]).bit_count() for p in range(4) for a in range(1, 10))
