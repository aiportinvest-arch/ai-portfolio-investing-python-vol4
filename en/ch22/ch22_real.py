"""Chapter 22, real data: rerun vk8.withdraw_rmd on the 20,000
resampled paths and compare with the stored result.

vk8.run() writes result files, so it is not called. Part (1) of
run() (vk8.py:100-113) is recomputed with the same functions and
seed, 2,000 lives at a time (lives are independent, so the values
are the same). Set DIGITAL_ROOT to the book8_digital_asset folder.
Nothing is written there (the numba cache goes to a temp folder).
Pass 75 to set the RMD age to 75.
"""
import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
        os.path.join(ROOT_ENV, "engine8")):
    print("Without the original engine, read the saved output.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402
import vk8 as K  # noqa: E402

RMD_AGE = int(sys.argv[1]) if len(sys.argv) > 1 else K.RMD_AGE
K.RMD_AGE = RMD_AGE   # withdraw_rmd reads the module global
CHUNK = 2000
t0 = time.time()


def load(name):
    p = os.path.join(ROOT_ENV, "results8", "main_x", name)
    with open(p, encoding="utf-8") as f:
        return json.load(f)


if RMD_AGE == 73:
    # K.tests() prints labels in the original's language;
    # keep the six verdicts and number them.
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        K.tests()
    out = buf.getvalue().splitlines()
    res = [ln for ln in out if "PASS" in ln or "FAIL" in ln]
    print("vk8.tests(): the original's own tests")
    for i, ln in enumerate(res, 1):
        print(f"  test {i}: {'PASS' if 'PASS' in ln else 'FAIL'}")

saved = load("X_vk.json")
S = load("X_vi.json")["S"]
n, LV, e_hist = V.level_returns()
rng = C.rng_for(43, 0, 0, 0)
# same seed and size as vk8.py:96-97
IDX = C.sb_index(720, K.N, 6.0, rng, total=n)
print(f"\nspending S = {S:.4f} (years of contributions),"
      f" start {V.W0_B}, {n} months, {K.N} lives,"
      f" RMD age {RMD_AGE}")


def combine(parts):
    """Pool the chunks (equal size: mean of means = overall mean)."""
    out = {}
    for key in ("p_short", "months_short", "max_run",
                "cum_short"):
        out[key] = float(np.mean([p[key] for p in parts]))
    allf = np.concatenate([p["_final"] for p in parts])
    out["ruin"] = float((allf <= 1e-12).mean())
    out["final_med"] = float(np.median(allf))
    if "_forced" in parts[0]:
        out["forced_share"] = float(np.concatenate(
            [p["_forced"] for p in parts]).mean())
        out["moved_mean"] = float(np.concatenate(
            [p["_moved"] for p in parts]).mean())
    return out


rows = []
for lv in ("equal", "history"):
    for w in K.W5:
        for tn, tau in V.TAUS.items():
            pl, rm = [], []
            for s0 in range(0, K.N, CHUNK):
                ids = IDX[s0:s0 + CHUNK]
                m = ids.shape[0]
                r = H.port(LV[lv][ids], np.full(720, w))[:, 360:]
                sh0, W0f = V.withdraw(
                    np.full(m, V.W0_B), r, "fixed", S, 0.0,
                    tau, 360)
                st0 = V.shortfall_stats(sh0, None)
                st0["_final"] = W0f
                sh, acct, side, forced, moved = K.withdraw_rmd(
                    np.full(m, V.W0_B), r, S, 0.0, tau)
                st = V.shortfall_stats(sh, None)
                st.update(_final=acct + side, _forced=forced,
                          _moved=moved)
                pl.append(st0)
                rm.append(st)
            rows.append((lv, K.wtag(w), tn, combine(pl),
                         combine(rm)))

print("\ncase          forced  moved(net)  lives short"
      "  wealth at 94 (none / RMD)")
for lv, wt, tn, a, b in rows:
    case = f"{lv[0].upper()}, {wt}, {tn}"
    print(f"{case:<12} {b['forced_share']:>7.1%}"
          f"  {b['moved_mean']:>9.2f}  {b['p_short']:>11.1%}"
          f"   {a['final_med']:>7.2f} / {b['final_med']:>7.2f}")

if RMD_AGE == 73:
    worst = 0.0
    for lv, wt, tn, a, b in rows:
        sv = saved["rmd"][lv][wt][tn]
        for k in ("forced_share", "moved_mean", "p_short",
                  "final_med", "cum_short", "ruin"):
            worst = max(worst, abs(sv["rmd"][k] - b[k]))
        for k in ("p_short", "final_med", "cum_short"):
            worst = max(worst, abs(sv["plain"][k] - a[k]))
    print("\nlargest gap to the stored result"
          f" (X_vk.json, rmd): {worst:.2e}")
print(f"elapsed {time.time() - t0:.0f} s")
