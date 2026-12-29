"""Chapter 13, real data: recompute Q13 and compare with results8/main/Q13.

Set DIGITAL_ROOT to the book8_digital_asset folder. Nothing is written there.
latam8.main13 writes files, so its lines are repeated here with the same seed.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "DIGITAL_ROOT (the book8_digital_asset folder) is not set. Read the saved output."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import latam8 as L  # noqa: E402

NAMES = {"AR": "Argentina", "BR": "Brazil", "MX": "Mexico", "CO": "Colombia"}


def mdd(r):
    w = np.cumprod(1 + r)
    return float((w / np.maximum.accumulate(w) - 1).min())


def main():
    df = L.panel13()
    X = df.to_numpy(float)
    n = len(X)
    cols = list(df.columns[1:])
    print(f"[1] sample: {df.index[0]} to {df.index[-1]}, {n} months")
    print(
        f"    (START={L.START} is the first FX level; returns start at {df.index[0]})"
    )
    print(f"    actual column order of panel13(): {list(df.columns)}")
    print(f"    order assumed by vol_diff and COUNTRIES: ['BTC'] + {L.COUNTRIES}")
    print(
        f"    order matches: {cols == L.COUNTRIES}  -> engine label<-actual column: "
        + ", ".join(f"{a}<-{c}" for a, c in zip(L.COUNTRIES, cols))
    )

    b = X[:, 0]
    print(
        f"\n[2] inputs (actual names): yearly volatility of BTC in dollars {b.std(ddof=1) * np.sqrt(12):.3f}"
    )
    print("    cc    FX monthly sd    FX yearly vol  corr with BTC    mean FX change")
    for k in L.COUNTRIES:
        f = df[k].to_numpy()
        print(
            f"    {k}    {f.std(ddof=1):.4f}           "
            f"{f.std(ddof=1) * np.sqrt(12):.3f}          {np.corrcoef(b, f)[0, 1]:+.3f}"
            f"           {f.mean():+.4f}"
        )

    print("\n[3] approximation vs engine formula (actual names, points per year)")
    for k in L.COUNTRIES:
        f = df[k].to_numpy()
        sb, sf = b.std(ddof=1), f.std(ddof=1)
        r = np.corrcoef(b, f)[0, 1]
        loc = (1 + b) * (1 + f) - 1
        vd = (loc.std(ddof=1) - sb) * np.sqrt(12)
        ap = (np.sqrt(sb * sb + sf * sf + 2 * r * sb * sf) - sb) * np.sqrt(12)
        print(
            f"    {k}: vol_diff {vd * 100:+7.2f}   approx. {ap * 100:+7.2f}   gap (product term) "
            f"{(vd - ap) * 100:+6.2f}"
        )

    print(
        "\n[4] main run again: rng_for(13,0,0,0), B=1,999, L=6, yardstick 0.02"
    )
    rng = C.rng_for(L.QI, 0, 0, 0)
    d, D, names = L.stats13(X, C.sb_index(n, L.B_MAIN, L.L_BLOCK, rng))
    j = C.judge(d, D, L.SESOI13)
    print(f"    family critical value c = {j['c']:.4f}")
    print(
        "    label(column) d [simultaneous int.]     s     p_maxT  lab | saved d, label"
    )
    worst = 0.0
    for i, k in enumerate(names):
        lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
        sv = json.loads(
            open(
                os.path.join(ROOT_ENV, "results8", "main", "Q13", "S_L2016", f"{k}.json"),
                encoding="utf-8",
            ).read()
        )
        diff = max(abs(d[i] - sv["d"]), abs(j["s"][i] - sv["s"]), abs(j["c"] - sv["c"]))
        worst = max(worst, diff)
        print(
            f"    {k}({cols[i]})  {d[i] * 100:+6.2f} [{lo * 100:+6.2f}, "
            f"{hi * 100:+6.2f}]  {j['s'][i] * 100:.2f}"
            f"  {j['p_maxT'][i]:.4f}  {int(j['label'][i]):+d}  | "
            f"{sv['d'] * 100:+6.2f}, {sv['label']:+d}"
        )
    print(f"    largest absolute gap to saved d, s, c: {worst:.2e}")
    print("    corrected labels (read again by actual column name):")
    for i, c in enumerate(cols):
        lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
        print(
            f"    {c} {NAMES[c]:9s} {d[i] * 100:+6.2f} [{lo * 100:+6.2f}, "
            f"{hi * 100:+6.2f}]  label {int(j['label'][i]):+d}"
        )

    print("\n[5] description only: max drawdown (actual names) and saved value")
    for i, k in enumerate(L.COUNTRIES):
        loc = (1 + b) * (1 + df[k].to_numpy()) - 1
        sv = json.loads(
            open(
                os.path.join(ROOT_ENV, "results8", "main", "Q13", "S_L2016", f"{k}.json"),
                encoding="utf-8",
            ).read()
        )
        print(
            f"    {k}: local {mdd(loc):+.3f}   dollar {mdd(b):+.3f}   | local drawdown in saved "
            f"{k}.json {sv['max_drawdown_local']:+.3f}"
        )

    print("\n[6] largest monthly moves of the peso price of a dollar (Argentina)")
    ar = df["AR"].sort_values(ascending=False).head(5)
    for p, v in ar.items():
        print(
            f"    {p}: FX {v:+.3f}, BTC that month (USD) {df.loc[p, 'BTC']:+.3f}, in pesos "
            f"{(1 + df.loc[p, 'BTC']) * (1 + v) - 1:+.3f}"
        )

    nl = json.loads(
        open(os.path.join(ROOT_ENV, "null8", "null_Q13.json"), encoding="utf-8").read()
    )
    print("\n[7] saved null test (null8/null_Q13.json, read only)")
    for w in nl["worlds"]:
        print(
            f"    world {w['world']:9s}: {w['false_verdicts']} false verdicts in {nl['R']} (limit "
            f"33), pass {w['pass']}"
        )


if __name__ == "__main__":
    main()
