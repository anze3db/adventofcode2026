"""🎄 Solution for Day 5 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 05-opus-5.6.py
"""

inp = """[9] [*9] [/2] [1->9] [oct] [bksp]"""
part1_asserts = [
    (inp, 4268),
]
part2_asserts = [
    (inp, 35332647),
]

# ---------------------------------------------------------------------------------------------
# Part 2 works on whole sets of displays at once. A display is a string of 1-4 digits (leading
# zeros can happen), and a set of them is one big int with a bit per display:
#
#     bit number = START[length] + int(display)        so bit(display + "7") = 10 * bit(display) + 17
#
# Pressing a button on every display in a set is then a matter of moving bits around: spreading them
# out (bit i -> k * i), packing them (bit k * i -> i) or shifting the ones with a certain digit.
# Spreading and packing go one binary digit of i at a time. All the masks only depend on the puzzle's
# rules, not on the input, so they are made once.
# ---------------------------------------------------------------------------------------------
START = (0, 0, 10, 110, 1110)
STATES = 11110
SHORT = (1 << 1110) - 1  # displays with room for another digit
LEN1, LEN2, LEN3 = (1 << 10) - 1, (1 << 100) - 1, (1 << 1000) - 1
TWO, THREE = LEN2 ^ LEN1, LEN3 ^ LEN2  # numbers with exactly that many digits
BELOW_4096 = (1 << 4096) - 1  # these still fit after "oct"
ALL_NUMBERS = (1 << 10000) - 1


def _repeat(bits: int, period: int, count: int) -> int:
    n = 1
    while n < count:
        bits |= bits << period * n
        n *= 2
    return bits & ((1 << period * count) - 1)


def _moves(k: int, size: int, spread: bool) -> list[tuple[int, int]]:
    """(mask, distance) steps that spread or pack `size` bits by a factor k."""
    digits = size.bit_length()
    steps = []
    for j in range(digits):
        run = ((1 << (1 << j)) - 1) << ((1 if spread else k) << j)
        steps.append((_repeat(run, k << j + 1, (1 << digits - j - 1) + 1), (k - 1) << j))
    return steps[::-1] if spread else steps


