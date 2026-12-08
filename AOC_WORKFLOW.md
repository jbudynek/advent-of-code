# Advent of Code workflow (any year, any day)

Replace `YYYY` and `D` below. All commands run from the year folder `aocYYYY/`.
Tools live in `tools/` (repo root): `dl.py` (input), `dl_puzzle.py` (puzzle text), `submit.py` (answers).
All three read `SESSION_TOKEN` from `tools/.env` and write their output in the current directory.

## Rules

- **Gates:** show each command (download, fetch puzzle, submit) and wait for approval before running it.
- **Imports:** keep them minimal. `networkx`, `re`, `numpy`, `shapely`, `collections`, `maths`, `itertools`, `functools` are allowed when needed.
- **Self-contained:** puzzles are almost always self-contained. Do not fetch or reuse earlier days
  unless the current text cannot be solved without it; if so, ask first.
- **No commits:** commits are done separately by the user.
- **Stop on failure:** if a test fails or a submission is not CORRECT, report it and stop.
  Wrong answers trigger a cooldown on the site, so never retry blindly.

## Steps

0. **Check tools and Python environment.** Make sure `tools/` has `dl.py`, `dl_puzzle.py` and `submit.py`;
   `tools/.env` must contain `SESSION_TOKEN`. Create `aocYYYY/` if missing.
   Check Conda environments with `conda env list`. If environments are available, show the
   names and ask the user to choose one. If no suitable environment exists, ask the user whether
   to create one and request or use a name for it, then create it with
   `conda create -n <ENV> python=3.12 -y` and select it. Use `conda run -n <ENV> python ...`
   for every Python command in the workflow.
1. **Download the input** (overwrites `aocYYYY/input.txt`, which is gitignored):
   `cd aocYYYY && conda run -n <ENV> python ../tools/dl.py YYYY D`
2. **Download part 1 text** (saved to `puzzle_YYYY_D_1.txt`, gitignored):
   `conda run -n <ENV> python ../tools/dl_puzzle.py YYYY D 1`, then read it.
3. **Write `dD.py`** (zero-padded, e.g. `d07.py`) with:
   - a header comment with the name of the AI model used: "Algorithm (code written by <AI_Model>)",
     in English, explaining the big idea (say explicitly that it's for part 1);
   - `ipt_test` from the puzzle example and `ipt_puzzle = open("input.txt").read().strip()`;
   - the solution functions;
   - asserts on the example's expected answers, before touching the real input.
4. **Run it** (`conda run -n <ENV> python dD.py`), fix until the tests pass, then show the part 1 answer
   and explain the big idea in your output.
5. **Submit part 1:** `conda run -n <ENV> python ../tools/submit.py YYYY D 1 <answer>`.
   If not CORRECT: tell the user and stop.
6. **Download part 2 text:** `conda run -n <ENV> python ../tools/dl_puzzle.py YYYY D 2`, then read it.
7. **Extend `dD.py`:** add part 2 solution and example test, update the header
   with part 2's big idea (say explicitly that it's for part 2), run it, show the answer and explain the big idea in your output.
8. **Submit part 2:** `conda run -n <ENV> python ../tools/submit.py YYYY D 2 <answer>`, report the result.
9. **Finish:** append the results as comments at the very end of `dD.py`:
   ```
   # Part 1 solution: <answer>
   # Part 2 solution: <answer>
   ```
   If part 2 takes longer than 5 seconds, also add timing around it (see `tools/timing.py`) and append a third comment:
   ```
   # Part 2 duration: <duration>
   ```
