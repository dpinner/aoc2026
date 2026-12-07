import sys
import numpy as np

if __name__ == "__main__":
    filename = sys.argv[1]
    locations = {}
    offsets = {}
    triples = set()
    idx = {}
    with open(filename, "r") as f:
        for line in f.read().splitlines():
            l = line.split(" ")
            if l[0] not in idx:
                idx[l[0]] = len(idx)
            if l[2] == "at":
                locations[l[0]] = tuple(int(x) for x in l[-1].split(","))
            elif l[2] == "between":
                if l[3] not in idx:
                    idx[l[3]] = len(idx)
                if l[5] not in idx:
                    idx[l[5]] = len(idx)
                triples.add((l[3], l[0], l[5]))
            else:
                if l[-1] not in idx:
                    idx[l[-1]] = len(idx)
                dx, dy = [int(x) for x in l[2].split(",")]
                offsets[(l[0], l[-1])] = dx, dy

    n = len(locations) + len(offsets) + len(triples)
    A = np.zeros((n, len(idx)))
    b = np.zeros((n, 2))

    i = 0
    for k, v in locations.items():
        A[i][idx[k]] = 1
        b[i] = np.array(v)
        i += 1

    for pair, v in offsets.items():
        A[i][idx[pair[0]]] = 1
        A[i][idx[pair[1]]] = -1
        b[i] = np.array(v)
        i += 1

    for v1, v2, v3 in triples:
        A[i][idx[v1]] = 1
        A[i][idx[v2]] = -2
        A[i][idx[v3]] = 1
        i += 1

    # should probably use a sparse matrix solver, but even O(N^3) is fast at this scale
    soln, _, _, _ = np.linalg.lstsq(A, b, rcond=None)

    print(soln[idx["SHOVEL"]])
    print(soln[idx["X"]] if "X" in idx else "unknown")
