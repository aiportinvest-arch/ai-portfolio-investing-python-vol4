"""Chapter 7, try it: depeg grid (chance x loss), break-even chance, two risks with equal expected loss.

Multiplied-out assumptions and a synthetic simulation; no stablecoin prices or depeg history are used.
The T-bill return 3.81% is the book's stored value (2025-07 to 2026-06), entered as a constant.
"""

import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
random.seed(20261008)
PS = (
    0.005,
    0.02,
    0.05,
)  # chance the peg breaks within a year (as desc8.q7)
LS = (0.03, 0.10, 0.30, 0.90)  # share lost if it breaks
TB12 = (
    0.03808  # book: T-bill return over the sample's last 12 months
)

# 1) grid: cell = p x L (expected yearly loss)
print("p \\ loss   " + "".join(f"{L:>9.0%}" for L in LS))
for p in PS:
    print(f"  {p:5.1%}  " + "".join(f"{p * L:9.3%}" for L in LS))
worst = max(p * L for p in PS for L in LS)
n_over = sum(1 for p in PS for L in LS if p * L > TB12)
print(
    f"Cells above the T-bill {TB12:.2%}: {n_over}; worst cell {worst:.1%} ({worst / TB12:.0%} of the T-bill)"
)

# 2) break-even: chance at which expected loss equals the T-bill return, p* = TB12 / L
print(
    "Break-even chance p* = T-bill / loss: "
    + ", ".join(f"loss {L:.0%} -> {TB12 / L:.1%}" for L in LS)
)

# 3) holding USD 10,000 for a year (chance 2%, loss 10%)
print(
    f"USD 10,000, 2% chance, 10% loss: expected loss {10000 * 0.02 * 0.10:.0f} USD a year, "
    f"loss in a break year {10000 * 0.10:.0f} USD, T-bill income {10000 * TB12:.0f} USD"
)

# 4) two risks with the same expected loss (0.2% a year), 10,000 ten-year paths
for p, L in ((0.02, 0.10), (0.002, 1.00)):
    ends, hit = [], 0
    for _ in range(10000):
        v, broke = 1.0, False
        for year in range(10):
            if random.random() < p:
                v *= 1 - L
                broke = True
        ends.append(v)
        hit += broke
    ends.sort()
    mean_loss = 1 - sum(ends) / len(ends)
    print(
        f"p {p:.1%} L {L:.0%}: 10 yrs no break {(1 - p) ** 10:.1%} (sim. {1 - hit / 10000:.1%}), "
        f"mean loss {mean_loss:.2%}, worst 1% loss {1 - ends[99]:.0%}"
    )
