"""Chapter 18 on the real data: rerun ce8.retire (the V8 retirement
simulation) with the same seed and the same 20,000 lives and compare

with the stored results. ce8.retire() writes a JSON at its end, so it
is not called: its body (ce8.py:292-328) is reproduced here, using the
original data (ce8.panel), resampling index (core8.sb_index), seed
(core8.rng_for) and cost constants. Lives are run 2,000 at a time
(they are independent). Part [5] does the same for
x8.retire_accounts (withdrawal tax, balance-based withdrawal) and
compares with X_accounts.json.
  DIGITAL_ROOT = the book8_digital_asset folder
"""
import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("DIGITAL_ROOT (book8_digital_asset folder) was not found.")
    print("Without the original engine, read the saved output.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ce8 as E  # noqa: E402

N, CHUNK = 20000, 2000
WEIGHTS = [0.0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]


def scenarios(X):
    """Two sets of real returns: as in history, and with bitcoin's
    monthly mean moved to the stock mean."""
    infl = X[:, 3]
    real = (1 + X[:, [0, 1, 2, 4]]) / (1 + infl[:, None]) - 1  # EQ,BD,TB,BTC
    sh = real.copy()
    sh[:, 3] = real[:, 3] - real[:, 3].mean() + real[:, 0].mean()
    return {"history": real, "equal_mean": sh}


def lag1(a):
    """Shift by one month (first is 0): weights drifted last month."""
    return np.concatenate([np.zeros((a.shape[0], 1)), a[:, :-1]], 1)


def life(Z, w, rate=0.04, acc=360):
    """Same computation as ce8.py:306-326.
    Z (m, 720, 4) -> ruin, wealth at retirement, worst late fall."""
    m = Z.shape[0]
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    e, b, c = Z[..., 0], Z[..., 1], Z[..., 3]
    gross = te * e + tb * b + tc * c
    g1 = 1 + gross
    pe = lag1(te * (1 + e) / g1)
    pb = lag1(tb * (1 + b) / g1)
    pc = lag1(tc * (1 + c) / g1)
    cost = E.CO * (np.abs(te - pe) + np.abs(tb - pb)) + E.CC * np.abs(tc - pc)
    r = gross - cost
    W = np.zeros(m)
    ruin = np.zeros(m, bool)
    wd = w360 = None
    for t in range(Z.shape[1]):
        if t < acc:
            W = (W + 1.0 / 12.0) * (1 + r[:, t])
        else:
            if t == acc:
                w360 = W.copy()
                wd = rate / 12.0 * w360
            W = (W - wd) * (1 + r[:, t])
            ruin |= W <= 0
            W = np.where(ruin, 0.0, W)
    idxr = np.cumprod(1 + r[:, acc - 60:acc], 1)
    dd = (idxr / np.maximum.accumulate(idxr, 1) - 1).min(1)
    return ruin, w360, dd


TAUS = {"t0": 0.0, "t10": 0.10, "t22": 0.22, "t32": 0.32}


def accounts(Z, w):
    """Same as x8.py:182-216 (retire_accounts): ruin and 'under 25%
    left' by tax rate, lowest spending ratio of balance-based draws."""
    m = Z.shape[0]
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    e, b, c = Z[..., 0], Z[..., 1], Z[..., 3]
    gross = te * e + tb * b + tc * c
    g1 = 1 + gross
    pe = lag1(te * (1 + e) / g1)
    pb = lag1(tb * (1 + b) / g1)
    pc = lag1(tc * (1 + c) / g1)
    r = gross - (E.CO * (np.abs(te - pe) + np.abs(tb - pb)) + E.CC * np.abs(tc - pc))
    W = np.zeros(m)
    for t in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[:, t])
    w360 = W.copy()
    out = {}
    for tn, tau in TAUS.items():
        wd = 0.04 / 12.0 * w360 / (1.0 - tau)   # gross-up for 4% net
        Wf = w360.copy()
        ruin = np.zeros(m, bool)
        for t in range(360, 720):
            Wf = (Wf - wd) * (1 + r[:, t])
            ruin |= Wf <= 0
            Wf = np.where(ruin, 0.0, Wf)
        out["ruin_" + tn] = ruin
        out["left_lt25_" + tn] = Wf < 0.25 * w360
    Wp = w360.copy()
    spend = np.zeros((m, 30))
    for k in range(30):                  # yearly: balance / years left
        a = Wp / (30 - k)
        spend[:, k] = a
        for mm in range(12):
            Wp = np.maximum((Wp - a / 12.0) * (1 + r[:, 360 + 12 * k + mm]), 0.0)
    out["min_ratio"] = (spend / spend[:, [0]]).min(1)
    return out


