import sys
import math

if __name__ == "__main__":
    filename = sys.argv[1]
    counts = {}
    with open(filename, "r") as f:
        for l in f.read().splitlines():
            n = int(l)
            counts[n] = counts.get(n, 0) + 1

    s = sorted(counts.keys(), key=counts.get)
    print(math.prod(s[-3:]))
    print(math.prod(s[:3]))
