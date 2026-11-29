# Algorithm (code written by MAI Code 2 Flash)
# Part 1: simulate simultaneous target selection and initiative-ordered attacks,
# then sum units in the surviving army.
# Part 2: binary-search the smallest immune-system attack boost that guarantees
# a clean win, and report the surviving immune units.

import re
from dataclasses import dataclass


@dataclass
class Group:
    army: str
    units: int
    hp: int
    weaknesses: set
    immunities: set
    damage: int
    attack: str
    initiative: int

    @property
    def power(self):
        return self.units * self.damage


IPT_TEST = """Immune System:
17 units each with 5390 hit points (weak to radiation, bludgeoning) with
 an attack that does 4507 fire damage at initiative 2
989 units each with 1274 hit points (immune to fire; weak to bludgeoning,
 slashing) with an attack that does 25 slashing damage at initiative 3

Infection:
801 units each with 4706 hit points (weak to radiation) with an attack
 that does 116 bludgeoning damage at initiative 1
4485 units each with 2961 hit points (immune to radiation; weak to fire,
 cold) with an attack that does 12 slashing damage at initiative 4"""

IPT_PUZZLE = open("input.txt").read().strip()


def parse(text):
    groups = []
    army = None
    logical_lines = []
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if raw_line.startswith((" ", "\t")) and logical_lines:
            logical_lines[-1] += " " + line
        else:
            logical_lines.append(line)

    for line in logical_lines:
        if line.endswith(":"):
            army = line[:-1]
            continue

        match = re.match(
            r"(\d+) units each with (\d+) hit points"
            r"(?: \(([^)]*)\))?"
            r" with an attack that does (\d+) (\w+) damage at initiative (\d+)",
            line,
        )
        if not match:
            raise ValueError("Could not parse: " + line)

        units, hp, traits, damage, attack, initiative = match.groups()
        weaknesses = set()
        immunities = set()
        if traits:
            for entry in traits.split("; "):
                kind, names = entry.split(" ", 1)
                names = names.removeprefix("to ")
                if kind == "weak":
                    weaknesses.update(names.split(", "))
                elif kind == "immune":
                    immunities.update(names.split(", "))

        groups.append(
            Group(
                army,
                int(units),
                int(hp),
                weaknesses,
                immunities,
                int(damage),
                attack,
                int(initiative),
            )
        )
    return groups


def damage_to(attacker, defender):
    if attacker.attack in defender.immunities:
        return 0
    if attacker.attack in defender.weaknesses:
        return 2 * attacker.power
    return attacker.power


def combat(groups, immune_boost=0):
    groups = [
        Group(
            g.army,
            g.units,
            g.hp,
            set(g.weaknesses),
            set(g.immunities),
            g.damage + (immune_boost if g.army == "Immune System" else 0),
            g.attack,
            g.initiative,
        )
        for g in groups
    ]

    while True:
        immune_units = sum(g.units for g in groups if g.army == "Immune System")
        infection_units = sum(g.units for g in groups if g.army == "Infection")
        if immune_units == 0 or infection_units == 0:
            break

        targets = {}
        available = {id(g): g for g in groups if g.units > 0}
        for attacker in sorted(
            (g for g in groups if g.units > 0),
            key=lambda g: (g.power, g.initiative),
            reverse=True,
        ):
            enemies = [
                g
                for g in available.values()
                if g.army != attacker.army and g.units > 0
            ]
            if not enemies:
                continue

            defender = max(
                enemies,
                key=lambda g: (
                    damage_to(attacker, g),
                    g.power,
                    g.initiative,
                ),
            )
            if damage_to(attacker, defender) > 0:
                targets[id(attacker)] = defender
                del available[id(defender)]

        total_units_before = sum(g.units for g in groups)
        for attacker in sorted(
            (g for g in groups if g.units > 0),
            key=lambda g: g.initiative,
            reverse=True,
        ):
            defender = targets.get(id(attacker))
            if defender is None or defender.units <= 0:
                continue
            killed = min(defender.units, damage_to(attacker, defender) // defender.hp)
            defender.units -= killed

        total_units_after = sum(g.units for g in groups)
        if total_units_after == total_units_before:
            break

    immune_units = sum(g.units for g in groups if g.army == "Immune System")
    infection_units = sum(g.units for g in groups if g.army == "Infection")
    if immune_units == 0:
        winner = "Infection"
        remaining = infection_units
    elif infection_units == 0:
        winner = "Immune System"
        remaining = immune_units
    else:
        winner = None
        remaining = immune_units + infection_units
    return winner, remaining


ipt_test = IPT_TEST
ipt_puzzle = IPT_PUZZLE

assert combat(parse(ipt_test)) == ("Infection", 5216)

answer1 = combat(parse(ipt_puzzle))[1]
print(answer1)


def smallest_winning_boost(groups):
    low = 0
    high = 1
    while combat(parse(groups), high)[0] != "Immune System":
        high *= 2
    while low < high:
        middle = (low + high) // 2
        if combat(parse(groups), middle)[0] == "Immune System":
            high = middle
        else:
            low = middle + 1
    return low


assert smallest_winning_boost(IPT_TEST) == 1570
assert combat(parse(IPT_TEST), 1570) == ("Immune System", 51)

answer2 = combat(parse(ipt_puzzle), smallest_winning_boost(ipt_puzzle))[1]
print(answer2)

# Part 1 solution: 33551
# Part 2 solution: 760
