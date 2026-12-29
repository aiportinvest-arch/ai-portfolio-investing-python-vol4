"""Chapter 19 on the real data: recompute ce8.believe (V9, break-even)
and V10 (18 verdict cells: bitcoin, small, value) and compare with the
stored results.

believe() writes a JSON at its end, so its body (ce8.py:337-352) is
reproduced. V10 uses the original v10_stats, core8.judge and seed 45.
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

RES = os.path.join(ROOT, "results8", "main_c")


def load(*p):
    with open(os.path.join(RES, *p), encoding="utf-8") as f:
        return json.load(f)


def believe(X):
    """The computation of ce8.py:337-352 without the file write."""
    n = len(X)
    P = 0.6 * X[:, 0] + 0.4 * X[:, 1]
    b = X[:, 4]
    sP, sb = P.std(ddof=1) * np.sqrt(12), b.std(ddof=1) * np.sqrt(12)
    rho = float(np.corrcoef(P, b)[0, 1])
    mu_gap = float((b.mean() - P.mean()) * 12)
    IDX = C.sb_index(n, 1999, E.L_BLOCK, C.rng_for(E.QI["V9"], 0, 0, 0))
    gaps = (b[IDX].mean(1) - P[IDX].mean(1)) * 12
    rows = {}
    for g in E.GAMMAS:
        row = {}
        for nm, r in (("rho0", 0.0), ("sample", rho), ("rho0p6", 0.6)):
            req = g * (r * sb * sP - sP * sP)
            row[nm] = {"required_gap": float(req),
                       "share_boot_above": float((gaps >= req).mean())}
        rows[E.gtag(g)] = row
    return {"sigma_P": float(sP), "sigma_b": float(sb), "rho": rho,
            "observed_gap": mu_gap, "gap_boot_lo": float(np.quantile(gaps, 0.025)),
            "gap_boot_hi": float(np.quantile(gaps, 0.975)), "rows": rows}, gaps


if __name__ == "__main__":
    t0 = time.time()
    X, cal, idx = E.panel()
    n = len(X)
    print(f"[1] sample {n} months {idx[0]:%Y-%m} to {idx[-1]:%Y-%m} (nominal)")

    out, gaps = believe(X)
    sv = load("V9_believe.json")
    diff = max(abs(out[k] - sv[k]) for k in out if k != "rows")
    for g, row in out["rows"].items():
        for nm, c in row.items():
            for k, v in c.items():
                diff = max(diff, abs(v - sv["rows"][g][nm][k]))
    print(f"[2] V9 recomputed, max gap vs stored V9_believe.json {diff:.1e}")
    print(f"    60/40 volatility {out['sigma_P'] * 100:.2f}%, bitcoin "
          f"{out['sigma_b'] * 100:.1f}%, correlation {out['rho']:.4f}")
    print(f"    observed excess {out['observed_gap'] * 100:.1f} pts, bootstrap 95% "
          f"[{out['gap_boot_lo'] * 100:.1f}, {out['gap_boot_hi'] * 100:.1f}]")
    print(f"    median bootstrap excess {np.median(gaps) * 100:.1f} pts,"
          f" share below 0: {(gaps < 0).mean() * 100:.2f}%")
    print("    break-even excess (points a year) / bootstrap share above (%)")
    print("    risk av.    corr. 0         sample          corr. 0.6")
    for g in E.GAMMAS:
        row = out["rows"][E.gtag(g)]
        cells = [f"{row[k]['required_gap'] * 100:+6.2f} · "
                 f"{row[k]['share_boot_above'] * 100:5.1f}"
                 for k in ("rho0", "sample", "rho0p6")]
        print(f"    {g:6g}   " + "   ".join(cells))
    allreq = [c["required_gap"] for r in out["rows"].values() for c in r.values()]
    print(f"    range of 51 cells (17 levels x 3): {min(allreq) * 100:+.2f}"
          f" ~ {max(allreq) * 100:+.2f}%p")

    print("[3] V10 verdicts (1999 resamples, seed 45, yardstick ±0.25)")
    IDX = C.sb_index(n, E.B_MAIN, E.L_BLOCK, C.rng_for(E.QI["V10"], 0, 0, 0))
    d, D = E.v10_stats(X, IDX)
    j = C.judge(d, D, E.YARD)
    names = E.v10_names()
    bad = 0
    print("    cell            estimate   95% joint interval    label")
    for i, nm in enumerate(names):
        r = load("V10", nm + ".json")
        lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
        bad += int(j["label"][i] != r["label"]) + int(abs(lo - r["lo"]) > 1e-12)
        print(f"    {nm:14s} {d[i] * 100:+6.2f}   [{lo * 100:+6.2f}, {hi * 100:+6.2f}]"
              f"   {j['label'][i]}")
    print(f"    c = {j['c']:.3f}, verdicts {int((j['label'] != 0).sum())},"
          f" mismatches vs stored {bad}")

    print("[4] Tilt proxies: yearly mean and volatility (nominal)")
    for nm, col in E.ASSETS:
        r = X[:, col]
        print(f"    {nm:6s} mean {r.mean() * 1200:6.2f}%, vol. "
              f"{r.std(ddof=1) * np.sqrt(12) * 100:5.1f}%, corr. with stocks "
              f"{np.corrcoef(r, X[:, 0])[0, 1]:.3f}")
    print(f"run time {time.time() - t0:.0f} s")
