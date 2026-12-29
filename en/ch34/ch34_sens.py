"""Chapter 34 sensitivity: how the share of lives with a shortfall changes as the steady
income covers 0% to 90% of the living cost.

The book computed only 0%, 50% and 80%. The same original function
(vi8.withdraw) fills the 10-point steps. Withdrawal tax 22%, fixed draw. To save
time only the first 10,000 of the 20,000 lives are used (same seed, first half
in the same order), so the 50% and 80% points differ a little from the
20,000-life results. Prints a table and writes the numbers for the figure to
_work/ch34/sens.json (nothing is written to the original folder).
"""
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
if not (DR / "engine8" / "vi8.py").is_file():
    print("Without the original engine, read the output in out/.")
    sys.exit(0)
WORK = Path(__file__).resolve().parent.parent / "_work" / "ch34"
os.environ.setdefault("NUMBA_CACHE_DIR", str(WORK / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

t0 = time.time()
VI = DR / "results8" / "main_x" / "X_vi.json"
S = json.loads(VI.read_text(encoding="utf-8"))["S"]
n, LV, e_hist = V.level_returns()
IDX = C.sb_index(720, V.N, 6.0, C.rng_for(43, 0, 0, 0), total=n)[:10000]
SH = [round(0.1 * i, 1) for i in range(10)]
tau = 0.22
res = {}
for lv in ("below", "equal", "history"):
    for w in (0.0, 0.05):
        Z = LV[lv][IDX]
        r = H.port(Z, np.full(720, w))
        Wc = np.zeros(len(Z))
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        for e in ("A", "B"):
            row = []
            for I in SH:
                W0 = Wc.copy() if e == "A" else np.full(len(Z), V.W0_B)
                sh, Wf = V.withdraw(W0, r[:, 360:], "fixed", S, I * S, tau, 360)
                st = V.shortfall_stats(sh, None)
                row.append({"I": I, "p_short": st["p_short"],
                            "cum_short": st["cum_short"],
                            "ruin": float((Wf <= 1e-12).mean())})
            res[e + "_" + lv + "_" + V.wtag(w)] = row
        del Z, r

print("10,000 lives, tax 22%, fixed draw.")
print("cell = lives with a shortfall (%), in brackets = mean 30-year")
print("cumulative shortfall (multiple of the yearly living cost S)")
for part in (SH[:5], SH[5:]):
    print("\nincome share " + " ".join(f"{int(I * 100):>11d}%" for I in part))
    for key, row in res.items():
        cells = [x for x in row if x["I"] in part]
        print(f"{key:12s} " + " ".join(
            f"{x['p_short'] * 100:6.2f}({x['cum_short'] / S:4.2f})" for x in cells))
print(f"\nelapsed {time.time() - t0:.0f} s")
WORK.mkdir(parents=True, exist_ok=True)
(WORK / "sens.json").write_text(json.dumps({"S": S, "res": res}), encoding="utf-8")
