"""Chapter 20 sensitivity: only x8 functions, one change at a time.

(a) Lower the 72-month minimum to 60: DOT enters
(b) Slice 1%, 5%, 10%: variance share (next to BTC, same months)
(c) Looser thin-month rule (15 closes, 7-day gap): does the start move?
(d) Range: 2.5-97.5 (engine) vs 5-95, block 3, 6, 12
(e) 60/40 volatility over each coin's months (vs the fixed 9.34%)
  DIGITAL_ROOT = the book8_digital_asset folder
"""
import os
import sys
import time

sys.dont_write_bytecode = True
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("DIGITAL_ROOT (book8_digital_asset folder) was not found.")
    print("Without the original engine, read the saved output.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import x8  # noqa: E402

t0 = time.time()
P, incl, excl = x8.build()
syms = list(incl)


def zmat(r, btc=False):
    d = P.loc[r.index]
    c = d["BTC"].to_numpy() if btc else r.to_numpy()
    return np.column_stack([d["US_EQ"], d["US_BOND"], c, d["BTC"]]).astype(float)


def share_w(Z, w):
    """Share at weight w (x8.stat_vec formula with w for 0.05)."""
    Pm = 0.6 * Z[:, 0] + 0.4 * Z[:, 1]
    c = Z[:, 2]
    mix = (1 - w) * Pm + w * c
    cv = np.cov(Pm, c)[0, 1]
    return (w * w * c.var(ddof=1) + w * (1 - w) * cv) / mix.var(ddof=1)


print("[a] coins that enter with MIN_MONTHS 60")
for sym, k in x8.COINS:
    if sym in excl:
        r = x8.coin_returns(k)
        r = r[r.index.isin(P.dropna(subset=["US_EQ", "US_BOND", "BTC"]).index)]
        if len(r) < 60:
            print(f"    {sym}: {len(r)} months, short of 60")
            continue
        o = x8.summarize(zmat(r), 20)
        b = x8.summarize(zmat(r, True), 20)
        print(f"    {sym}: {len(r)} months ({r.index[0]}~) vol. {o['vol']['est']*100:.1f}%"
              f" share {o['share5']['est']*100:.1f}%"
              f" [{o['share5']['lo']*100:.1f}, {o['share5']['hi']*100:.1f}]"
              f" / BTC same {b['share5']['est']*100:.1f}%")
        com = None
        for s in syms + [sym]:
            ix = r.index if s == sym else incl[s].index
            com = ix if com is None else com.intersection(ix)
        print(f"    with {sym}: common window {com[0]}~{com[-1]}, {len(com)} months")

print("[b] variance share (%) by slice weight: coin / BTC same months")
print("    coin     1%           5%           10%")
for s in syms:
    Z, Zb = zmat(incl[s]), zmat(incl[s], True)
    cells = "  ".join(f"{share_w(Z, w)*100:5.1f}/{share_w(Zb, w)*100:4.1f}"
                      for w in (0.01, 0.05, 0.10))
    print(f"    {s:5s} {cells}")

print("[c] months entering by thin-month rule (<n closes or gap >g days)")
for nmin, gmax in ((20, 3), (15, 7), (25, 2)):
    row = []
    for sym, k in x8.COINS:
        M = x8.D.month_end(x8.D.kraken(k)).loc[:x8.END]
        bad = M[(M["n_days"] < nmin) | (M["max_gap"] > gmax)]
        st = M.index[0] if len(bad) == 0 else max(M.index[0], bad.index[-1] + 1)
        n = len(pd.period_range(st, x8.END, freq="M")) - 1
        row.append(f"{sym}{n}")
    print(f"    ({nmin:2d},{gmax}) " + " ".join(row))

print("[d] 5% share range: percentile definition and block length L")
print("    coin  L   2.5-97.5     5-95")
for s in ["XRP", "LINK", "DOGE"]:
    Z = zmat(incl[s])
    for L in (3.0, 6.0, 12.0):
        IDX = C.sb_index(len(Z), x8.B_MAIN, L, C.rng_for(x8.QA, 10 + syms.index(s), 0, 0))
        bs = x8.stat_vec(Z[IDX])[:, 4] * 100
        q = np.quantile(bs, [0.025, 0.975, 0.05, 0.95])
        print(f"    {s:5s}{L:3.0f}  {q[0]:4.1f}~{q[1]:4.1f}  {q[2]:4.1f}~{q[3]:4.1f}")
print("[e] 60/40 volatility (%) in each coin's months; approx. vs engine")
for s in syms:
    Z = zmat(incl[s])
    pm = 0.6 * Z[:, 0] + 0.4 * Z[:, 1]
    sp = pm.std(ddof=1) * np.sqrt(12)
    sc = Z[:, 2].std(ddof=1) * np.sqrt(12)
    rho = np.corrcoef(pm, Z[:, 2])[0, 1]
    w = x8.W5
    cov = rho * sc * sp
    vm = (1 - w) ** 2 * sp * sp + w * w * sc * sc + 2 * w * (1 - w) * cov
    ap = (w * w * sc * sc + w * (1 - w) * cov) / vm
    print(f"    {s:5s} 60/40 {sp*100:5.2f}  approx {ap*100:5.1f}  engine {share_w(Z, w)*100:5.1f}")
print("[f] run time", f"{time.time() - t0:.1f} s")
