"""Exact minimum vertex cover sizes for a batch of undirected graphs.

A minimum vertex cover is the complement of a maximum independent set,
and a maximum independent set of a graph is a maximum clique of its
complement.  Each graph is therefore solved as a maximum-clique problem
on the complement graph: vertices live in Python integer bitmasks, and a
greedy colouring of the candidate set gives the branch-and-bound bound
(Tomita-style MCQ).  Colour classes are independent sets of the
complement, so a clique takes at most one vertex from each class; once
the candidates are coloured, a branch whose depth plus its colour bound
cannot beat the best clique found is cut.  Branching runs from the
last-coloured vertex backwards, where the bound is largest, so strong
cliques surface early and prune the rest.  Repeated edges need no
special handling: setting the same adjacency bit twice is idempotent.

Input is /input/<id>.in, the only file in /input: T, then T graphs, each
"N M" followed by M edge lines "u v" (N <= 40, T <= 64).  Answers go to
/output/<id>.out, one integer per line.  With no /input directory the
batch is read from stdin and the answers printed instead, which is how
the public sample is checked.
"""

import os


def cover_size(adj, n):
    """Minimum vertex cover size of the graph with adjacency bitmasks adj."""
    if n == 0:
        return 0
    full = (1 << n) - 1
    comp = [full ^ adj[i] ^ (1 << i) for i in range(n)]
    best = 0

    def expand(candidates, depth):
        nonlocal best
        verts = []
        colours = []
        vappend = verts.append
        cappend = colours.append
        colour = 0
        uncoloured = candidates
        while uncoloured:
            colour += 1
            avail = uncoloured
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                vappend(v)
                cappend(colour)
                uncoloured &= ~lsb
                avail &= ~lsb
                avail &= ~comp[v]
        for i in range(len(verts) - 1, -1, -1):
            if depth + colours[i] <= best:
                return
            v = verts[i]
            nxt = candidates & comp[v]
            if nxt:
                expand(nxt, depth + 1)
            elif depth + 1 > best:
                best = depth + 1
            candidates &= ~(1 << v)

    expand(full, 0)
    return n - best


def solve_batch(data):
    """Answers for one batch: raw bytes in, list of ints out."""
    nums = list(map(int, data.split()))
    if not nums:
        return []
    pos = 1
    answers = []
    append = answers.append
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        append(cover_size(adj, n))
    return answers


def main():
    try:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            answers = solve_batch(fh.read())
        text = "".join("%d\n" % a for a in answers)
        try:
            with open("/output/" + name[:-3] + ".out", "w") as fh:
                fh.write(text)
        except OSError:
            os.makedirs("/output", exist_ok=True)
            with open("/output/" + name[:-3] + ".out", "w") as fh:
                fh.write(text)
    else:
        with open(0, "rb") as fh:
            answers = solve_batch(fh.read())
        print("\n".join(map(str, answers)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
