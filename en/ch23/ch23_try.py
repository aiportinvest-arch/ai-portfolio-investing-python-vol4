"""Chapter 23, try it: equity ranges of Chile's five funds, and the
share of a digital-asset slice held outside the pension.

Standard library only. Fund ranges: the table in section 23.1 of the
main book (read 2026-10-10). The volatilities and correlations in
3) and 4) are illustrative assumptions, not real data.
"""
import math
import sys

sys.stdout.reconfigure(encoding="utf-8")

FUNDS = {"A": (0.40, 0.80), "B": (0.25, 0.60),
         "C": (0.15, 0.40), "D": (0.05, 0.20),
         "E": (0.00, 0.05)}

# --- 1. equity range of each fund
print("1) equity range and midpoint by fund"
      " (digital assets not on the list: 0%)")
for f, (lo, hi) in FUNDS.items():
    print(f"   {f}: {lo:.0%}~{hi:.0%},"
          f" midpoint {(lo + hi) / 2:.1%}")
print("   moving A→E cuts the equity maximum",
      f"{FUNDS['A'][1]:.0%} → {FUNDS['E'][1]:.0%}")

# --- 2. digital assets as a share of everything
print("2) pension 90 + outside 10: share q of the outside money"
      " in digital assets")
for q in (0.05, 0.25, 0.50, 1.00):
    print(f"   q = {q:>4.0%} → of the total {0.10 * q:.1%}")

# --- 3. share of risk (assumed numbers)
VOL = {"eq": 0.16, "bd": 0.06, "btc": 0.70, "tb": 0.0}
COR = {("eq", "bd"): 0.10, ("eq", "btc"): 0.30,
       ("bd", "btc"): 0.05}


def cov(a, b):
    if a == b:
        return VOL[a] ** 2
    r = COR.get((a, b), COR.get((b, a), 0.0))
    return r * VOL[a] * VOL[b]


def btc_share(eq_share, q, pension=0.90):
    """pension (equity e, bonds 1-e) + outside (btc q, cash)."""
    w = {"eq": pension * eq_share,
         "bd": pension * (1 - eq_share),
         "btc": (1 - pension) * q,
         "tb": (1 - pension) * (1 - q)}
    var = sum(w[a] * w[b] * cov(a, b) for a in w for b in w)
    contrib = sum(w["btc"] * w[b] * cov("btc", b) for b in w)
    return contrib / var, math.sqrt(var)


print("3) assumed: stocks 16%, bonds 6%, bitcoin 70%,"
      " correlations 0.1/0.3/0.05")
print("   fund  q=5%:share vol | q=25%:share vol |"
      " q=50%:share vol")
for f, (lo, hi) in FUNDS.items():
    e = (lo + hi) / 2
    cells = []
    for q in (0.05, 0.25, 0.50):
        s, v = btc_share(e, q)
        cells.append(f"{s:>6.1%} {v:>6.1%}")
    print(f"   {f}    " + " | ".join(cells))

# --- 4. the q that gives the same share
print("4) q at which bitcoin is 20% of total variance (assumed)")
for f in ("A", "C", "E"):
    e = sum(FUNDS[f]) / 2
    lo, hi = 0.0, 1.0
    for _ in range(60):                       # bisection
        mid = (lo + hi) / 2
        if btc_share(e, mid)[0] < 0.20:
            lo = mid
        else:
            hi = mid
    print(f"   fund {f}: q = {lo:.1%},"
          f" bitcoin in the total {0.10 * lo:.2%}")
