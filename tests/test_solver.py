"""Tests for the nonogram solver.

Runnable with pytest, or directly:  python tests/test_solver.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from nonogram_solver import (  # noqa: E402
    EMPTY,
    FILLED,
    UNKNOWN,
    Puzzle,
    clues_for_bitmap,
    format_grid,
    parse_puzzle,
    solve,
    solve_line,
    verify,
)

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")


def test_solve_line_forced_cells():
    # A run of 3 in a line of 5 forces the middle cell.
    assert solve_line([UNKNOWN] * 5, (3,)) == [
        UNKNOWN, UNKNOWN, FILLED, UNKNOWN, UNKNOWN,
    ]
    # A full line is forced everywhere.
    assert solve_line([UNKNOWN] * 4, (4,)) == [FILLED] * 4
    # An empty clue forces everything empty.
    assert solve_line([UNKNOWN] * 3, ()) == [EMPTY] * 3
    # Known cells constrain placements.
    assert solve_line([FILLED, UNKNOWN, UNKNOWN, UNKNOWN], (2,)) == [
        FILLED, FILLED, EMPTY, EMPTY,
    ]


def test_solve_line_contradiction():
    assert solve_line([FILLED, EMPTY, FILLED], (3,)) is None
    assert solve_line([EMPTY, EMPTY], (1,)) is None
    assert solve_line([FILLED], ()) is None


def test_parse_and_solve_heart():
    puzzle = parse_puzzle(
        "5 5\n1 1\n5\n5\n3\n1\n2\n4\n4\n4\n2\n"
    )
    result = solve(puzzle)
    assert result.solved
    assert verify(puzzle, result.grid)
    assert format_grid(result.grid).splitlines() == [
        ".#.#.", "#####", "#####", ".###.", "..#..",
    ]


def test_comments_and_empty_clues():
    puzzle = parse_puzzle("# demo\n3 2\n0\n3\n1\n1\n1\n")
    result = solve(puzzle)
    assert result.solved
    assert format_grid(result.grid).splitlines() == ["...", "###"]


def test_unsolvable_puzzle():
    # Row wants a filled cell, every column wants none.
    puzzle = Puzzle(rows=((1,),), cols=((), ()))
    result = solve(puzzle)
    assert not result.solved


def test_search_finds_solution_when_propagation_stalls():
    # Checkerboard: propagation alone deduces nothing.
    bitmap = ["#.#.", ".#.#", "#.#.", ".#.#"]
    puzzle = clues_for_bitmap(bitmap)
    result = solve(puzzle)
    assert result.solved
    assert verify(puzzle, result.grid)


def test_no_probe_mode_also_solves():
    bitmap = ["#.#.", ".#.#", "#.#.", ".#.#"]
    puzzle = clues_for_bitmap(bitmap)
    result = solve(puzzle, probe=False)
    assert result.solved
    assert verify(puzzle, result.grid)


def test_work_limit_is_respected():
    puzzle = clues_for_bitmap(["#.#.#.#.", ".#.#.#.#"] * 4)
    result = solve(puzzle, work_limit=5)
    assert not result.solved


def test_deterministic():
    puzzle = clues_for_bitmap(["#..#", "####", "#..#", ".##."])
    a, b = solve(puzzle), solve(puzzle)
    assert a.grid == b.grid and a.work == b.work and a.nodes == b.nodes


def test_examples_all_solve_and_verify():
    for name in sorted(os.listdir(EXAMPLES)):
        if not name.endswith(".txt"):
            continue
        with open(os.path.join(EXAMPLES, name), encoding="utf-8") as fh:
            puzzle = parse_puzzle(fh.read())
        result = solve(puzzle)
        assert result.solved, name
        assert verify(puzzle, result.grid), name


def test_invalid_clue_rejected():
    try:
        Puzzle(rows=((0,),), cols=((1,),))
    except ValueError:
        pass
    else:
        raise AssertionError("zero run length should be rejected")


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except Exception as exc:  # noqa: BLE001
                failures += 1
                print(f"FAIL {name}: {exc!r}")
    raise SystemExit(1 if failures else 0)
