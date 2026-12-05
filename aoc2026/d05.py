# Algorithm (code written by GitHub Copilot): Parse each bracketed button,
# then breadth-expand through reachable states. Part 1 stops after three
# presses; part 2 continues until no new state appears, while rejecting
# values that exceed four digits.

import re


ipt_test = "[9] [*9] [/2] [1->9] [oct] [bksp]"


def parse_buttons(text):
    return re.findall(r"\[([^\]]+)\]", text)


def apply_button(value, button):
    if button == "oct":
        return int(format(value, "o"), 10)
    if button == "bksp":
        digits = str(value)
        return int(digits[:-1]) if len(digits) > 1 else 0
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        source, target = button.split("->", 1)
        return int(str(value).replace(source, target))
    if button.isdigit():
        return int(button) if value == 0 else int(str(value) + button)
    raise AssertionError(f"Unknown button: {button}")


def solve_part1(text):
    buttons = parse_buttons(text)

    reached = {0}
    frontier = {0}
    for _ in range(3):
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                next_frontier.add(apply_button(value, button))
        reached.update(next_frontier)
        frontier = next_frontier
    return sum(reached)


def solve_part2(text):
    buttons = parse_buttons(text)
    reached = {0}
    frontier = {0}
    while frontier:
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                result = apply_button(value, button)
                if result <= 9999:
                    next_frontier.add(result)
        next_frontier -= reached
        reached.update(next_frontier)
        frontier = next_frontier
    return sum(reached)

assert solve_part1(ipt_test) == 4268
assert solve_part2(ipt_test) == 35332647


ipt_puzzle = open("input.txt").read().strip()
answer1 = solve_part1(ipt_puzzle)
answer2 = solve_part2(ipt_puzzle)
print(f"# Part 1 solution: {answer1}")
print(f"# Part 2 solution: {answer2}")

# Part 1 solution: 21013
# Part 2 solution: 39895704
