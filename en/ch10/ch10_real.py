"""Chapter 10, real data: rerun tax8.tax_stats and core8.judge on
S1_BTC and compare with the saved results (results8/main/Q10).

Set DIGITAL_ROOT to the book8_digital_asset folder. Nothing is
written there (the numba cache goes to a temp folder).
Same seed and order as the Q10 branch of run8.stats
(rng_for(10,0,0,0), then sb_index(142, 1999, 6)).
"""

import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"),
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "Without the original engine, read the saved output. (Set"
        " DIGITAL_ROOT to the book8_digital_asset folder.)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import tax8 as T  # noqa: E402

SESOI = R.QS["Q10"]["sesoi"]  # 0.0025


def main():
    t0 = time.time()
    X, cal, dates = R.sample("S1_BTC")
    rng = C.rng_for(R.QS["Q10"]["qi"], 0, 0, 0)
    IDX = C.sb_index(len(X), R.B_MAIN, R.L_BLOCK, rng)
    d, D, names = T.tax_stats(X, cal, IDX)
    J = C.judge(d, D, SESOI)
    print(
        f"Sample {dates[0]:%Y-%m} to {dates[-1]:%Y-%m}, {len(X)} months,"
        f" {IDX.shape[0]} resamples, yardstick ±{SESOI * 100:.2f}%p, c = {J['c']:.4f}"
    )
    base = os.path.join(
        ROOT_ENV, "results8", "main", "Q10", "S1_BTC"
    )
    print(
        "cell      estimate d  interval [d-cs, d+cs]  label  diff vs saved"
    )
    worst = 0.0
    for i, nm in enumerate(names):
        sv = json.load(
            open(os.path.join(base, nm + ".json"), encoding="utf-8")
        )
        lo, hi = (
            d[i] - J["c"] * J["s"][i],
            d[i] + J["c"] * J["s"][i],
        )
        diff = max(abs(d[i] - sv["d"]), abs(J["s"][i] - sv["s"]))
        worst = max(worst, diff)
        print(
            f"{nm:<10} {d[i] * 100:7.2f}%p  [{lo * 100:6.2f}, {hi * 100:6.2f}]%p  "
            f" {int(J['label'][i]):>2}   {diff:.1e}"
        )
    print(
        f"Max d, s difference from saved {worst:.1e}; difference in c"
        f" {abs(J['c'] - sv['c']):.1e}"
    )
    # levels: after-tax growth of 60/40 and +5% on the actual path
    S, names2, pairs = T.q10_specs()
    a = np.empty((1, len(S)))
    T.tax_batch(X, np.arange(len(X))[None, :], cal, S, a)
    print(
        "After-tax yearly growth on the actual path (%): 60/40 -> +5% BTC"
    )
    for k, (i, j) in zip(names2, pairs):
        print(
            f"  {k:<10} {a[0, j] * 100:6.2f} → {a[0, i] * 100:6.2f}"
        )
    # what tax takes: drop in growth from T0 to T2
    print("Growth T2 takes vs T0 (pp): rule, 60/40, 60/40+BTC5%")
    idx = {k: n for n, k in enumerate(names2)}
    for r in T.TAX_RULES:
        i0, j0 = pairs[idx["T0_" + r]]
        i2, j2 = pairs[idx["T2_" + r]]
        print(
            f"  {r:<7} {(a[0, j0] - a[0, j2]) * 100:5.2f} "
            f" {(a[0, i0] - a[0, i2]) * 100:5.2f}"
        )
    b0 = S[pairs[idx["T2_BAND50"]][1]]
    b1 = S[pairs[idx["T2_BH"]][1]]
    print(
        "Is the BAND50 60/40 baseline the same as BH 60/40:",
        a[0, pairs[idx["T2_BAND50"]][1]]
        == a[0, pairs[idx["T2_BH"]][1]],
        "(at w=0 the band never triggers)",
        b0[:2],
        b1[:2],
    )
    print(f"Elapsed {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
