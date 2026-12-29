"""Chapter 9 exercise check (standard library only: the hand
calculations redone in code)."""

import math
import sys

sys.stdout.reconfigure(encoding="utf-8")

# Ex 1: annual probability p split into p/12 per month; chance of at
# least one failure over 120 (or 240) months
print("Ex 1  chance of at least one failure")
for p in (0.005, 0.01, 0.02, 0.05):
    print(
        f"  {p * 100:g}% a year: 10y {(1 - (1 - p / 12) ** 120) * 100:5.1f}%   20y"
        f" {(1 - (1 - p / 12) ** 240) * 100:5.1f}%"
    )

# Ex 2: distribution of the failure count (binomial, n=120, q=0.02/12)
print("Ex 2  theoretical failure counts in 10 years at 2% a year")
n, q = 120, 0.02 / 12
for k in range(4):
    print(
        f"  {k}x: {math.comb(n, k) * q ** k * (1 - q) ** (n - k) * 100:6.2f}%"
    )

# Ex 3: one failure sized by the slice weight (times D1 median 0.9983)
print(
    "Ex 3  ratio after one failure = (1 - slice weight then) x 0.9983"
)
for s in (0.05, 0.06, 0.07, 0.0728):
    print(f"  slice {s * 100:.2f}%: {(1 - s) * 0.9983:.4f}")

# Ex 4: E2 vs E1. A 0.13 pp fee gap on a 5% slice for 10 years
print("Ex 4  E2/E1 estimate")
approx = 1 + 0.05 * (0.0025 - 0.0012) * 10
print(
    f"  1 + 0.05 x 0.0013 x 10 = {approx:.5f} (saved result 1.00070)"
)
