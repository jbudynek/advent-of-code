# Algorithm (code written by MAI Code 2 Flash)
# Part 1: compute erosion levels with a memoized grid and sum each region type.
# Part 2: Dijkstra over position and equipped tool, costing 1 minute to move and 7 to switch.

ipt_test = """depth: 510
target: 10,10"""
ipt_puzzle = open("input.txt").read().strip()

import heapq
import sys

sys.path.append("../tools")
from timing import print_time, timer


def parse(text):
    lines = text.strip().splitlines()
    depth = int(lines[0].split(": ")[1])
    x, y = map(int, lines[1].split(": ")[1].split(","))
    return depth, (x, y)


def part1(text):
    depth, (target_x, target_y) = parse(text)

    def erosion(x, y, cache):
        if (x, y) in cache:
            return cache[x, y]
        if (x == 0 and y == 0) or (x == target_x and y == target_y):
            geologic = 0
        elif y == 0:
            geologic = x * 16807
        elif x == 0:
            geologic = y * 48271
        else:
            geologic = erosion(x - 1, y, cache) * erosion(x, y - 1, cache)
        result = (geologic + depth) % 20183
        cache[x, y] = result
        return result

    cache = {}
    return sum(
        erosion(x, y, cache) % 3
        for y in range(target_y + 1)
        for x in range(target_x + 1)
    )


assert part1(ipt_test) == 114

answer1 = part1(ipt_puzzle)
print(answer1)

# Part 2: run Dijkstra over (X, Y, tool), with 1-minute moves and 7-minute switches.


def part2(text):
    depth, (target_x, target_y) = parse(text)

    def erosion(x, y, cache):
        if (x, y) in cache:
            return cache[x, y]
        if (x == 0 and y == 0) or (x == target_x and y == target_y):
            geologic = 0
        elif y == 0:
            geologic = x * 16807
        elif x == 0:
            geologic = y * 48271
        else:
            geologic = erosion(x - 1, y, cache) * erosion(x, y - 1, cache)
        result = (geologic + depth) % 20183
        cache[x, y] = result
        return result

    # Tool IDs: 0=torch, 1=climbing gear, 2=neither.
    allowed = (
        {0, 1},  # rocky
        {1, 2},  # wet
        {0, 2},  # narrow
    )
    cache = {}
    start = (0, 0, 0)
    distances = {start: 0}
    queue = [(0, *start)]

    while queue:
        minutes, x, y, tool = heapq.heappop(queue)
        if minutes != distances[(x, y, tool)]:
            continue
        if (x, y) == (target_x, target_y) and tool == 0:
            return minutes

        region_type = erosion(x, y, cache) % 3
        for new_tool in allowed[region_type]:
            if new_tool == tool:
                continue
            state = (x, y, new_tool)
            candidate = minutes + 7
            if candidate < distances.get(state, 1 << 60):
                distances[state] = candidate
                heapq.heappush(queue, (candidate, x, y, new_tool))

        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if nx < 0 or ny < 0:
                continue
            if tool not in allowed[erosion(nx, ny, cache) % 3]:
                continue
            state = (nx, ny, tool)
            candidate = minutes + 1
            if candidate < distances.get(state, 1 << 60):
                distances[state] = candidate
                heapq.heappush(queue, (candidate, nx, ny, tool))


assert part2(ipt_test) == 45

t_start = timer()
answer2 = part2(ipt_puzzle)
t_end = timer()
print(answer2)
print_time(t_start, t_end)

# Part 1 solution: 6256
# Part 2 solution: 973
# Part 2 duration: 13386 ms
