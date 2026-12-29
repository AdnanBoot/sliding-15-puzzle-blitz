# Sliding 15-Puzzle Blitz: Fastest Solver

[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/AdnanBoot/sliding-15-puzzle-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/AdnanBoot/sliding-15-puzzle-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Exact optimal solver for the 4x4 sliding 15-puzzle, written in Python
(standard library only). Given a file of boards (4 lines of 4 numbers
each), it writes the minimum number of single-tile slides for every
board, one number per line, in file order.

## Method

A\* search with an exact (admissible) heuristic from three additive
pattern databases (disjoint pattern databases, 5 tiles each: {1..5},
{6..10}, {11..15}). Each table stores, for every arrangement of its
five tiles, the fewest moves that bring those tiles home when the
blank and the other tiles are ignored; the three values are added.
Because the groups share no tile, the sum never overshoots the true
optimum, so the first solution A\* pops is proven optimal.

The tables were computed offline by breadth-first search over the
abstract pattern space (524,160 arrangements per table) and are shipped
in `tables.txt` as zlib-deflated base64 text (one line per table).
They are loaded once per run, however many boards the file holds.

## Local test

```sh
printf '2 3 7 4\n1 5 0 8\n9 6 10 12\n13 14 11 15\n' | python3 main.py
# 9
```

With the kit's harness directories:

```sh
MAKEFUN_INPUT_DIR=<dir with <id>.in> MAKEFUN_OUTPUT_DIR=<dir> python3 -P -s main.py
```

## Verification (local, Python 3.12)

All seven public example files match the kit's reference outputs
byte-for-byte (`ex1-brief`, `ex2-near`, `p1`–`p5-practice`); two runs
of `p5-longest` produce identical bytes (sha256
`078bb06593ce18b623bdc09b197d0fbd185822d13328b850669158a9663456b9`,
the same digest the kit lists for its reference).

Known limit: the blank-free pattern databases are weaker than the
reference's tables, so whole-file runs take 7–28 s on this machine —
above the competition's 1.92 s per-file cap on the hardest practice
files. Answers are exact; speed is the open improvement, not
correctness.

## Files

- `main.py` — the entrypoint (A\* + pattern-database heuristic).
- `tables.txt` — the three precomputed pattern tables (base64 text).
- `LICENSE` — MIT.
