# Algorithm (code written by GitHub Copilot): Scan grid squares by their
# corners. Part 1 checks axis-aligned diagonals; part 2 derives every
# possible pair of rotated opposite corners and deduplicates each square.


ipt_test = """#...#
.....
.....
.....
#...#

.#..#
.....
.....
.#..#
.....

.....
.....
.##..
.##..
.....

#.###
.##.#
##.##
.#.#.
.##.#

#..#
.##.
.##.
#..#

#...#
.....
..#.#
.....
#.#.#

#...#..
.......
..#...#
.......
#...#..
.......
..#...#

.##..
.##.#
.....
#.##.
..##.

#.#.#
.....
#.#.#
.....
#.#.#

#####
#####
#####
#####
#####"""


ipt_test_part2 = """#...#
.....
.....
.....
#...#

.#...
....#
.....
#....
...#.

..#..
.....
#...#
.....
..#..

....#..
.......
#......
.......
......#
.......
..#....

#..#..#
.......
.......
#..#..#
.......
.......
#..#..#

..#....
....#..
.#....#
...#...
#....#.
..#....

#.###
.##.#
##.##
.#.#.
.##.#

#######
#######
#######
#######
#######
#######
#######"""


def solve_part1(map_text):
    grid = map_text.splitlines()
    height = len(grid)
    width = len(grid[0])
    count = 0

    for side in range(1, min(height, width)):
        for row in range(height - side):
            for col in range(width - side):
                if (
                    grid[row][col] == "#"
                    and grid[row][col + side] == "#"
                    and grid[row + side][col] == "#"
                    and grid[row + side][col + side] == "#"
                ):
                    count += 1

    return count


def solve_part2(map_text):
    grid = map_text.splitlines()
    height = len(grid)
    width = len(grid[0])
    trees = [
        (row, col)
        for row in range(height)
        for col in range(width)
        if grid[row][col] == "#"
    ]
    squares = set()

    for index, (row1, col1) in enumerate(trees):
        for row2, col2 in trees[index + 1:]:
            row_delta = row2 - row1
            col_delta = col2 - col1
            sum_row = row1 + row2
            sum_col = col1 + col2
            corner1_row_numerator = sum_row - col_delta
            corner2_row_numerator = sum_row + col_delta
            corner1_col_numerator = sum_col + row_delta
            corner2_col_numerator = sum_col - row_delta
            if (
                corner1_row_numerator % 2
                or corner2_row_numerator % 2
                or corner1_col_numerator % 2
                or corner2_col_numerator % 2
            ):
                continue

            corner1 = (
                corner1_row_numerator // 2,
                corner1_col_numerator // 2,
            )
            corner2 = (
                corner2_row_numerator // 2,
                corner2_col_numerator // 2,
            )
            if all(
                0 <= r < height
                and 0 <= c < width
                and grid[r][c] == "#"
                for r, c in (corner1, corner2)
            ):
                squares.add(frozenset(((row1, col1), (row2, col2), corner1, corner2)))

    return len(squares)


# The two sets of examples contain 1 square and 2 squares, respectively.
example_maps = [map_text for map_text in ipt_test.split("\n\n")]
assert [solve_part1(map_text) for map_text in example_maps[:4]] == [1, 1, 1, 1]
assert [solve_part1(map_text) for map_text in example_maps[4:8]] == [2, 2, 2, 2]
assert solve_part1(example_maps[8]) == 5
assert solve_part1(example_maps[9]) == 30

example_maps_part2 = [map_text for map_text in ipt_test_part2.split("\n\n")]
assert [solve_part2(map_text) for map_text in example_maps_part2[:4]] == [1, 1, 1, 1]
assert solve_part2(example_maps_part2[4]) == 6
assert solve_part2(example_maps_part2[6]) == 5
assert solve_part2(example_maps_part2[7]) == 196


ipt_puzzle = open("input.txt").read().strip()
answer1 = solve_part1(ipt_puzzle)
answer2 = solve_part2(ipt_puzzle)
print(f"# Part 1 solution: {answer1}")
print(f"# Part 2 solution: {answer2}")

# Part 1 solution: 331
# Part 2 solution: 1369
