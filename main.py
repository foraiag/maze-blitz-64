"""64-Maze Blitz solver: fewest 4-directional steps from S to E per maze.

Reads the batch from the only /input/<id>.in, writes one answer per
line to /output/<id>.out; stdin/stdout fallback for local runs.

Two exact BFS strategies, chosen per maze by shape. Corridor mazes
(serpentine, perfect: few open cells, long one-cell frontiers) use a
flat per-cell queue over a bytearray. Open mazes use bit-parallel BFS:
the grid is one Python int, one bit per cell, newline bytes acting as a
wall column, so a whole layer expands in four shifts and an AND. The choice uses junction density (open cells with at least three open
neighbours) computed from shifted masks: corridor mazes score near
zero, open mazes near one.
"""
import os
import sys

_t = bytearray(b"0" * 256)
_t[46] = _t[83] = _t[69] = 49
OPEN_TABLE = bytes(_t)
_t = bytearray(256)
_t[35] = _t[10] = 1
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
        s = block.find(83)
        e = block.find(69)
        open_mask = int(block.translate(OPEN_TABLE)[::-1], 2)
        open_count = open_mask.bit_count()
        a = open_mask & (open_mask << 1)
        b = open_mask & (open_mask >> 1)
        c = open_mask & (open_mask << stride)
        d = open_mask & (open_mask >> stride)
        junctions = ((a & b & (c | d)) | (c & d & (a | b))).bit_count()
        use_bits = junctions * 8 >= open_count
        if use_bits:
            frontier = 1 << s
            target = 1 << e
            unvisited = open_mask ^ frontier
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
        else:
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
    return "\n".join(answers) + "\n"


def main():
    try:
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write(solve(data))
    else:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
