# Algorithm (code written by GitHub Copilot): For part 1, interpret each
# accumulator instruction in order, applying its optional condition to the
# current value before either adding an operand or subtracting acc from it.
# For part 2, reverse the instructions over merged integer intervals, taking
# the preimage of both the executed and skipped branches of each condition.

ipt_test = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""


def parse_program(program):
    instructions = []
    for line in program.splitlines():
        if not line:
            continue
        parts = line.split(" if ")
        if len(parts) > 2:
            raise ValueError(f"Invalid instruction: {line}")

        assignment = parts[0].split(" = ")
        if len(assignment) != 2 or assignment[0] != "acc":
            raise ValueError(f"Invalid instruction: {line}")
        expression = assignment[1].split()

        condition = None
        if len(parts) == 2:
            condition_parts = parts[1].split()
            if (
                len(condition_parts) != 3
                or condition_parts[0] != "acc"
                or condition_parts[1] not in ("<", ">")
            ):
                raise ValueError(f"Invalid condition: {line}")
            condition = (condition_parts[1], int(condition_parts[2]))

        if len(expression) == 3 and expression[:2] == ["acc", "+"]:
            operation, operand = "+", int(expression[2])
        elif len(expression) == 3 and expression[1:] == ["-", "acc"]:
            operation, operand = "-", int(expression[0])
        else:
            raise ValueError(f"Invalid expression: {line}")
        instructions.append((operation, operand, condition))
    return instructions


def solve(program):
    acc = 2026
    for operation, operand, condition in parse_program(program):
        if condition is not None:
            comparator, threshold = condition
            if comparator == "<" and not acc < threshold:
                continue
            if comparator == ">" and not acc > threshold:
                continue
        if operation == "+":
            acc += operand
        else:
            acc = operand - acc
    return acc


assert solve(ipt_test) == 3545


def merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def constrain_interval(interval, condition, executing):
    start, end = interval
    comparator, threshold = condition
    if comparator == "<":
        if executing:
            end = min(end, threshold - 1)
        else:
            start = max(start, threshold)
    elif executing:
        start = max(start, threshold + 1)
    else:
        end = min(end, threshold)
    return (start, end) if start <= end else None


def solve_part2(program):
    possible = [(2026, 2026)]
    for operation, operand, condition in reversed(parse_program(program)):
        previous = []
        for start, end in possible:
            if condition is not None:
                unchanged = constrain_interval((start, end), condition, False)
                if unchanged is not None:
                    previous.append(unchanged)

            if operation == "+":
                preimage = (start - operand, end - operand)
            else:
                preimage = (operand - end, operand - start)
            if condition is not None:
                preimage = constrain_interval(preimage, condition, True)
                if preimage is None:
                    continue
            previous.append(preimage)
        possible = merge_intervals(previous)
    return sum(end - start + 1 for start, end in possible)


assert solve_part2(ipt_test) == 40

ipt_puzzle = open("input.txt").read().strip()
answer1 = solve(ipt_puzzle)
print(f"Part 1 solution: {answer1}")
print(
    "Big idea: interpret the accumulator instructions in order, checking "
    "conditions against the current value before executing each operation."
)
answer2 = solve_part2(ipt_puzzle)
print(f"Part 2 solution: {answer2}")
print(
    "Big idea: reverse each instruction over integer intervals, including "
    "both the transformed and unchanged preimages of conditional instructions."
)

# Part 1 solution: 6410713
# Part 2 solution: 135989496682838
