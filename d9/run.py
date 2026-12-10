import sys
from collections import deque
from typing import List, Tuple, Optional

dirs = {"u": (-1, 0), "l": (0, -1), "d": (1, 0), "r": (0, 1)}
blocking = {
    "l": {"#", "7", "|", "J"},
    "r": {"#", "F", "|", "L"},
    "u": {"#", "L", "-", "J"},
    "d": {"#", "7", "-", "F"},
}
connects = {
    "|": ("u", "d"),
    "-": ("l", "r"),
    "F": ("d", "r"),
    "7": ("d", "l"),
    "L": ("u", "r"),
    "J": ("u", "l"),
}
blocked = {
    "lr": "|",
    "rl": "|",
    "ur": "7",
    "ru": "7",
    "rd": "J",
    "dr": "J",
    "ud": "-",
    "du": "-",
    "ul": "F",
    "lu": "F",
    "ld": "L",
    "dl": "L",
}
connected = {
    "lr": "-",
    "rl": "-",
    "ur": "L",
    "ru": "L",
    "rd": "F",
    "dr": "F",
    "ud": "|",
    "du": "|",
    "ul": "J",
    "lu": "J",
    "ld": "7",
    "dl": "7",
}
base_score = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


class UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, a: int) -> int:
        root = self.parent[a]
        while root != self.parent[root]:
            root = self.parent[root]

        while a != root:
            tmp = self.parent[a]
            self.parent[a] = root
            a = tmp

        return root

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False

        if self.size[ra] < self.size[rb]:
            self.parent[ra] = rb
            self.size[rb] += self.size[ra]
        else:
            self.parent[rb] = ra
            self.size[ra] += self.size[rb]

        return True

    def copy(self) -> "UnionFind":
        uf = UnionFind(0)
        uf.parent = self.parent[:]
        uf.size = self.size[:]

        return uf


def propagate(
    g: List[List[str]], uf: UnionFind, seed: Optional[List[Tuple[int, int]]] = None
) -> bool:
    if not g or not g[0]:
        return False

    n, m = len(g), len(g[0])
    if seed:
        q = deque(seed)
    else:
        q = deque(
            [(0, 0), (0, m - 1), (n - 1, 0), (n - 1, m - 1)]
            + [
                (i + di, j + dj)
                for i in range(n)
                for j in range(m)
                for di, dj in dirs.values()
                if 0 <= i + di < n and 0 <= j + dj < m and g[i][j] != "."
            ]
        )

    rem = sum(1 for i in range(n) for j in range(m) if g[i][j] == ".")

    while q:
        i, j = q.popleft()
        if g[i][j] != ".":
            continue
        b = ""
        c = ""
        for k, v in dirs.items():
            if (
                i + v[0] < 0
                or i + v[0] >= n
                or j + v[1] < 0
                or j + v[1] >= m
                or g[i + v[0]][j + v[1]] in blocking[k]
            ):
                b += k
            elif g[i + v[0]][j + v[1]] != ".":
                c += k

        if len(b) > 2 or len(c) > 2:
            return False

        if b not in blocked and c not in connected:
            continue

        if b in blocked:
            g[i][j] = blocked[b]
        else:
            g[i][j] = connected[c]
        q += [
            (i + di, j + dj)
            for di, dj in dirs.values()
            if 0 <= i + di < n and 0 <= j + dj < m and g[i + di][j + dj] == "."
        ]
        rem -= 1
        # update union find for each connection, check for incompatible neighbors
        for connection in c:
            di, dj = dirs[connection]
            if not (uf.union(m * i + j, m * (i + di) + j + dj) or rem == 0):
                return False

    return True


def _connects_back(tile: str, toward_dir: str) -> bool:
    if tile in {".", "#"}:
        return False
    opposite = {"u": "d", "d": "u", "l": "r", "r": "l"}[toward_dir]
    return opposite in connects[tile]


