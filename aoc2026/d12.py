# Algorithm (code written by GitHub Copilot): For part 1, recursively compose
# shortest doorway-to-doorway distances across eight expansions. This avoids
# constructing the final workshop's enormous floor plan.

from collections import deque
from heapq import heappop, heappush


SIDES = ((-1, 0), (0, 1), (1, 0), (0, -1))

ipt_test = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##

Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##

Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##

Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""


def parse_rooms(text):
    sections = [
        section.strip()
        for section in text.strip().split("\n\n")
        if section.strip()
    ]
    if len(sections) % 3:
        raise ValueError("Room definitions must contain two maps each")

    rooms = {}
    for index in range(0, len(sections), 3):
        header = sections[index].splitlines()
        if len(header) != 1 or not header[0].startswith('Room "') or not header[0].endswith('":'):
            raise ValueError(f"Invalid room header: {sections[index]}")
        name = header[0].split('"')[1]
        recursive = sections[index + 1].splitlines()
        mundane = sections[index + 2].splitlines()
        if (
            not recursive
            or not mundane
            or any(len(row) != len(recursive[0]) for row in recursive)
            or any(len(row) != len(mundane[0]) for row in mundane)
            or any(character not in ".#" for row in mundane for character in row)
        ):
            raise ValueError(f"Invalid maps for room {name}")
        if name in rooms:
            raise ValueError(f"Duplicate room definition: {name}")
        rooms[name] = (recursive, mundane)

    for name, (recursive, _) in rooms.items():
        if any(character not in rooms for row in recursive for character in row):
            raise ValueError(f"Unknown room in recursive map for room {name}")
    return rooms


def portal_cells(grid):
    size = len(grid)
    if size != len(grid[0]) or size % 2 == 0:
        raise ValueError("Mundane room maps must be odd-sized squares")
    portals = []
    for side in range(4):
        cells = [
            (row, column)
            for row in range(size)
            for column in range(size)
            if grid[row][column] == "."
            and (
                (side == 0 and row == 0)
                or (side == 1 and column == size - 1)
                or (side == 2 and row == size - 1)
                or (side == 3 and column == 0)
            )
        ]
        if len(cells) != 1:
            raise ValueError("Each mundane room must have one doorway per side")
        portals.append(cells[0])
    return portals


def room_portal_distances(grid, portals):
    distances = []
    for start in portals:
        found = {start: 0}
        pending = deque([start])
        while pending:
            row, column = pending.popleft()
            for row_step, column_step in SIDES:
                neighbor = row + row_step, column + column_step
                nr, nc = neighbor
                if (
                    0 <= nr < len(grid)
                    and 0 <= nc < len(grid)
                    and grid[nr][nc] == "."
                    and neighbor not in found
                ):
                    found[neighbor] = found[(row, column)] + 1
                    pending.append(neighbor)
        distances.append([found.get(portal) for portal in portals])
    return distances


def mundane_metrics(grid):
    portals = portal_cells(grid)
    offsets = tuple(
        portal[1] if side in (0, 2) else portal[0]
        for side, portal in enumerate(portals)
    )
    return len(grid), offsets, room_portal_distances(grid, portals)


def compose_metrics(room_map, child_metrics):
    height, width = len(room_map), len(room_map[0])
    if height != width or height % 2 == 0:
        raise ValueError("Recursive room maps must be odd-sized squares")

    sample_metrics = next(iter(child_metrics.values()))
    child_size = sample_metrics[0]
    if any(metrics[0] != child_size for metrics in child_metrics.values()):
        raise ValueError("All rooms at the same expansion level must have equal size")

    def boundary_node(side):
        if side == 0:
            row, column = 0, width // 2
        elif side == 1:
            row, column = height // 2, width - 1
        elif side == 2:
            row, column = height - 1, width // 2
        else:
            row, column = height // 2, 0
        return (row * width + column) * 4 + side

    result_distances = []
    result_offsets = []
    for source_side in range(4):
        source = boundary_node(source_side)
        distances = {source: 0}
        pending = [(0, source)]
        targets = {}

        while pending:
            distance, node = heappop(pending)
            if distance != distances[node]:
                continue

            tile, side = divmod(node, 4)
            row, column = divmod(tile, width)
            name = room_map[row][column]
            local_metrics = child_metrics[name]
            if node == boundary_node(side):
                targets[side] = distance
                if len(targets) == 4:
                    break

            for next_side, local_distance in enumerate(local_metrics[2][side]):
                if next_side == side or local_distance is None:
                    continue
                neighbor = tile * 4 + next_side
                next_distance = distance + local_distance
                if next_distance < distances.get(neighbor, float("inf")):
                    distances[neighbor] = next_distance
                    heappush(pending, (next_distance, neighbor))

            row_step, column_step = SIDES[side]
            next_row, next_column = row + row_step, column + column_step
            if 0 <= next_row < height and 0 <= next_column < width:
                next_name = room_map[next_row][next_column]
                opposite = (side + 2) % 4
                this_offset = local_metrics[1][side]
                next_offset = child_metrics[next_name][1][opposite]
                if this_offset == next_offset:
                    neighbor = (next_row * width + next_column) * 4 + opposite
                    next_distance = distance + 1
                    if next_distance < distances.get(neighbor, float("inf")):
                        distances[neighbor] = next_distance
                        heappush(pending, (next_distance, neighbor))

        result_distances.append([targets.get(side) for side in range(4)])

        tile, _ = divmod(boundary_node(source_side), 4)
        row, column = divmod(tile, width)
        name = room_map[row][column]
        offset_within_child = child_metrics[name][1][source_side]
        tile_offset = column if source_side in (0, 2) else row
        result_offsets.append(tile_offset * child_size + offset_within_child)

    return height * child_size, tuple(result_offsets), result_distances


def solve(text, expansion_count):
    rooms = parse_rooms(text)
    metrics = {
        name: mundane_metrics(mundane)
        for name, (_, mundane) in rooms.items()
    }
    for _ in range(expansion_count):
        metrics = {
            name: compose_metrics(recursive, metrics)
            for name, (recursive, _) in rooms.items()
        }

    total_metrics = compose_metrics(rooms["T"][0], metrics)
    answer = total_metrics[2][3][1]
    if answer is None:
        raise ValueError("No path reaches the right edge")
    return answer


assert solve(ipt_test, 0) == 40
assert solve(ipt_test, 1) == 222
assert solve(ipt_test, 8) == 19472200

ipt_puzzle = open("input.txt").read().strip()
answer1 = solve(ipt_puzzle, 8)
print(f"Part 1 solution: {answer1}")
print(
    "Big idea: recursively compose shortest doorway-to-doorway distances "
    "for eight expansions, avoiding construction of the enormous floor plan."
)
