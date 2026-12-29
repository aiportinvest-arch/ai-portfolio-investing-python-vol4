"""Chapter 34 on real data: recompute the cells of the Section 34.5 table with the
original functions and match them with the stored results.

Experiments A and B of Chapter 26 (steady income 0%, 50%) and the reinforcement
of Chapter 27 (80%). Only the pure functions of engine8 are used
(vi8.level_returns, vi8.withdraw, vh8.port, core8.rng_for, core8.sb_index);
vi8.run and vk8.run are not called (they write result files). The 20,000 lives
are computed 5,000 at a time. Lives are independent, so the split gives the same
values. The living cost S is the stored value of X_vi.json and is recomputed as
4% of the median no-bitcoin wealth at retirement.
The original folder is the environment variable DIGITAL_ROOT. Nothing is
written there.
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
HERE = Path(__file__).resolve().parent
os.environ.setdefault("NUMBA_CACHE_DIR",
                      str(HERE.parent / "_work" / "ch34" / "numba_cache"))
sys.path.insert(0, str(DR / "engine8"))
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

t0 = time.time()
MX = DR / "results8" / "main_x"
vi = json.loads((MX / "X_vi.json").read_text(encoding="utf-8"))
vk = json.loads((MX / "X_vk.json").read_text(encoding="utf-8"))
S = vi["S"]
n, LV, e_hist = V.level_returns()
rng = C.rng_for(43, 0, 0, 0)
IDX = C.sb_index(720, V.N, 6.0, rng, total=n)
print(f"monthly panel {n} months, {V.N} lives x 720 months,")
print(f"living cost S = {S:.4f} (stored), historical monthly excess return"
      f" {e_hist:.4f}")

CH = 5000
INC = {"i0": 0.0, "i50": 0.5, "i80": 0.8}
TAU = {"t0": 0.0, "t22": 0.22}
cnt = {}          # (exp, level, weight, income, tax) -> lives with a shortfall
w360_equal0 = []
for lv in ("below", "equal", "history"):
    for w in (0.0, 0.05):
        for a in range(0, V.N, CH):
            Z = LV[lv][IDX[a:a + CH]]
            r = H.port(Z, np.full(720, w))
            Wc = np.zeros(len(Z))
            for k in range(360):
                Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
            if lv == "equal" and w == 0.0:
                w360_equal0.append(Wc.copy())
            for inm, I in INC.items():
                for tn, tau in TAU.items():
                    shA, _ = V.withdraw(Wc.copy(), r[:, 360:], "fixed",
                                        S, I * S, tau, 360)
                    shB, _ = V.withdraw(np.full(len(Z), V.W0_B), r[:, 360:], "fixed",
                                        S, I * S, tau, 360)
                    for e, sh in (("A", shA), ("B", shB)):
                        key = (e, lv, V.wtag(w), inm, tn)
                        cnt[key] = cnt.get(key, 0) + int((sh > 1e-12).any(1).sum())
S_re = V.S_RULE * float(np.median(np.concatenate(w360_equal0)))
print(f"S recomputed: {S_re:.6f}  stored {S:.6f}  difference {abs(S_re - S):.2e}")


def saved(e, lv, w, inm, tn):
    if inm == "i80":
        return vk["i80"][e][lv][w][tn]["p_short"]
    if e == "A":
        return vi["A"][lv][w][inm + "_" + tn]["p_short"]
    return vi["B"][lv][w]["fixed_" + inm + "_" + tn]["p_short"]


print("\nLives with a shortfall (of 20,000: count, share)  recomputed / stored")
bad = 0
for e in ("A", "B"):
    for inm in INC:
        for tn in TAU:
            line = []
            for lv in ("below", "equal", "history"):
                for w in ("w0", "w5"):
                    m = cnt[(e, lv, w, inm, tn)]
                    head = f"{lv[0]}{w[1:]} {m:5d} lives {m / V.N * 100:6.3f}%"
                    if inm == "i80" and lv == "below":
                        line.append(head + "   (not stored)")
                        continue
                    sv = saved(e, lv, w, inm, tn)
                    ok = abs(m / V.N - sv) < 1e-12
                    bad += not ok
                    line.append(head + f" / {sv * 100:6.3f}%" + ("" if ok else " !"))
            print(f"exp. {e} income {inm:3s} tax {tn:3s}")
            for x in line:
                print("   " + x)
print(f"\ncells that differ from the stored value: {bad}")
print("(b=below level, e=equal to stocks, h=history; 0/5=bitcoin weight %)")
print(f"elapsed {time.time() - t0:.0f} s")
