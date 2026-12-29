"""Chapter 15, real data: rerun V1, V2, V3 of v8.py, compare with
results8/main_v, and re-measure the descriptive values.

The engine is read only (v8.main writes files, so it is not called).
Run with DIGITAL_ROOT set to the book8_digital_asset folder.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
ENGINE = os.path.join(ROOT_ENV or "", "engine8")
if not ROOT_ENV or not os.path.isfile(os.path.join(ENGINE, "v8.py")):
    print("DIGITAL_ROOT (the book8_digital_asset folder) is not set."
          " Read the saved output.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import v8  # noqa: E402

SAVED = os.path.join(ROOT_ENV, "results8", "main_v")


def saved(q, nm):
    with open(os.path.join(SAVED, q, nm + ".json"), encoding="utf-8") as f:
        return json.load(f)


def months(asset):
    p = v8.panel()
    start = "2014-09" if asset == "BTC" else "2016-01"
    s = p.loc[start:"2026-06", ["US_EQ", "US_BOND", "TBILL", asset]].dropna()
    return s.index


def main():
    data = v8.data_all()
    print("[0] Samples")
    for a in ("BTC", "ETH"):
        ix = months(a)
        print(f"    {a}: {len(ix)} months, {ix[0]:%Y-%m} ~ {ix[-1]:%Y-%m}")
    X, cal = data["BTC"]
    base = 0.6 * X[:, 0] + 0.4 * X[:, 1]
    sb = base.std(ddof=1) * np.sqrt(12)
    sc = X[:, 3].std(ddof=1) * np.sqrt(12)
    rho = np.corrcoef(base, X[:, 3])[0, 1]
    print(f"    yearly volatility: 60/40 {sb:.4f}, bitcoin {sc:.4f} (ratio {sc / sb:.2f}x),"
          f" bitcoin-60/40 correlation {rho:.4f}")

    print("\n[1] Verdicts rerun (same seed, B=1999) against saved results")
    for q in ("V1", "V2", "V3"):
        rng = C.rng_for(v8.QI[q], 0, 0, 0)
        d, D, names = v8.stats(q, data, v8.B_MAIN, rng)
        j = C.judge(d, D, v8.YARD[q])
        worst = 0.0
        print(f"  {q}  yardstick {v8.YARD[q]}  family critical value c = {j['c']:.3f}")
        for i, nm in enumerate(names):
            lo = d[i] - j["c"] * j["s"][i]
            hi = d[i] + j["c"] * j["s"][i]
            sv = saved(q, nm)
            worst = max(worst, abs(d[i] - sv["d"]), abs(lo - sv["lo"]), abs(hi - sv["hi"]))
            if q == "V3":
                print(f"    {nm:6s} {d[i] * 100:+6.3f}%p [{lo * 100:+6.3f}, {hi * 100:+6.3f}]"
                      f" label {int(j['label'][i]):+d} | saved label {sv['label']:+d}")
            else:
                print(f"    {nm:8s} {d[i]:+.3f} [{lo:+.3f}, {hi:+.3f}]"
                      f" label {int(j['label'][i]):+d} | saved label {sv['label']:+d}")
        print(f"    largest gap to saved result {worst:.2e}")

    print("\n[2] The two halves of V2 (first h months, last h months)")
    for a in ("BTC", "ETH"):
        Xa, _ = data[a]
        ix = months(a)
        h = len(Xa) // 2
        A, Bh = Xa[:h], Xa[len(Xa) - h:]
        c1, c2 = v8.v1(A), v8.v1(Bh)
        print(f"    {a}: first {ix[0]:%Y-%m}~{ix[h - 1]:%Y-%m}, second {ix[len(Xa) - h]:%Y-%m}~"
              f"{ix[-1]:%Y-%m} ({h} months each)")
        print(f"        stock corr {c1[0]:+.3f} -> {c2[0]:+.3f},"
              f" bond corr {c1[1]:+.3f} -> {c2[1]:+.3f}")

    print("\n[3] Minimum-variance weight (description)")
    with open(os.path.join(SAVED, "V_desc.json"), encoding="utf-8") as f:
        desc = json.load(f)
    rng = C.rng_for(33, 1, 0, 0)
    IDX = C.sb_index(len(X), v8.B_MAIN, v8.L_BLOCK, rng)
    mw = v8.mv_weight(X[IDX])
    print(f"    sample {v8.mv_weight(X) * 100:+.2f}%  bootstrap 2.5%~97.5%"
          f" [{np.quantile(mw, 0.025) * 100:+.2f}, {np.quantile(mw, 0.975) * 100:+.2f}]"
          f"  | saved {desc['mv_weight'] * 100:+.2f}%"
          f" [{desc['mv_weight_p025'] * 100:+.2f}, {desc['mv_weight_p975'] * 100:+.2f}]")
    vb, vc = base.var(ddof=1), X[:, 3].var(ddof=1)
    print(f"    had correlation been 0, vb/(vb+vc) = {vb / (vb + vc) * 100:.2f}%")
    print(f"    bitcoin share of portfolio variance at 5% {desc['share_w5_actual']:.3f}"
          f" (if correlation were 1: {desc['share_w5_if_corr1']:.3f})")
    for a in ("ETH",):
        Xa, _ = data[a]
        print(f"    (note) ether sample min-variance weight {v8.mv_weight(Xa) * 100:+.2f}%")

    print("\n[4] 36-month rolling correlation (description)")
    ix = months("BTC")
    s = pd.Series(X[:, 3], ix)
    rc = s.rolling(36).corr(pd.Series(X[:, 0], ix)).dropna()
    rb = s.rolling(36).corr(pd.Series(X[:, 1], ix)).dropna()
    for nm, r in (("stocks", rc), ("bonds", rb)):
        print(f"    {nm}: first window ends {r.index[0]:%Y-%m}, min {r.min():+.3f}({r.idxmin():%Y-%m}),"
              f" max {r.max():+.3f}({r.idxmax():%Y-%m}), last {r.iloc[-1]:+.3f}")
    print(f"    saved: stocks min {desc['rolling36_corr_eq_min']:+.3f} max"
          f" {desc['rolling36_corr_eq_max']:+.3f} last {desc['rolling36_corr_eq_last']:+.3f}")


if __name__ == "__main__":
    main()
