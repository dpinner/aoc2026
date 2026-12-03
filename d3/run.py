import sys
from typing import List, Tuple


def square_count(g: List[List[str]]) -> Tuple[int, int]:
    tot_sq = 0
    tot_rot = 0
    for i in range(len(g)):
        for j in range(len(g[0])):
            if g[i][j] == ".":
                continue
            for k in range(1, min(len(g[0]) - j, len(g) - i)):
                for r in range(min(j + 1, len(g) - i - k)):
                    if (
                        g[i + r][j + k] == "#"
                        and g[i + k + r][j + k - r] == "#"
                        and g[i + k][j - r] == "#"
                    ):
                        tot_sq += int(r == 0)
                        tot_rot += 1
    return tot_sq, tot_rot


if __name__ == "__main__":
    filename = sys.argv[1]
    grid = []
    with open(filename, "r") as f:
        for l in f.read().splitlines():
            grid.append(list(l))

    print(square_count(grid))
