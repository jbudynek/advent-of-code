# Algorithm (code written by MAI Code 2 Flash)
# Part 1: find the nanobot with maximum radius and count nanobots within Manhattan distance.

import re
import heapq
import sys
from timeit import default_timer as timer  # noqa: F401

ipt_test = """pos=<0,0,0>, r=4
pos=<1,0,0>, r=1
pos=<4,0,0>, r=3
pos=<0,2,0>, r=1
pos=<0,5,0>, r=3
pos=<0,0,3>, r=1
pos=<1,1,1>, r=1
pos=<1,1,2>, r=1
pos=<1,3,1>, r=1"""
ipt_puzzle = open("input.txt").read().strip()


def parse(text):
    nanobots = []
    for line in text.splitlines():
        x, y, z, radius = map(int, re.findall(r"-?\d+", line))
        nanobots.append(((x, y, z), radius))
    return nanobots


def manhattan(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))


def part1(text):
    nanobots = parse(text)
    strongest_position, strongest_radius = max(nanobots, key=lambda item: item[1])
    return sum(
        manhattan(strongest_position, position) <= strongest_radius
        for position, _ in nanobots
    )


assert part1(ipt_test) == 7

answer1 = part1(ipt_puzzle)
print(answer1)

# Part 2: branch-and-bound over coordinate cubes, pruning by maximum possible coverage.


def box_bounds(low, size):
    return tuple(value + size - 1 for value in low)


def distance_to_box(position, low, size):
    high = box_bounds(low, size)
    distance = 0
    for coordinate, axis_low, axis_high in zip(position, low, high):
        if coordinate < axis_low:
            distance += axis_low - coordinate
        elif coordinate > axis_high:
            distance += coordinate - axis_high
    return distance


def distance_box_to_origin(low, size):
    high = box_bounds(low, size)
    distance = 0
    for axis_low, axis_high in zip(low, high):
        if axis_high < 0:
            distance -= axis_high
        elif axis_low > 0:
            distance += axis_low
    return distance


def part2(text):
    nanobots = parse(text)

    required_bound = max(
        max(abs(coordinate) for coordinate in position) + radius
        for position, radius in nanobots
    )
    bound = 1
    while bound < required_bound:
        bound *= 2

    low = (-bound, -bound, -bound)
    size = 2 * bound
    queue = []

    initial_coverage = sum(
        distance_to_box(position, low, size) <= radius
        for position, radius in nanobots
    )
    heapq.heappush(
        queue,
        (-initial_coverage, distance_box_to_origin(low, size), -size, low, size),
    )

    best_coverage = -1
    best_distance = 1 << 60

    while queue:
        negative_upper_bound, lower_distance, negative_size, box_low, box_size = heapq.heappop(queue)
        upper_bound = -negative_upper_bound

        if upper_bound < best_coverage:
            continue
        if upper_bound == best_coverage and lower_distance >= best_distance:
            continue

        if box_size == 1:
            coordinate = box_low
            coverage = sum(
                manhattan(coordinate, position) <= radius
                for position, radius in nanobots
            )
            origin_distance = manhattan((0, 0, 0), coordinate)
            if coverage > best_coverage:
                best_coverage = coverage
                best_distance = origin_distance
            elif coverage == best_coverage:
                best_distance = min(best_distance, origin_distance)
            continue

        half = box_size // 2
        for dx in (0, half):
            for dy in (0, half):
                for dz in (0, half):
                    child_low = (
                        box_low[0] + dx,
                        box_low[1] + dy,
                        box_low[2] + dz,
                    )
                    child_upper_bound = sum(
                        distance_to_box(position, child_low, half) <= radius
                        for position, radius in nanobots
                    )
                    if child_upper_bound < best_coverage:
                        continue

                    child_lower_distance = distance_box_to_origin(child_low, half)
                    if child_upper_bound == best_coverage and child_lower_distance >= best_distance:
                        continue

                    heapq.heappush(
                        queue,
                        (
                            -child_upper_bound,
                            child_lower_distance,
                            -half,
                            child_low,
                            half,
                        ),
                    )

    return best_distance


ipt_test2 = """pos=<10,12,12>, r=2
pos=<12,14,12>, r=2
pos=<16,12,12>, r=4
pos=<14,14,14>, r=6
pos=<50,50,50>, r=200
pos=<10,10,10>, r=5"""

def print_time(t_start, t_end):
    s = t_end - t_start
    print(int(s * 1000), "ms = ", int(s), "s = ", int(s / 60), "min")

t_start = timer()
assert part2(ipt_test2) == 36
t_end = timer()
print_time(t_start, t_end)

t_start = timer()
answer2 = part2(ipt_puzzle)
t_end = timer()
print(answer2)
print_time(t_start, t_end)

# Part 1 solution: 737
# Part 2 solution: 123356173
# Part 2 duration: 2353 ms
