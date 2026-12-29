"""Chapter 16, real data: rerun V4 and V5 of v8.py, compare with saved
results, and re-measure the descriptions with dates.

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
import core8 as C  # noqa: E402
import v8  # noqa: E402

SAVED = os.path.join(ROOT_ENV, "results8", "main_v")


def saved(q, nm):
    with open(os.path.join(SAVED, q, nm + ".json"), encoding="utf-8") as f:
        return json.load(f)


def btc_index():
    p = v8.panel()
    return p.loc["2014-09":"2026-06", ["US_EQ", "US_BOND", "TBILL", "BTC"]].dropna().index


def main():
    data = v8.data_all()
    X, cal = data["BTC"]
    ix = btc_index()

    print("[1] Verdicts rerun (same seed, B=1999) against saved results")
    for q in ("V4", "V5"):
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
            print(f"    {nm:8s} {d[i]:+.4f} [{lo:+.4f}, {hi:+.4f}]"
                  f" label {int(j['label'][i]):+d} | saved label {sv['label']:+d}")
        print(f"    largest gap to saved result {worst:.2e}")

    print("\n[2] Months when walk-forward set the weight (after 36 months, then January)")
    raw, picked = [], []
    for t in range(v8.TRAIN, len(X)):
        if t == v8.TRAIN or cal[t] == 0:
            m = v8.mv_weight(X[t - v8.TRAIN:t])
            raw.append(m)
            picked.append(float(np.clip(m, 0, 0.15)))
            print(f"    {ix[t]:%Y-%m} (window {ix[t - v8.TRAIN]:%Y-%m}~{ix[t - 1]:%Y-%m}):"
                  f" min-var {m * 100:+6.2f}% -> chosen {picked[-1] * 100:.2f}%")
    with open(os.path.join(SAVED, "V_desc.json"), encoding="utf-8") as f:
        desc = json.load(f)
    same = np.allclose(picked, desc["wf_mv_weights"])
    print(f"    {len(picked)} decisions, zero in {sum(p == 0 for p in picked)},"
          f" same as saved path: {same}")

    print("\n[3] Out-of-sample Sharpe (2017-09~2026-06, 106 months, after costs)")
    for rule in ("MV", "F5"):
        diff = v8.wf_sharpe(X[None], cal, rule)[0]
        print(f"    {rule}: rule - 60/40 = {diff:+.4f}")

    print("\n[4] Year-to-year rank persistence (description): 12-month periods")
    n = len(X) // 12
    for i in range(n):
        s = X[i * 12:(i + 1) * 12]
        r = np.corrcoef(s[:, 3], s[:, 0])[0, 1]
        sd = s[:, 3].std(ddof=1)
        print(f"    {ix[i * 12]:%Y-%m}~{ix[i * 12 + 11]:%Y-%m}: monthly vol {sd:.3f},"
              f" return {np.prod(1 + s[:, 3]) - 1:+8.1%}, stock corr {r:+.2f}")
    print(f"    last {len(X) - n * 12} months dropped: {ix[n * 12]:%Y-%m}~{ix[-1]:%Y-%m}")
    rp = v8.rank_persist(X)
    print("    Spearman (adjacent periods):", {k: (round(v, 3) if isinstance(v, float) else v)
                                    for k, v in rp.items()})
    print("    saved:", {k: (round(v, 3) if isinstance(v, float) else v)
                      for k, v in desc["rank_persist_btc"].items()})


if __name__ == "__main__":
    main()
