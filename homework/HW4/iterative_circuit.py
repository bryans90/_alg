"""習題一：使用不動點迭代法求解非線性電路的電流。"""


def transition(i):
    # 電壓方程式：5 = i + 0.2 * i^2，i 的單位為 mA。
    return 5 / (1 + 0.2 * i)


def residual(i):
    return abs(i + 0.2 * i**2 - 5)


def solve(initial=2.5, tolerance=1e-6, max_iter=100):
    if not 2 <= initial <= 5:
        raise ValueError("請輸入 2 至 5 mA 之間的初始值")
    if tolerance <= 0 or max_iter < 1:
        raise ValueError("容許誤差與最大迭代次數必須為正數")

    i = initial
    print(f"{'Step':>4} {'I (mA)':>14} {'Change (mA)':>15} {'Residual (V)':>15}")
    print(f"{0:>4} {i:>14.9f} {'-':>15} {residual(i):>15.3e}")

    for step in range(1, max_iter + 1):
        next_i = transition(i)
        change = abs(next_i - i)
        error = residual(next_i)
        print(f"{step:>4} {next_i:>14.9f} {change:>15.3e} {error:>15.3e}")

        # 同時檢查電流變化量與原方程式的電壓殘差。
        if change < tolerance and error < tolerance:
            return next_i, step, True

        i = next_i

    return i, max_iter, False


if __name__ == "__main__":
    current, steps, converged = solve()
    print(f"\nConverged: {converged}")
    print(f"Current = {current:.9f} mA")
    print(f"Iterations = {steps}")
    print(f"Residual = {residual(current):.3e} V")
