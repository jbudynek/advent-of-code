# Algorithm (code written by MAI Code 2 Flash, a GitHub Copilot coding model)
# Parse branch points in the regular expression while keeping every possible current room.
# Record shortest distances to rooms: part 1 takes the maximum, while part 2 counts rooms
# whose shortest distance is at least 1000 doors.

ipt_test = [
    ("^WNE$", 3),
    ("^ENWWW(NEEE|SSE(EE|N))$", 10),
    ("^ENNWSWW(NEWS|)SSSEEN(WNSE|)EE(SWEN|)NNN$", 18),
]
ipt_puzzle = open("input.txt").read().strip()


def shortest_distances(regex):
    regex = regex.strip()[1:-1]
    start = (0, 0)
    active = {start}
    distances = {start: 0}
    stack = []
    steps = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}

    for char in regex:
        if char == "(":
            stack.append((active.copy(), set()))
        elif char == "|":
            branch_starts, branch_exits = stack[-1]
            branch_exits.update(active)
            active = branch_starts.copy()
        elif char == ")":
            branch_starts, branch_exits = stack.pop()
            branch_exits.update(active)
            active = branch_exits
        else:
            dx, dy = steps[char]
            next_active = set()
            for x, y in active:
                room = (x + dx, y + dy)
                next_distance = distances[(x, y)] + 1
                if next_distance < distances.get(room, 10**9):
                    distances[room] = next_distance
                next_active.add(room)
            active = next_active

    return distances


for regex, expected in ipt_test:
    assert max(shortest_distances(regex).values()) == expected


distances = shortest_distances(ipt_puzzle)
part1 = max(distances.values())
part2 = sum(distance >= 1000 for distance in distances.values())

print("Part 1:", part1)
print("Part 2:", part2)

# Part 1 solution: 3568
# Part 2 solution: 8475
