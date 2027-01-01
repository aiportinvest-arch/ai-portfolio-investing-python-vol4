"""Chapter 29, run on real data: recompute the shock-timing experiment
(b) of vj8 and check it against the stored results.

Uses vi8.level_returns, vh8.port, vi8.withdraw, core8.rng_for and
core8.sb_index of the original engine8, read only. Nothing is written
into the original folder. To save memory the 20,000 lives are computed
2,000 at a time (lives are independent, so results are the same).
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch29_real.py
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
import vj8 as J  # noqa: E402

N, CH = 20000, 2000
NAMES = {"none": "no shock", "m300": "5 yrs before (300)",
         "m366": "1st year ret. (366)", "m480": "year 10 (480)"}


def cell(LVlv, IDX, w, S, shocks):
    """Same calculation as vj8.cell_A, in chunks.

    shocks: [(month, column, value)]. Returns tax 0% and 22%.
    """
    acc = {t: {"p": 0, "ruin": 0, "cum": 0.0} for t in V.TAUS}
    W360 = []
    for a in range(0, N, CH):
        Z = LVlv[IDX[a:a + CH]].copy()
        for m, col, val in shocks:
            Z[:, m, col] = val
        r = H.port(Z, np.full(720, w))
        Wc = np.zeros(Z.shape[0])
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        W360.append(Wc.copy())
        for tn, tau in V.TAUS.items():
            rr = r[:, 360:720]
            sh, Wf = V.withdraw(
                Wc.copy(), rr, "fixed", S, 0.0, tau, 360)
            acc[tn]["p"] += int((sh > 1e-12).any(1).sum())
            acc[tn]["ruin"] += int((Wf <= 1e-12).sum())
            acc[tn]["cum"] += float(sh.sum())
    med = float(np.median(np.concatenate(W360)))
    out = {}
    for tn in V.TAUS:
        a = acc[tn]
        out[tn] = {"p_short": a["p"] / N, "ruin": a["ruin"] / N,
                   "cum_short": a["cum"] / N, "w360_med": med}
    return out


def show(tab, tn):
    print("shock               kind     E 0%    E 5%    H 0%    H 5%")
    for sn in J.SHOCK_MONTHS:
        for kind in ("btc", "joint"):
            if (sn, kind, "equal", 0.0) not in tab:
                continue
            v = [tab[(sn, kind, lv, w)][tn]["p_short"] * 100
                 for lv in ("equal", "history") for w in (0.0, 0.05)]
            cells = "".join(f"{x:>7.1f}%" for x in v)
            print(f"{NAMES[sn]:<20}{kind:<6}" + cells)


def main():
    t0 = time.time()
    n, LV, e_hist = V.level_returns()
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vj.json")
    vj = json.loads(open(path, encoding="utf-8").read())
    S = vj["S"]
    print(f"Sample {n} months, bitcoin's historical excess monthly"
          f" return {e_hist:.4f},\n living cost S = {S:.4f}")
    Hh = LV["history"]
    lo = [Hh[:, k].min() * 100 for k in (3, 0, 1)]
    print(f"Lowest real monthly return in the 142 months: bitcoin"
          f" {lo[0]:.1f}%,\n U.S. stocks {lo[1]:.1f}%,"
          f" bonds {lo[2]:.1f}%")
    b30, e10 = Hh[:, 3] < -0.30, Hh[:, 0] < -0.10
    nb, ne, nn = int(b30.sum()), int(e10.sum()), int((b30 & e10).sum())
    print(f"Bitcoin below -30%: {nb} months, stocks below -10%:"
          f" {ne} month(s),\n both in the same month: {nn}")
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    print("Shock settings (vj8.py:23-25):", J.SHOCK_MONTHS)
    print("  bitcoin", J.BTC_SHOCK, "stocks", J.STOCK_SHOCK)
    maxdiff, tab = 0.0, {}
    for sn, m in J.SHOCK_MONTHS.items():
        for kind in ("btc", "joint"):
            if m is None and kind == "joint":
                continue
            sh = [] if m is None else [(m, 3, J.BTC_SHOCK)]
            if kind == "joint":
                sh.append((m, 0, J.STOCK_SHOCK))
            for lv in ("equal", "history"):
                for w in (0.0, 0.05):
                    res = cell(LV[lv], IDX, w, S, sh)
                    for tn in V.TAUS:
                        sv = vj["shock"][sn][kind][lv][J.wtag(w)][tn]
                        for key in res[tn]:
                            d = abs(res[tn][key] - sv[key])
                            maxdiff = max(maxdiff, d)
                    tab[(sn, kind, lv, w)] = res
    print(f"Done computing ({time.time() - t0:.0f} s).")
    print(f"Largest difference from stored results: {maxdiff:.2e}")
    print("\nShare of lives with a shortfall (tax 0%, no stable"
          " income) — this run")
    show(tab, "t0")
    print("\nSame table, 22% tax on withdrawals")
    show(tab, "t22")
    print("\nE, tax 0%: median wealth at retirement (med) and mean"
          " total shortfall (cum)")
    for (sn, kind, lv, w), res in tab.items():
        if lv == "equal":
            r = res["t0"]
            med, cum = r["w360_med"], r["cum_short"]
            print(f"  {NAMES[sn]:<20}{kind:<6}{w * 100:>3.0f}%:"
                  f" med {med:6.2f}  cum {cum:5.2f}")
    same = all(abs(r[t]["p_short"] - r[t]["ruin"]) < 1e-12
               for r in tab.values() for t in V.TAUS)
    print("\nIn every cell, 'lives with a shortfall' = 'lives that"
          " ran out':", same)
    Z = LV["equal"][IDX[:CH]].copy()
    base = H.port(Z, np.full(720, 0.05))[:, 366]
    Z[:, 366, 3] = J.BTC_SHOCK
    sb = H.port(Z, np.full(720, 0.05))[:, 366]
    Z[:, 366, 0] = J.STOCK_SHOCK
    sj = H.port(Z, np.full(720, 0.05))[:, 366]

    def q(x):
        qs = np.quantile(x, [0.1, 0.5, 0.9])
        return " ".join(f"{v * 100:6.2f}%" for v in qs)
    print("Portfolio return in month 366 (first 2,000 lives,"
          " 10%/50%/90% quantiles):")
    print("  no shock     ", q(base))
    print("  bitcoin only ", q(sb))
    print("  with stocks  ", q(sj))
    db, dj = np.median(sb - base) * 100, np.median(sj - base) * 100
    print(f"  change from the shock (median): bitcoin only {db:.2f}"
          f" points,\n  with stocks {dj:.2f} points")
    print(f"End ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
