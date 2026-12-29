"""Chapter 13 sensitivity: rerun Q13 with labels and date order corrected.

Set DIGITAL_ROOT to the book8_digital_asset folder. Nothing is written there.
The null test is cut (R=100, B=499, long path 120,000 months).
"""

import json
import os
import sys
import tempfile
import time

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "DIGITAL_ROOT (the book8_digital_asset folder) is not set. Read the saved output."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import latam8 as L  # noqa: E402


def monthly_last_sorted(s):
    s = s.dropna()
    s.index = pd.to_datetime(s.index)
    s = s.sort_index()  # fix: sort by date, then take the month's last value
    return s.groupby(s.index.to_period("M")).last()


def panel_fixed():
    """panel13, but (1) BCRA daily data sorted, (2) COUNTRIES column order."""
    fx = L.load_fx()
    fx["AR"] = monthly_last_sorted(
        pd.Series(json.loads((L.LAT / "bcra_usd_daily.json").read_text()))
    )
    fx = fx.loc[L.START : L.END]
    p = pd.read_csv(L.ROOT / "data8" / "panel_monthly.csv", index_col=0, parse_dates=True)
    p.index = p.index.to_period("M")
    df = (
        pd.DataFrame({"BTC": p["BTC"]})
        .join(fx.pct_change(), how="inner")
        .loc[L.START : L.END]
        .dropna()
    )
    return df[["BTC"] + L.COUNTRIES]


def run(X, B=L.B_MAIN, Lb=L.L_BLOCK, sesoi=L.SESOI13, seed=(L.QI, 0, 0, 0)):
    rng = C.rng_for(*seed)
    d, D, _ = L.stats13(X, C.sb_index(len(X), B, Lb, rng))
    j = C.judge(d, D, sesoi)
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    return d, lo, hi, j["label"], j["c"]


def show(tag, r, names=L.COUNTRIES):
    d, lo, hi, lab, c = r
    print(f"  {tag}  (c={c:.3f})")
    for i, k in enumerate(names):
        print(
            f"    {k}: {d[i] * 100:+6.2f} [{lo[i] * 100:+7.2f}, {hi[i] * 100:+7.2f}]  "
            f"label {int(lab[i]):+d}"
        )


