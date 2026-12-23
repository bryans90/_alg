"""習題一：河內塔的遞迴與非遞迴解法。"""


def hanoi_recursive(n, source="A", auxiliary="B", target="C"):
    """回傳移動步驟，每步為 (圓盤編號, 起點, 終點)。"""
    if n < 0:
        raise ValueError("圓盤數量不可小於零")
    if n == 0:
        return []
    return (
        hanoi_recursive(n - 1, source, target, auxiliary)
        + [(n, source, target)]
        + hanoi_recursive(n - 1, auxiliary, source, target)
    )


def hanoi_iterative(n, source="A", auxiliary="B", target="C"):
    """以堆疊和 while 迴圈模擬遞迴，不呼叫自身。"""
    if n < 0:
        raise ValueError("圓盤數量不可小於零")
    moves = []
    stack = [("solve", n, source, auxiliary, target)]

    while stack:
        action, disk, start, spare, end = stack.pop()
        if action == "move":
            moves.append((disk, start, end))
        elif disk > 0:
            # LIFO：依照執行順序的反方向放入堆疊。
            stack.append(("solve", disk - 1, spare, start, end))
            stack.append(("move", disk, start, spare, end))
            stack.append(("solve", disk - 1, start, end, spare))

    return moves


if __name__ == "__main__":
    n = 3
    print("Recursive:")
    for disk, start, end in hanoi_recursive(n):
        print(f"Disk {disk}: {start} -> {end}")

    print("\nNon-recursive:")
    for disk, start, end in hanoi_iterative(n):
        print(f"Disk {disk}: {start} -> {end}")

    print(f"\nTotal moves: {len(hanoi_iterative(n))}")
