import sys

pattern = "roygbv"
idx = {c: i for i, c in enumerate(pattern)}

if __name__ == "__main__":
    filename = sys.argv[1]
    counts = {c: 0 for c in pattern}
    with open(filename, "r") as f:
        cur = 0
        tot1 = 0
        moves = 0
        for c in f.read():
            moves += 1
            counts[c] += 1
            # advance from cur to c
            tot1 += idx[c] - cur
            if idx[c] <= cur:
                # c is behind cur, so jump to next iteration
                tot1 += len(pattern)
            cur = idx[c]

    tot2 = 0
    cur = 0
    for _ in range(moves):
        for i in range(len(pattern)):
            if counts[pattern[cur - i]] > 0:
                counts[pattern[cur - i]] -= 1
                tot2 += len(pattern) - i
                cur -= i
                cur %= len(pattern)
                break

    print(tot1)
    print(tot2)
