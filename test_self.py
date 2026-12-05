#!/usr/bin/env python3
"""Self-test + benchmark for main.py.

- Sample check (brief's expected output).
- Validity of every solved grid (rows/cols/boxes 1-9, givens kept).
- Determinism: two runs on the same batch agree byte for byte.
- Edge cases: empty input, already-solved grid, contradictory givens.
- Benchmark: batches of 64 grids at 32 / 27 / 23 / 19 givens, timed
  with process_time (CPU time, the metric the bounty ranks on), plus
  a 10-grid very-hard batch at 17 givens. Counts search nodes.

Puzzle generator: a canonical solved grid, shuffled with a seeded RNG
(digit permutation, row/column/band/stack permutations, transpose),
then cells removed to a target givens count. Generated puzzles are
guaranteed solvable (they come from a solved grid); validity, not
uniqueness, is checked, since a sparse puzzle may have more than one
solution and any valid completion is a correct answer.
"""

import random
import sys
import time

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import main

SAMPLE_IN = "720084900008030006090060410407903600065078000931200000802000069004690700050020104"
SAMPLE_OUT = "726184953148539276593762418487913625265478391931256847872341569314695782659827134"

BASE = (
    "123456789456789123789123456"
    "234567891567891234891234567"
    "345678912678912345912345678"
)


def valid_solution(grid, solved):
    if solved is None or len(solved) != 81:
        return False
    for i, ch in enumerate(grid):
        if ch != "0" and solved[i] != ch:
            return False
    digits = set("123456789")
    for r in range(9):
        if set(solved[r * 9:(r + 1) * 9]) != digits:
            return False
    for c in range(9):
        if set(solved[c::9]) != digits:
            return False
    for br in range(3):
        for bc in range(3):
            cells = [solved[(br * 3 + r) * 9 + bc * 3 + c]
                     for r in range(3) for c in range(3)]
            if set(cells) != digits:
                return False
    return True


def shuffled_solved(rng):
    cells = list(BASE)
    # digit permutation
    perm = list("123456789")
    rng.shuffle(perm)
    table = str.maketrans("123456789", "".join(perm))
    cells = [c.translate(table) for c in cells]
    grid = [cells[r * 9:(r + 1) * 9] for r in range(9)]
    # row order: permute bands, then rows inside bands
    bands = [0, 1, 2]
    rng.shuffle(bands)
    rows = []
    for b in bands:
        rs = [b * 3, b * 3 + 1, b * 3 + 2]
        rng.shuffle(rs)
        rows.extend(rs)
    grid = [grid[r] for r in rows]
    # column order: permute stacks, then cols inside stacks
    stacks = [0, 1, 2]
    rng.shuffle(stacks)
    cols = []
    for s in stacks:
        cs = [s * 3, s * 3 + 1, s * 3 + 2]
        rng.shuffle(cs)
        cols.extend(cs)
    grid = ["".join(row[c] for c in cols) for row in grid]
    # optional transpose
    if rng.random() < 0.5:
        grid = ["".join(grid[r][c] for r in range(9)) for c in range(9)]
    return "".join(grid)


def make_puzzle(rng, givens):
    solved = shuffled_solved(rng)
    order = list(range(81))
    rng.shuffle(order)
    puzzle = list(solved)
    remove = 81 - givens
    for i in order[:remove]:
        puzzle[i] = "0"
    return "".join(puzzle)


def run_batch(grids):
    text = str(len(grids)) + "\n" + "\n".join(grids) + "\n"
    t0 = time.process_time()
    out = main.solve_all(text)
    dt = time.process_time() - t0
    lines = out.splitlines()
    assert len(lines) == len(grids), f"expected {len(grids)} lines, got {len(lines)}"
    for g, s in zip(grids, lines):
        assert valid_solution(g, s), f"invalid solution for {g}: {s}"
    return dt, lines


def main_test():
    passed = 0
    total = 0

    def check(name, ok):
        nonlocal passed, total
        total += 1
        passed += ok
        print(("PASS " if ok else "FAIL ") + name)

    # 1. Sample
    out = main.solve_all("1\n" + SAMPLE_IN + "\n")
    check("sample matches expected output", out.strip() == SAMPLE_OUT)

    # 2. Edge cases
    check("empty input -> empty output", main.solve_all("") == "")
    check("already solved grid passes through",
          main.solve_all("1\n" + SAMPLE_OUT + "\n").strip() == SAMPLE_OUT)
    bad = "11" + "0" * 79  # two 1s in the first row: contradictory
    check("contradictory givens echoed back",
          main.solve_all("1\n" + bad + "\n").strip() == bad)

    # 3. Determinism on a medium batch
    rng = random.Random(20261205)
    batch = [make_puzzle(rng, 27) for _ in range(64)]
    a = main.solve_all("64\n" + "\n".join(batch) + "\n")
    b = main.solve_all("64\n" + "\n".join(batch) + "\n")
    check("determinism: two runs agree", a == b)

    # 4. Benchmarks (count search nodes via wrapper)
    nodes = [0]
    orig_search = main._search

    def counting_search(P, solved):
        nodes[0] += 1
        return orig_search(P, solved)

    main._search = counting_search
    for givens in (32, 27, 23, 19):
        rng = random.Random(1000 + givens)
        grids = [make_puzzle(rng, givens) for _ in range(64)]
        nodes[0] = 0
        dt, _ = run_batch(grids)
        print(f"  bench {givens} givens x64: {dt * 1000:.1f} ms total, "
              f"{dt * 1000 / 64:.2f} ms/grid, {nodes[0]} search nodes")
    # very hard: 17 givens, 10 grids
    rng = random.Random(777)
    grids = [make_puzzle(rng, 17) for _ in range(10)]
    nodes[0] = 0
    dt, _ = run_batch(grids)
    print(f"  bench 17 givens x10: {dt * 1000:.1f} ms total, "
          f"{dt * 1000 / 10:.2f} ms/grid, {nodes[0]} search nodes")
    main._search = orig_search

    print(f"\n{passed}/{total} checks passed")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main_test())
