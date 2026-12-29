"""Chapter 11, real data: read Argentina (official rate, INDEC
prices, BADLAR) with latam8.panel11,
redo the windows of latam8.main11 without writing files, and compare
with the saved results (results8/main/Q11/none).

Set DIGITAL_ROOT to the book8_digital_asset folder. Nothing is
written there.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"),
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "Without the original engine, read the saved output. (Set"
        " DIGITAL_ROOT to the book8_digital_asset folder.)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import latam8 as LA  # noqa: E402


def windows(df, h, L, c, lag=0, haircut=0.0, skip0=True):
    """Windows of latam8.py:158-166. lag=1 applies the same month-end
    rate in that month (sensitivity); haircut is pp off the rate."""
    fx, cpi, bad = (
        df["fx"].to_numpy(),
        df["cpi"].to_numpy(),
        df["badlar"].to_numpy() - haircut,
    )
    n = len(df)
    out = []
    for s in range(0, n - h):
        if skip0 and s == 0:
            continue
        e = s + h
        infl = cpi[e] / cpi[s]
        dep = (
            np.prod(1 + bad[s + lag : e + lag] / 100.0 / 12.0)
            / infl
        )
        cash = fx[e] / fx[s] / infl
        stb = (1 - c) ** 2 * (1 - L) * fx[e] / fx[s] / infl
        out.append((df.index[s], dep - 1, stb - 1, cash - 1))
    return out


def main():
    df = LA.panel11()
    print(
        f"Data {df.index[0]} to {df.index[-1]}, {len(df)} months. First: FX"
        f" {df['fx'].iloc[0]:.2f} pesos, BADLAR {df['badlar'].iloc[0]:.2f}%; last: FX"
        f" {df['fx'].iloc[-1]:.1f} pesos, BADLAR {df['badlar'].iloc[-1]:.2f}%"
    )
    print(
        f"Prices x{df['cpi'].iloc[-1] / df['cpi'].iloc[0]:.1f}, exchange rate"
        f" x{df['fx'].iloc[-1] / df['fx'].iloc[0]:.1f}"
    )
    base = os.path.join(ROOT_ENV, "results8", "main", "Q11", "none")
    print(
        "hold loss cost    n  dep med  stable med  cash med  stable>dep"
        "  cash>dep  dep<0  max diff"
    )
    for h in LA.Q11_H:
        for L in LA.Q11_LOSS:
            for c in LA.Q11_COST:
                w = windows(df, h, L, c)
                R_dep, R_stb, R_cash = (
                    np.array([x[k] for x in w]) for k in (1, 2, 3)
                )
                q = lambda a: [
                    float(np.quantile(a, x))
                    for x in (0.1, 0.5, 0.9)
                ]
                rec = {
                    "n_windows": len(R_dep),
                    "deposit_p10_p50_p90": q(R_dep),
                    "stablecoin_p10_p50_p90": q(R_stb),
                    "dollar_cash_p10_p50_p90": q(R_cash),
                    "share_stable_beats_deposit": float(
                        np.mean(R_stb > R_dep)
                    ),
                    "share_cash_beats_deposit": float(
                        np.mean(R_cash > R_dep)
                    ),
                    "share_stable_negative_real": float(
                        np.mean(R_stb < 0)
                    ),
                    "share_deposit_negative_real": float(
                        np.mean(R_dep < 0)
                    ),
                }
                sv = json.load(
                    open(
                        os.path.join(
                            base,
                            f"h{h}_loss{int(L * 100)}_cost{c * 100:g}.json",
                        ),
                        encoding="utf-8",
                    )
                )
                diff = 0.0
                for k, v in rec.items():
                    diff = max(
                        diff,
                        float(
                            np.max(
                                np.abs(
                                    np.array(v, float)
                                    - np.array(sv[k], float)
                                )
                            )
                        ),
                    )
                print(
                    f"{h:>3} {L * 100:4.0f}% {c * 100:4.1f}% {rec['n_windows']:>4}"
                    f" {rec['deposit_p10_p50_p90'][1] * 100:8.1f}%"
                    f" {rec['stablecoin_p10_p50_p90'][1] * 100:10.1f}%"
                    f" {rec['dollar_cash_p10_p50_p90'][1] * 100:8.1f}%"
                    f" {rec['share_stable_beats_deposit'] * 100:11.1f}%"
                    f" {rec['share_cash_beats_deposit'] * 100:9.1f}%"
                    f" {rec['share_deposit_negative_real'] * 100:9.1f}%   {diff:.1e}"
                )
    # break-even: stable > deposit iff (cash+1)/(dep+1) > 1/((1-c)^2 (1-L))
    w = windows(df, 12, 0.0, 0.0)
    ratio = np.array([(1 + x[3]) / (1 + x[1]) for x in w])
    print(
        "1-year cash/deposit multiple: 10%, 50%, 90% =",
        np.round(np.quantile(ratio, [0.1, 0.5, 0.9]), 3),
    )
    for L in (0.0, 0.10):
        for c in (0.005, 0.03):
            th = 1 / ((1 - c) ** 2 * (1 - L))
            print(
                f"  loss {L * 100:3.0f}%, cost {c * 100:3.1f}%: break-even {th:.4f}x,"
                f" windows above {np.mean(ratio > th) * 100:5.1f}%"
            )
    print(
        "  windows between the two 10%-loss break-evens (1.1223, 1.1809):",
        int(
            np.sum(
                (ratio > 1 / (0.995**2 * 0.9))
                & (ratio <= 1 / (0.97**2 * 0.9))
            )
        ),
    )
    print(
        "1-year windows by start year (loss 0, cost 0.5%): year, n, share"
        " stable>deposit, median deposit real"
    )
    w = windows(df, 12, 0.0, 0.005)
    years = sorted({x[0].year for x in w})
    for y in years:
        g = [x for x in w if x[0].year == y]
        print(
            f"  {y}  {len(g):>2}  {np.mean([x[2] > x[1] for x in g]) * 100:5.1f}% "
            f" {np.median([x[1] for x in g]) * 100:6.1f}%"
        )


def panel11_sorted():
    """Like latam8.panel11, but sort the daily data by date before
    taking each month's last value."""
    import pandas as pd

    lat = os.path.join(ROOT_ENV, "data8", "latam")

    def last(fname):
        s = pd.Series(
            json.load(
                open(os.path.join(lat, fname), encoding="utf-8")
            )
        )
        s = s.dropna()
        s.index = pd.to_datetime(s.index)
        s = s.sort_index()
        return s.groupby(s.index.to_period("M")).last()

    df = LA.panel11()
    out = df.copy()
    out["fx"] = last("bcra_usd_daily.json").reindex(df.index)
    out["badlar"] = last("bcra_badlar_daily.json").reindex(df.index)
    return out


