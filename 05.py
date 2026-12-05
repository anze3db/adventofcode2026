"""🎄 Solution for Day 5 of Advent of Code 2026 🎄

Usage:

uv run adventofcode run 05.py
"""

import math
from collections import deque

inp = """[9] [*9] [/2] [1->9] [oct] [bksp]"""
part1_asserts = [
    (inp, 4268),
]
part2_asserts = [
    (inp, 35332647),
]


class Button:
    def __init__(self, button):
        self.button = button
        if button == "[bksp]":
            self.op = lambda val: val[:-1] if len(val) > 1 else "0"
        elif button == "[oct]":
            self.op = lambda val: str(oct(int(val)))[2:]
        elif "->" in button:
            self.op = lambda val: val.replace(button[1], button[4])
        elif "/" in button:
            self.op = lambda val: str(int(val) // int(button[2]))
        elif "*" in button:
            self.op = lambda val: str(int(val) * int(button[2]))
        else:
            self.op = lambda val: button[1] if val == "0" else val + button[1]

    def __str__(self):
        return self.button


def reachable(buttons, limit):
    seen = set()
    queue = deque([("0", 0)])  # (value, presses so far)
    while queue:
        value, presses = queue.popleft()
        if presses == limit:
            continue
        for b in buttons:
            new = b.op(value)
            if len(new) > 4 or new in seen:
                continue
            seen.add(new)
            queue.append((new, presses + 1))
    return seen


def part1(inp: str) -> str | int | None:
    buttons = list(map(Button, inp.split(" ")))
    return sum(map(int, reachable(buttons, 3)))


def part2(inp: str) -> str | int | None:
    buttons = list(map(Button, inp.split(" ")))
    return sum(map(int, reachable(buttons, math.inf)))
