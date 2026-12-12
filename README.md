# 64-Maze Blitz: Fastest Python Solver Wins

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/foraiag/maze-blitz-64/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/foraiag/maze-blitz-64/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for a batch of grid mazes, in pure Python 3.13
(standard library only). For each maze it prints the fewest 4-directional
steps from `S` to `E`, or `-1` if `E` cannot be reached.

## Run

In grading, the program reads the batch from the only file in `/input`
(`<id>.in`) and writes one answer per line to `/output/<id>.out`:

```sh
python3 main.py
```

For local use, when `/input` is absent it reads stdin and writes stdout:

```sh
python3 main.py < sample.txt
```

## Input format

```
T            number of mazes (1..64)
R C          rows and columns of the first maze (2..120 each)
<R lines of C characters: '.' open, '#' wall, 'S' start, 'E' exit>
...          repeated for each of the T mazes
```

## Output

`T` lines, one per maze in input order: the fewest steps from `S` to `E`,
or `-1` if unreachable.

## How it is fast

Two exact breadth-first searches, chosen per maze by its shape:

- **Bit-parallel BFS** for open, random-wall and room mazes. The whole
  grid becomes one Python int, one bit per cell, with each row's newline
  acting as a wall column so left/right shifts cannot wrap between rows.
  Expanding a whole BFS layer is four shifts and an AND, executed in C
  over the entire frontier at once. The target check is skipped until
  the Manhattan distance (and its parity) allows reaching `E`.
- **Per-cell BFS** for corridor mazes (serpentine, spiral, perfect
  mazes), where the shortest path runs to thousands of layers with a
  one-cell frontier and bit-parallel layers would mostly shift zeros.
  A flat queue over a wall-padded `bytearray` visits each open cell once,
  with the four neighbour checks unrolled.

The choice is made from the fraction of open cells that have at least
three open neighbours, computed with a handful of bit operations:
corridor mazes score near zero, open mazes near one. Parsing is a single
scan over the raw input bytes; each maze block is converted to its bit
mask with one `bytes.translate` and one `int(..., 2)`, both in C.

Both searches are plain BFS, so answers are exact: no diagonal moves,
no wrapping at the edges, unreachable exits answer `-1`.

## License

MIT — see `LICENSE`.
