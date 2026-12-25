# Draft notes (set cover, exact minimum, least CPU):
# - Universe has at most 40 elements, so one Python int is a whole mask
#   and covering a subset is a single AND-NOT on that int.
# - Only the count is asked for, never which subsets, so the search is
#   a decision problem: can d subsets cover what is still uncovered?
# - Try d from a lower bound upward; the first d that works is exact,
#   and a greedy cover caps how far d ever has to climb.
# - Lower bounds: the d largest subsets must hold enough elements in
#   total, and a packing of elements no two sharing a subset needs a
#   distinct subset per packed element.
# - Branch on the uncovered element contained in the fewest subsets:
#   every cover must pick one of those, so branching over them is
#   exhaustive with the smallest branching factor available.
# - Renumber elements rarest-first so that element is the lowest set
#   bit, and the packing bound also meets rare elements first.
# - Drop empty, duplicate and dominated subsets up front, and among
#   branch children drop any leaving a superset of another's remainder;
#   try children covering the most first.
# - Remember masks proved uncoverable with d subsets, and answer -1
#   at once when some element is in no subset at all.
import os
import sys


def solve_one(u, masks):
    full = (1 << u) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # Drop empty and duplicate subsets, then dominated ones: sorted by
    # size descending, a subset contained in an already-kept subset can
    # never beat swapping it for that larger subset.
    uniq = sorted({m for m in masks if m}, key=int.bit_count, reverse=True)
    sets = []
    for m in uniq:
        for kept in sets:
            if m & kept == m:
                break
        else:
            sets.append(m)
    if sets[0] == full:
        return 1
    # Element frequencies, then renumber rarest-first.
    freq = [0] * u
    for m in sets:
        while m:
            b = m & -m
            freq[b.bit_length() - 1] += 1
            m ^= b
    order = sorted(range(u), key=freq.__getitem__)
    remap = [0] * u
    for new, old in enumerate(order):
        remap[old] = 1 << new
    rsets = []
    for m in sets:
        r = 0
        while m:
            b = m & -m
            r |= remap[b.bit_length() - 1]
            m ^= b
        rsets.append(r)
    sets = rsets
    # Candidates per element (largest first, as sets is size-sorted) and
    # the conflict mask of an element: everything sharing a subset with it.
    cand = [[] for _ in range(u)]
    conflict = [0] * u
    for s in sets:
        m = s
        while m:
            b = m & -m
            e = b.bit_length() - 1
            cand[e].append(s)
            conflict[e] |= s
            m ^= b
    # Prefix sums of the largest subset sizes, for a counting bound.
    pref = [0]
    for s in sets:
        pref.append(pref[-1] + s.bit_count())
    # Greedy cover: an upper bound, and the answer if bounds meet.
    rem = full
    ub = 0
    while rem:
        best = 0
        best_gain = -1
        for s in sets:
            g = (s & rem).bit_count()
            if g > best_gain:
                best_gain = g
                best = s
        rem &= ~best
        ub += 1
    # Lower bound: smallest d whose d largest subsets could hold U
    # elements, and a greedy packing of pairwise-incompatible elements.
    lb = 1
    while pref[lb] < u:
        lb += 1
    pack = 0
    rest = full
    while rest:
        e = (rest & -rest).bit_length() - 1
        pack += 1
        rest &= ~conflict[e]
    if pack > lb:
        lb = pack
    if lb >= ub:
        return ub
    memo = {}
    plen = len(pref)

    def dfs(mask, d):
        if not mask:
            return True
        if d == 0:
            return False
        if d < plen and mask.bit_count() > pref[d]:
            memo[mask] = d
            return False
        # Packing bound, abandoning as soon as it exceeds d.
        cnt = 0
        rest = mask
        while rest:
            e = (rest & -rest).bit_length() - 1
            cnt += 1
            if cnt > d:
                memo[mask] = d
                return False
            rest &= ~conflict[e]
        if memo.get(mask, -1) >= d:
            return False
        # Branch on the rarest uncovered element (lowest set bit):
        # some chosen subset must contain it.
        e = (mask & -mask).bit_length() - 1
        if d == 1:
            for s in cand[e]:
                if s & mask == mask:
                    return True
            memo[mask] = d
            return False
        if d == 2:
            for s in cand[e]:
                child = mask & ~s
                if not child:
                    return True
                e2 = (child & -child).bit_length() - 1
                for s2 in cand[e2]:
                    if s2 & child == child:
                        return True
            memo[mask] = d
            return False
        # Children covering the most first; drop a child whose
        # remainder is a superset of an earlier child's remainder,
        # since covering the smaller remainder is never harder.
        children = sorted((mask & ~s for s in cand[e]), key=int.bit_count)
        kept = []
        for child in children:
            for k in kept:
                if k | child == child:
                    break
            else:
                kept.append(child)
        for child in kept:
            if dfs(child, d - 1):
                return True
        memo[mask] = d
        return False

    for d in range(lb, ub):
        if dfs(full, d):
            return d
    return ub


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    data = None
    out_path = None
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
        if names:
            name = sorted(names)[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
            out_path = os.path.join(out_dir, name[:-3] + ".out")
    if data is None:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    answers = []
    pos = 1
    for _ in range(nums[0]):
        u, m = nums[pos], nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(m):
            k = nums[pos]
            mask = 0
            for e in nums[pos + 1:pos + 1 + k]:
                mask |= 1 << e
            pos += 1 + k
            masks.append(mask)
        answers.append(str(solve_one(u, masks)))
    text = "\n".join(answers) + "\n"
    if out_path is None:
        sys.stdout.write(text)
    else:
        with open(out_path, "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
