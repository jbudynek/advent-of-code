# Algorithm (code written by GitHub Copilot): Treat each light as a graph
# vertex and each wire as an undirected edge. Part 1 finds the vertex with
# the smallest greatest shortest-path distance. Part 2 derives grid
# coordinates from distances to three corners, then aligns them to the
# provided anchors to resolve rotation, reflection, and offset.

from collections import deque


ipt_test = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

ipt_test_part2_anchors = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
ipt_puzzle_part2_anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def parse_graph(text):
    graph = {}
    for line in text.splitlines():
        light, connected = line.split("-", 1)
        light = int(light)
        graph.setdefault(light, set())
        for neighbor in connected.split(","):
            neighbor = int(neighbor)
            graph.setdefault(neighbor, set())
            graph[light].add(neighbor)
            graph[neighbor].add(light)
    return graph


def distances_from(graph, start):
    distances = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbor in graph[light]:
            if neighbor not in distances:
                distances[neighbor] = distances[light] + 1
                queue.append(neighbor)
    if len(distances) != len(graph):
        raise ValueError("The light grid is not fully connected")
    return distances


def find_middle_light(text):
    graph = parse_graph(text)

    eccentricities = {}
    for start in graph:
        distances = distances_from(graph, start)
        eccentricities[start] = max(distances.values())

    best_distance = min(eccentricities.values())
    middle_lights = [
        light
        for light, distance in eccentricities.items()
        if distance == best_distance
    ]
    if len(middle_lights) != 1:
        raise ValueError("The light grid does not have one unique middle light")
    return middle_lights[0]


def light_coordinates(text, anchors, target):
    graph = parse_graph(text)
    side_length = int(len(graph) ** 0.5)
    if side_length * side_length != len(graph):
        raise ValueError("The light grid does not have a square number of lights")

    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("The light grid does not have exactly four corners")

    origin = min(corners)
    origin_distances = distances_from(graph, origin)
    adjacent_corners = [
        corner
        for corner in corners
        if origin_distances[corner] == side_length - 1
    ]
    if len(adjacent_corners) != 2:
        raise ValueError("Could not identify the grid's adjacent corners")

    x_corner, y_corner = sorted(adjacent_corners)
    x_distances = distances_from(graph, x_corner)
    y_distances = distances_from(graph, y_corner)
    raw_coordinates = {}
    for light in graph:
        x = (
            origin_distances[light]
            - x_distances[light]
            + side_length
            - 1
        ) // 2
        y = (
            origin_distances[light]
            - y_distances[light]
            + side_length
            - 1
        ) // 2
        raw_coordinates[light] = (x, y)

    last = side_length - 1

    def orientations(x, y):
        return (
            (x, y),
            (last - y, x),
            (last - x, last - y),
            (y, last - x),
            (last - x, y),
            (x, last - y),
            (y, x),
            (last - y, last - x),
        )

    candidates = []
    for orientation in range(8):
        anchor = anchors[1]
        x, y = orientations(*raw_coordinates[1])[orientation]
        offset = (anchor[0] - x, anchor[1] - y)
        if all(
            (
                orientations(*raw_coordinates[light])[orientation][0]
                + offset[0],
                orientations(*raw_coordinates[light])[orientation][1]
                + offset[1],
            )
            == coordinate
            for light, coordinate in anchors.items()
        ):
            candidates.append((orientation, offset))

    if len(candidates) != 1:
        raise ValueError("The anchor coordinates do not uniquely orient the grid")
    if target not in raw_coordinates:
        raise ValueError(f"Light {target} is not present in the grid")

    orientation, offset = candidates[0]
    x, y = orientations(*raw_coordinates[target])[orientation]
    return x + offset[0], y + offset[1]


assert find_middle_light(ipt_test) == 6
assert light_coordinates(ipt_test, ipt_test_part2_anchors, 7) == (12, 22)


ipt_puzzle = open("input.txt").read().strip()
answer1 = find_middle_light(ipt_puzzle)
answer2 = light_coordinates(ipt_puzzle, ipt_puzzle_part2_anchors, 2026)
print(f"# Part 1 solution: {answer1}")
print(f"# Part 2 solution: {answer2}")

# Part 1 solution: 1591
# Part 2 solution: (43, 53)
