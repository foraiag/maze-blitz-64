"""64-Maze Blitz solver (revised): fewest 4-directional steps from S to E per maze.

Reads the batch from the only file in /input (<id>.in) and writes one
answer per line to /output/<id>.out.  If /input is absent (local use),
reads stdin and writes stdout instead.

Two exact breadth-first searches, chosen per maze by shape:

* Bit-parallel BFS (open / random / room mazes): the whole grid is one
  Python int, one bit per cell, rows separated by the newline byte acting
  as a wall column.  Expanding a BFS layer is four shifts and an AND,
  done in C over the whole frontier at once.
* Per-cell BFS (corridor mazes: serpentine, spiral, perfect mazes):
  there the shortest path can be thousands of layers with a one-cell
  frontier, so layer-at-a-time bit work is wasted; a flat queue over a
  bytearray visits each open cell once in Python instead.

The choice uses the fraction of open cells with at least three open
neighbours (junctions), computed with a handful of bit operations:
corridor mazes score near zero, open mazes near one.
"""

import os
import sys

# translate() tables: open cells -> '1', everything else -> '0' (for
# int(..., 2)); walls/newlines -> 1, everything else -> 0 (for seen[]).
_t = bytearray(b"0" * 256)
_t[46] = _t[83] = _t[69] = 49  # '.' 'S' 'E' -> '1'
OPEN_TABLE = bytes(_t)
_t = bytearray(256)
_t[35] = _t[10] = 1  # '#' '\n' -> wall
WALL_TABLE = bytes(_t)
del _t


def solve(data):
    pos = data.find(b"\n")
    total = int(data[:pos])
    pos += 1
    answers = []
    append = answers.append
    for _ in range(total):
        space = data.find(b" ", pos)
        rows = int(data[pos:space])
        newline = data.find(b"\n", space)
        cols = int(data[space + 1:newline])
        start = newline + 1
        size = rows * (cols + 1)
        block = data[start:start + size]
        pos = start + size
        if block[-1:] != b"\n":
            block += b"\n"
        stride = cols + 1
        s = block.find(83)  # 'S'
        e = block.find(69)  # 'E'

        # One bit per cell; bit i is block[i].  The newline at the end of
        # each row is a 0 bit, so left/right shifts cannot wrap rows.
        open_mask = int(block.translate(OPEN_TABLE)[::-1], 2)
        open_count = open_mask.bit_count()
        # Cells with >= 3 open neighbours, from the four shifted masks.
        a = open_mask & (open_mask << 1)
        b = open_mask & (open_mask >> 1)
        c = open_mask & (open_mask << stride)
        d = open_mask & (open_mask >> stride)
        junctions = ((a & b & (c | d)) | (c & d & (a | b))).bit_count()

        if junctions * 8 < open_count:
            # Corridor maze: per-cell BFS on a wall-padded bytearray.
            pad = b"#" * stride
            seen = bytearray((pad + block + pad).translate(WALL_TABLE))
            s += stride
            e += stride
            seen[s] = 1
            queue = [s]
            head = 0
            dist = 0
            ans = -1
            while head < len(queue):
                dist += 1
                end = len(queue)
                while head < end:
                    i = queue[head]
                    head += 1
                    j = i - 1
                    if not seen[j]:
                        if j == e:
                            ans = dist
                            head = end = len(queue)
                            break
                        seen[j] = 1
                        queue.append(j)
                    j = i + 1
                    if not seen[j]:
                        if j == e:
                            ans = dist
                            head = end = len(queue)
                            break
                        seen[j] = 1
                        queue.append(j)
                    j = i - stride
                    if not seen[j]:
                        if j == e:
                            ans = dist
                            head = end = len(queue)
                            break
                        seen[j] = 1
                        queue.append(j)
                    j = i + stride
                    if not seen[j]:
                        if j == e:
                            ans = dist
                            head = end = len(queue)
                            break
                        seen[j] = 1
                        queue.append(j)
                if ans >= 0:
                    break
            append(str(ans))
        else:
            # Open maze: bit-parallel BFS, one layer per iteration.
            frontier = 1 << s
            target = 1 << e
            unvisited = open_mask ^ frontier
            # The target cannot be reached before the Manhattan distance,
            # and only at distances of the same parity.
            manhattan = abs(s // stride - e // stride) + abs(s % stride - e % stride)
            dist = 0
            ans = -1
            while frontier:
                nxt = ((frontier << 1) | (frontier >> 1)
                       | (frontier << stride) | (frontier >> stride)) & unvisited
                if not nxt:
                    break
                dist += 1
                if dist >= manhattan and (dist - manhattan) & 1 == 0 and nxt & target:
                    ans = dist
                    break
                unvisited ^= nxt
                frontier = nxt
            append(str(ans))
    return "\n".join(answers) + "\n"


def main():
    try:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as handle:
            data = handle.read()
        result = solve(data)
        with open("/output/" + name[:-3] + ".out", "w") as handle:
            handle.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