SPREAD = {k: _moves(k, 9999 // k, True) for k in range(1, 10)} | {10: _moves(10, 1110, True)}
PACK = {k: _moves(k, STATES // k, False) for k in range(2, 11)}
EVERY = {k: _repeat(1, k, STATES // k + 1) for k in range(2, 11)}

# HAS[p][d]: displays with digit d in position p, counted from the right.
HAS = [
    [
        sum(
            _repeat(((1 << 10**p) - 1) << d * 10**p, 10 ** (p + 1), 10 ** (length - 1 - p)) << START[length]
            for length in range(p + 1, 5)
        )
        for d in range(10)
    ]
    for p in range(4)
]
# Octal digit o in position p moves from o * 8**p to o * 10**p.
OCTAL = [
    [(_repeat(((1 << 8**p) - 1) << o * 8**p, 10 ** (p + 1), 10 ** (3 - p)), o * (10**p - 8**p)) for o in range(8)]
    for p in (3, 2, 1)
]


def _pack(x: int, k: int) -> int:
    """Bit i of the result: is any of bits k*i .. k*i + k-1 set?"""
    if k == 1:
        return x
    width = 1
    while 2 * width <= k:
        x |= x >> width
        width *= 2
    if width < k:
        x |= x >> k - width
    x &= EVERY[k]
    for mask, distance in PACK[k]:
        moving = x & mask
        x ^= moving
        x |= moving >> distance
    return x


def _spread(x: int, k: int) -> int:
    for mask, distance in SPREAD[k]:
        moving = x & mask
        x ^= moving
        x |= moving << distance
    return x


def part2(inp: str) -> str | int | None:
    append = zero = 0  # one bit per digit button; multiplying by "append" makes a shifted copy for each
    swaps, over, times = [], [], []
    octal = backspace = False
    for b in inp.split():
        if b == "[bksp]":
            backspace = True
        elif b == "[oct]":
            octal = True
        elif "->" in b:
            x, y = int(b[1]), int(b[4])
            if x != y:
                swaps.append([(HAS[p][x], (y - x) * 10**p) for p in range(4)])
        elif b[1] == "/":
            over.append((int(b[2]), len(over)))
        elif b[1] == "*":
            k = int(b[2])
            times.append((k, (1 << 9999 // k + 1) - 1 if k else ALL_NUMBERS, len(times)))
        else:
            append |= 1 << 10 + int(b[1])
            zero |= 1 << int(b[1])

    # Every button remembers what it has been pressed on and only does the rest, until none of them
    # finds anything new. Buttons see the results of the ones before them straight away.
    # "*", "/" and "oct" ignore leading zeros, so they work on the set of numbers instead.
    seen = numbers = 1
    results = 0
    done_append = done_octal = done_backspace = 0
    done_over = [0] * len(over)
    done_times = [0] * len(times)
    done_swap = [0] * len(swaps)
    while True:
        before = seen
        todo = seen & SHORT & ~done_append
        if todo and append:
            done_append |= todo
            if todo & 1:
                todo ^= 1
                seen |= zero
            seen |= _spread(todo, 10) * append

        numbers |= seen & LEN1 | seen >> 10 & LEN2 | seen >> 110 & LEN3 | seen >> 1110
        for k, i in over:
            todo = numbers & ~done_over[i]
            if todo:
                done_over[i] = numbers
                todo = _pack(todo, k)
                results |= todo
                numbers |= todo
        for k, fits, i in times:
            todo = numbers & fits & ~done_times[i]
            if todo:
                done_times[i] |= todo
                todo = _spread(todo, k) if k else 1
                results |= todo
                numbers |= todo
        todo = numbers & BELOW_4096 & ~done_octal
        if todo and octal:
            done_octal |= todo
            for step in OCTAL:
                x = 0
                for mask, distance in step:
                    x |= (todo & mask) << distance
                todo = x
            results |= todo
            numbers |= todo
        # Only results are certain to be on the display without leading zeros.
        seen |= results & LEN1 | (results & TWO) << 10 | (results & THREE) << 110 | results >> 1000 << 2110

        todo = seen & ~done_backspace
        if todo and backspace:
            done_backspace = seen
            if todo & LEN1:
                seen |= 1
            seen |= _pack(todo >> 10, 10)
        for i, moves in enumerate(swaps):
            todo = seen & ~done_swap[i]
            if todo:
                done_swap[i] = seen
                for mask, distance in moves:
                    x = todo & mask
                    if x:
                        todo ^= x
                        todo |= x << distance if distance > 0 else x >> -distance
                seen |= todo
        if seen == before:
            break
    return sum(d * 10**p * (seen & HAS[p][d]).bit_count() for p in range(4) for d in range(1, 10))


def part1(inp: str) -> str | int | None:
    # Three presses reach so few displays that plain strings are fastest, a whole level at a time.
    buttons = [(b, b[1], b[-2]) for b in inp.split()]
    seen: set[str] = set()
    front = ["0"]
    for _ in range(3):
        numbers = set(map(int, front))
        joined = "\n".join(front)
        found = set()
        for b, x, y in buttons:
            if len(b) == 3:
                found.update([s + x for s in front if len(s) < 4 and s != "0"])
                if "0" in front:
                    found.add(x)
            elif x == "*":
                k = int(y)
                found.update([str(n * k) for n in numbers if n * k < 10000])
            elif x == "/":
                k = int(y)
                found.update(map(str, {n // k for n in numbers}))
            elif x == "b":
                found.update([s[:-1] or "0" for s in front])
            elif x == "o":
                found.update(["%o" % n for n in numbers if n < 4096])
            else:
                found.update(joined.replace(x, y).split("\n"))
        found -= seen
        if not found:
            break
        seen |= found
        front = list(found)
    return sum(map(int, seen))
