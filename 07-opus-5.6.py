"""🎄 Solution for Day 7 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 07-opus-5.6.py
"""

from fractions import Fraction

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

def part1(inp: str) -> str | int | None:
    lines = iter(inp.replace(" is ", "\n").splitlines())
    rules = dict(zip(lines, lines))  # when a location has several rules, the last one counts
    known: dict[str, tuple[int, int]] = {}

    def find(name: str) -> tuple[int, int]:
        rule = rules[name]
        if rule[0] == "b":
            a, _, b = rule[8:].partition(" and ")
            ax, ay = known.get(a) or find(a)
            bx, by = known.get(b) or find(b)
            res = (ax + bx) // 2, (ay + by) // 2
        elif rule[0] == "a":
            x, _, y = rule[3:].partition(",")
            res = int(x), int(y)
        else:
            offset, _, a = rule.partition(" from ")
            x, _, y = offset.partition(",")
            ax, ay = known.get(a) or find(a)
            res = ax + int(x), ay + int(y)
        known[name] = res
        return res

    x, y = find("SHOVEL")
    return f"{x},{y}"


def _eliminate(rules: list[tuple[str, str, str, str]]) -> str:
    """Gauss-Jordan elimination, for any set of rules that pins down X somehow (as in 07.py)."""
    solved: dict[str, tuple[dict[str, Fraction], Fraction, Fraction]] = {}
    for name, kind, a, b in rules:
        terms = [(name, 1)]
        x = y = Fraction(0)
        if kind == "between":
            terms = [(name, 2), (a, -1), (b, -1)]
        elif kind == "at":
            x, y = map(Fraction, b.split(","))
        else:
            terms.append((b, -1))
            x, y = map(Fraction, kind.split(","))
        row: dict[str, Fraction] = {}
        for k, f in terms:  # fill in what's known so far
            if k in solved:
                others, ox, oy = solved[k]
                x -= f * ox
                y -= f * oy
                for other, v in others.items():
                    row[other] = row.get(other, 0) + f * v
            else:
                row[k] = row.get(k, 0) + Fraction(f)
        row = {k: v for k, v in row.items() if v}
        if not row:
            continue
        pivot = next((k for k in row if k != "X"), "X")
        f = row.pop(pivot)
        row = {k: -v / f for k, v in row.items()}
        x, y = x / f, y / f
        for k, (others, ox, oy) in solved.items():
            if pivot in others:
                f = others.pop(pivot)
                for other, v in row.items():
                    others[other] = others.get(other, 0) + f * v
                solved[k] = ({o: v for o, v in others.items() if v}, ox + f * x, oy + f * y)
        solved[pivot] = (row, x, y)  # pivot = (x, y) + sum(factor * name for the names in row)
    row, x, y = solved["X"]
    if row:
        raise ValueError("X could be anywhere")
    return f"{x},{y}"


def _cancel(rules: list[tuple[str, str, str, str]]) -> str | None:
    """X, if every location that matters is in exactly two equations, otherwise None."""
    # For each location: the number of equations it is in * ONE + the sum of their indexes. With two
    # equations, that makes the other one easy to find.
    one = 1 << 20
    uses: dict[str, int] = {}
    get = uses.get
    fixed = {}
    for i, (name, kind, a, b) in enumerate(rules, one):
        if kind == "at":
            fixed[name] = b
        else:
            uses[name] = get(name, 0) + i
            uses[b] = get(b, 0) + i
            if kind == "between":
                uses[a] = get(a, 0) + i

    # Drop the equations that only define a location nobody else uses.
    todo = [x for x, n in uses.items() if n < 2 * one and x not in fixed and x != "X"]
    for x in todo:
        i = uses[x]
        if i:
            name, kind, a, b = rules[i - one]
            for y in (name, a, b) if kind == "between" else (name, b):
                uses[y] = n = uses[y] - i
                if one <= n < 2 * one and y not in fixed and y != "X":
                    todo.append(y)

    start = get("X", 0)
    if not one <= start < 2 * one:
        return None
    weights = {start: 1.0}
    todo = [start]
    total = 0j
    x_factor = 0.0
    for i in todo:
        w = weights[i]
        name, kind, a, b = rules[i - one]
        if kind == "between":
            terms = ((name, 2 * w), (a, -w), (b, -w))
        else:
            x, _, y = kind.partition(",")
            total += w * complex(int(x), int(y))
            terms = ((name, w), (b, -w))
        for x, f in terms:
            if x in fixed:
                px, _, py = fixed[x].partition(",")
                total -= f * complex(int(px), int(py))
            elif x == "X":
                x_factor += f
            else:
                j = uses[x] - i  # the other equation with x, where x has to cancel out
                if j == i or not one <= j < 2 * one:
                    return None
                other = rules[j - one]
                if other[0] != x:
                    w = f
                elif other[1] == "between":
                    w = f / -2
                else:
                    w = -f
                if j not in weights:
                    weights[j] = w
                    todo.append(j)
                elif weights[j] != w:
                    return None
    sizes = set(map(abs, weights.values()))
    if not x_factor or max(sizes) > min(sizes) * 2**20:
        return None  # nothing left, or too much for floats to be exact
    x, y = total.real / x_factor, total.imag / x_factor
    return f"{int(x)},{int(y)}" if x.is_integer() and y.is_integer() else None


def part2(inp: str) -> str | int | None:
    # Every line is an equation, and some combination of them leaves only X:
    #     N is x,y from A        N - A = (x, y)
    #     N is between A and B   2N - A - B = 0
    # Finding that combination normally takes elimination. But in this puzzle, once the lines that
    # only define a location nobody else uses are dropped (over and over), every location is left in
    # exactly two equations. The location has to cancel out between them, so the factor of one gives
    # the factor of the other. Starting from the equation with X, that takes one walk through them.
    # The factors are powers of two, so floats are exact, and complex numbers do x and y in one go.
    words = inp.replace(" and ", " ").replace(" at ", " at at ").split()
    # Now always five words: "N is at at x,y", "N is x,y from A" or "N is between A B".
    rules = list(zip(words[::5], words[2::5], words[3::5], words[4::5]))
    return _cancel(rules) or _eliminate(rules)
