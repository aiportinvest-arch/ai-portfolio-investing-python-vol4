"""Chapter 31 exercise solutions.

Checked with the functions of ch31_try.py and a small function that
moves three lines of vi8.withdraw.
"""
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch31_try as T  # noqa: E402


def withdraw(W, rs, need, tau):
    """vi8.py:73-75 for one life. Returns monthly shortfalls."""
    short = []
    for r in rs:
        pay = min(need / (1.0 - tau), W)
        short.append(max(need - pay * (1.0 - tau), 0.0))
        W = (W - pay) * (1 + r)
    return short


def main():
    print("Ex 1) Withdrawal rate at which traditional equals taxable\n"
          "      (144.3) when doubled")
    t = 1 - T.taxable(2) / 200
    print(f"  200 x (1 - t) = {T.taxable(2):.1f} -> t = {t * 100:.2f}%")

    print("\nEx 2) Multiples where a taxable account with loss"
          " deduction\n      leaves more than Roth")
    better = []
    for k in range(5, 400, 5):
        g = k / 100
        if T.taxable(g, loss_credit=True) > T.roth(g) + 1e-9:
            better.append(g)
    lo, hi = min(better), max(better)
    print(f"  {lo:.2f} to {hi:.2f} (that is g < 1, only when the slice"
          " loses)")

    print("\nEx 3) Korean example: credit rate 12%, pension tax 4%")
    pay = 9_000_000
    net = pay - round(pay * 0.12)
    left = pay * 2 * (1 - 0.04)
    print(f"  net cost {net:,}, left {left:,.0f},"
          f" multiple {left / net:.3f}")

    print("\nEx 4) Are shortfalls equal for traditional 22% and Roth\n"
          "      (balance x0.78, rate 0)? (5 synthetic paths)")
    rng = random.Random(31)
    for k in range(5):
        rs = [rng.gauss(0.003, 0.03) for _ in range(360)]
        W = rng.uniform(40, 120)
        a = withdraw(W, rs, 0.27, 0.22)
        b = withdraw(W * 0.78, rs, 0.27, 0.0)
        diff = max(abs(x - y) for x, y in zip(a, b))
        print(f"  path {k}: start {W:6.1f}, total short {sum(a):7.3f}"
              f" / {sum(b):7.3f}, max gap {diff:.1e}")


if __name__ == "__main__":
    main()
