"""HW9：ChatGPT 協助實作及測試。"""
from collections import deque
from heapq import heappush, heappop

GRID = ("S...#....", ".##.#.##.", "....#....", ".####.##.",
        ".........", ".#####.#.", ".......#G")


def neighbors(grid, p):
    r, c = p
    for dr, dc in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        a, b = r + dr, c + dc
        if 0 <= a < len(grid) and 0 <= b < len(grid[0]) and grid[a][b] != "#":
            yield a, b


def endpoints(grid):
    return tuple(next((r, c) for r, line in enumerate(grid)
                      for c, x in enumerate(line) if x == ch)
                 for ch in "SG")


def path_from(parent, end):
    path = [end]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


def maze_dfs(grid):
    start, goal = endpoints(grid)
    seen = set()
    path = []
    def visit(p):
        seen.add(p)
        path.append(p)
        if p == goal:
            return True
        for q in neighbors(grid, p):
            if q not in seen and visit(q):
                return True
        path.pop()
        return False
    return path if visit(start) else []


# 狀態 (農夫, 狼, 羊, 甘藍菜)：0 左岸、1 右岸。
def safe(s):
    f, w, sheep, c = s
    return not ((w == sheep != f) or (sheep == c != f))


def river_bfs():
    start, goal = (0, 0, 0, 0), (1, 1, 1, 1)
    queue = deque([start])
    parent = {start: None}
    while queue:
        s = queue.popleft()
        if s == goal:
            return path_from(parent, s)
        for passenger in (None, 1, 2, 3):
            if passenger is not None and s[passenger] != s[0]:
                continue
            q = list(s)
            q[0] ^= 1
            if passenger is not None:
                q[passenger] ^= 1
            q = tuple(q)
            if safe(q) and q not in parent:
                parent[q] = s
                queue.append(q)
    return []


def queens(n=8):
    solutions = []
    def dfs(row, cols, diag1, diag2, placement):
        if row == n:
            solutions.append(tuple(placement))
            return
        for col in range(n):
            if col not in cols and row-col not in diag1 and row+col not in diag2:
                dfs(row+1, cols | {col}, diag1 | {row-col},
                    diag2 | {row+col}, placement + [col])
    dfs(0, set(), set(), set(), [])
    return solutions


def shortest_grid(grid, method="astar", weights=None):
    """A*、Dijkstra 共用優先佇列。Lee 即單位成本 BFS。"""
    start, goal = endpoints(grid)
    parent = {start: None}
    if method == "lee":
        queue = deque([start])
        while queue:
            p = queue.popleft()
            if p == goal:
                return path_from(parent, p), len(path_from(parent, p))-1
            for q in neighbors(grid, p):
                if q not in parent:
                    parent[q] = p
                    queue.append(q)
        return [], float("inf")

    weights = weights or {}
    if any(w < 1 for w in weights.values()):
        raise ValueError("weights must be >= 1")
    def h(p):
        return abs(p[0]-goal[0]) + abs(p[1]-goal[1]) if method == "astar" else 0
    dist = {start: 0}
    heap = [(h(start), 0, start)]
    while heap:
        _, g, p = heappop(heap)
        if g != dist[p]:
            continue
        if p == goal:
            return path_from(parent, p), g
        for q in neighbors(grid, p):
            new = g + weights.get(q, 1)
            if new < dist.get(q, float("inf")):
                dist[q], parent[q] = new, p
                heappush(heap, (new+h(q), new, q))
    return [], float("inf")


def show_grid(grid, path):
    path = set(path)
    return "\n".join("".join("*" if (r,c) in path and x == "." else x
                             for c,x in enumerate(line)) for r,line in enumerate(grid))


def main():
    print("1. Mouse maze DFS")
    p = maze_dfs(GRID)
    print(show_grid(GRID, p), "\nMoves:", len(p)-1)
    print("\n2. Wolf-sheep-cabbage BFS")
    river = river_bfs()
    for i, s in enumerate(river):
        print(i, s)
    print("Crossings:", len(river)-1)
    print("\n3. Eight queens DFS")
    solutions = queens()
    print("Solutions:", len(solutions))
    for col in solutions[0]:
        print("".join("Q" if i==col else "." for i in range(8)))
    print("\n4. NPC A*")
    p, cost = shortest_grid(GRID)
    print(show_grid(GRID, p), "\nCost:", cost)
    print("\n5. IC routing (Lee, A*, weighted Dijkstra)")
    weights = {(4, c): 5 for c in range(1, 8)}
    for method in ("lee", "astar", "dijkstra"):
        p, cost = shortest_grid(GRID, method, weights if method=="dijkstra" else None)
        print(method, "cost", cost, "moves", len(p)-1)
        print(show_grid(GRID, p))


if __name__ == "__main__":
    main()
