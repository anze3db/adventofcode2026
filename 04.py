"""🎄 Solution for Day 4 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 04.py
"""

inp = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""
part1_asserts = [
    (inp, 16),  # 16 (3 + 2 + 5 + 4 + 1 + 1)
]
inp2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""
part2_asserts = [
    (inp2, 16),  # remove new lines, solution is rrovbrgogryybvro
]


def part1(inp: str) -> str | int | None:
    res = 0
    for barcode in inp.splitlines():
        for i in range(1, len(barcode) + 1):
            pattern = barcode[:i]

            for b_indx, color in enumerate(barcode):
                pattern_indx = b_indx % len(pattern)
                if color == "?":
                    continue
                if pattern[pattern_indx] == "?":
                    pattern = (
                        pattern[:pattern_indx] + color + pattern[pattern_indx + 1 :]
                    )
                if pattern[pattern_indx] != color:
                    break
            else:
                res += i
                break

    return res


def part2(inp: str) -> str | int | None:
    barcode = inp.replace("\n", "")
    res = 0
    for i in range(1, len(barcode) + 1):
        pattern = barcode[:i]

        for b_indx, color in enumerate(barcode):
            pattern_indx = b_indx % len(pattern)
            if color == "?":
                continue
            if pattern[pattern_indx] == "?":
                pattern = pattern[:pattern_indx] + color + pattern[pattern_indx + 1 :]
            if pattern[pattern_indx] != color:
                break
        else:
            return i

    return res
