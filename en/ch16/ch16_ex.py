"""Chapter 16 exercises. [1],[2] standard library (values from ch16_real);
[3],[4] read DIGITAL_ROOT."""

import os
import random
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")

VOL = [0.154, 0.150, 0.246, 0.307, 0.249, 0.190, 0.242, 0.205, 0.156, 0.163, 0.135]
RAW = [-1.64, -1.68, -0.50, 0.53, -1.90, -1.81, -7.47, -5.20, -7.64, -3.59]


def ranks(a):
    o = sorted(range(len(a)), key=lambda i: a[i])
    r = [0] * len(a)
    for k, i in enumerate(o):
        r[i] = k + 1
    return r


def sp_next(a):
    x, y = ranks(a[:-1]), ranks(a[1:])
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((p - mx) * (q - my) for p, q in zip(x, y))
    return sxy / (sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y)) ** 0.5


print("[Ex.1] how often does volatility persistence 0.43 arise from shuffling?")
obs = sp_next(VOL)
rng = random.Random(161)
hit = 0
for _ in range(20000):
    v = VOL[:]
    rng.shuffle(v)
    hit += sp_next(v) >= obs - 1e-12
print(f"  observed {obs:.3f}, share of 20,000 shuffles at or above {hit / 20000:.3f}")

print("\n[Ex.2] weights chosen with a lower bound of -5% (borrowing allowed)")
pick = [min(max(r, -5.0), 15.0) for r in RAW]
print("  " + ", ".join(f"{p:+.2f}%" for p in pick))
print(f"  negative in {sum(p < 0 for p in pick)} years, at -5% in {sum(p == -5.0 for p in pick)}")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("\nDIGITAL_ROOT (book8_digital_asset) is not set; [3] and [4] skipped."
          " Read the saved output.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import v8  # noqa: E402

cols = ["US_EQ", "US_BOND", "TBILL", "BTC"]
p = v8.panel().loc["2014-09":"2026-06", cols].dropna()

print("\n[Ex.3] rank persistence with calendar years (Jan-Dec)")
yrs = [y for y in range(2015, 2026)]
vol = [p.loc[str(y), "BTC"].std(ddof=1) for y in yrs]
ret = [np.prod(1 + p.loc[str(y), "BTC"]) - 1 for y in yrs]


def sp(a):
    return float(pd.Series(a[:-1]).corr(pd.Series(a[1:]), method="spearman"))


print(f"  {yrs[0]}~{yrs[-1]} ({len(yrs)} years, pairs {len(yrs) - 1}): volatility {sp(vol):+.3f},"
      f" return {sp(ret):+.3f}")

print("\n[Ex.4] windows of the 2020-01 and 2025-01 decisions")
for a, b in (("2017-01", "2019-12"), ("2022-01", "2024-12")):
    w = p.loc[a:b]
    base = 0.6 * w["US_EQ"] + 0.4 * w["US_BOND"]
    sc, sb = w["BTC"].std(ddof=1) * 12 ** 0.5, base.std(ddof=1) * 12 ** 0.5
    rho = np.corrcoef(base, w["BTC"])[0, 1]
    print(f"  {a}~{b}: corr {rho:+.3f}, volatility ratio {sc / sb:.1f}x,"
          f" threshold sb/sc {sb / sc:.3f}, min-var {v8.mv_weight(w.to_numpy(float)) * 100:+.2f}%")
