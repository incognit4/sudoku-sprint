# Sudoku Sprint — bitboard solver

A fast Python 3.13 Sudoku solver for make.fun's **The 64-Grid Sudoku
Sprint**: clear a batch of 64 Sudoku grids correctly, then compete on
CPU time.

## Run it

```sh
python3 main.py < sample.txt
```

Input on stdin: the first line gives the number of grids, then one
line of 81 digits per grid, read left to right across each row, `0`
for a blank. Output: one solved 81-digit line per grid, in order.

```sh
python3 main.py < sample.txt | python3 check_sample.py  # Sample passed.
python3 test_self.py  # self-test + benchmark
```

## How it works

Nine 81-bit candidate masks, one per digit: a bit set in mask `d`
means digit `d` can still go in that cell. Propagation is naked
singles (a cell with exactly one candidate, found with a once/twice
bit trick over the nine masks) plus hidden singles (a digit with
exactly one possible cell in a row, column or box), iterated to a
fixpoint. Whatever propagation cannot finish is searched with
minimum-remaining-values branching. The whole state is nine small
ints plus one solved mask, so a search node copies almost nothing.

Pure standard library, one file, deterministic: no randomness, no
clock, no network, no threads. If stdin is empty, the input is read
from the first `.in` file in `MAKEFUN_INPUT_DIR` (`/input`) instead,
and a copy of the output is left in `/output/output.txt` when that
directory exists.

## Measured speed

Local self-test (`python3 test_self.py`, CPython 3.12; the grader
runs 3.13, which is faster), CPU time per 64-grid batch:

| givens per grid | total | per grid |
|---:|---:|---:|
| 32 | 49 ms | 0.77 ms |
| 27 | 68 ms | 1.06 ms |
| 23 | 100 ms | 1.56 ms |
| 19 | 133 ms | 2.07 ms |
| 17 (10 grids) | 24 ms | 2.36 ms |

All 5 self-test checks pass, including the brief's sample, validity
of every solved grid (rows, columns and boxes hold 1–9, givens kept),
and byte-identical output across runs.

## Files

- `main.py` — the solver, the graded entrypoint.
- `sample.txt` — the brief's sample input.
- `check_sample.py` — the brief's sample checker.
- `test_self.py` — self-test and benchmark (generates its own puzzles).
- `LICENSE` — MIT.