def main():
    print("[0] Are the daily source files in date order?")
    for f in ("bcra_usd_daily.json", "banrep_trm_daily.json"):
        s = pd.Series(json.loads((L.LAT / f).read_text()))
        s.index = pd.to_datetime(s.index)
        print(f"    {f}: in date order {s.index.is_monotonic_increasing}")
    for f in ("DEXBZUS", "DEXMXUS"):
        d = pd.read_csv(L.LAT / f"fred_{f}.csv")
        print(
            f"    fred_{f}.csv: in date order {pd.to_datetime(d.iloc[:, 0]).is_monotonic_increasing}"
        )
    raw = L.panel13()
    fix = panel_fixed()
    a = monthly_last_sorted(
        pd.Series(json.loads((L.LAT / "bcra_usd_daily.json").read_text()))
    ).loc[L.START : L.END]
    u = L.load_fx()["AR"]
    print(f"    months whose Argentine month-end value changes: {int((a != u).sum())} / {len(a)}")
    for p in ("2023-11", "2023-12", "2024-01"):
        print(f"      {p}: engine {u.loc[p]:8.2f}   sorted {a.loc[p]:8.2f}")

    print("\n[A] Main run by correction step (B=1,999, L=6, 0.02, same seed)")
    show("A0 engine as is (engine labels)", run(raw.to_numpy(float)))
    rel = raw[["BTC"] + L.COUNTRIES]
    show("A1 column order corrected", run(rel.to_numpy(float)))
    show("A2 column order + BCRA date sort", run(fix.to_numpy(float)))

    X = fix.to_numpy(float)
    print("\n[B] Mean block length (corrected sample)")
    for Lb in (3.0, 6.0, 12.0):
        d, lo, hi, lab, c = run(X, Lb=Lb)
        print(
            f"    L={Lb:>4}: "
            + "  ".join(
                f"{k} {d[i] * 100:+.1f}[{lo[i] * 100:+.1f},{hi[i] * 100:+.1f}]{int(lab[i]):+d}"
                for i, k in enumerate(L.COUNTRIES)
            )
        )

    print("\n[C] Other yardsticks (corrected: same intervals, only labels change)")
    d, lo, hi, lab, c = run(X)
    for y in (0.005, 0.01, 0.02, 0.03, 0.05):
        labs = [
            (1 if d[i] > 0 else -1) if abs(d[i]) - (d[i] - lo[i]) >= y else 0
            for i in range(4)
        ]
        print(
            f"    yardstick {y * 100:.1f}pp: labels "
            + ", ".join(f"{k} {l:+d}" for k, l in zip(L.COUNTRIES, labs))
        )
    print(
        "    countries with lower end above 0: "
        + (", ".join(k for i, k in enumerate(L.COUNTRIES) if lo[i] > 0) or "none")
    )

    print("\n[D] Split periods (corrected sample)")
    for a_, b_ in (("2016-02", "2020-12"), ("2021-01", "2026-06")):
        Xs = fix.loc[a_:b_].to_numpy(float)
        d, lo, hi, lab, c = run(Xs)
        print(
            f"    {a_}~{b_} ({len(Xs)} months): "
            + "  ".join(
                f"{k} {d[i] * 100:+.1f}[{lo[i] * 100:+.1f},{hi[i] * 100:+.1f}]"
                for i, k in enumerate(L.COUNTRIES)
            )
        )

    print("\n[E] Drop Argentina's largest FX month (corrected sample)")
    big = fix["AR"].idxmax()
    Xd = fix.drop(index=big).to_numpy(float)
    d, lo, hi, lab, c = run(Xd)
    print(
        f"    dropped {big} (FX {fix.loc[big, 'AR']:+.3f}): AR {d[0] * 100:+.2f} "
        f"[{lo[0] * 100:+.2f}, {hi[0] * 100:+.2f}] label {int(lab[0]):+d}"
    )

    print("\n[F] Reduced null test (corrected, R=100, B=499, path 120,000 months)")
    n = len(X)
    for wi, w in enumerate(("raw", "fx_indep")):
        t0 = time.time()
        rng = C.rng_for(L.QI, 9, wi + 1, 0)
        XL = X[C.long_path(n, 120_000, L.L_BLOCK, rng)].copy()
        if w == "fx_indep":
            XL[:, 1:] = X[C.long_path(n, 120_000, L.L_BLOCK, rng)][:, 1:]
        Dl = L.vol_diff(XL)
        tnull = np.abs(Dl) < L.SESOI13
        fv = 0
        for rep in range(100):
            rng = C.rng_for(L.QI, 0, wi + 1, rep + 1)
            Xs = X[C.sb_index(n, 1, L.L_BLOCK, rng)[0]].copy()
            if w == "fx_indep":
                Xs[:, 1:] = Xs[C.sb_index(n, 1, L.L_BLOCK, rng)[0]][:, 1:]
            d, D, _ = L.stats13(Xs, C.sb_index(n, 499, L.L_BLOCK, rng))
            lab = C.judge(d, D, L.SESOI13)["label"]
            fv += bool(
                (
                    (tnull & (lab != 0)) | (~tnull & (lab == -np.sign(Dl)) & (lab != 0))
                ).any()
            )
        print(
            f"    world {w:9s}: long-path truth (pp/yr) "
            + ", ".join(f"{k} {v * 100:+.1f}" for k, v in zip(L.COUNTRIES, Dl))
            + f" | false verdicts {fv}/100 ({time.time() - t0:.0f}s)"
        )


if __name__ == "__main__":
    main()
