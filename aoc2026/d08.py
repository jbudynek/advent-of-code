# Algorithm (code written by GitHub Copilot): Extend the seed one step at a
# time, appending the reverse of the N letters beginning at position N. For
# large positions, locate the step that created each letter and reflect its
# index back into the previous string instead of constructing the full string.


ipt_test = """Seed: abcde
Password start: 60
Password length: 8"""


def find_password(seed, start, length):
    letters = seed
    step = 1
    while len(letters) < start + length - 1:
        selected = letters[step - 1 : step - 1 + step]
        if len(selected) != step:
            raise ValueError(f"Not enough letters to complete step {step}")
        letters += selected[::-1]
        step += 1
    return letters[start - 1 : start - 1 + length]


def character_at(seed, position):
    while position >= len(seed):
        low, high = 1, 2
        while len(seed) + high * (high + 1) // 2 <= position:
            high *= 2

        while low < high:
            middle = (low + high) // 2
            if len(seed) + middle * (middle + 1) // 2 > position:
                high = middle
            else:
                low = middle + 1

        previous_length = len(seed) + low * (low - 1) // 2
        position = previous_length + 2 * low - 2 - position
    return seed[position]


def find_password_at(seed, start, length):
    return "".join(
        character_at(seed, position)
        for position in range(start - 1, start + length - 1)
    )


def solve(text):
    lines = text.splitlines()
    seed = lines[0].removeprefix("Seed: ")
    start = int(lines[1].removeprefix("Password start: "))
    length = int(lines[2].removeprefix("Password length: "))
    return find_password(seed, start, length)


def solve_part2(text):
    lines = text.splitlines()
    seed = lines[0].removeprefix("Seed: ")
    start = int(lines[1].removeprefix("Password start: ")) + 100000000000000
    length = int(lines[2].removeprefix("Password length: "))
    return find_password_at(seed, start, length)


assert solve(ipt_test) == "dceacbed"
assert find_password_at("abcde", 100000000000060, 8) == "edebcaac"
assert "".join(character_at("abcde", i) for i in range(100)) == find_password(
    "abcde", 1, 100
)


ipt_puzzle = open("input.txt").read().strip()
answer1 = solve(ipt_puzzle)
answer2 = solve_part2(ipt_puzzle)
print(f"# Part 1 solution: {answer1}")
print(f"# Part 2 solution: {answer2}")

# Part 1 solution: jcmdfshfthmdftjc
# Part 2 solution: htfshjcfdfshjcmd
