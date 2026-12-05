# Algorithm (code written by GitHub Copilot): Test periods from 1 upward.
# A period is valid if every position residue has at most one known color.
# Part 1 sums the first valid period for each barcode; part 2 does the same
# after joining every line of the document into one long barcode.


ipt_test = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""

ipt_test_part2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""


def shortest_period(barcode):
    barcode = barcode.strip()
    for period in range(1, len(barcode) + 1):
        colors_by_residue = {}
        valid = True
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            residue = index % period
            if residue in colors_by_residue and colors_by_residue[residue] != color:
                valid = False
                break
            colors_by_residue[residue] = color
        if valid:
            return period
    raise AssertionError("A barcode should always permit period len(barcode)")


def solve_part1(text):
    return sum(shortest_period(barcode) for barcode in text.splitlines())


def solve_part2(text):
    return shortest_period("".join(text.split()))


assert solve_part1(ipt_test) == 16
assert solve_part2(ipt_test_part2) == 16


ipt_puzzle = open("input.txt").read().strip()
answer1 = solve_part1(ipt_puzzle)
answer2 = solve_part2(ipt_puzzle)
print(f"# Part 1 solution: {answer1}")
print(f"# Part 2 solution: {answer2}")

# Part 1 solution: 7823
# Part 2 solution: 1803