def run(R4, IDX, w, rate=0.04):
    """Run all lives CHUNK at a time and concatenate."""
    out = [life(R4[IDX[i:i + CHUNK]], w, rate) for i in range(0, len(IDX), CHUNK)]
    return [np.concatenate([o[k] for o in out]) for k in range(3)]


if __name__ == "__main__":
    t0 = time.time()
    X, cal, idx = E.panel()
    n = len(X)
    S = scenarios(X)
    print(f"[1] sample {n} months {idx[0]:%Y-%m} to {idx[-1]:%Y-%m}, real returns")
    print("    scenario   yearly mean(x12): stocks bonds  bills  bitcoin"
          " | volatility: stocks bitcoin")
    for nm, R4 in S.items():
        mu = R4.mean(0) * 12 * 100
        sd = R4.std(0, ddof=1) * np.sqrt(12) * 100
        print(f"    {nm:10s} {mu[0]:5.2f}% {mu[1]:5.2f}% {mu[2]:5.2f}% {mu[3]:6.2f}%"
              f" | {sd[0]:4.1f}% {sd[3]:5.1f}%")
    rh, re_ = S["history"][:, 3], S["equal_mean"][:, 3]
    rho = np.corrcoef(rh, S["history"][:, 0])[0, 1]
    print(f"    bitcoin gap between scenarios: {(rh - re_)[0] * 100:.3f} pts every month")
    print(f"    same sd ({rh.std():.6f} = {re_.std():.6f}), corr. with stocks {rho:.4f}")

    rng = C.rng_for(43, 0, 0, 0)
    IDX = C.sb_index(720, N, E.L_BLOCK, rng, total=n)
    jumps = (IDX[:, 1:] != (IDX[:, :-1] + 1) % n).sum(1)
    nb = 1 + jumps.mean()
    print(f"[2] index {IDX.shape}, mean blocks per life {nb:.0f}"
          f" (mean length about {720 / nb:.1f} months)")
    print(f"    each original month appears {720 / n:.2f} times per life")

    path = os.path.join(ROOT, "results8", "main_c", "V8_retire.json")
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)
    print("[3] recompute 20,000 lives")
    print("    scenario   weight  ruin  wealth at retirement(10th, median)"
          "  late fall(mean, >30%)")
    worst = 0.0
    for sname, R4 in S.items():
        for w in WEIGHTS:
            ru, wl, dd = run(R4, IDX, w)
            rec = {"ruin": ru.mean(), "w360_p10": np.quantile(wl, 0.10),
                   "w360_med": np.median(wl), "dd_mean": dd.mean(),
                   "dd_gt30": (dd < -0.30).mean(), "dd_p10": np.quantile(dd, 0.10)}
            sv = saved[sname][E.wtag(w)]
            worst = max(worst, max(abs(rec[k] - sv[k]) for k in rec))
            print(f"    {sname:10s} {w * 100:4.1f}% {rec['ruin'] * 100:5.2f}%"
                  f"  {rec['w360_p10']:6.1f} {rec['w360_med']:6.1f}"
                  f"  {rec['dd_mean'] * 100:6.1f}% {rec['dd_gt30'] * 100:5.1f}%")
    print(f"    max gap vs stored V8_retire.json {worst:.1e}")
    print("[4] Note: 1/12 a month for 360 months = 30.0 paid in (real).")
    print("    With zero return wealth is 30; 4% of it = 1.2 a year")
    path = os.path.join(ROOT, "results8", "main_x", "X_accounts.json")
    with open(path, encoding="utf-8") as f:
        xs = json.load(f)
    print("[5] ruin (%) and under-25%-left (%) by tax; balance-based draws")
    print("    ruin (tax 0/10/22/32%) | under 25% (0/10/22/32%)"
          " | lowest draw ratio, 10th pct")
    worst = 0.0
    for sname, R4 in S.items():
        for w in WEIGHTS:
            parts = [accounts(R4[IDX[i:i + CHUNK]], w) for i in range(0, N, CHUNK)]
            a = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
            rec = {k: float(v.mean()) for k, v in a.items() if k != "min_ratio"}
            rec["prop_min_ratio_p10"] = float(np.quantile(a["min_ratio"], 0.10))
            sv = xs[sname][E.wtag(w)]
            worst = max(worst, max(abs(rec[k] - sv[k]) for k in rec))
            r1 = " ".join(f"{rec['ruin_' + t] * 100:5.2f}" for t in TAUS)
            r2 = " ".join(f"{rec['left_lt25_' + t] * 100:5.2f}" for t in TAUS)
            print(f"    {sname:10s} {w * 100:4.1f}%  {r1}   {r2}"
                  f"   {rec['prop_min_ratio_p10']:.3f}")
    print(f"    max gap vs stored X_accounts.json {worst:.1e}")
    print(f"run time {time.time() - t0:.0f} s")
