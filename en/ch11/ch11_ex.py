"""Chapter 11 exercise check (standard library only; hand-set
examples and saved values quoted in the book)."""

import sys

sys.stdout.reconfigure(encoding="utf-8")

print("Ex 1  windows: 115 months (2016-12 to 2026-06), s=1..n-h-1")
n = 115
for h in (12, 36):
    print(f"  {h} months: {len(range(1, n - h))}")

print(
    "Ex 2  a constant parallel-market premium k cancels in the ratio"
)
P0, P1 = 100.0, 180.0
for k in (0.0, 0.5, 1.0):
    print(
        f"  k={k:.1f}: sale/purchase = {P1 * (1 + k) / (P0 * (1 + k)):.3f}"
    )
print(
    "  with k=1.0 at purchase, k=0.2 at sale:",
    round(P1 * 1.2 / (P0 * 2.0), 3),
)

print("Ex 3  BADLAR 20.25% compounded 12 months, prices +25%")
dep = (1 + 0.2025 / 12) ** 12
print(f"  nominal x{dep:.4f}, real {dep / 1.25 - 1:+.1%}")

print("Ex 4  100,000 pesos, 3-year deposit, median real -25.97%")
print(
    f"  purchasing power after 3 years: {100000 * (1 - 0.2597):,.0f} pesos"
)

print("Ex 5  break-even multiple 1/((1-c)^2 (1-L))")
for L in (0.0, 0.02, 0.10):
    for c in (0.0, 0.005, 0.03):
        print(
            f"  L={L:.0%} c={c:.1%}: {1 / ((1 - c) ** 2 * (1 - L)):.4f}"
        )
