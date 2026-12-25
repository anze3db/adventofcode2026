"""🎄 Solution for Day 9 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 09-opus-5.6.py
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
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
TIMES = {LEFT | RIGHT: 3, UP | DOWN: 2, DOWN | RIGHT: 5, DOWN | LEFT: 7, UP | RIGHT: 11, UP | LEFT: 13}

# With three bits per character, (goes right, goes down, goes left) can be read off directly for all
# traces, 000 is left for "." and 111 for "#" (and the newlines, which serve as a wall on the right).
_GOES_RIGHT = bytes.maketrans(b"|-F7LJ.#\n", b"011010011")
_GOES_DOWN = bytes.maketrans(b"|-F7LJ.#\n", b"101100011")
_GOES_LEFT = bytes.maketrans(b"|-F7LJ.#\n", b"010101011")


def _deduce(inp: str) -> tuple[int, int, int, int, int, int]:
    """Repeat two rules on the whole board at once until nothing changes: a tile with two connections
    has no others, and a tile that can't connect in two directions connects in the other two.

    Returns the size of the board, the width of a row, and four big ints with a bit for each tile:
    is it certainly connected to the tile on its right, certainly not connected to that, and the
    same for the tile below. The board gets a row of wall at the top and at the bottom.
    """
    body = inp.strip("\n").encode()
    w = body.index(b"\n") + 1
    text = (b"#" * w + body + b"\n" + b"#" * w)[::-1]  # reversed: bit i is character i
    size = len(text)
    right, down, left = (int(text.translate(t), 2) for t in (_GOES_RIGHT, _GOES_DOWN, _GOES_LEFT))
    wall = right & down & left
    known = right | down | left
    up = right ^ down ^ left ^ wall  # known traces go in two directions
    right ^= wall
    down ^= wall
    left ^= wall
    tiles = ((1 << size) - 1) ^ wall
    on_r = right | left >> 1
    on_d = down | up >> w
    off_r = known ^ right | (known ^ left) >> 1
    off_d = known ^ down | (known ^ up) >> w
    while True:
        # Left and right follow from up and down and from each other, ...
        up = on_d << w
        no_up = off_d << w
        left = on_r << 1
        no_left = off_r << 1
        both, one = up & on_d, up | on_d
        no_both, no_one = no_up & off_d, no_up | off_d
        new_on = on_r | (no_both | no_left & no_one) & tiles | ((no_both | off_r & no_one) & tiles) >> 1
        new_off = off_r | both | left & one | (both | on_r & one) >> 1
        same = new_on == on_r and new_off == off_r
        on_r, off_r = new_on, new_off
        # ... and then up and down from left and right.
        left = on_r << 1
        no_left = off_r << 1
        both, one = left & on_r, left | on_r
        no_both, no_one = no_left & off_r, no_left | off_r
        new_on = on_d | (no_both | no_up & no_one) & tiles | ((no_both | off_d & no_one) & tiles) >> w
        new_off = off_d | both | up & one | (both | on_d & one) >> w
        if same and new_on == on_d and new_off == off_d:
            return size, w, on_r, off_r, on_d, off_d
        on_d, off_d = new_on, new_off


def _time(size: int, w: int, right: int, down: int) -> int:
    """Total printing time of all the finished tiles."""
    left = right << 1
    up = down << w
    across, upright, f, seven, l, j = left & right, up & down, down & right, down & left, up & right, up & left
    # The time per tile split into binary digits: 3, 2, 5, 7, 11 and 13
    ones = across | f | seven | l | j
    twos = across | upright | seven | l
    fours = f | seven | j
    eights = l | j
    rows = size // w

    def add_up(mask: int) -> int:
        return (
            (ones & mask).bit_count()
            + 2 * (twos & mask).bit_count()
            + 4 * (fours & mask).bit_count()
            + 8 * (eights & mask).bit_count()
        )

    # Each tile counts row + 1000 * column times, with rows from 1 (0 is the wall) and columns from 0.
    # Go through the binary digits of those as well, each time with the tiles that have a 1 there.
    total = 0
    digit = 1
    while digit < rows:
        mask = ((1 << w * digit) - 1) << w * digit
        total += digit * add_up(_repeat(mask, 2 * w * digit, size))
        digit *= 2
    digit = 1
    while digit < w:
        mask = _repeat(((1 << digit) - 1) << digit, 2 * digit, w) & ((1 << w) - 1)
        total += 1000 * digit * add_up(_repeat(mask, w, size))
        digit *= 2
    return total


def _repeat(bits: int, period: int, size: int) -> int:
    while period < size:
        bits |= bits << period
        period *= 2
    return bits


def part1(inp: str) -> str | int | None:
    size, w, right, _, down, _ = _deduce(inp)
    return _time(size, w, right, down)


def _bytes(size: int, bits: int) -> int:
    """An int with a byte per tile instead of a bit."""
    return int.from_bytes(format(bits, f"0{size}b").encode()) & int.from_bytes(b"\x01" * size)


# What _deduce() does, for a single tile. The state of a tile is a byte with the directions it is
# connected in, plus 16 * the ones it isn't.
def _settle(state: int) -> int:
    on, off = state & 15, state >> 4
    if on.bit_count() == 2:
        off |= 15 ^ on
    if off.bit_count() == 2:
        on |= 15 ^ off
    return on | off << 4


_WALL = 0xF0
_SETTLED = [_settle(s) for s in range(256)]
_IMPOSSIBLE = [bool(s & s >> 4) or (s & 15).bit_count() > 2 or (s >> 4).bit_count() > 2 for s in range(256)]
_UNFINISHED = bytes(s != _WALL and (s & 15).bit_count() < 2 for s in range(256))
_HAS_RIGHT = bytes(48 + bool(s & RIGHT) for s in range(256))
_HAS_DOWN = bytes(48 + bool(s & DOWN) for s in range(256))
_LOOSE_END = bytes(s != _WALL and (s & 15).bit_count() == 1 for s in range(256))


class _Board:
    """Tiles, plus the loose ends of the traces: which one is at the other end of which."""

    def __init__(self, tiles: bytearray, w: int, other_end: dict[int, int], connections: int, needed: int):
        self.tiles = tiles
        self.w = w
        self.other_end = other_end
        self.connections = connections
        self.needed = needed  # connections in the finished loop, which is the number of open tiles

    def update(self, todo: list[int]) -> bool:
        """Follow up on changes to the tiles in todo. False if that leads to a contradiction."""
        tiles, w, other_end, connections, needed = (
            self.tiles, self.w, self.other_end, self.connections, self.needed
        )  # fmt: skip
        steps = {UP: -w, DOWN: w, LEFT: -1, RIGHT: 1}
        direction = {-w: UP, w: DOWN, -1: LEFT, 1: RIGHT}.get
        moves = [[(steps[d], OPPOSITE[d]) for d in steps if d & s] for s in range(16)]
        settled, impossible = _SETTLED, _IMPOSSIBLE
        end_of = other_end.get
        pop, push = todo.pop, todo.append
        while todo:
            i = pop()
            state = tiles[i]
            if impossible[state]:
                return False
            new = settled[state]
            if new == state:
                continue
            tiles[i] = new
            new ^= state
            for step, back in moves[new >> 4]:
                tiles[i + step] |= back << 4
                push(i + step)
            for step, back in moves[new & 15]:
                j = i + step
                tiles[j] |= back
                push(j)
                # This joins two traces (or single tiles) into a longer one.
                a, b = end_of(i, i), end_of(j, j)
                connections += 1
                if a == j:
                    if connections != needed:
                        return False  # a loop, but not with everything in it
                    continue
                other_end[a] = b
                other_end[b] = a
                d = direction(b - a)
                if d and connections != needed - 1 and not (tiles[a] | tiles[a] >> 4) & d:
                    tiles[a] |= d << 4  # connecting these two would close the loop too early
                    tiles[b] |= OPPOSITE[d] << 4
                    push(a)
                    push(b)
        self.connections = connections
        return True

    def solve(self) -> "_Board | None":
        """Guess a connection where there's still a choice, and see where that leads."""
        i = self.tiles.translate(_UNFINISHED).find(1)
        if i < 0:
            return self if self.connections == self.needed else None
        state = self.tiles[i]
        d = next(d for d in OPPOSITE if not (state | state >> 4) & d)
        j = i + {UP: -self.w, DOWN: self.w, LEFT: -1, RIGHT: 1}[d]
        without = _Board(self.tiles.copy(), self.w, self.other_end.copy(), self.connections, self.needed)
        a, b = self.other_end.get(i, i), self.other_end.get(j, j)
        self.connections += 1
        if a != j or self.connections == self.needed:
            self.tiles[i] |= d
            self.tiles[j] |= OPPOSITE[d]
            self.other_end[a], self.other_end[b] = b, a
            if self.update([i, j]) and (res := self.solve()):
                return res
        without.tiles[i] |= d << 4
        without.tiles[j] |= OPPOSITE[d] << 4
        return without.solve() if without.update([i, j]) else None


