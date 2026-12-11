# Algorithm (code written by GitHub Copilot): For part 1, repeatedly remove
# trace shapes that cannot connect reciprocally to their neighbors, then sum
# the print times of known traces. For part 2, search remaining shapes while
# rejecting branches that cannot form one connected closed circuit.

import sys

sys.path.append("../tools")
from timing import print_time, timer


ipt_test = """...#..
......
F...F.
L..7..
......
...#.."""

ipt_small_test = """F-7
|#|
L-J"""

ipt_large_test = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""


SHAPES = {
    "|": frozenset(("N", "S")),
    "-": frozenset(("E", "W")),
    "F": frozenset(("S", "E")),
    "7": frozenset(("S", "W")),
    "L": frozenset(("N", "E")),
    "J": frozenset(("N", "W")),
}
ALL_SHAPES = frozenset(SHAPES)
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}
DIRECTIONS = (
    (-1, 0, "N"),
    (1, 0, "S"),
    (0, 1, "E"),
    (0, -1, "W"),
)
PRINT_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def parse_board(text):
    board = text.splitlines()
    if not board or not board[0] or any(len(row) != len(board[0]) for row in board):
        raise ValueError("The mainboard must be a non-empty rectangle")
    if any(tile not in ".#" and tile not in SHAPES for row in board for tile in row):
        raise ValueError("The mainboard contains an unrecognized tile")
    return board


def make_domains(board):
    return [
        [
            set(ALL_SHAPES) if tile == "." else ({tile} if tile in SHAPES else set())
            for tile in row
        ]
        for row in board
    ]


def propagate(board, domains, trail=None):
    height, width = len(board), len(board[0])
    queue = [
        (row, column)
        for row in range(height)
        for column in range(width)
        if board[row][column] != "#"
    ]
    queued = set(queue)
    while queue:
        row, column = queue.pop()
        queued.remove((row, column))
        possible = domains[row][column]
        remaining = {
            shape
            for shape in possible
            if all(
                (
                    direction not in SHAPES[shape]
                    if not (0 <= row + dr < height and 0 <= column + dc < width)
                    or board[row + dr][column + dc] == "#"
                    else any(
                        (direction in SHAPES[shape])
                        == (OPPOSITE[direction] in SHAPES[neighbor_shape])
                        for neighbor_shape in domains[row + dr][column + dc]
                    )
                )
                for dr, dc, direction in DIRECTIONS
            )
        }
        if not remaining:
            return False
        if remaining != possible:
            if trail is not None:
                trail.append((row, column, possible))
            domains[row][column] = remaining
            for dr, dc, _ in DIRECTIONS:
                nr, nc = row + dr, column + dc
                neighbor = (nr, nc)
                if (
                    0 <= nr < height
                    and 0 <= nc < width
                    and board[nr][nc] != "#"
                    and neighbor not in queued
                ):
                    queue.append(neighbor)
                    queued.add(neighbor)
    return True


def solve(text):
    board = parse_board(text)
    height, width = len(board), len(board[0])
    domains = make_domains(board)
    if not propagate(board, domains):
        raise ValueError("The mainboard has inconsistent trace connections")

    total = 0
    for row in range(height):
        for column in range(width):
            if len(domains[row][column]) == 1:
                shape = next(iter(domains[row][column]))
                position_factor = 1 + row + 1000 * column
                total += PRINT_TIMES[shape] * position_factor
    return total


