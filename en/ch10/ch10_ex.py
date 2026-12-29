"""Chapter 10 exercise check (standard library only). Uses sell and
december from ch10_try.py."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ch10_try import REGIMES, december, sell  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

print("Ex 1  $10,000 -> sold at $25,000, gain $15,000")
for k, (lt, st) in REGIMES.items():
    print(
        f"  {k}: long-term ${15000 * lt:,.0f}, short-term ${15000 * st:,.0f}"
    )

print("Ex 2  T1: year 1 ST +20, LT -30; year 2 ST +12")
lt, st = REGIMES["T1"]
tax1, carry = december([20.0, -30.0], 0.0, lt, st)
tax2, carry2 = december([12.0, 0.0], carry, lt, st)
print(
    f"  year 1 tax {tax1:.2f}, carry {carry:.2f} / year 2 tax {tax2:.2f}, carry"
    f" {carry2:.2f}"
)

print(
    "Ex 3  what a 0.25 pp a year yardstick compounds to in 30 years"
)
print(f"  1.0025^30 = {1.0025 ** 30:.4f}")

print(
    "Ex 4  T2_Q interval = d ± c·s (saved d=0.031275, s=0.013275, c=2.651495)"
)
d, s, c = (
    0.03127461925578978,
    0.013275315800909326,
    2.6514954738557788,
)
print(
    f"  [{(d - c * s) * 100:.2f}, {(d + c * s) * 100:.2f}]%p, |d| - c·s ="
    f" {(abs(d) - c * s) * 100:.2f}%p (verdict if at least the 0.25%p yardstick)"
)

print("Ex 5  a lot bought in month 0, sold in month 11 or 12")
for t in (11, 12):
    g = [0.0, 0.0]
    sell([[110.0, 100.0, 0]], 0, 110.0, t, g)
    print(f"  sale in month {t}: short {g[0]:.1f}, long {g[1]:.1f}")
