"""文字演算法：比較動態規劃與無記憶化遞迴的 Levenshtein 編輯距離。"""

import argparse
from time import perf_counter


def edit_distance_dp(source, target):
    """回傳最小編輯距離與完整 DP 表格。"""
    m, n = len(source), len(target)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    # 將字串變成空字串需要刪除；空字串變成目標需要插入。
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if source[i - 1] == target[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,         # 刪除
                dp[i][j - 1] + 1,         # 插入
                dp[i - 1][j - 1] + cost,  # 保留或替換
            )
    return dp[m][n], dp


def edit_distance_recursive(source, target, max_calls=2_000_000):
    """純遞迴：不使用 DP 表格、快取或記憶化。回傳距離與呼叫次數。"""
    calls = 0

    def solve(i, j):
        nonlocal calls
        calls += 1
        if calls > max_calls:
            raise RuntimeError("超過遞迴呼叫次數上限，請縮短輸入字串")

        if i == 0:
            return j
        if j == 0:
            return i

        if source[i - 1] == target[j - 1]:
            return solve(i - 1, j - 1)

        return 1 + min(
            solve(i - 1, j),     # 刪除
            solve(i, j - 1),     # 插入
            solve(i - 1, j - 1), # 替換
        )

    distance = solve(len(source), len(target))
    return distance, calls


def edit_operations(source, target, dp):
    """從 DP 表右下角回溯，找出一組最短編輯操作。"""
    i, j = len(source), len(target)
    ops = []
    while i > 0 or j > 0:
        if i > 0 and j > 0:
            cost = int(source[i - 1] != target[j - 1])
            if dp[i][j] == dp[i - 1][j - 1] + cost:
                action = "replace" if cost else "keep"
                ops.append((action, source[i - 1], target[j - 1]))
                i -= 1
                j -= 1
                continue

        if i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            ops.append(("delete", source[i - 1], ""))
            i -= 1
        else:
            ops.append(("insert", "", target[j - 1]))
            j -= 1

    return list(reversed(ops))


def print_table(source, target, dp):
    """顯示 DP 計算矩陣（ε 代表空字串）。"""
    print("      " + " ".join(f"{ch:>3}" for ch in ["ε"] + list(target)))
    for ch, row in zip(["ε"] + list(source), dp):
        print(f"{ch:>4}  " + " ".join(f"{value:>3}" for value in row))


def compare(source, target, show_table=True):
    print(f"Source: {source!r}")
    print(f"Target: {target!r}")
    start = perf_counter()
    dp_distance, table = edit_distance_dp(source, target)
    dp_time = (perf_counter() - start) * 1000

    print(f"DP distance: {dp_distance}")
    if show_table:
        print("DP table:")
        print_table(source, target, table)

    print("Optimal edit operations:")
    for action, old, new in edit_operations(source, target, table):
        if action != "keep":
            print(f"  {action}: {old or 'ε'} -> {new or 'ε'}")

    try:
        start = perf_counter()
        rec_distance, calls = edit_distance_recursive(source, target)
        rec_time = (perf_counter() - start) * 1000
        print(f"Recursive distance: {rec_distance}")
        print(f"Same answer: {dp_distance == rec_distance}")
        print(f"DP cells: {(len(source) + 1) * (len(target) + 1)}")
        print(f"Recursive calls: {calls}")
        print(f"DP time: {dp_time:.6f} ms")
        print(f"Recursive time: {rec_time:.6f} ms")
    except (RuntimeError, RecursionError) as exc:
        print(f"Recursive computation stopped: {exc}")
    print()


def benchmark():
    """測試完全不相同的字串，使純遞迴出現較多重複計算。"""
    print("Benchmark: source='a'*n, target='b'*n")
    print(f"{'n':>3} {'distance':>9} {'DP cells':>10} {'rec calls':>12}"
          f" {'DP (ms)':>12} {'rec (ms)':>12}")
    for n in (2, 4, 6, 8):
        a, b = "a" * n, "b" * n
        start = perf_counter()
        d1, _ = edit_distance_dp(a, b)
        dp_time = (perf_counter() - start) * 1000
        start = perf_counter()
        d2, calls = edit_distance_recursive(a, b)
        rec_time = (perf_counter() - start) * 1000
        assert d1 == d2
        print(f"{n:3d} {d1:9d} {(n + 1)**2:10d} {calls:12d}"
              f" {dp_time:12.6f} {rec_time:12.6f}")


def main():
    parser = argparse.ArgumentParser(description="Levenshtein distance comparison")
    parser.add_argument("--source", default="kitten")
    parser.add_argument("--target", default="sitting")
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    if args.benchmark:
        benchmark()
    else:
        compare(args.source, args.target)


if __name__ == "__main__":
    main()
