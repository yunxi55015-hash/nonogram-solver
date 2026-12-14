# nonogram-solver

An exact solver for [nonogram](https://en.wikipedia.org/wiki/Nonogram)
(picross / griddlers) puzzles, in pure Python — standard library only,
no dependencies.

Most published puzzles are solved by pure logical deduction, with no
guessing. Harder ones fall to exhaustive probing and a small amount of
search. The solver is fully deterministic: same input, same output, same
amount of work, on any machine.

## How it works

Three layers, each exact:

1. **Line solving (forward/backward DP).** For one row or column, a
   dynamic program over the clue blocks computes which cells are filled
   in *every* placement consistent with the clue and the cells already
   known, which are empty in every placement, and which are still
   ambiguous. This extracts every deduction a single line can make —
   unlike the common "overlap" heuristic, nothing is missed.
2. **Propagation to a fixed point.** Whenever a line changes, the
   crossing lines are re-solved, until nothing changes. Well-posed
   newspaper-style puzzles usually finish here.
3. **Probing + depth-first search.** If propagation stalls, every unknown
   cell is tentatively set both ways and propagated: a contradiction
   rules that value out, and cells both trials agree on are kept. This
   repeats until stable; anything still ambiguous is resolved by
   branching on the cell in the most-constrained line and recursing.

Budgets are counted in *line solves* ("work units"), never wall-clock
time, so a work limit means the same thing everywhere.

## Usage

### Command line

```console
$ python -m nonogram_solver examples/heart-5x5.txt
.#.#.
#####
#####
.###.
..#..
# solved · 15 line solves · 0 branch nodes · 0.3 ms
```

With no file argument the puzzle is read from stdin. Options:
`--no-probe` (skip probing, branch immediately), `--work-limit N`
(deterministic budget), `--json` (machine-readable output).

### Puzzle format

```
<width> <height>
<row clue 1>        one line per row, space-separated run lengths
...
<column clue 1>     one line per column
...
```

A clue line of `0` means the line is entirely empty. Lines starting
with `#` are comments. See [`examples/`](examples/).

### Library

```python
from nonogram_solver import parse_puzzle, solve, format_grid, verify

puzzle = parse_puzzle(open("examples/house-15x15.txt").read())
result = solve(puzzle)
assert result.solved and verify(puzzle, result.grid)
print(format_grid(result.grid))
print(result.work, "line solves,", result.nodes, "branch nodes")
```

You can also build a puzzle from a picture with `clues_for_bitmap`,
solve a single line with `solve_line`, or cap the effort with
`solve(puzzle, work_limit=10000)`.

## Benchmarks

Best of 5 runs, CPython 3.12, single core (`python benchmarks/bench.py`):

| Puzzle | Size | Time | Line solves | Branch nodes |
|---|---|---:|---:|---:|
| heart-5x5 | 5×5 | 0.18 ms | 15 | 0 |
| cat-10x10 | 10×10 | 4.59 ms | 175 | 2 |
| house-15x15 | 15×15 | 1.61 ms | 50 | 0 |
| ring-25x25 | 25×25 | 36.69 ms | 540 | 0 |
| checker-8x8 | 8×8 | 121.65 ms | 3085 | 1 |

The checkerboard is the pathological case: every clue is `1 1 1 1`, so
propagation deduces nothing and probing does all the work. It is
included on purpose — try `--no-probe` on it to see the trade-off.

## Tests

```console
$ python tests/test_solver.py     # no pytest needed
$ python -m pytest                # also works
```

## Install

```console
$ pip install .        # provides the `nonogram-solver` command
```

Or just copy the `nonogram_solver/` package — it has no dependencies.
Requires Python 3.9+.

## License

MIT © xike. See [LICENSE](LICENSE).

---

## 中文说明

一个精确的数织（Nonogram / Picross）求解器，纯 Python 标准库实现，
零依赖。算法分三层：

1. **单行精确求解**：用前向/后向动态规划算出每一行（列）中被线索
   强制填满、强制留空、或仍不确定的格子，不遗漏任何单行推理。
2. **传播到不动点**：某行变化就重算交叉的列，直到不再变化。
   大多数正式出版的题目在这一步就解完了，无需猜测。
3. **穷举试探 + 深度优先搜索**：传播停滞时，对每个未知格分别试填
   两种值并传播，矛盾则排除该值，两次试探一致的格子直接确定；
   仍有歧义时选约束最紧的格子分支递归。

求解过程完全确定性：不使用随机数，预算按「行求解次数」计数而非
时间，任何机器上结果一致。

用法：`python -m nonogram_solver examples/heart-5x5.txt`，题目格式
见上文与 `examples/` 目录。测试：`python tests/test_solver.py`。
