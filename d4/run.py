import sys


def shortest_rep(s: str) -> str:
    # greedy search over pattern length
    for p in range(1, len(s) + 1):
        pat = [None] * p
        valid = True
        for i, c in enumerate(s):
            if c == "?":
                continue
            idx = i % p
            if not pat[idx]:
                pat[idx] = c
            if pat[idx] != c:
                valid = False
                break

        if valid:
            return p

    return len(s)


if __name__ == "__main__":
    filename = sys.argv[1]
    full = ""
    with open(filename, "r") as f:
        sum = 0
        for line in f:
            l = line.strip()
            if not l:
                continue
            sum += shortest_rep(l)
            full += l

    print(sum)
    print(shortest_rep(full))
