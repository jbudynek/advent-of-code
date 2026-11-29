# Algorithm (code written by MAI Code 2 Flash)
# Part 1: connect fixed points with 4-dimensional Manhattan distance at most 3,
# then count the connected components (constellations).
# Part 2: no puzzle to solve; it is unlocked by earning the other 49 stars.

from collections import deque

IPT_TEST_1 = """0,0,0,0
3,0,0,0
0,3,0,0
0,0,3,0
0,0,0,3
0,0,0,6
9,0,0,0
12,0,0,0"""

IPT_TEST_2 = """-1,2,2,0
0,0,2,-2
0,0,0,-2
-1,2,0,0
-2,-2,-2,2
3,0,2,-1
-1,3,2,2
-1,0,-1,0
0,2,1,-2
3,0,0,0"""

IPT_TEST_3 = """1,-1,0,1
2,0,-1,0
3,2,-1,0
0,0,3,1
0,0,-1,-1
2,3,-2,0
-2,2,0,0
2,-2,0,-1
1,-1,0,-1
3,2,0,2"""

IPT_TEST_4 = """1,-1,-1,-2
-2,-2,0,1
0,2,1,3
-2,3,-2,1
0,2,3,-2
-1,-1,1,-2
0,-2,-1,0
-2,2,3,-1
1,2,2,0
-1,-2,0,-2"""

IPT_PUZZLE = open("input.txt").read().strip()


def parse(text):
    return [tuple(map(int, line.split(','))) for line in text.splitlines() if line.strip()]


def distance(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))


def constellation_count(text):
    points = parse(text)
    unseen = set(range(len(points)))
    constellations = 0

    while unseen:
        constellations += 1
        start = unseen.pop()
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for candidate in tuple(unseen):
                if distance(points[current], points[candidate]) <= 3:
                    unseen.remove(candidate)
                    queue.append(candidate)

    return constellations


ipt_test = IPT_TEST_1
ipt_puzzle = IPT_PUZZLE

assert constellation_count(IPT_TEST_1) == 2
assert constellation_count(IPT_TEST_2) == 4
assert constellation_count(IPT_TEST_3) == 3
assert constellation_count(IPT_TEST_4) == 8

answer1 = constellation_count(ipt_puzzle)
print(answer1)

# Part 1 solution: 428
# Part 2 solution: none (no answer to submit; requires all 49 other stars)
