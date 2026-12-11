# Algorithm (code written by GitHub Copilot): For part 1, use breadth-first
# search to find each robot's shortest path to every shelter, then use a
# bitmask dynamic program to find the cheapest one-to-one assignment. For
# part 2, use A* search with an admissible distance lower bound on group
# positions, applying each broadcast direction to all robots at once.

from collections import deque
from functools import lru_cache
from heapq import heappop, heappush


ipt_test = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""


def shortest_distances(grid, start):
    height, width = len(grid), len(grid[0])
    distances = {start: 0}
    pending = deque([start])
    while pending:
        row, column = pending.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            neighbor = row + dr, column + dc
            nr, nc = neighbor
            if (
                0 <= nr < height
                and 0 <= nc < width
                and grid[nr][nc] in ".@S"
                and neighbor not in distances
            ):
                distances[neighbor] = distances[(row, column)] + 1
                pending.append(neighbor)
    return distances


def minimum_region_steps(region):
    grid = region.splitlines()
    if not grid or not grid[0] or any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("Each region must be a non-empty rectangle")
    if any(tile not in ".#@S" for row in grid for tile in row):
        raise ValueError("A region contains an unrecognized tile")

    robots = [
        (row, column)
        for row, line in enumerate(grid)
        for column, tile in enumerate(line)
        if tile == "@"
    ]
    shelters = [
        (row, column)
        for row, line in enumerate(grid)
        for column, tile in enumerate(line)
        if tile == "S"
    ]
    if len(robots) != len(shelters):
        raise ValueError("Each region must have the same number of robots and shelters")

    costs = [
        [shortest_distances(grid, robot).get(shelter) for shelter in shelters]
        for robot in robots
    ]
    best = {0: 0}
    for robot_costs in costs:
        next_best = {}
        for assigned, total in best.items():
            for shelter, distance in enumerate(robot_costs):
                bit = 1 << shelter
                if distance is None or assigned & bit:
                    continue
                new_assignment = assigned | bit
                next_best[new_assignment] = min(
                    next_best.get(new_assignment, float("inf")), total + distance
                )
        best = next_best

    complete_assignment = (1 << len(shelters)) - 1
    if complete_assignment not in best:
        raise ValueError("The robots cannot reach a distinct shelter each")
    return best[complete_assignment]


def solve(text):
    return product_of_regions(text, minimum_region_steps)


def minimum_broadcast_steps(region):
    grid = region.splitlines()
    if not grid or not grid[0] or any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("Each region must be a non-empty rectangle")
    if any(tile not in ".#@S" for row in grid for tile in row):
        raise ValueError("A region contains an unrecognized tile")

    height, width = len(grid), len(grid[0])
    start = tuple(
        row * width + column
        for row, line in enumerate(grid)
        for column, tile in enumerate(line)
        if tile == "@"
    )
    shelters = {
        row * width + column
        for row, line in enumerate(grid)
        for column, tile in enumerate(line)
        if tile == "S"
    }
    if len(start) != len(shelters):
        raise ValueError("Each region must have the same number of robots and shelters")

    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
    walkable = {
        row * width + column
        for row, line in enumerate(grid)
        for column, tile in enumerate(line)
        if tile in ".@S"
    }
    direction_steps = []
    for dr, dc in directions:
        neighbors = {}
        for cell in walkable:
            row, column = divmod(cell, width)
            nr, nc = row + dr, column + dc
            neighbors[cell] = (
                nr * width + nc
                if 0 <= nr < height
                and 0 <= nc < width
                and nr * width + nc in walkable
                else None
            )
        direction_steps.append((neighbors, dr, dc))

    start = tuple(sorted(start))

    @lru_cache(maxsize=None)
    def heuristic(positions):
        nearest = [min(shelter_distances[position]) for position in positions]
        return max(max(nearest), (sum(nearest) + len(nearest) - 1) // len(nearest))

    shelter_distances = {}
    for shelter in shelters:
        distances = {shelter: 0}
        pending = deque([shelter])
        while pending:
            cell = pending.popleft()
            row, column = divmod(cell, width)
            for dr, dc in directions:
                nr, nc = row + dr, column + dc
                neighbor = nr * width + nc
                if (
                    0 <= nr < height
                    and 0 <= nc < width
                    and neighbor in walkable
                    and neighbor not in distances
                ):
                    distances[neighbor] = distances[cell] + 1
                    pending.append(neighbor)
        for cell, distance in distances.items():
            shelter_distances.setdefault(cell, []).append(distance)
    for cell in walkable:
        shelter_distances.setdefault(cell, [height * width])

    distances = {start: 0}
    pending = [(heuristic(start), 0, start)]
    while pending:
        _, distance, positions = heappop(pending)
        if distance != distances[positions]:
            continue
        if all(position in shelters for position in positions):
            return distance

        for neighbors, dr, dc in direction_steps:
            occupied = set(positions)
            order = sorted(
                positions,
                key=lambda cell: dr * (cell // width) + dc * (cell % width),
                reverse=True,
            )
            for position in order:
                target = neighbors[position]
                if target is not None and target not in occupied:
                    occupied.remove(position)
                    occupied.add(target)
            next_positions = tuple(sorted(occupied))
            next_distance = distance + 1
            if next_distance < distances.get(next_positions, float("inf")):
                distances[next_positions] = next_distance
                heappush(
                    pending,
                    (
                        next_distance + heuristic(next_positions),
                        next_distance,
                        next_positions,
                    ),
                )
    raise ValueError("The robots cannot all reach shelters in broadcast mode")


def product_of_regions(text, steps_for_region):
    product = 1
    for region in text.strip().split("\n\n"):
        product *= steps_for_region(region)
    return product


def solve_part2(text):
    return product_of_regions(text, minimum_broadcast_steps)


assert solve(ipt_test) == 48384
example_broadcast_answers = []
for index, region in enumerate(ipt_test.split("\n\n"), start=1):
    example_broadcast_answers.append(minimum_broadcast_steps(region))
assert example_broadcast_answers == [21, 16, 34]
assert solve_part2(ipt_test) == 11424


ipt_puzzle = open("input.txt").read().strip()
answer1 = solve(ipt_puzzle)
print(f"Part 1 solution: {answer1}")
print(
    "Big idea: use BFS for shortest paths, then a bitmask dynamic program "
    "to find the minimum-cost assignment of robots to distinct shelters."
)
answer2 = solve_part2(ipt_puzzle)
print(f"Part 2 solution: {answer2}")
print(
    "Big idea: use A* search over the group configuration graph with an "
    "admissible shortest-path lower bound, applying each direction to all "
    "robots simultaneously while respecting occupancy."
)

# Part 1 solution: 46953553920
# Part 2 solution: 1083440000
