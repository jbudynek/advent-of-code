# Algorithm (code written by GitHub Copilot): Convert each location
# instruction into exact linear equations and use sparse Gaussian
# elimination to solve the requested coordinates, including cyclic rules.

import re
from fractions import Fraction


ipt_test = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
X is between F and C
UNRELATED is between A and B"""

ipt_reverse_test = """X is +9,+9 from ORIGIN
KNOWN is +9,+9 from X
KNOWN is at 12,13"""

ipt_midpoint_test = """CENTER is between LEFT and RIGHT
LEFT is at 1,1
CENTER is at 2,3"""


def find_location(text, target):
    equations = []
    names = {target}

    def add_equation(coefficients, x, y):
        coefficients = {
            name: Fraction(value)
            for name, value in coefficients.items()
            if value
        }
        names.update(coefficients)
        equations.append(
            (coefficients, (Fraction(x), Fraction(y)))
        )

    for line in text.splitlines():
        match = re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line)
        if match:
            name, x, y = match.groups()
            add_equation({name: 1}, int(x), int(y))
            continue

        match = re.fullmatch(
            r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)", line
        )
        if match:
            name, dx, dy, source = match.groups()
            add_equation({name: 1, source: -1}, int(dx), int(dy))
            continue

        match = re.fullmatch(
            r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line
        )
        if match:
            name, first, second = match.groups()
            add_equation({name: 2, first: -1, second: -1}, 0, 0)
            continue

        raise ValueError(f"Unrecognized instruction: {line}")

    variable_order = [target] + sorted(names - {target})
    rows = [
        (dict(coefficients), [x, y])
        for coefficients, (x, y) in equations
    ]
    pivot_rows = {}
    pivot_row = 0

    for name in variable_order:
        selected = next(
            (
                index
                for index in range(pivot_row, len(rows))
                if rows[index][0].get(name, 0)
            ),
            None,
        )
        if selected is None:
            continue
        rows[pivot_row], rows[selected] = rows[selected], rows[pivot_row]
        coefficients, values = rows[pivot_row]
        pivot = coefficients[name]
        coefficients = {
            key: value / pivot for key, value in coefficients.items()
        }
        values = [value / pivot for value in values]
        rows[pivot_row] = (coefficients, values)

        for index, (other_coefficients, other_values) in enumerate(rows):
            if index == pivot_row:
                continue
            factor = other_coefficients.get(name, 0)
            if not factor:
                continue
            updated = {
                key: value - factor * coefficients.get(key, 0)
                for key, value in other_coefficients.items()
            }
            for key, value in coefficients.items():
                if key not in other_coefficients:
                    updated[key] = -factor * value
            updated = {key: value for key, value in updated.items() if value}
            rows[index] = (
                updated,
                [
                    value - factor * pivot_value
                    for value, pivot_value in zip(other_values, values)
                ],
            )

        pivot_rows[name] = pivot_row
        pivot_row += 1

    for coefficients, values in rows:
        if not coefficients and any(values):
            raise ValueError("The location instructions are inconsistent")

    if target not in pivot_rows:
        raise ValueError(f"Could not determine location of {target}")
    coefficients, (x, y) = rows[pivot_rows[target]]
    if any(name != target for name in coefficients):
        raise ValueError(f"Could not uniquely determine location of {target}")
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"{target} does not have integer coordinates")
    return x.numerator, y.numerator


assert find_location(ipt_test, "SHOVEL") == (10185, 13797)
assert find_location(ipt_test, "X") == (10185, 13797)
assert find_location(ipt_reverse_test, "X") == (3, 4)
assert find_location(ipt_midpoint_test, "RIGHT") == (3, 5)


ipt_puzzle = open("input.txt").read().strip()
answer1 = find_location(ipt_puzzle, "SHOVEL")
answer2 = find_location(ipt_puzzle, "X")
print(f"# Part 1 solution: {answer1}")
print(f"# Part 2 solution: {answer2}")

# Part 1 solution: (15512, 14274)
# Part 2 solution: (12187, 14041)
