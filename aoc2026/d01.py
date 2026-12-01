# Algorithm (code written by GitHub Copilot): Count every ID, rank IDs by
# frequency, and multiply together either the three most or least common values.
from collections import Counter


ipt_test = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""


def solve_part1(lines):
    counts = Counter(int(line) for line in lines)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:3]
    return ranked[0][0] * ranked[1][0] * ranked[2][0]


def solve_part2(lines):
    counts = Counter(int(line) for line in lines)
    ranked = sorted(counts.items(), key=lambda item: (item[1], item[0]))[:3]
    return ranked[0][0] * ranked[1][0] * ranked[2][0]


assert solve_part1(ipt_test.splitlines()) == 186276
assert solve_part2(ipt_test.splitlines()) == 193050

ipt_puzzle = open("input.txt").read().strip()
answer1 = solve_part1(ipt_puzzle.splitlines())
answer2 = solve_part2(ipt_puzzle.splitlines())
print(f"# Part 1 solution: {answer1}")
print(f"# Part 2 solution: {answer2}")

# Part 1 solution: 57062816
# Part 2 solution: 163021374
