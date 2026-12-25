"""🎄 Solution for Day 5 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 05-astra.py
"""

inp = """[9] [*9] [/2] [1->9] [oct] [bksp]"""
part1_asserts = [
    (inp, 4268),
]
part2_asserts = [
    (inp, 35332647),
]


def solve(inp, limit):
    digits = []
    divides = []
    multiplies = []
    replacements = []
    buttons = inp.split()
    for b in buttons:
        if "->" in b:
            replacements.append((b[1], b[4]))
        elif b[1] == "/":
            divides.append(int(b[2]))
        elif b[1] == "*":
            multiplies.append(int(b[2]))
        elif b[1].isdigit():
            digits.append(b[1])
    back = "[bksp]" in buttons
    base8 = "[oct]" in buttons
    seen = {"0"}
    frontier = ["0"]
    while frontier and limit:
        nxt = set()
        add = nxt.add
        for s in frontier:
            v = int(s)
            if len(s) < 4:
                for digit in digits:
                    add(digit if s == "0" else s + digit)
            if back:
                add(s[:-1] or "0")
            for x, y in replacements:
                if x in s:
                    add(s.replace(x, y))
            for k in divides:
                add(str(v // k))
            for k in multiplies:
                if v * k < 10000:
                    add(str(v * k))
            if base8 and v < 4096:
                add(oct(v)[2:])
        nxt -= seen
        seen.update(nxt)
        frontier = nxt
        limit -= 1
    return sum(map(int, seen))


def part1(inp):
    return solve(inp, 3)


# The four-digit display has a fixed domain. Keep numeric states for
# arithmetic, converting only for the two display-based operations.
DECIMAL = tuple(map(str, range(10000)))
OCTAL = tuple(int(oct(i)[2:]) for i in range(4096))


def part2(inp):
    buttons = inp.split()
    if any("->0" in b for b in buttons):
        # Replacement may introduce leading zeroes, which matter to bksp.
        return solve(inp, -1)
    digits = [int(b[1]) for b in buttons if len(b) == 3]
    divide = [int(b[2]) for b in buttons if b[1] == "/"]
    multiply = [int(b[2]) for b in buttons if b[1] == "*"]
    replace = [(b[1], b[4]) for b in buttons if "->" in b]
    back = "[bksp]" in buttons
    base8 = "[oct]" in buttons
    seen = bytearray(10000)
    seen[0] = 1
    queue = [0]
    for v in queue:
        if v < 1000:
            for digit in digits:
                x = v * 10 + digit
                if not seen[x]:
                    seen[x] = 1
                    queue.append(x)
        if back:
            x = v // 10
            if not seen[x]:
                seen[x] = 1
                queue.append(x)
        for k in divide:
            x = v // k
            if not seen[x]:
                seen[x] = 1
                queue.append(x)
        for k in multiply:
            x = v * k
            if x < 10000 and not seen[x]:
                seen[x] = 1
                queue.append(x)
        if base8 and v < 4096:
            x = OCTAL[v]
            if not seen[x]:
                seen[x] = 1
                queue.append(x)
        s = DECIMAL[v]
        for a, b in replace:
            if a in s:
                x = int(s.replace(a, b))
                if not seen[x]:
                    seen[x] = 1
                    queue.append(x)
    return sum(queue)
