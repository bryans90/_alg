"""旅行推銷員問題：五種最佳化方法（Python 標準函式庫）。"""

from itertools import permutations
from math import exp, hypot
from random import Random
from time import perf_counter

# 自訂八個平面城市，非真實地理位置。
CITIES = [(0, 0), (3, 8), (8, 7), (10, 2),
          (6, 0), (2, 3), (5, 5), (9, 10)]
NAMES = "ABCDEFGH"


def distance_matrix(points):
    return [[hypot(x - u, y - v) for u, v in points] for x, y in points]


def length(route, d):
    return sum(d[route[i]][route[(i + 1) % len(route)]]
               for i in range(len(route)))


def valid(route, n):
    return len(route) == n and set(route) == set(range(n))


def anchor(route):
    """將循環路徑旋轉到城市 0 開頭，不改變長度。"""
    i = route.index(0)
    return route[i:] + route[:i]


# 1. 改良法：2-opt，接受第一個改善的反轉。
def improvement(initial, d):
    route = list(initial)
    n = len(route)
    improvements = 0
    while True:
        changed = False
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                a, b = route[i - 1], route[i]
                c, e = route[j], route[(j + 1) % n]
                # 只需比較兩條被替換的邊（對稱距離）。
                delta = d[a][c] + d[b][e] - d[a][b] - d[c][e]
                if delta < -1e-10:
                    route[i:j + 1] = reversed(route[i:j + 1])
                    improvements += 1
                    changed = True
                    break
            if changed:
                break
        if not changed:
            return route, improvements


# 2. 爬山：每輪嘗試所有兩城市交換，選取最佳改善。
def hill_climbing(initial, d):
    route = list(initial)
    current = length(route, d)
    improvements = 0
    while True:
        best_route = route
        best_cost = current
        for i in range(1, len(route) - 1):
            for j in range(i + 1, len(route)):
                candidate = route[:]
                candidate[i], candidate[j] = candidate[j], candidate[i]
                cost = length(candidate, d)
                if cost < best_cost - 1e-10:
                    best_route, best_cost = candidate, cost
        if best_route is route:
            return route, improvements
        route, current = best_route, best_cost
        improvements += 1


# 3. 模擬退火：允許以機率接受較差的解。
def simulated_annealing(initial, d, steps=6000, seed=42):
    rng = Random(seed)
    route = list(initial)
    current = length(route, d)
    best_route, best_cost = route[:], current
    temperature = 10.0
    cooling = 0.998

    for _ in range(steps):
        i, j = rng.sample(range(1, len(route)), 2)
        candidate = route[:]
        candidate[i], candidate[j] = candidate[j], candidate[i]
        cost = length(candidate, d)
        delta = cost - current
        if delta <= 0 or rng.random() < exp(-delta / temperature):
            route, current = candidate, cost
            if current < best_cost:
                best_route, best_cost = route[:], current
        temperature *= cooling
    return best_route, steps


# 4. 梯度下降：把離散排列放寬為連續指派矩陣。
# P[k][i] 表示第 k 個位置指派給城市 i 的連續權重。
def relaxation_objective(p, d, penalty=5.0, binary=0.2):
    n = len(p)
    travel = sum(p[k][i] * d[i][j] * p[(k + 1) % n][j]
                 for k in range(n) for i in range(n) for j in range(n))
    rows = sum((sum(row) - 1) ** 2 for row in p)
    cols = sum((sum(p[k][i] for k in range(n)) - 1) ** 2
               for i in range(n))
    fractional = sum(v * (1 - v) for row in p for v in row)
    return travel + penalty * (rows + cols) + binary * fractional


def relaxation_gradient(p, d, penalty=5.0, binary=0.2):
    """對稱距離矩陣下，上述目標函數的解析梯度。"""
    n = len(p)
    row_sums = [sum(row) for row in p]
    col_sums = [sum(p[k][i] for k in range(n)) for i in range(n)]
    return [
        [sum(d[i][j] * (p[(k - 1) % n][j] + p[(k + 1) % n][j])
             for j in range(n))
         + 2 * penalty * (row_sums[k] + col_sums[i] - 2)
         + binary * (1 - 2 * p[k][i])
         for i in range(n)]
        for k in range(n)
    ]


