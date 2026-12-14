"""🎄 Solution for Day 9 of Advent of Code 2026 🎄

Fast variant. Every cell's state is one byte: low nibble = directions known
to be connected ("on"), high nibble = directions known to be unconnected
("off"). The whole board is one bytes object, so

* the per-cell rule "two connections known => the rest are off, two
  non-connections known => the rest are on" is a single bytes.translate, and
* telling neighbours about it is a handful of big-int shifts (SWAR on the
  board read as one integer).

Part 1 is exactly that propagation run to a fixpoint (a few bulk rounds,
then a worklist for the few cells still changing). Part 2 additionally needs
"never close a loop early", which is global: after the bulk rounds we walk
each chain once to pair up its two ends, then finish with a worklist that
keeps those pairs up to date and bans any edge that would close a chain on
itself (falling back to a branching search if deduction ever gets stuck).

Usage:

uv run adventofcode run 09-claude.py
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

UP, DOWN, LEFT, RIGHT = 1, 2, 4, 8
OPP = (0, DOWN, UP, 0, RIGHT, 0, 0, 0, LEFT)  # indexed by a single dir bit
SHAPES = {"|": UP | DOWN, "-": LEFT | RIGHT, "F": DOWN | RIGHT,
          "7": DOWN | LEFT, "L": UP | RIGHT, "J": UP | LEFT}
TIME_TO_PRINT = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
BLOCKED = 0xF0  # every direction off
BITS = [tuple(b for b in (1, 2, 4, 8) if m & b) for m in range(16)]


def _local(v: int) -> int:
    on, off = v & 15, v >> 4
    while not on & off:
        new_off = off | (15 & ~on) if BITS[on][1:] else off
        new_on = on | (15 & ~off) if len(BITS[off]) == 2 else on
        if (new_on, new_off) == (on, off):
            break
        on, off = new_on, new_off
    return on | off << 4


LOCAL = bytes(_local(v) for v in range(256))  # one cell's deduction step
# Initial byte per input character.
INIT = bytearray(256)
INIT[ord("#")] = INIT[ord("\n")] = BLOCKED  # newline doubles as right padding
for _c, _m in SHAPES.items():
    INIT[ord(_c)] = _m | (15 & ~_m) << 4
INIT = bytes(INIT)
# Final byte -> time to print (0 unless exactly two connections are known).
WEIGHT = bytes(
    TIME_TO_PRINT[next((c for c, m in SHAPES.items() if m == v & 15), "|")]
    if len(BITS[v & 15]) == 2 else 0
    for v in range(256)
)
ON_BITS = bytes(v & 15 for v in range(256))
ON_COUNT = bytes(len(BITS[v & 15]) for v in range(256))
ENDPOINT = bytes(len(BITS[v & 15]) == 1 for v in range(256))
UNDECIDED = bytes(v != BLOCKED and len(BITS[v & 15]) < 2 for v in range(256))


BULK_ROUNDS = 8  # after this few cells change per round: switch to a worklist
DIRTY = bytes(v != 0 for v in range(256))
BAD = bytes(  # a contradiction in an open cell
    v != BLOCKED and bool(v & v >> 4 or len(BITS[v & 15]) > 2 or len(BITS[v >> 4]) > 2)
    for v in range(256)
)


def propagate(inp: str) -> tuple[bytearray, int, list[int]]:
    """Run the local rules over the whole board at once (SWAR) until few
    cells still change. Returns the board (every connection recorded on both
    of its cells), the row stride and the cells the local rule would still
    change."""
    body = inp.strip("\n")
    w = body.index("\n") + 1
    s = (b"#" * w + body.encode() + b"\n" + b"#" * w).translate(INIT)
    n = len(s)
    ones = int.from_bytes(b"\x01" * n, "little")
    # (The last byte sends nothing right, the last row nothing down, so
    # the board never grows past n bytes.)
    mr, ml = (ones >> 8) * 0x88, ones * 0x44
    md, mu = (ones >> 8 * w) * 0x22, ones * 0x11
    k = 8 * w - 1
    for _ in range(BULK_ROUNDS):
        x = int.from_bytes(s, "little")
        # Right bits become the right neighbour's left bits, and so on,
        # for "on" (low nibble) and "off" (high nibble) at once.
        x |= (x & mr) << 7 | (x & ml) >> 7 | (x & md) << k | (x & mu) >> k
        m = x.to_bytes(n, "little")
        s = m.translate(LOCAL)
        if s == m:
            return bytearray(m), w, []
    diff = (x ^ int.from_bytes(s, "little")).to_bytes(n, "little").translate(DIRTY)
    dirty = []
    i = diff.find(1)
    while i >= 0:
        dirty.append(i)
        i = diff.find(1, i + 1)
    return bytearray(m), w, dirty


def score(s: bytes, w: int) -> int:
    t = s.translate(WEIGHT)
    rows = sum(r * sum(t[r * w:(r + 1) * w]) for r in range(1, len(t) // w))
    cols = sum(c * sum(t[c::w]) for c in range(1, w - 1))
    return rows + 1000 * cols


def part1(inp: str) -> str | int | None:
    b, w, queue = propagate(inp)
    # Finish with a worklist: only the few cells that still change.
    offs = (0, -w, w, 0, -1, 0, 0, 0, 1)
    local, bits, opp = LOCAL, BITS, OPP
    pop, push = queue.pop, queue.append
    while queue:
        i = pop()
        v = b[i]
        v2 = local[v]
        if v2 != v:
            b[i] = v2
            for d in bits[(v2 ^ v) >> 4]:  # newly off
                j = i + offs[d]
                b[j] |= opp[d] << 4
                push(j)
            for d in bits[(v2 ^ v) & 15]:  # newly on
                j = i + offs[d]
                b[j] |= opp[d]
                push(j)
    return score(b, w)


def _moves(w: int) -> list[tuple[tuple[int, int], ...]]:
    """For each direction mask: (offset to neighbour, neighbour's bit)."""
    offs = {UP: -w, DOWN: w, LEFT: -1, RIGHT: 1}
    return [tuple((offs[d], OPP[d]) for d in BITS[m]) for m in range(16)]


def _settle(b, queue, end, edges, cells, w) -> int:
    """Worklist propagation of the local rules plus "no early loop".

    end[x] is the other end of the chain that x ends (x itself if missing).
    Returns the number of connections afterwards, or -1 on a contradiction."""
    moves = _moves(w)
    dir_of = {-w: UP, w: DOWN, -1: LEFT, 1: RIGHT}.get
    local, bad = LOCAL, BAD
    pop, push, get = queue.pop, queue.append, end.get
    almost = cells - 1
    while queue:
        i = pop()
        v = b[i]
        if bad[v]:
            return -1
        v2 = local[v]
        if v2 == v:
            continue
        b[i] = v2
        new = v2 ^ v
        for o, d in moves[new >> 4]:  # newly off
            j = i + o
            b[j] |= d << 4
            push(j)
        for o, d in moves[new & 15]:  # newly on: join two chains
            j = i + o
            b[j] |= d
            push(j)
            a, c = get(i, i), get(j, j)
            edges += 1
            if a == j:  # closed a loop: fine only if it is the whole board
                if edges != cells:
                    return -1
                continue
            end[a] = c
            end[c] = a
            dd = dir_of(c - a)
            if dd and not (b[a] | b[a] >> 4) & dd and edges != almost:
                # a-c would close the chain into a loop too early: ban it.
                b[a] |= dd << 4
                b[c] |= OPP[dd] << 4
                push(a)
                push(c)
    return edges


def _search(b, end, edges, cells, w):
    """Branch on an undecided edge when deduction gets stuck."""
    i = bytes(b).translate(UNDECIDED).find(1)
    if i < 0:
        return b if edges == cells else None
    offs = (0, -w, w, 0, -1, 0, 0, 0, 1)
    d = next(d for d in (1, 2, 4, 8) if not (b[i] | b[i] >> 4) & d)
    j = i + offs[d]
    for turn_on in (True, False):
        b2, end2, edges2 = bytearray(b), end.copy(), edges
        if turn_on:  # join the chains ending at i and j by hand
            b2[i] |= d
            b2[j] |= OPP[d]
            a, c = end2.get(i, i), end2.get(j, j)
            edges2 += 1
            if a == j and edges2 != cells:
                continue
            end2[a], end2[c] = c, a
        else:
            b2[i] |= d << 4
            b2[j] |= OPP[d] << 4
        edges2 = _settle(b2, [i, j], end2, edges2, cells, w)
        if edges2 >= 0:
            res = _search(b2, end2, edges2, cells, w)
            if res is not None:
                return res
    return None


def part2(inp: str) -> str | int | None:
    b, w, queue = propagate(inp)
    edges = sum(b.translate(ON_COUNT)) >> 1
    cells = len(b) - b.count(BLOCKED)
    # Pair up the two ends of every chain by walking it once. The walk keeps
    # its step as an offset d; nxt[d][on bits] is the step out of the next
    # cell (0 at the chain's end). Offsets -1 and -w index from the back.
    end = {}  # chain end -> other end; a cell with no connections is its own
    step = {UP: -w, DOWN: w, LEFT: -1, RIGHT: 1}
    first = [step.get(m, 0) for m in range(16)]
    nxt = [None] * (2 * w + 2)
    for bit, d in step.items():
        back = OPP[bit]
        nxt[d] = [step.get(m ^ back, 0) if m & back else 0 for m in range(16)]
    on = b.translate(ON_BITS)
    find = b.translate(ENDPOINT).find
    dir_of = {-w: UP, w: DOWN, -1: LEFT, 1: RIGHT}.get
    a = find(1)
    while a >= 0:
        if a not in end:
            j = a
            d = first[on[a]]
            while d:
                j += d
                d = nxt[d][on[j]]
            end[a] = j
            end[j] = a
            dd = dir_of(j - a)
            if dd and not (b[a] >> 4) & dd and edges != cells - 1:
                b[a] |= dd << 4  # ban closing this chain early
                b[j] |= OPP[dd] << 4
                queue += (a, j)
        a = find(1, a + 1)
    edges = _settle(b, queue, end, edges, cells, w)
    if edges != cells:
        b = _search(b, end, edges, cells, w) if edges >= 0 else None
        if b is None:
            raise ValueError("no single loop fits this mainboard")
    return score(b, w)
