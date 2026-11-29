# Algorithm (code written by MAI Code 2 Flash, a GitHub Copilot coding model)
# Execute the bound-instruction-pointer program and observe register 3 at the only equality
# check against register 0. Part 1 uses the first comparison value; part 2 records values
# until the comparison sequence repeats and uses the last unique value.

ipt_test = """#ip 0
seti 123 0 3
bani 3 456 3
eqri 3 72 3
addr 3 0 0
seti 0 0 0"""
ipt_puzzle = open("input.txt").read().strip()


def execute_opcode(name, a, b, c, registers):
    result = registers.copy()
    if name == "addr":
        result[c] = registers[a] + registers[b]
    elif name == "addi":
        result[c] = registers[a] + b
    elif name == "mulr":
        result[c] = registers[a] * registers[b]
    elif name == "muli":
        result[c] = registers[a] * b
    elif name == "banr":
        result[c] = registers[a] & registers[b]
    elif name == "bani":
        result[c] = registers[a] & b
    elif name == "borr":
        result[c] = registers[a] | registers[b]
    elif name == "bori":
        result[c] = registers[a] | b
    elif name == "setr":
        result[c] = registers[a]
    elif name == "seti":
        result[c] = a
    elif name == "gtir":
        result[c] = int(a > registers[b])
    elif name == "gtri":
        result[c] = int(registers[a] > b)
    elif name == "gtrr":
        result[c] = int(registers[a] > registers[b])
    elif name == "eqir":
        result[c] = int(a == registers[b])
    elif name == "eqri":
        result[c] = int(registers[a] == b)
    elif name == "eqrr":
        result[c] = int(registers[a] == registers[b])
    else:
        raise ValueError(name)
    return result


def find_test_values(program):
    lines = program.strip().splitlines()
    ip_register = int(lines[0].split()[1])
    instructions = [line.split() for line in lines[1:]]
    registers = [0] * 6
    ip = 0

    seen = set()
    last = None
    while 0 <= ip < len(instructions):
        registers[ip_register] = ip
        name, a, b, c = instructions[ip]
        a, b, c = int(a), int(b), int(c)
        if name == "eqrr" and a == 3 and b == 0:
            value = registers[3]
            if value in seen:
                return last
            seen.add(value)
            last = value
        registers = execute_opcode(name, a, b, c, registers)
        ip = registers[ip_register] + 1

    raise RuntimeError("The comparison sequence did not repeat")


assert execute_opcode("bani", 3, 456, 3, [0, 0, 0, 123, 0, 0])[3] == 72
assert execute_opcode("bori", 2, 1, 3, [0, 0, 16, 0, 0, 0])[3] == 17

lines = ipt_puzzle.splitlines()
ip_register = int(lines[0].split()[1])
instructions = [line.split() for line in lines[1:]]
registers = [0] * 6
ip = 0
while 0 <= ip < len(instructions):
    registers[ip_register] = ip
    name, a, b, c = instructions[ip]
    a, b, c = int(a), int(b), int(c)
    if name == "eqrr" and a == 3 and b == 0:
        part1 = registers[3]
        break
    registers = execute_opcode(name, a, b, c, registers)
    ip = registers[ip_register] + 1

part2 = find_test_values(ipt_puzzle)

print("Part 1:", part1)
print("Part 2:", part2)

# Part 1 solution: 10147168
# Part 2 solution: 15929730
