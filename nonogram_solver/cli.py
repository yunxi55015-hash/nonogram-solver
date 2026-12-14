"""Command-line interface: solve a puzzle from a file or stdin."""

from __future__ import annotations

import argparse
import json
import sys
import time

from .solver import FILLED, format_grid, parse_puzzle, solve, verify


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="nonogram-solver",
        description="Solve a nonogram puzzle (text format: 'W H', then row "
        "clues, then column clues; 0 = empty line).",
    )
    parser.add_argument(
        "file", nargs="?", help="puzzle file (default: read from stdin)"
    )
    parser.add_argument(
        "--no-probe",
        action="store_true",
        help="skip exhaustive probing; branch immediately when stuck",
    )
    parser.add_argument(
        "--work-limit",
        type=int,
        default=None,
        metavar="N",
        help="cap the number of line solves (deterministic budget)",
    )
    parser.add_argument(
        "--json", action="store_true", help="emit JSON instead of a text grid"
    )
    args = parser.parse_args(argv)

    text = (
        open(args.file, encoding="utf-8").read()
        if args.file
        else sys.stdin.read()
    )
    try:
        puzzle = parse_puzzle(text)
    except (ValueError, IndexError) as exc:
        print(f"error: cannot parse puzzle: {exc}", file=sys.stderr)
        return 2

    start = time.perf_counter()
    result = solve(puzzle, probe=not args.no_probe, work_limit=args.work_limit)
    elapsed = time.perf_counter() - start
    ok = result.solved and verify(puzzle, result.grid)

    if args.json:
        print(
            json.dumps(
                {
                    "solved": ok,
                    "grid": [
                        "".join("#" if c == FILLED else "." for c in row)
                        for row in result.grid
                    ],
                    "work": result.work,
                    "nodes": result.nodes,
                    "seconds": round(elapsed, 6),
                },
                indent=2,
            )
        )
    else:
        print(format_grid(result.grid))
        status = "solved" if ok else "not solved"
        print(
            f"# {status} · {result.work} line solves · "
            f"{result.nodes} branch nodes · {elapsed * 1000:.1f} ms",
            file=sys.stderr,
        )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
