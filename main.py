"""Sliding 15-Puzzle Blitz: fastest exact solver (build-only entry).

Reads every board of one test file and writes the minimum number of
single-tile slides for each board, one number per line, in file order.

Method: A* search with an exact (admissible) heuristic from three
additive pattern databases (disjoint pattern databases, 5 tiles each:
{1..5}, {6..10}, {11..15}).  Each table stores, for every arrangement
of its five tiles, the fewest moves that bring those tiles home when
the blank and the other tiles are ignored; the three values are added.
Because the groups share no tile, the sum never overshoots the true
optimum, so the first solution A* pops is proven optimal: A* expands
states in order of g + h and h never overestimates, therefore no
shorter solution can exist once the goal is popped.

The tables were computed offline (breadth-first search over the
abstract pattern space, 524,160 arrangements per table) and are shipped
in tables.txt as zlib-deflated base64 text (one line per table).  They
are loaded once per run, however many boards the file holds.

Input/output follow the competition harness: the run reads the single
file in MAKEFUN_INPUT_DIR (falling back to /input) and writes the
answers to MAKEFUN_OUTPUT_DIR (falling back to /output), using the
same <id>.  When no input directory exists (local smoke test), the
program reads boards from standard input and prints answers to
standard output instead.

Standard library only. Deterministic: heap ties break on the board
code, so two runs write identical bytes.
"""

import base64
import heapq
import os
import sys
import zlib

# Groups of tiles for the three additive pattern databases.
GROUPS = ((1, 2, 3, 4, 5), (6, 7, 8, 9, 10), (11, 12, 13, 14, 15))
# Which group each tile (1..15) belongs to.
GROUP_OF = [0] * 16
for _gi, _g in enumerate(GROUPS):
    for _t in _g:
        GROUP_OF[_t] = _gi

# Neighbour cells of each of the 16 cells (row-major 4x4 board).
NBR = []
for _c in range(16):
    _r, _col = _c // 4, _c % 4
    _ns = []
    if _r > 0:
        _ns.append(_c - 4)
    if _r < 3:
        _ns.append(_c + 4)
    if _col > 0:
        _ns.append(_c - 1)
    if _col < 3:
        _ns.append(_c + 1)
    NBR.append(tuple(_ns))

# Solved board as a 64-bit code: 4 bits per cell, cell 0 in the low bits.
GOAL_CODE = 0
for _cell in range(15):
    GOAL_CODE |= (_cell + 1) << (4 * _cell)


def load_tables():
    """Load the three pattern tables shipped in tables.txt."""
    here = os.path.dirname(os.path.abspath(__file__))
    tabs = []
    with open(os.path.join(here, "tables.txt"), "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                tabs.append(zlib.decompress(base64.b64decode(line)))
    if len(tabs) != 3:
        raise ValueError("tables.txt must hold exactly 3 tables")
    return tabs


TABLES = load_tables()


def group_index(pos, gi):
    """Base-16 index of group gi's tiles in the position array."""
    g = GROUPS[gi]
    return (
        pos[g[0]]
        | (pos[g[1]] << 4)
        | (pos[g[2]] << 8)
        | (pos[g[3]] << 12)
        | (pos[g[4]] << 16)
    )


def heuristic(pos):
    """Additive pattern-database heuristic for a position array."""
    return (
        TABLES[0][group_index(pos, 0)]
        + TABLES[1][group_index(pos, 1)]
        + TABLES[2][group_index(pos, 2)]
    )


def solve_board(board):
    """Return the optimal number of moves for one 16-cell board."""
    pos = [0] * 16
    code = 0
    for cell, tile in enumerate(board):
        pos[tile] = cell
        code |= tile << (4 * cell)
    if code == GOAL_CODE:
        return 0
    blank = pos[0]
    h0 = heuristic(pos)
    idx = (
        group_index(pos, 0),
        group_index(pos, 1),
        group_index(pos, 2),
    )
    # Heap entries: (f, -g, code, blank, pos-bytes, h, idx-triple, prev-tile).
    # -g breaks f-ties deepest-first; code breaks the rest deterministically.
    start_pos = bytes(pos)
    heap = [(h0, 0, code, blank, start_pos, h0, idx, -1)]
    best = {code: 0}
    nbr = NBR
    t0, t1, t2 = TABLES
    groups = GROUPS
    group_of = GROUP_OF
    heappush = heapq.heappush
    heappop = heapq.heappop
    best_get = best.get
    while heap:
        f, negg, code, blank, pos_b, h, idx, prev = heappop(heap)
        g = -negg
        if best_get(code, 1 << 30) < g:
            continue
        if code == GOAL_CODE:
            return g
        ng = g + 1
        for nb in nbr[blank]:
            tile = (code >> (4 * nb)) & 15
            if tile == prev:
                continue
            ncode = code ^ (tile << (4 * nb)) ^ (tile << (4 * blank))
            if best_get(ncode, 1 << 30) <= ng:
                continue
            gi = group_of[tile]
            npos = bytearray(pos_b)
            npos[tile] = blank
            npos[0] = nb
            gidx = groups[gi]
            nidx_val = (
                npos[gidx[0]]
                | (npos[gidx[1]] << 4)
                | (npos[gidx[2]] << 8)
                | (npos[gidx[3]] << 12)
                | (npos[gidx[4]] << 16)
            )
            tab = t0 if gi == 0 else (t1 if gi == 1 else t2)
            nh = h - tab[idx[gi]] + tab[nidx_val]
            if gi == 0:
                nidx = (nidx_val, idx[1], idx[2])
            elif gi == 1:
                nidx = (idx[0], nidx_val, idx[2])
            else:
                nidx = (idx[0], idx[1], nidx_val)
            best[ncode] = ng
            heappush(
                heap, (ng + nh, -ng, ncode, nb, bytes(npos), nh, nidx, tile)
            )
    raise ValueError("unsolvable board")


def read_boards(path):
    """Read all boards (16 integers each) from a test input file."""
    with open(path, "r", encoding="utf-8") as fh:
        nums = [int(x) for x in fh.read().split()]
    if not nums or len(nums) % 16:
        raise ValueError("input must hold a whole number of 16-cell boards")
    return [nums[i : i + 16] for i in range(0, len(nums), 16)]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(in_dir) and os.listdir(in_dir):
        in_file = os.path.join(in_dir, sorted(os.listdir(in_dir))[0])
        out_name = os.path.basename(in_file)
        if out_name.endswith(".in"):
            out_name = out_name[:-3] + ".out"
        boards = read_boards(in_file)
        answers = [str(solve_board(b)) for b in boards]
        os.makedirs(out_dir, exist_ok=True)
        with open(
            os.path.join(out_dir, out_name), "w", encoding="utf-8"
        ) as fh:
            fh.write("\n".join(answers) + "\n")
    else:
        # Local smoke test: boards on stdin, answers on stdout.
        nums = [int(x) for x in sys.stdin.read().split()]
        if not nums or len(nums) % 16:
            raise ValueError("input must hold a whole number of 16-cell boards")
        boards = [nums[i : i + 16] for i in range(0, len(nums), 16)]
        for b in boards:
            print(solve_board(b))


if __name__ == "__main__":
    main()
