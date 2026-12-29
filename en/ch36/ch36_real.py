"""Chapter 36 on real data: recompute KE1 of Section 36.7 (volatility in local
currency - in dollars).

Uses panel1 and stats of the original engine8/ke8.py and rng_for, sb_index,
judge of core8, read-only. ke8.main writes result files, so it is not called;
the same order (rng_for(21, 0, 0, 0) -> sb_index(n, 1999, 6.0) -> judge) and
the same maximum-drawdown formula (ke8.py:157-159) are followed. Each cell is
matched with the stored result (ke.KE1). The size of each currency's swings and
its correlation with bitcoin are printed. Needs DIGITAL_ROOT.
"""
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
if not (DR / "engine8" / "ke8.py").is_file():
    print("Without the original engine, read the output in out/.")
    sys.exit(0)
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR",
                      str(HERE.parent / "_work" / "ch36" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

t0 = time.time()
P = K.panel1()
X = P.to_numpy(float)
n = len(X)
print(f"panel KE1: {n} months {P.index[0]}~{P.index[-1]},")
print(f"columns {list(P.columns)}")
rng = C.rng_for(K.Q1, 0, 0, 0)
d, D = K.stats(1, X, C.sb_index(n, K.B_MAIN, K.L_BLOCK, rng))
j = C.judge(d, D, K.SESOI1)
saved = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                   .read_text(encoding="utf-8"))["ke"]["KE1"]
print(f"simultaneous critical value c = {j['c']:.4f}"
      f" (stored {saved['KRW']['c']:.4f}), yardstick ±{K.SESOI1 * 100:g} pts")


def mdd(r):
    v = np.cumprod(1 + r)
    return float((v / np.maximum.accumulate(v) - 1).min())


b = X[:, 0]
print("\ncur  diff(pts)  interval(pts)  label same inside  max fall local/USD")
bad = 0
for i, cur in enumerate(K.CUR):
    sv = saved[cur]
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    ml, mu = mdd((1 + b) * (1 + X[:, 1 + i]) - 1), mdd(b)
    same = abs(d[i] - sv["d"]) < 1e-12 and abs(lo - sv["lo"]) < 1e-9 and \
        j["label"][i] == sv["label"] and abs(ml - sv["max_drawdown_local"]) < 1e-12
    bad += not same
    band = "yes" if -K.SESOI1 < lo and hi < K.SESOI1 else ""
    print(f"{cur}  {d[i] * 100:+6.2f}  [{lo * 100:+5.2f}, {hi * 100:+5.2f}]  "
          f"{j['label'][i]:+d}  {'yes' if same else 'no '}  {band:3s}  "
          f"{ml * 100:5.1f} / {mu * 100:5.1f}")
print(f"cells that differ from the stored value: {bad}")

print(f"\nbitcoin yearly volatility in dollars"
      f" {b.std(ddof=1) * np.sqrt(12) * 100:.1f}%")
print("cur  FX monthly sd  corr. with bitcoin  yearly vol. in local currency")
for i, cur in enumerate(K.CUR):
    f = X[:, 1 + i]
    loc = (1 + b) * (1 + f) - 1
    print(f"{cur}    {f.std(ddof=1) * 100:5.2f}%        "
          f"{np.corrcoef(b, f)[0, 1]:+.2f}"
          f"                {loc.std(ddof=1) * np.sqrt(12) * 100:5.1f}%")
print(f"elapsed {time.time() - t0:.1f} s")