def part2(inp: str) -> str | int | None:
    size, w, on_r, off_r, on_d, off_d = _deduce(inp)
    connections = on_r.bit_count() + on_d.bit_count()

    # Switch from bits to bytes: from here on it's a few tiles at a time.
    right = _bytes(size, on_r) | _bytes(size, off_r) << 4
    down = _bytes(size, on_d) | _bytes(size, off_d) << 4
    mask = (1 << 8 * size) - 1
    x = (right << 3 | down << 1 | right << 10 | down << 8 * w) & mask
    tiles = bytearray(x.to_bytes(size, "little"))
    tiles[0:w] = tiles[-w:] = bytes([_WALL]) * w  # nothing to connect to outside

    needed = size - tiles.count(_WALL)

    # Follow the traces to find out which loose ends belong together. The offset to the next tile on
    # the trace depends on the offset that led to this one: after[offset][tile] is 0 at the end.
    steps = {UP: -w, DOWN: w, LEFT: -1, RIGHT: 1}
    direction = {step: d for d, step in steps.items()}.get
    after: list = [None] * (2 * w + 1)  # negative offsets count from the back
    for d, step in steps.items():
        after[step] = [steps.get(s & 15 ^ OPPOSITE[d], 0) for s in range(256)]
    first = [steps.get(s & 15, 0) for s in range(256)]
    find = tiles.translate(_LOOSE_END).find
    states = list(tiles)  # slightly faster to look things up in, and only the "off" part changes here
    other_end: dict[int, int] = {}
    todo = []
    i = find(1)
    while i >= 0:
        if i not in other_end:
            j = i
            step = first[states[i]]
            while step:
                j += step
                step = after[step][states[j]]
            other_end[i] = j
            other_end[j] = i
            d = direction(j - i)
            if d and connections != needed - 1 and not tiles[i] >> 4 & d:  # don't connect a trace to itself
                tiles[i] |= d << 4
                tiles[j] |= OPPOSITE[d] << 4
                todo += (i, j)
        i = find(1, i + 1)

    board = _Board(tiles, w, other_end, connections, needed)
    solved = board.solve() if board.update(todo) else None
    if not solved:
        raise ValueError("no single loop fits this mainboard")
    backwards = solved.tiles[::-1]
    return _time(size, w, int(backwards.translate(_HAS_RIGHT), 2), int(backwards.translate(_HAS_DOWN), 2))
