import sys
from typing import List


def union(ivals: List[List[int]]) -> List[List[int]]:
    if len(ivals) <= 1:
        return ivals

    s = sorted(ivals)
    res = [s[0]]
    for i in range(1, len(s)):
        if s[i][0] <= res[-1][-1]:
            res[-1][-1] = max(res[-1][-1], s[i][1])
        else:
            res.append(s[i])

    return res


def invert(inst: List[str]) -> int:
    # ordered list of [inclusive, exclusive) intervals
    res = [[2026, 2027]]
    while inst:
        x = inst.pop()
        # just hard-coding the observed pattern
        f = lambda acc: (acc - int(x[2]) if x[0] == "acc" else int(x[0]) - acc)
        prev = []
        for a, b in res:
            # no conditions, just apply the transformation
            if len(x) <= 3:
                na, nb = f(a), f(b)
                # inverted order messes with inclusivity
                if nb < na:
                    na, nb = nb + 1, na + 1
                prev.append([na, nb])
                continue
            bdy = int(x[-1])
            if x[5] == ">" and a <= bdy:
                prev.append([a, min(b, bdy + 1)])
            if x[5] == "<" and b >= bdy:
                prev.append([max(a, bdy), b])
            na, nb = f(a), f(b)
            # inverted order messes with inclusivity
            if nb < na:
                na, nb = nb + 1, na + 1
            if x[5] == ">" and nb > bdy:
                prev.append([max(na, bdy), nb])
            if x[5] == "<" and na < bdy:
                prev.append([na, min(nb, bdy)])
        res = union(prev)

    return sum(x[1] - x[0] for x in res)


if __name__ == "__main__":
    filename = sys.argv[1]
    acc = 2026
    stack = []
    with open(filename, "r") as f:
        for line in f:
            l = line.strip()
            if not l:
                continue

            stack.append(l.split(" ")[2:])

            try:
                exec(l)
            except SyntaxError:
                exec(l + " else acc")

    print(acc)
    print(invert(stack))