def decode(p):
    """由最大權重開始指派，每個位置與城市只能被使用一次。"""
    n = len(p)
    ranked = sorted((-p[k][i], k, i) for k in range(n) for i in range(n))
    route = [-1] * n
    used = set()
    for _, k, i in ranked:
        if route[k] == -1 and i not in used:
            route[k] = i
            used.add(i)
    return anchor(route)


def gradient_descent(d, steps=350, restarts=6, seed=42):
    """投影梯度下降，最後將連續解解碼成合法路徑。"""
    rng = Random(seed)
    n = len(d)
    max_distance = max(max(row) for row in d) or 1.0
    normalized = [[v / max_distance for v in row] for row in d]
    best_route = None
    best_cost = float("inf")
    history = []
    total_steps = 0
    for _ in range(restarts):
        p = [[rng.uniform(0.1, 1.0) for _ in range(n)] for _ in range(n)]
        p = [[v / sum(row) for v in row] for row in p]
        start_obj = obj = relaxation_objective(p, normalized)
        accepted = 0
        for _ in range(steps):
            g = relaxation_gradient(p, normalized)
            rate = 0.05
            # 回溯步長，確保連續目標函數不增加。
            for _ in range(20):
                q = [[min(1.0, max(0.0, p[k][i] - rate * g[k][i]))
                      for i in range(n)] for k in range(n)]
                new_obj = relaxation_objective(q, normalized)
                if new_obj <= obj:
                    break
                rate *= 0.5
            else:
                break
            decrease = obj - new_obj
            p, obj = q, new_obj
            accepted += 1
            if decrease < 1e-9:
                break
        total_steps += accepted
        route = decode(p)
        cost = length(route, d)
        history.append((start_obj, obj, cost))
        if cost < best_cost:
            best_route, best_cost = route, cost
    return best_route, total_steps, history


# 5. 貪婪演算法：從目前城市選最近的未訪城市。
def greedy(d):
    route = [0]
    remaining = set(range(1, len(d)))
    while remaining:
        next_city = min(remaining, key=lambda i: (d[route[-1]][i], i))
        route.append(next_city)
        remaining.remove(next_city)
    return route, len(route) - 1


# 額外基準：枚舉全部排列，僅用來驗證五種方法。
def exact(d):
    return min(([0] + list(p) for p in permutations(range(1, len(d)))),
               key=lambda route: length(route, d))


def route_text(route):
    return " -> ".join(NAMES[i] for i in route + [route[0]])


def main():
    d = distance_matrix(CITIES)
    initial = [0] + Random(2026).sample(range(1, len(d)), len(d) - 1)
    optimum = exact(d)
    best_length = length(optimum, d)
    methods = [
        ("Improvement (2-opt)", lambda: improvement(initial, d)),
        ("Hill climbing", lambda: hill_climbing(initial, d)),
        ("Simulated annealing", lambda: simulated_annealing(initial, d)),
        ("Gradient descent", lambda: gradient_descent(d)),
        ("Greedy", lambda: greedy(d)),
    ]
    print("Cities:", dict(zip(NAMES, CITIES)))
    print(f"Initial route: {route_text(initial)} | length={length(initial, d):.6f}")
    print(f"Exact optimum: {route_text(optimum)} | length={best_length:.6f}")
    print()
    print(f"{'Algorithm':<23} {'Length':>10} {'Gap %':>9} {'Steps':>8} {'Time (ms)':>12}")
    routes = []
    for name, solver in methods:
        start = perf_counter()
        answer = solver()
        elapsed = (perf_counter() - start) * 1000
        route, steps = answer[:2]
        assert valid(route, len(d))
        cost = length(route, d)
        gap = max(0.0, (cost - best_length) / best_length * 100)
        print(f"{name:23} {cost:10.6f} {gap:9.3f} {steps:8d} {elapsed:12.3f}")
        routes.append((name, route, answer[2] if len(answer) == 3 else None))
    print("\nRoutes:")
    for name, route, history in routes:
        print(f"{name}: {route_text(route)}")
        if history:
            for i, (before, after, cost) in enumerate(history, 1):
                print(f"  restart {i}: relaxed F {before:.6f} -> {after:.6f}; decoded length {cost:.6f}")


if __name__ == "__main__":
    main()
