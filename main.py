from os import environ, listdir
from sys import stdin, stdout

# masks of values strictly below / above a value (bit v-1 stands for value v)
BELOW = [0, 0, 1, 3, 7, 15, 31, 63, 127]
ABOVE = [0, 254, 252, 248, 240, 224, 192, 128, 0]
# per-mask tables: smallest value, largest value, candidate count
LO = [0] + [(d & -d).bit_length() for d in range(1, 256)]
HI = [d.bit_length() for d in range(256)]
POP = [d.bit_count() for d in range(256)]
CACHE = {}


def tables(n):
    t = CACHE.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                peers.append(tuple(
                    [r * n + x for x in range(n) if x != c] +
                    [x * n + c for x in range(n) if x != r]))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        cell_units = [(i // n, n + i % n) for i in range(n * n)]
        t = (peers, units, cell_units)
        CACHE[n] = t
    return t


def solve(n, givens, edges):
    """givens: list of n*n ints; edges: list of (smaller, larger) cell ids."""
    m = n * n
    full = (1 << n) - 1
    peers, units, cell_units = tables(n)
    # adjacency: for cell i, entries (other, i_is_smaller)
    adj = [[] for _ in range(m)]
    for a, b in edges:
        adj[a].append((b, 1))
        adj[b].append((a, 0))
    dom0 = [full] * m
    for i, g in enumerate(givens):
        if g:
            dom0[i] = 1 << (g - 1)

    def propagate(dom, stack, ustack):
        inq = bytearray(m)
        for i in stack:
            inq[i] = 1
        uinq = bytearray(2 * n)
        for u in ustack:
            uinq[u] = 1
        spush = stack.append
        upush = ustack.append
        lo_t, hi_t = LO, HI
        peers_l, adj_l, units_l, cu_l = peers, adj, units, cell_units
        above_l, below_l = ABOVE, BELOW
        while stack or ustack:
            while stack:
                i = stack.pop()
                inq[i] = 0
                d = dom[i]
                if not d:
                    return False
                if d & (d - 1) == 0:  # singleton: clear from row/column
                    keep = ~d
                    for p in peers_l[i]:
                        pd = dom[p]
                        if pd & d:
                            nd = pd & keep
                            if not nd:
                                return False
                            dom[p] = nd
                            if not inq[p] and (nd & (nd - 1) == 0 or
                                               lo_t[nd] != lo_t[pd] or
                                               hi_t[nd] != hi_t[pd]):
                                inq[p] = 1
                                spush(p)
                            u1, u2 = cu_l[p]
                            if not uinq[u1]:
                                uinq[u1] = 1
                                upush(u1)
                            if not uinq[u2]:
                                uinq[u2] = 1
                                upush(u2)
                if adj_l[i]:
                    lo = lo_t[d]
                    hi = hi_t[d]
                    for o, smaller in adj_l[i]:
                        od = dom[o]
                        nd = od & (above_l[lo] if smaller else below_l[hi])
                        if nd != od:
                            if not nd:
                                return False
                            dom[o] = nd
                            if not inq[o]:
                                inq[o] = 1
                                spush(o)
                            u1, u2 = cu_l[o]
                            if not uinq[u1]:
                                uinq[u1] = 1
                                upush(u1)
                            if not uinq[u2]:
                                uinq[u2] = 1
                                upush(u2)
            if ustack:
                u = ustack.pop()
                uinq[u] = 0
                cells = units_l[u]
                once = 0
                twice = 0
                for i in cells:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                hidden = once & ~twice
                if hidden and twice:
                    for i in cells:
                        d = dom[i]
                        hit = d & hidden
                        if hit and hit != d:
                            if hit & (hit - 1):
                                return False
                            dom[i] = hit
                            if not inq[i]:
                                inq[i] = 1
                                spush(i)
                            u1, u2 = cu_l[i]
                            if not uinq[u1]:
                                uinq[u1] = 1
                                upush(u1)
                            if not uinq[u2]:
                                uinq[u2] = 1
                                upush(u2)
        return True

    def search(dom):
        # MRV branch cell; ties go to the cell constraining the most
        # still-unsolved peers and inequality neighbours
        best = -1
        best_cnt = 99
        cands = []
        for i, d in enumerate(dom):
            c = POP[d]
            if 1 < c < best_cnt:
                best_cnt = c
                cands = [i]
            elif c == best_cnt:
                cands.append(i)
        if cands:
            best = cands[0]
            if len(cands) > 1:
                best_deg = -1
                for i in cands:
                    dg = 0
                    for p in peers[i]:
                        if POP[dom[p]] > 1:
                            dg += 1
                    for o, _s in adj[i]:
                        if POP[dom[o]] > 1:
                            dg += 1
                    if dg > best_deg:
                        best_deg = dg
                        best = i
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best], list(cell_units[best])):
                got = search(nd)
                if got is not None:
                    return got
        return None

    stack0 = [i for i in range(m)
              if adj[i] or dom0[i] & (dom0[i] - 1) == 0]
    if not propagate(dom0, stack0, list(range(2 * n))):
        return dom0
    return search(dom0)


def run(data):
    a = list(map(int, data.split()))
    pos = 1
    out = bytearray()
    for _ in range(a[0]):
        n = a[pos]
        k = a[pos + 1]
        pos += 2
        m = n * n
        givens = a[pos:pos + m]
        pos += m
        edges = []
        for _ in range(k):
            r1, c1, r2, c2 = a[pos], a[pos + 1], a[pos + 2], a[pos + 3]
            pos += 4
            edges.append((r1 * n + c1, r2 * n + c2))
        dom = solve(n, givens, edges)
        for r in range(n):
            base = r * n
            for c in range(n):
                out.append(48 + HI[dom[base + c]])
                out.append(32 if c + 1 < n else 10)
    return bytes(out)


def main():
    indir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    try:
        names = listdir(indir)
    except OSError:
        names = None
    if not names:
        stdout.buffer.write(run(stdin.buffer.read()))
        return
    name = names[0]
    with open(indir + "/" + name, "rb") as f:
        data = f.read()
    outdir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    outname = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(outdir + "/" + outname, "wb") as f:
        f.write(run(data))


main()
