import sys
from collections.abc import Callable
from itertools import product

MAX_VALUE = 9999

def _make_op(symbol: str) -> Callable[[int], int]:
    sym = symbol[1:-1]
    # [A]
    if len(sym) == 1 and sym.isdigit():
        return lambda v: int(str(v) + sym)
    # [bksp]
    if sym == "bksp":
        return lambda v: int(str(v)[:-1]) if len(str(v)) > 1 else 0
    # [oct]
    if sym == "oct":
        return lambda v: int(oct(v)[2:])
    # [/A]
    if sym.startswith("/"):
        return lambda v: v // int(sym[1:])
    # [*A]
    if sym.startswith("*"):
        return lambda v: v * int(sym[1:])
    # [A->B]
    if "->" in sym:
        a, b = sym.split("->")
        return lambda v: int(str(v).replace(a, b))
    raise ValueError(f"Unknown button: {symbol}")


def _make_inverse_op(symbol: str) -> Callable[[int], list[int]]:
    sym = symbol[1:-1]
    # [A]
    if len(sym) == 1 and sym.isdigit():
        return lambda v: [int(str(v)[:-1] or "0")] if str(v).endswith(sym) else []
    # [bksp]
    if sym == "bksp":
        return lambda v: [v * 10 + digit for digit in range(10)] if 0 <= v < 1000 else []
    # [oct]
    if sym == "oct":
        def inverse_octal(v: int) -> list[int]:
            digits = str(v)
            if not all(digit in "01234567" for digit in digits):
                return []
            previous = int(digits, 8)
            return [previous] if previous <= MAX_VALUE else []
        return inverse_octal
    # [/A]
    if sym.startswith("/"):
        divisor = int(sym[1:])
        return lambda v: list(range(v * divisor, min((v + 1) * divisor, MAX_VALUE + 1)))
    # [*A]
    if sym.startswith("*"):
        factor = int(sym[1:])
        return lambda v: [v // factor] if v % factor == 0 else []
    # [A->B]
    if "->" in sym:
        a, b = sym.split("->")
        def inverse_replacement(v: int) -> list[int]:
            digits = str(v)
            if a in digits:
                return []
            options = [(a, b) if digit == b else (digit,) for digit in digits]
            return sorted(int("".join(prev)) for prev in product(*options) if len(prev) == 1 or prev[0] != "0")
        return inverse_replacement
    raise ValueError(f"Unknown button: {sym}")


def main():

    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(input_file, "r") as file:
        lines = map(lambda x: x.strip(), file.readlines())

    buttons = next(lines).split(" ")

    sol_1 = solve_1(buttons)
    sol_2 = solve_2(buttons)

    print(f"Answer part 1: {sol_1}")
    print(f"Answer part 2: {sol_2}")


def solve_1(data: list[str]) -> int:

    ops = [_make_op(button) for button in data]

    combos = list(product(ops, repeat=3)) + list(product(ops, repeat=2)) + list(product(ops, repeat=1))

    results = set()

    for perm in combos:
        value = 0
        for op in perm:
            value = op(value)
        results.add(value)

    return sum(results)


def solve_2(data: list[str]) -> int:

    inverse_ops = [_make_inverse_op(button) for button in data]

    successors = [set() for _ in range(MAX_VALUE + 1)]

    for result in range(MAX_VALUE + 1):
        for inverse_op in inverse_ops:
            for previous in inverse_op(result):
                successors[previous].add(result)

    possible_values = {0}
    stack = [0]
    while stack:
        value = stack.pop()
        for result in successors[value]:
            if result not in possible_values:
                possible_values.add(result)
                stack.append(result)

    return sum(possible_values)


if __name__ == "__main__":
    main()