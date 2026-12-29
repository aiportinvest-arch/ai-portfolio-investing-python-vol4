"""Chapter 17 on the real data: rerun the main computations of V6
(105 cells) and V7 (out-of-sample) of ce8.py and compare with storage.

The original engine8 is imported read-only; nothing is written there.
  DIGITAL_ROOT = the book8_digital_asset folder
Reads data8/panel_monthly.csv, the French factor zip (ce8.panel) and
         results8/main_c/*.json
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

RES = os.path.join(ROOT, "results8", "main_c")
t0 = time.time()


def load(*p):
    with open(os.path.join(RES, *p), encoding="utf-8") as f:
        return json.load(f)


def pct(x):
    return f"{x * 100:+6.2f}"


# 1. Data ------------------------------------------------------------
X, cal, idx = E.panel()
n = len(X)
print(f"[1] sample {n} months {idx[0]:%Y-%m} to {idx[-1]:%Y-%m}")
print("    columns = stocks, bonds, T-bills, CPI, bitcoin, small, value")
print(f"    overlapping 12-month windows = {n - 11}")

# 2. V6 estimates (17 levels x 7 weights) vs stored -------------------
zero = np.zeros((1, n), dtype=np.int64)
dd, _ = E.v6_stats(X, zero, gl=E.GAMMAS)
saved_all = load("V6_cells_all.json")
names = E.v6_names(E.GAMMAS)
mx = max(abs(dd[i] - saved_all[nm]["d"]) for i, nm in enumerate(names))
print(f"[2] V6 estimates, {len(names)} cells; max gap vs stored {mx:.1e}")
print("    CE gain over 60/40 (points a year)")
print("    risk av.     1%     2%     3%     5%   7.5%    10%    15%")
for g in [0.5, 1.0, 1.5, 2.0, 4.0, 6.5, 8.0, 10.0]:
    row = [dd[names.index(f"{E.gtag(g)}_{E.wtag(w)}")] for w in E.W7]
    print(f"    {g:>6} " + " ".join(pct(v) for v in row))

# 3. V6 verdicts (1999 resamples, seed 41) -----------------------------
rng = C.rng_for(E.QI["V6"], 0, 0, 0)
IDX = C.sb_index(n, E.B_MAIN, E.L_BLOCK, rng)
d, D = E.v6_stats(X, IDX)
j = C.judge(d, D, E.YARD)
lab, c, s = j["label"], j["c"], j["s"]
nm6 = E.v6_names()
sv = [load("V6", nm + ".json") for nm in nm6]
bad = sum(int(lab[i] != sv[i]["label"]) for i in range(len(nm6)))
dlo = max(abs((d[i] - c * s[i]) - sv[i]["lo"]) for i in range(len(nm6)))
nsv = sum(1 for r in sv if r["label"])
print(f"[3] V6 verdicts: {int((lab != 0).sum())} of {len(nm6)} cells"
      f" (stored {nsv})")
print(f"    label mismatches {bad}, max gap of lower ends {dlo:.1e},"
      f" c = {c:.3f}")
gs = sorted({nm.split("_")[0] for nm, l in zip(nm6, lab) if l},
            key=lambda t: float(t[1:].replace("p", ".")))
print("    risk aversion levels with a verdict:", gs)
print("    cell       estimate    lower      upper      lower-0.25  label")
for k in ["g0p5_w2", "g0p5_w3", "g1p5_w3", "g1p5_w5", "g1p5_w15",
          "g2_w5", "g4_w5"]:
    i = nm6.index(k)
    lo, hi = d[i] - c * s[i], d[i] + c * s[i]
    print(f"    {k:9s} {pct(d[i])}  {pct(lo)}    {pct(hi)}    "
          f"{pct(lo - E.YARD)}   {lab[i]}")

# 4. Best weight in hindsight w* ---------------------------------------
ws = E.wstar(X)
desc = load("V6_desc.json")
gap = np.abs(ws - np.array(desc["wstar"])).max()
print(f"[4] best weight in hindsight (0-40%), max gap vs stored {gap:.1e}")
pairs = [f"γ{g:g}:{w * 100:.1f}%" for g, w in zip(E.GAMMAS, ws)]
for i in range(0, len(pairs), 6):
    print("    " + "  ".join(pairs[i:i + 6]))

# 5. V7 out of sample: weight picked each year --------------------------
print("[5] weight picked each year on the previous 60 months (0-15%)")
R = E.port_ret(X[None], E.WG)[0]          # (31, n)
lgs = E.logG(R)
starts = list(range(E.TRAIN, n, 12))
print("    decision dates:", ", ".join(f"{idx[t]:%Y-%m}" for t in starts))
print(f"    ({len(starts)} decisions)")
for g in E.GV7:
    ks = []
    for t in starts:
        cc = E.ce(lgs[:, t - E.TRAIN:t - 11], g)
        ks.append(E.WG[int(np.argmax(cc))])
    print(f"    γ={g:<4g}: " + " ".join(f"{w * 100:4.1f}%" for w in ks))

# 6. V7 verdicts (1999 resamples, seed 42) ------------------------------
print("[6] out-of-sample CE - 60/40 (points a year), 95% joint band")
rng = C.rng_for(E.QI["V7"], 0, 0, 0)
IDX7 = C.sb_index(n, E.B_MAIN, E.L_BLOCK, rng)
d7, D7 = E.v7_stats(X, cal, IDX7)
j7 = C.judge(d7, D7, E.YARD)
mism = 0
for i, nm in enumerate(E.v7_names()):
    r = load("V7", nm + ".json")
    mism += int(j7["label"][i] != r["label"]) + int(abs(d7[i] - r["d"]) > 1e-12)
    lo = d7[i] - j7["c"] * j7["s"][i]
    hi = d7[i] + j7["c"] * j7["s"][i]
    print(f"    {nm:12s} est. {pct(d7[i])}  [{pct(lo)}, {pct(hi)}]"
          f"  label {j7['label'][i]}")
print(f"    V7 mismatches vs stored {mism}, c = {j7['c']:.3f}")
print(f"run time {time.time() - t0:.0f} s")