def check_order():
    """Are the daily files in date order, and does the order change
    the month's last value?"""
    lat = os.path.join(ROOT_ENV, "data8", "latam")
    for fname in ("bcra_usd_daily.json", "bcra_badlar_daily.json"):
        keys = list(
            json.load(
                open(os.path.join(lat, fname), encoding="utf-8")
            )
        )
        print(
            f"  {fname}: first key {keys[0]}, last key {keys[-1]}, date order"
            f" {keys == sorted(keys)}"
        )
    df, ds = LA.panel11(), panel11_sorted()
    print(
        f"  of 115 months, FX differs in {int((df['fx'] != ds['fx']).sum())},"
        f" BADLAR differs in {int((df['badlar'] != ds['badlar']).sum())}"
    )
    for m in ("2023-11", "2023-12", "2024-01"):
        print(
            f"  {m}: engine 'month-end' FX {df.loc[m, 'fx']:.2f}, date-order"
            f" {ds.loc[m, 'fx']:.2f}"
        )
    print(
        "  Eight cells with date-order month ends (stable>dep, deposit real<0):"
    )
    for h in LA.Q11_H:
        for L in LA.Q11_LOSS:
            for c in LA.Q11_COST:
                a = windows(df, h, L, c)
                b = windows(ds, h, L, c)
                sa = np.mean([x[2] > x[1] for x in a]) * 100
                sb = np.mean([x[2] > x[1] for x in b]) * 100
                na = np.mean([x[1] < 0 for x in a]) * 100
                nb = np.mean([x[1] < 0 for x in b]) * 100
                print(
                    f"  {h:>2}m loss{L * 100:3.0f}% cost{c * 100:4.1f}%:"
                    f" {sa:5.1f}% -> {sb:5.1f}%,  {na:5.1f}% -> {nb:5.1f}%"
                )


if __name__ == "__main__":
    main()
    print("Data order check")
    check_order()