def _candidates(g: List[List[str]], r: int, col: int) -> List[str]:
    n, m = len(g), len(g[0])
    valid = []
    for sym, conns in connects.items():
        ok = True
        for k, (di, dj) in dirs.items():
            nr, nc = r + di, col + dj
            in_bounds = 0 <= nr < n and 0 <= nc < m
            if k in conns:
                if not in_bounds or g[nr][nc] in blocking[k]:
                    ok = False
                    break
            else:
                if in_bounds and _connects_back(g[nr][nc], k):
                    ok = False
                    break
        if ok:
            valid.append(sym)
    return valid


def backtrack(g: List[List[str]], uf: UnionFind, total: int):
    best_pos: Optional[Tuple[int, int]] = None
    best_cands: Optional[List[str]] = None

    for i in range(len(g)):
        for j in range(len(g[0])):
            if g[i][j] != ".":
                continue
            cands = _candidates(g, i, j)
            if not cands:
                # Dead end: this "." tile has no valid symbol
                return None
            if best_cands is None or len(cands) < len(best_cands):
                best_cands = cands
                best_pos = (i, j)
                if len(best_cands) == 1:
                    break
        if best_cands is not None and len(best_cands) == 1:
            break
    # Base case: verify single connected component covering all trace tiles
    if best_pos is None:
        root = None
        count = 0
        for i in range(len(g)):
            for j in range(len(g[0])):
                if g[i][j] not in {"#", "."}:
                    rt = uf.find(len(g[0]) * i + j)
                    if root is None:
                        root = rt
                    elif root != rt:
                        return None
                    count += 1
        return g if count == total else None
    r, c = best_pos
    for cand in best_cands:
        gc = [row[:] for row in g]
        gc[r][c] = cand
        rem_dots = sum(1 for row in gc for cell in row if cell == ".")
        ufc = uf.copy()
        cycle_too_early = False
        seeds = []
        for k, (dr, dc) in dirs.items():
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(g) and 0 <= nc < len(g[0]) and gc[nr][nc] == ".":
                seeds.append((nr, nc))
            if k in connects[cand] and 0 <= nr < len(g) and 0 <= nc < len(g[0]):
                if _connects_back(gc[nr][nc], k):
                    merged = ufc.union(len(g[0]) * r + c, len(g[0]) * nr + nc)
                    if not merged and rem_dots > 0:
                        cycle_too_early = True
                        break

        if cycle_too_early:
            continue

        if not propagate(gc, ufc, seeds):
            continue

        ans = backtrack(gc, ufc, total)
        if ans is not None:
            return ans
    return None


if __name__ == "__main__":
    filename = sys.argv[1]
    grid = []
    with open(filename, "r") as f:
        for l in f.read().splitlines():
            grid.append([c for c in l])

    uf = UnionFind(len(grid) * len(grid[0]))
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] not in connects:
                continue
            for dir in connects[grid[r][c]]:
                dr, dc = dirs[dir]
                if (
                    0 <= r + dr < len(grid)
                    and 0 <= c + dc < len(grid[0])
                    and _connects_back(grid[r + dr][c + dc], dir)
                ):
                    uf.union(len(grid[0]) * r + c, len(grid[0]) * (r + dr) + (c + dc))

    propagate(grid, uf)

    print(
        sum(
            (
                (1 + i + 1000 * j) * base_score[grid[i][j]]
                if grid[i][j] in base_score
                else 0
            )
            for i in range(len(grid))
            for j in range(len(grid[0]))
        )
    )

    tot = len(grid) * len(grid[0]) - sum(1 for row in grid for c in row if c == "#")
    solved = backtrack(grid, uf, tot)

    if solved:
        print(
            sum(
                (
                    (1 + i + 1000 * j) * base_score[solved[i][j]]
                    if solved[i][j] in base_score
                    else 0
                )
                for i in range(len(solved))
                for j in range(len(solved[0]))
            )
        )
    else:
        print("uh oh")