def solve_part2(text):
    board = parse_board(text)
    height, width = len(board), len(board[0])
    cells = [
        (row, column)
        for row in range(height)
        for column in range(width)
        if board[row][column] != "#"
    ]
    cell_index = {cell: index for index, cell in enumerate(cells)}
    edges = []
    incident = [[] for _ in cells]
    directions = [{} for _ in cells]
    for index, (row, column) in enumerate(cells):
        for dr, dc, direction in DIRECTIONS[1:3]:
            neighbor = (row + dr, column + dc)
            if neighbor not in cell_index:
                continue
            neighbor_index = cell_index[neighbor]
            edge = len(edges)
            edges.append((index, neighbor_index))
            incident[index].append(edge)
            incident[neighbor_index].append(edge)
            directions[index][direction] = edge
            directions[neighbor_index][OPPOSITE[direction]] = edge

    states = [-1] * len(edges)
    for index, (row, column) in enumerate(cells):
        tile = board[row][column]
        if tile not in SHAPES:
            continue
        for _, _, direction in DIRECTIONS:
            edge = directions[index].get(direction)
            connected = direction in SHAPES[tile]
            if edge is None:
                if connected:
                    raise ValueError("A fixed trace points outside the board")
                continue
            state = int(connected)
            if states[edge] not in (-1, state):
                raise ValueError("The fixed traces have inconsistent connections")
            states[edge] = state

    trail = []

    def undo(mark):
        while len(trail) > mark:
            edge, previous = trail.pop()
            states[edge] = previous

    def propagate():
        queue = list(range(len(cells)))
        queued = set(queue)
        while queue:
            cell = queue.pop()
            queued.remove(cell)
            connected = sum(states[edge] == 1 for edge in incident[cell])
            unknown = [edge for edge in incident[cell] if states[edge] == -1]
            if connected > 2 or connected + len(unknown) < 2:
                return False
            required_state = 0 if connected == 2 else 1 if connected + len(unknown) == 2 else None
            if required_state is None:
                continue
            for edge in unknown:
                trail.append((edge, states[edge]))
                states[edge] = required_state
                first, second = edges[edge]
                for neighbor in (first, second):
                    if neighbor not in queued:
                        queue.append(neighbor)
                        queued.add(neighbor)
        return True

    def connected_components_are_possible():
        possible_neighbors = [[] for _ in cells]
        forced_neighbors = [[] for _ in cells]
        for edge, (first, second) in enumerate(edges):
            if states[edge] != 0:
                possible_neighbors[first].append(second)
                possible_neighbors[second].append(first)
            if states[edge] == 1:
                forced_neighbors[first].append(second)
                forced_neighbors[second].append(first)

        reached = {0} if cells else set()
        pending = list(reached)
        while pending:
            cell = pending.pop()
            for neighbor in possible_neighbors[cell]:
                if neighbor not in reached:
                    reached.add(neighbor)
                    pending.append(neighbor)
        if len(reached) != len(cells):
            return False

        visited = set()
        for start in range(len(cells)):
            if start in visited:
                continue
            component = []
            pending = [start]
            visited.add(start)
            while pending:
                cell = pending.pop()
                component.append(cell)
                for neighbor in forced_neighbors[cell]:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        pending.append(neighbor)
            if len(component) < len(cells) and all(
                len(forced_neighbors[cell]) == 2 for cell in component
            ):
                return False
        return bool(cells)

    def search():
        mark = len(trail)
        if not propagate() or not connected_components_are_possible():
            undo(mark)
            return None

        choices = [
            (edge, states[edge])
            for edge in range(len(edges))
            if states[edge] == -1
        ]
        if not choices:
            return states.copy()

        def edge_priority(choice):
            edge, _ = choice
            priorities = []
            for cell in edges[edge]:
                unknown_count = sum(states[item] == -1 for item in incident[cell])
                deficit = 2 - sum(states[item] == 1 for item in incident[cell])
                priorities.append(unknown_count - deficit)
            return min(priorities), sum(priorities)

        edge, _ = min(choices, key=edge_priority)
        for state in (1, 0):
            branch_mark = len(trail)
            trail.append((edge, states[edge]))
            states[edge] = state
            result = search()
            if result is not None:
                undo(mark)
                return result
            undo(branch_mark)
        undo(mark)
        return None

    solution = search()
    if solution is None:
        raise ValueError("Could not repair the mainboard as one closed circuit")

    repaired = [["#" for _ in range(width)] for _ in range(height)]
    for index, (row, column) in enumerate(cells):
        connections = set()
        for _, _, direction in DIRECTIONS:
            edge = directions[index].get(direction)
            if edge is not None and solution[edge] == 1:
                connections.add(direction)
        repaired[row][column] = next(
            shape for shape, connected in SHAPES.items() if connected == connections
        )
    return sum(
        PRINT_TIMES[tile] * (1 + row + 1000 * column)
        for row, line in enumerate(repaired)
        for column, tile in enumerate(line)
        if tile != "#"
    )


assert solve(ipt_test) == 290521
assert solve(ipt_small_test) == 50104
assert solve(ipt_large_test) == 1853455
assert solve_part2(ipt_test) == 662985
assert solve_part2(ipt_large_test) == 2663193


ipt_puzzle = open("input.txt").read().strip()
answer1 = solve(ipt_puzzle)
print(f"Part 1 solution: {answer1}")
print(
    "Big idea: propagate reciprocal connection constraints until no more "
    "shapes can be ruled out, then price only known traces."
)
t_start = timer()
answer2 = solve_part2(ipt_puzzle)
t_end = timer()
print(f"Part 2 solution: {answer2}")
print(
    "Big idea: search the remaining shape choices while ruling out branches "
    "that cannot produce a single connected loop."
)
print_time(t_start, t_end)

# Part 1 solution: 8068587192
# Part 2 solution: 8723706570
# Part 2 duration: 38322 ms
