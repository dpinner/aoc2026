import sys
import math
from typing import List, Tuple, Dict, Union, Set
from collections import deque
import heapq

dirs = [(0, 1), (0, -1), (-1, 0), (1, 0)]
shortest_dist: Dict[Tuple[int, int], int] = {}


def bfs(g: List[List[str]]):
    n, m = len(g), len(g[0])
    q = deque((i, j, 0) for i in range(n) for j in range(m) if g[i][j] == "S")

    while q:
        i, j, d = q.popleft()
        if (i, j) in shortest_dist:
            continue

        shortest_dist[(i, j)] = d

        for di, dj in dirs:
            if (
                0 <= i + di < n
                and 0 <= j + dj < m
                and g[i + di][j + dj] != "#"
                and d + 1 < shortest_dist.get((i + di, j + dj), float("inf"))
            ):
                q.append((i + di, j + dj, d + 1))


def estimated_dist(s: Union[List[Tuple[int, int]], Set[Tuple[int, int]]]) -> int:
    return max(shortest_dist[l] for l in s)


def astar(
    starts: List[Tuple[int, int]], targets: List[Tuple[int, int]], g: List[List[str]]
) -> int:
    n, m = len(g), len(g[0])
    seen = {frozenset(starts): 0}
    q = [(estimated_dist(starts), 0, frozenset(starts))]

    while q:
        _, count, cur = heapq.heappop(q)
        if all(t in cur for t in targets):
            return count
        if count > seen.get(cur, float("inf")):
            continue

        for di, dj in dirs:
            # Process robots furthest along (di, dj) first so blocked front robots
            # keep their cell occupied and stop trailing robots from colliding.
            ordered = sorted(
                cur,
                key=lambda x: x[0] * di + x[1] * dj,
                reverse=True,
            )
            occupied = set(cur)
            for i, j in ordered:
                if (
                    0 <= i + di < n
                    and 0 <= j + dj < m
                    and g[i + di][j + dj] != "#"
                    and (i + di, j + dj) not in occupied
                ):
                    occupied.remove((i, j))
                    occupied.add((i + di, j + dj))

            state = frozenset(occupied)
            if count + 1 < seen.get(state, float("inf")):
                seen[state] = count + 1
                heapq.heappush(
                    q,
                    (
                        count + 1 + estimated_dist(occupied),
                        count + 1,
                        state,
                    ),
                )

    return -1


def make_safe(g: List[List[str]], simul: bool = False) -> int:
    if not g or not g[0]:
        return 0
    robots = []
    shelters = []
    for i in range(len(g)):
        for j in range(len(g[0])):
            if g[i][j] == "@":
                robots.append((i, j))
            if g[i][j] == "S":
                shelters.append((i, j))

    # clear and repopulate the astar heuristic dictionary
    shortest_dist.clear()
    bfs(g)

    if simul:
        x = astar(robots, shelters, g)
        if x < 0:
            print(f"no solution for grid with robots at {robots}")
        return x

    return sum(shortest_dist[r] for r in robots)


if __name__ == "__main__":
    filename = sys.argv[1]
    grids = []
    with open(filename, "r") as f:
        g = []
        for line in f:
            l = line.strip()
            if not l:
                if g:
                    grids.append(g)
                    g = []
                continue

            g.append([c for c in l])

        if g:
            grids.append(g)

    print(math.prod(make_safe(g) for g in grids))
    print(math.prod(make_safe(g, True) for g in grids))
