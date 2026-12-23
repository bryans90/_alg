"""HW11：數值微分與積分（由 ChatGPT 協助撰寫、測試）。"""
from itertools import product
from math import prod, sqrt
from random import Random


def derivative(f, x, h=1e-5):
    return (f(x+h)-f(x-h))/(2*h)


def integral_1d(f, a, b, n=1000):
    h = (b-a)/n
    return h*sum(f(a+(i+0.5)*h) for i in range(n))


def gradient(f, x, h=1e-5):
    ans = []
    for i in range(len(x)):
        a, b = list(x), list(x)
        a[i] += h
        b[i] -= h
        ans.append((f(a)-f(b))/(2*h))
    return ans


def bounds(low, high):
    if not low or len(low) != len(high) or any(a > b for a,b in zip(low,high)):
        raise ValueError("invalid bounds")
    return len(low)


def integral(f, low, high, subdivisions=None, max_cells=200_000):
    """通用 n 維中點黎曼積分；自動限制格點數量。"""
    n = bounds(low, high)
    if subdivisions is None:
        subdivisions = min(100, max(1, int(max_cells**(1/n))))
        while subdivisions**n > max_cells:
            subdivisions -= 1
    if not isinstance(subdivisions, int) or subdivisions < 1 or subdivisions**n > max_cells:
        raise ValueError("grid exceeds cell budget")
    h = [(b-a)/subdivisions for a,b in zip(low,high)]
    total = sum(f([low[i]+(idx[i]+0.5)*h[i] for i in range(n)])
                for idx in product(range(subdivisions), repeat=n))
    return prod(h)*total


def monte_carlo(f, low, high, samples=20_000, seed=42):
    """均勻抽樣，回傳積分估計與估計標準誤。"""
    n = bounds(low, high)
    if samples < 2:
        raise ValueError("samples must be >= 2")
    rng = Random(seed)
    mean = m2 = 0.0
    for k in range(1, samples+1):
        x = [rng.uniform(low[i], high[i]) for i in range(n)]
        y = f(x)
        delta = y-mean
        mean += delta/k
        m2 += delta*(y-mean)
    vol = prod(b-a for a,b in zip(low,high))
    return vol*mean, vol*sqrt(max(0.0, m2/(samples-1))/samples)


def mc_1d(f, a, b, samples=20_000, seed=42):
    return monte_carlo(lambda x:f(x[0]), [a], [b], samples, seed)


def separable_integral(functions, low, high, subdivisions=1000):
    """僅適用 f(x)=sum(g_i(x_i))；利用積分線性性，不是通用高維網格。"""
    n = bounds(low, high)
    if len(functions) != n:
        raise ValueError("one function per dimension")
    width = [b-a for a,b in zip(low,high)]
    return sum(integral_1d(functions[i], low[i], high[i], subdivisions)
               *prod(width[:i]+width[i+1:]) for i in range(n))


def f(x):
    return sum(v*v for v in x)


def main():
    print("1. Single variable derivative, numerical integral")
    print("d(x^2)/dx at x=3:", derivative(lambda x:x*x,3))
    print("Integral x^2 over [0,1]:", integral_1d(lambda x:x*x,0,1))
    print("2. Single variable Monte Carlo:", mc_1d(lambda x:x*x,0,1))
    print("3. Gradient and multidimensional integral")
    print("gradient at [1,2,3]:", gradient(f,[1,2,3]))
    print("2D integral:", integral(f,[0]*2,[1]*2))
    print("4. Multidimensional Monte Carlo:", monte_carlo(f,[0]*2,[1]*2))
    print("5–6. Midpoint Riemann and Monte Carlo; exact n/3")
    print("dim  grid    Riemann       separable      Monte Carlo    Std. error    exact")
    for n, k in ((1,100),(2,100),(5,10),(100,1)):
        a,b=[0]*n,[1]*n
        riemann=integral(f,a,b,k)
        sep=separable_integral([lambda t:t*t]*n,a,b)
        mc,se=monte_carlo(f,a,b)
        print(f"{n:3d} {k**n:6d} {riemann:13.6f} {sep:15.6f} {mc:15.6f} {se:13.6f} {n/3:10.6f}")


if __name__=="__main__":
    main()
