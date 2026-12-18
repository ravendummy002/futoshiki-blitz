#!/usr/bin/env python3
"""Futoshiki Blitz: fastest inequality grid solver.

Reads a batch of Futoshiki puzzles and writes the solved grids.
Grading mode: reads /input/<id>.in, writes /output/<id>.out.
Local mode: reads stdin, writes stdout.

Solver: bitmask domains (bit v-1 set means value v is still possible),
queue-driven constraint propagation (singleton peer elimination plus
inequality bound pruning), hidden-single scans over row/column units,
and MRV backtracking with degree tie-breaking.
"""

import os
import sys

# ---- Precomputed mask tables for all 8-bit domains (values 1..8) ----
POP = [0] * 256
VALS = [()] * 256
MINV = [0] * 256
MAXV = [0] * 256
for _m in range(256):
    _vs = tuple(v for v in range(1, 9) if _m >> (v - 1) & 1)
    VALS[_m] = _vs
    POP[_m] = len(_vs)
    if _vs:
        MINV[_m] = _vs[0]
        MAXV[_m] = _vs[-1]

# LOW[k]: bits for values < k ; HIGH[k]: bits for values > k
LOW = [0] * 10
HIGH = [0] * 10
for _k in range(10):
    LOW[_k] = (1 << (_k - 1)) - 1 if _k >= 1 else 0
    HIGH[_k] = 0xFF ^ ((1 << _k) - 1) if _k <= 8 else 0

# ---- Per-N structure cache: peers, units, base degree ----
_CACHE = {}


def structures(n):
    got = _CACHE.get(n)
    if got is not None:
        return got
    peers = []
    for r in range(n):
        for c in range(n):
            ps = []
            for cc in range(n):
                if cc != c:
                    ps.append(r * n + cc)
            for rr in range(n):
                if rr != r:
                    ps.append(rr * n + c)
            peers.append(tuple(ps))
    units = []
    for r in range(n):
        units.append(tuple(r * n + c for c in range(n)))
    for c in range(n):
        units.append(tuple(r * n + c for r in range(n)))
    got = (peers, units)
    _CACHE[n] = got
    return got


def propagate(dom, queue, peers, lt, gt, m):
    """Drain the changed-cell queue. Returns False on contradiction.

    lt[c]: cells that must be greater than c (c < other).
    gt[c]: cells that must be smaller than c (other < c).
    """
    inq = bytearray(m)
    stack = []
    for c in queue:
        if not inq[c]:
            inq[c] = 1
            stack.append(c)
    pop = POP
    minv = MINV
    maxv = MAXV
    low = LOW
    high = HIGH
    while stack:
        c = stack.pop()
        inq[c] = 0
        d = dom[c]
        if d == 0:
            return False
        if pop[d] == 1:
            nd_bit = ~d
            for p in peers[c]:
                pd = dom[p]
                if pd & d:
                    pd &= nd_bit
                    if pd == 0:
                        return False
                    dom[p] = pd
                    if not inq[p]:
                        inq[p] = 1
                        stack.append(p)
        # c < b  =>  b must exceed min(c)
        keep = high[minv[d]]
        for b in lt[c]:
            bd = dom[b]
            nb = bd & keep
            if nb != bd:
                if nb == 0:
                    return False
                dom[b] = nb
                if not inq[b]:
                    inq[b] = 1
                    stack.append(b)
        # a < c  =>  a must stay below max(c)
        keep = low[maxv[d]]
        for a in gt[c]:
            ad = dom[a]
            na = ad & keep
            if na != ad:
                if na == 0:
                    return False
                dom[a] = na
                if not inq[a]:
                    inq[a] = 1
                    stack.append(a)
    return True


def hidden_singles(dom, units, n):
    """One scan over all units. Returns (ok, changed_cells).

    A value that fits in exactly one cell of a unit is assigned there.
    A value that fits nowhere in a unit is a contradiction.
    """
    pop = POP
    vals = VALS
    changed = []
    for unit in units:
        counts = [0] * (n + 1)
        where = [-1] * (n + 1)
        for cell in unit:
            for v in vals[dom[cell]]:
                counts[v] += 1
                where[v] = cell
        for v in range(1, n + 1):
            cnt = counts[v]
            if cnt == 0:
                return False, changed
            if cnt == 1:
                cell = where[v]
                bit = 1 << (v - 1)
                d = dom[cell]
                if d != bit and d & bit and pop[d] > 1:
                    dom[cell] = bit
                    changed.append(cell)
    return True, changed


def search(dom, queue, peers, units, lt, gt, degree, n, m):
    """Propagate to fixpoint, then branch on the MRV cell."""
    pop = POP
    while True:
        if not propagate(dom, queue, peers, lt, gt, m):
            return None
        ok, changed = hidden_singles(dom, units, n)
        if not ok:
            return None
        if not changed:
            break
        queue = changed
    # Pick smallest domain > 1, tie-break on highest degree.
    best = -1
    best_pop = 9
    best_deg = -1
    for c in range(m):
        pc = pop[dom[c]]
        if 1 < pc < best_pop or (pc == best_pop and degree[c] > best_deg):
            if pc > 1:
                best = c
                best_pop = pc
                best_deg = degree[c]
                if pc == 2 and degree[c] >= 2 * (n - 1):
                    pass  # keep scanning for a higher-degree 2
    if best < 0:
        return dom
    for v in VALS[dom[best]]:
        nd = dom[:]
        nd[best] = 1 << (v - 1)
        got = search(nd, [best], peers, units, lt, gt, degree, n, m)
        if got is not None:
            return got
    return None


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        full = (1 << n) - 1
        dom = [full] * m
        for i in range(m):
            g = nums[pos + i]
            if g:
                dom[i] = 1 << (g - 1)
        pos += m
        lt = [[] for _ in range(m)]
        gt = [[] for _ in range(m)]
        for _ in range(k):
            r1 = nums[pos]
            c1 = nums[pos + 1]
            r2 = nums[pos + 2]
            c2 = nums[pos + 3]
            pos += 4
            a = r1 * n + c1
            b = r2 * n + c2
            lt[a].append(b)
            gt[b].append(a)
        peers, units = structures(n)
        degree = [len(peers[c]) + len(lt[c]) + len(gt[c]) for c in range(m)]
        solved = search(dom, list(range(m)), peers, units, lt, gt,
                        degree, n, m)
        if solved is None:
            solved = dom  # guaranteed unique solution; defensive fallback
        for r in range(n):
            base = r * n
            out_lines.append(" ".join(
                str(MINV[solved[base + c]]) for c in range(n)))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = "/input"
    files = []
    if os.path.isdir(in_dir):
        files = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    if files:
        os.makedirs("/output", exist_ok=True)
        for name in files:
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            result = solve_batch(data)
            out_name = name[:-3] + ".out"
            with open(os.path.join("/output", out_name), "w") as fh:
                fh.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
