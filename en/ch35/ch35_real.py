"""Chapter 35 on real data: recompute KE2 of Section 35.6 (KRW risk multiple - USD
risk multiple).

Uses panel2, rm_diff and _rm of the original engine8/ke8.py and rng_for,
sb_index, judge of core8, read-only. ke8.main writes result files, so it is not
called; the same order is followed (rng_for(22, 0, 0, 0) ->
sb_index(n, 1999, 6.0) -> judge). Each cell is matched with the stored result
(ke.KE2 of writing/values/results_values_plus.json). The multiples in USD and
KRW and the correlation of the exchange-rate change with the assets are printed.
The original folder is DIGITAL_ROOT. Nothing is written there.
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
                      str(HERE.parent / "_work" / "ch35" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ke8 as K  # noqa: E402

t0 = time.time()
P = K.panel2()
X = P.to_numpy(float)
n = len(X)
print(f"panel KE2: {n} months {P.index[0]}~{P.index[-1]},")
print(f"columns {list(P.columns)}")
rng = C.rng_for(K.Q2, 0, 0, 0)
IDX = C.sb_index(n, K.B_MAIN, K.L_BLOCK, rng)
d, D = K.stats(2, X, IDX)
j = C.judge(d, D, K.SESOI2)
saved = json.loads((DR / "writing" / "values" / "results_values_plus.json")
                   .read_text(encoding="utf-8"))["ke"]["KE2"]
print(f"simultaneous critical value c = {j['c']:.4f}"
      f" (stored {saved['w5']['c']:.4f}), yardstick ±{K.SESOI2}")
print("\nweight  diff d  interval (d -/+ c*s)  label  stored d  same  inside")
bad = 0
for i, w in enumerate(K.W8):
    tag = K.wtag(w).replace(".", "p")
    sv = saved[tag]
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    same = abs(d[i] - sv["d"]) < 1e-12 and abs(lo - sv["lo"]) < 1e-9 and \
        j["label"][i] == sv["label"]
    bad += not same
    band = "yes" if -K.SESOI2 < lo and hi < K.SESOI2 else ""
    print(f"{w * 100:5.1f}%  {d[i]:+.3f}  [{lo:+.3f}, {hi:+.3f}]  {j['label'][i]:+d}"
          f"    {sv['d']:+.3f}    {'yes' if same else 'no'}   {band}")
print(f"cells that differ from the stored value: {bad}")

# ---- risk multiple in KRW and USD
e, b, c, f = X[:, 0], X[:, 1], X[:, 2], X[:, 3]
k = lambda r: (1 + r) * (1 + f) - 1  # noqa: E731
usd, krw = K._rm(e, b, c), K._rm(k(e), k(b), k(c))
print("\nweight  USD multiple  KRW multiple")
for w, u, a in zip(K.W8, usd, krw):
    print(f"{w * 100:5.1f}%   {u:7.2f}      {a:7.2f}")

# ---- exchange-rate change (f > 0: won weakens) against the assets
cor = np.corrcoef(np.vstack([f, e, b, c]))[0]
print(f"\nmonthly KRW/USD change: mean {f.mean() * 100:+.2f}%,"
      f" std dev {f.std(ddof=1) * 100:.2f}%")
print(f"correlation: U.S. stocks {cor[1]:+.2f}, U.S. bonds {cor[2]:+.2f},"
      f" bitcoin {cor[3]:+.2f}")
worst = np.argsort(e)[:12]
print(f"mean KRW/USD change in the 12 worst U.S. stock months"
      f" {f[worst].mean() * 100:+.2f}%\n    (mean stock return"
      f" {e[worst].mean() * 100:+.1f}%)")

# ---- weight 5%: how covariance and variance change in won
w = 0.05
Pu = (1 - w) * (0.6 * e + 0.4 * b) + w * c
Pk = (1 - w) * (0.6 * k(e) + 0.4 * k(b)) + w * k(c)
cu, vu = np.cov(c, Pu)[0, 1], Pu.var(ddof=1)
ck, vk = np.cov(k(c), Pk)[0, 1], Pk.var(ddof=1)
print("\ndecomposition at weight 5% (monthly, x1e4)")
print(f"  USD: cov(BTC, P) {cu * 1e4:7.2f}  var(P) {vu * 1e4:6.2f}"
      f"  multiple {cu / vu:.2f}")
print(f"  KRW: cov(BTC, P) {ck * 1e4:7.2f}  var(P) {vk * 1e4:6.2f}"
      f"  multiple {ck / vk:.2f}")
print(f"elapsed {time.time() - t0:.1f} s")
