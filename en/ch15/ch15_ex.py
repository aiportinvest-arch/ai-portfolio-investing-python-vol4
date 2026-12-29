"""Chapter 15 exercises. [1],[3] standard library; [2],[4] read DIGITAL_ROOT."""

import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
SB, SC, RHO = 0.0934, 0.7191, 0.3094


def pv(w, rho=RHO):
    v = (1 - w) ** 2 * SB ** 2 + w ** 2 * SC ** 2 + 2 * w * (1 - w) * rho * SB * SC
    return math.sqrt(v)


print("[Ex.1] smallest weight whose point change reaches 0.5pp (bisection)")
a, b = 0.0, 0.15
for _ in range(60):
    m = (a + b) / 2
    a, b = (m, b) if pv(m) - SB < 0.005 else (a, m)
print(f"  w = {b * 100:.2f}%  (change at that weight {(pv(b) - SB) * 100:+.3f}pp)")

print("\n[Ex.3] bitcoin share of portfolio variance at a 5% slice")
w = 0.05
share = (w * w * SC ** 2 + w * (1 - w) * RHO * SB * SC) / pv(w) ** 2
print(f"  (w²σc² + w(1-w)ρσbσc) / σp² = {share:.3f}")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("\nDIGITAL_ROOT (book8_digital_asset) is not set; [2] and [4] skipped."
          " Read the saved output.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
import numpy as np  # noqa: E402
import v8  # noqa: E402

print("\n[Ex.2] verdicts had the yardstick been 1pp a year (saved lower ends)")
for wt in v8.W8:
    fn = os.path.join(ROOT_ENV, "results8", "main_v", "V3", v8.wtag(wt) + ".json")
    with open(fn, encoding="utf-8") as f:
        r = json.load(f)
    print(f"  {v8.wtag(wt):6s} lower end {r['lo'] * 100:+.3f}pp -> band 0.5: {r['label']:+d},"
          f" band 1.0: {'+1' if r['lo'] >= 0.01 else '+0'}")

print("\n[Ex.4] bitcoin-stock correlation split at 2020-03")
p = v8.panel().loc["2014-09":"2026-06", ["US_EQ", "US_BOND", "TBILL", "BTC"]].dropna()
PARTS = (("2014-09~2020-02", p.loc[:"2020-02"]), ("2020-03~2026-06", p.loc["2020-03":]),
         ("2014-09~2020-07 (engine 1st)", p.iloc[:71]),
         ("2020-08~2026-06 (engine 2nd)", p.iloc[-71:]))
for nm, part in PARTS:
    r = np.corrcoef(part["BTC"], part["US_EQ"])[0, 1]
    print(f"  {nm:28s} {len(part):3d} months  corr {r:+.3f}")
