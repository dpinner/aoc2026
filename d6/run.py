import sys
from collections import defaultdict, deque
from typing import Dict, Set, List, Tuple


# center point is equidistant from opposite corners
def find_center(g: Dict[str, Set[str]]) -> str:
    corners = [n for n in g if len(g[n]) == 2]
    seen = [set() for _ in range(len(corners))]
    queue = [deque([c]) for c in corners]
    center = set()
    while not center:
        for i in range(len(queue)):
            if not queue[i]:
                continue
            n = queue[i].popleft()
            seen[i].add(n)
            queue[i] += [nn for nn in g[n] if nn not in seen[i]]
            seen[i] |= g[n]
        center = set.intersection(*seen)

    return center.pop()


def dist(g: Dict[str, Set[str]], s: str, t: str) -> int:
    queue = deque([(s, 0)])
    seen = {s}
    while queue:
        n, d = queue.popleft()
        if n == t:
            return d
        queue += [(nn, d + 1) for nn in g[n] if nn not in seen]
        seen |= g[n]

    return 0


def triangulate(coords: List[Tuple[int, int]], dists: List[int]) -> Tuple[int, int]:
    # |xi - x| + |yi - y| = di
    # => max(|xi + yi - x - y|, |xi - yi - x + y|) = di
    # === max(|ui - u|, |vi - v|)
    # => u in [ui - di, ui + di], v in [vi - di, vi + di]

    u_min = max(x + y - d for (x, y), d in zip(coords, dists))
    u_max = min(x + y + d for (x, y), d in zip(coords, dists))
    v_min = max(x - y - d for (x, y), d in zip(coords, dists))
    v_max = min(x - y + d for (x, y), d in zip(coords, dists))

    if u_min == u_max and v_min == v_max:
        # completely determined -- we're finished
        return (u_min + v_min) // 2, (u_min - v_min) // 2

    # for linearly independent anchors, at least one of these should be fixed
    if u_min == u_max:
        for i in range(len(coords)):
            xi, yi = coords[i]
            di = dists[i]
            # pick whichever anchor doesn't fix u
            if xi + yi + di == u_max or xi + yi - di == u_max:
                continue
            v = xi - yi - di if v_min <= xi - yi - di <= v_max else xi - yi + di
            return (u_min + v) // 2, (u_min - v) // 2
    if v_min == v_max:
        for i in range(len(coords)):
            xi, yi = coords[i]
            di = dists[i]
            # pick whichever anchor doesn't fix v
            if xi - yi + di == v_max or xi - yi - di == v_max:
                continue
            u = xi + yi - di if u_min <= xi + yi - di <= u_max else xi + yi + di
            return (u + v_min) // 2, (u - v_min) // 2

    # uh oh, we need more anchors
    return -1, -1


if __name__ == "__main__":
    filename = sys.argv[1]
    graph = defaultdict(set)
    with open(filename, "r") as f:
        for l in f.read().splitlines():
            a, b = l.split("-")
            for n in b.split(","):
                graph[a].add(n)
                graph[n].add(a)

    print(find_center(graph))
    nodes = ["1", "2", "3"]
    coords = [(47, 30), (29, 59), (56, 35)]
    d = [dist(graph, n, "2026") for n in nodes]
    loc = triangulate(coords, d)
    n = "4"
    while loc == (-1, -1):
        # add anchors
        dn = [dist(graph, x, n) for x in nodes]
        cn = triangulate(coords, dn)
        if cn == (-1, -1):
            n = str(int(n) + 1)
            continue
        d.append(dist(graph, n, "2026"))
        coords.append(cn)
        nodes.append(n)
        n = str(int(n) + 1)
        loc = triangulate(coords, d)

    print(loc)
