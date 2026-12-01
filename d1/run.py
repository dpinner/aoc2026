import sys
import math
import heapq

if __name__ == "__main__":
    filename = sys.argv[1]
    counts = {}
    with open(filename, "r") as f:
        for l in f.read().splitlines():
            n = int(l)
            counts[n] = counts.get(n, 0) + 1

    # slow version: O(NlogN) sorting
    # s = sorted(counts.keys(), key=counts.get)
    # print(math.prod(s[-3:]))
    # print(math.prod(s[:3]))

    # faster version O(klogk) sorting for top-k elements
    top = []  # min-heap of top 3 elements
    bot = []  # max-heap of bottom 3 elements
    for v, c in counts.items():
        if len(top) < 3:
            heapq.heappush(top, (c, v))
            heapq.heappush(bot, (-c, v))
            continue
        if c > top[0][0]:
            heapq.heappushpop(top, (c, v))
        if c < -bot[0][0]:
            heapq.heappushpop(bot, (-c, v))

    print(math.prod(x[1] for x in top))
    print(math.prod(x[1] for x in bot))
