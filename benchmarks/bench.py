"""Benchmark the solver on the bundled examples.

Usage:  python benchmarks/bench.py [--repeat N]
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from nonogram_solver import parse_puzzle, solve, verify  # noqa: E402

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat", type=int, default=5)
    args = parser.parse_args()

    print(f"{'puzzle':<18} {'size':<8} {'best ms':>9} {'work':>7} {'nodes':>6}")
    for name in sorted(os.listdir(EXAMPLES)):
        if not name.endswith(".txt"):
            continue
        with open(os.path.join(EXAMPLES, name), encoding="utf-8") as fh:
            puzzle = parse_puzzle(fh.read())
        best = None
        result = None
        for _ in range(args.repeat):
            start = time.perf_counter()
            result = solve(puzzle)
            elapsed = time.perf_counter() - start
            best = elapsed if best is None else min(best, elapsed)
        assert result is not None and result.solved and verify(puzzle, result.grid)
        size = f"{puzzle.width}x{puzzle.height}"
        print(
            f"{name:<18} {size:<8} {best * 1000:>9.2f} "
            f"{result.work:>7} {result.nodes:>6}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
