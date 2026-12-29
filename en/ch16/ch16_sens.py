"""Chapter 16 sensitivity: chance level of rank persistence, start month,
training window, fixed weights, cost and V4 block length.

The engine is read only. v8.TRAIN is changed only in this script, then reset.
Run with DIGITAL_ROOT set to the book8_digital_asset folder.
"""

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

B = 1999


def spearman(a):
    return float(pd.Series(a[:-1]).corr(pd.Series(a[1:]), method="spearman"))


def seg_stats(X, off):
    """Rank persistence of volatility, return after skipping off months."""
    Y = X[off:]
    n = len(Y) // 12
    seg = [Y[i * 12:(i + 1) * 12] for i in range(n)]
    vol = np.array([s[:, 3].std(ddof=1) for s in seg])
    ret = np.array([np.prod(1 + s[:, 3]) - 1 for s in seg])
    return n - 1, spearman(vol), spearman(ret), vol


def judge_v5(X, cal, rules, seed=(35, 0, 0, 0)):
    rng = C.rng_for(*seed)
    IDX = C.sb_index(len(X), B, v8.L_BLOCK, rng)
    d = np.array([v8.wf_sharpe(X[None], cal, r)[0] for r in rules])
    D = np.stack([v8.wf_sharpe(X[IDX], cal, r) for r in rules], -1)
    j = C.judge(d, D, v8.YARD["V5"])
    return d, d - j["c"] * j["s"], d + j["c"] * j["s"], j["label"]


def main():
    data = v8.data_all()
    X, cal = data["BTC"]

    print("[A] How large can a 10-pair Spearman be by chance? (20,000 shuffles)")
    _, rv, rr, vol = seg_stats(X, 0)
    rng = np.random.default_rng(16)
    sims = np.array([spearman(rng.permutation(vol)) for _ in range(20000)])
    q95, q975 = np.quantile(sims, 0.95), np.quantile(sims, 0.975)
    print(f"    shuffled order: 95th pct {q95:.3f}, 97.5th pct {q975:.3f}")
    print(f"    share at or above volatility persistence {rv:.3f}: {np.mean(sims >= rv):.3f}")

    print("\n[B] Other start months for the 12-month periods (engine: 2014-09)")
    cols = ["US_EQ", "US_BOND", "TBILL", "BTC"]
    ix = v8.panel().loc["2014-09":"2026-06", cols].dropna().index
    for off in (0, 3, 4, 6, 9):
        npair, rv, rr, _ = seg_stats(X, off)
        print(f"    start {ix[off]:%Y-%m}: pairs {npair}, volatility {rv:+.3f}, return {rr:+.3f}")

    print("\n[C] Other training windows (MV rule, point and verdict)")
    keep = v8.TRAIN
    try:
        for tr in (24, 36, 60):
            v8.TRAIN = tr
            w = [float(np.clip(v8.mv_weight(X[t - tr:t]), 0, 0.15))
                 for t in range(tr, len(X)) if t == tr or cal[t] == 0]
            d, lo, hi, lab = judge_v5(X, cal, ("MV", "F5"))
            print(f"    window {tr}: {len(w)} decisions, nonzero in {sum(x > 0 for x in w)},"
                  f" max {max(w) * 100:.2f}% | MV {d[0]:+.4f} [{lo[0]:+.4f}, {hi[0]:+.4f}]"
                  f" F5 {d[1]:+.3f} [{lo[1]:+.3f}, {hi[1]:+.3f}]")
    finally:
        v8.TRAIN = keep

    print("\n[D] Fixed weights of 1, 3, 5, 10% (106 months, Sharpe gap after costs)")
    for fw in (0.01, 0.03, 0.05, 0.10):
        tgt = np.zeros(len(X))
        tgt[v8.TRAIN:] = fw
        e, b, tb, c = X[:, 0], X[:, 1], X[:, 2], X[:, 3]

        def sh(wt):
            t3 = np.stack([0.6 * (1 - wt), 0.4 * (1 - wt), wt], -1)
            ret = np.stack([e, b, c], -1)
            gross = (t3 * ret).sum(-1)
            drift = t3 * (1 + ret)
            drift = drift / drift.sum(-1, keepdims=True)
            prev = np.concatenate([t3[:1], drift[:-1]], 0)
            turn = np.abs(t3 - prev)
            cost = turn[:, 0] * v8.CO + turn[:, 1] * v8.CO + turn[:, 2] * v8.CC
            ex = (gross - cost - tb)[v8.TRAIN:]
            return ex.mean() / ex.std(ddof=1) * np.sqrt(12)

        s1, s0 = sh(tgt), sh(np.zeros(len(X)))
        print(f"    {fw * 100:4.0f}%: rule Sharpe {s1:.3f}, 60/40 Sharpe {s0:.3f}, gap {s1 - s0:+.3f}")
    print(f"    (check) is 5% the engine's F5: {v8.wf_sharpe(X[None], cal, 'F5')[0]:+.4f}")

    print("\n[E] Coin trading cost from 0.2% to 1% (point estimates)")
    keep = v8.CC
    try:
        for cc in (0.002, 0.01):
            v8.CC = cc
            print(f"    cost {cc * 100:.1f}%: MV {v8.wf_sharpe(X[None], cal, 'MV')[0]:+.4f},"
                  f" F5 {v8.wf_sharpe(X[None], cal, 'F5')[0]:+.4f}")
    finally:
        v8.CC = keep

    print("\n[F] V4 block length (bitcoin monthly return autocorrelation [interval])")
    for L in (3.0, 6.0, 12.0):
        rng = C.rng_for(34, 0, 0, 0)
        ds, Ds = [], []
        for a in ("BTC", "ETH"):
            Xa, _ = data[a]
            IDX = C.sb_index(len(Xa), B, L, rng)
            ds.append(v8.v4(Xa))
            Ds.append(v8.v4(Xa[IDX]))
        d, D = np.concatenate(ds), np.concatenate(Ds, 1)
        j = C.judge(d, D, 0.10)
        s = j["s"]
        print(f"    L={L:4.0f}: BTC-ret {d[0]:+.3f} [{d[0] - j['c'] * s[0]:+.3f},"
              f" {d[0] + j['c'] * s[0]:+.3f}]  ETH-abs {d[3]:+.3f}"
              f" [{d[3] - j['c'] * s[3]:+.3f}, {d[3] + j['c'] * s[3]:+.3f}]"
              f"  labels {[int(x) for x in j['label']]}")


if __name__ == "__main__":
    main()
