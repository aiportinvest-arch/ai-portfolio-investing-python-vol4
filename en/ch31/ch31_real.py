"""Chapter 31, run on real data.

Check Section 31.1 with the only place tax enters the engine
(vi8.py:73-74).

Traditional = balance W saved pre-tax, taken out at rate tau.
Roth type = 22% paid when contributing, so balance 0.78 x W, rate 0.
The same 20,000 lives (seed 43,0,0,0, E level) and the original living
cost S. The original files are only read.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch31_real.py
"""
import json
import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("Without the original engine, read the saved output"
          " (DIGITAL_ROOT is not set).")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

N, CH, T_IN = 20000, 2000, 0.22
VARIANTS = [("Trad. 0% (no tax)", 1.0, 0.0),
            ("Traditional 12%", 1.0, 0.12),
            ("Traditional 22%", 1.0, 0.22),
            ("Traditional 32%", 1.0, 0.32),
            ("Roth (x0.78, 0%)", 1 - T_IN, 0.0)]
TRAD, ROTH = VARIANTS[2][0], VARIANTS[4][0]


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vi.json")
    vi = json.loads(open(path, encoding="utf-8").read())
    S = vi["S"]
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    print(f"Living cost S = {S:.4f} (stored), {S / 12:.4f} needed a"
          " month after tax")
    for w in (0.0, 0.05):
        acc = {v[0]: [0, 0.0] for v in VARIANTS}
        maxdiff = 0.0
        for a in range(0, N, CH):
            r = H.port(LV["equal"][IDX[a:a + CH]], np.full(720, w))
            Wc = np.zeros(r.shape[0])
            for k in range(360):
                Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
            out = {}
            for nm, scale, tau in VARIANTS:
                rr = r[:, 360:720]
                sh, _ = V.withdraw(Wc * scale, rr, "fixed", S, 0.0,
                                   tau, 360)
                out[nm] = sh
                acc[nm][0] += int((sh > 1e-12).any(1).sum())
                acc[nm][1] += float(sh.sum())
            d = float(np.abs(out[TRAD] - out[ROTH]).max())
            maxdiff = max(maxdiff, d)
        print(f"\nBitcoin {w * 100:g}%, E level, 20,000 lives"
              " — this run")
        print("  account             short lives  mean total short")
        for nm, _, _ in VARIANTS:
            p, cum = acc[nm][0] / N * 100, acc[nm][1] / N
            print(f"  {nm:<20}{p:>9.1f}%{cum:>16.3f}")
        print("  Largest monthly shortfall gap, traditional 22% vs"
              f" Roth: {maxdiff:.2e}")
        cellA = vi["A"]["equal"]["w0" if w == 0 else "w5"]
        p0 = cellA["i0_t0"]["p_short"] * 100
        p22 = cellA["i0_t22"]["p_short"] * 100
        print("  Stored results (X_vi.json, experiment A):")
        print(f"    tax 0% {p0:.1f}%, tax 22% {p22:.1f}%")
    print(f"\nEnd ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
