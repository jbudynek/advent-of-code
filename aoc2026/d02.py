# Algorithm (code written by GitHub Copilot): Model the robot's position
# on a repeating six-color cycle. For part 1, follow the input instructions;
# for part 2, greedily choose each remaining instruction that gives the
# longest forward distance on the cycle.

COLORS = "roygbv"


ipt_test = """obbvb
roygbv
vbgyor
vvvvvv"""


def solve_part1(program):
    position = 0
    total = 0
    for waypoint in program:
        for distance in range(1, len(COLORS) + 1):
            if COLORS[(position + distance) % len(COLORS)] == waypoint:
                position += distance
                total += distance
                break
    return total


def solve_part2(program):
    remaining = {color: program.count(color) for color in COLORS}
    position = 0
    total = 0

    for _ in range(len(program)):
        waypoint = max(
            (color for color in COLORS if remaining[color] > 0),
            key=lambda color: (color_index_distance(position, color)),
        )
        distance = color_index_distance(position, waypoint)
        position += distance
        total += distance
        remaining[waypoint] -= 1

    return total


def color_index_distance(position, waypoint):
    return (COLORS.index(waypoint) - position % len(COLORS)) % len(COLORS) or len(COLORS)


assert solve_part1("obbvb") == 16
assert solve_part1("roygbv") == 11
assert solve_part1("vbgyor") == 30
assert solve_part1("vvvvvv") == 35

assert solve_part2("rybryb") == 32
assert solve_part2("vrvbvg") == 33
assert solve_part2("groovyyoyo") == 55
assert solve_part2("roygbvroygbvroygbv") == 103


ipt_puzzle = open("input.txt").read().strip()
answer1 = solve_part1(ipt_puzzle)
answer2 = solve_part2(ipt_puzzle)
print(f"# Part 1 solution: {answer1}")
print(f"# Part 2 solution: {answer2}")

# Part 1 solution: 3798
# Part 2 solution: 6313
