"""Chapter 26, run on the real data.

Calls vi8.level_returns, vi8.withdraw, vi8.shortfall_stats, vh8.port
and core8.sb_index read only. With the book's seed and 20,000 lives it
recomputes experiment A (same saving, same living cost) and the
retirement-length runs, and compares them with the stored X_vi.json.
Lives are computed 2,500 at a time (means are means of equal-sized
chunks; medians use all lives). All 20,000 lives are run, so it takes
a little over two minutes. Nothing is written to the original folder.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch26_real.py
"""

import contextlib
import io
import json
import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print("DIGITAL_ROOT (book8_digital_asset folder) is not set.")
    print("Without the original engine, read the saved output.")
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import vh8 as H  # noqa: E402
import vi8 as V  # noqa: E402

N, CH = 20000, 2500
KEYS = ("i0_t0", "i0_t22", "i50_t0", "i50_t22")


def accumulate(r):
    W = np.zeros(r.shape[0])
    for k in range(360):  # vi8.py:96-98
        W = (W + 1.0 / 12.0) * (1 + r[:, k])
    return W


def combos(years):
    if years is None:
        return [
            (inm + "_" + tn, I, tau, 360)
            for inm, I in V.INCOME.items()
            for tn, tau in V.TAUS.items()
        ]
    return [("y%d" % y, 0.0, 0.0, 12 * y) for y in years]


def cell_A(R, IDX, w, S, T=720, years=None):
    """One level and weight: wealth, shortfall per combination."""
    Ws, stats = [], {}
    for a in range(0, N, CH):
        r = H.port(R[IDX[a : a + CH]], np.full(T, w))
        Wc = accumulate(r)
        Ws.append(Wc)
        for key, I, tau, TT in combos(years):
            sh, Wf = V.withdraw(
                Wc.copy(),
                r[:, 360 : 360 + TT],
                "fixed",
                S,
                I * S,
                tau,
                TT,
            )  # vi8.py:103
            st = V.shortfall_stats(sh, None)
            st["ruin"] = float((Wf <= 1e-12).mean())
            for k2, v in st.items():
                stats.setdefault(key, {}).setdefault(k2, []).append(
                    v
                )
    W = np.concatenate(Ws)
    out = {
        "w360_med": float(np.median(W)),
        "w360_p10": float(np.quantile(W, 0.10)),
    }
    for key, d in stats.items():
        out[key] = {k2: float(np.mean(v)) for k2, v in d.items()}
    return out


def main():
    t0 = time.time()
    n, LV, e_hist = V.level_returns()
    eq, bt = LV["history"][:, 0].mean(), LV["history"][:, 3].mean()
    print(
        f"sample {n} months. historical excess {e_hist:.4%}/mo"
        f" (bitcoin {bt:.4%} − stocks {eq:.4%})"
    )
    for lv, f in V.LEVELS.items():
        b = LV[lv][:, 3]
        print(
            f"  {lv:<8} f={f:+.1f}: btc mean {b.mean():+.4%}/mo,"
            f" worst {b.min():+.1%}, sd {b.std():.2%}"
        )
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    W0 = np.concatenate(
        [
            accumulate(
                H.port(LV["equal"][IDX[a : a + CH]], np.zeros(720))
            )
            for a in range(0, N, CH)
        ]
    )
    S = V.S_RULE * float(np.median(W0))  # vi8.py:86-90
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vi.json")
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)
    print(
        f"living cost S = 4% × median wealth without bitcoin"
        f" {np.median(W0):.4f} = {S:.6f} (stored {saved['S']:.6f})"
    )
    worst = 0.0
    print("\nshare of lives with any shortfall")
    print(
        "A: income 0, tax 0.  B: income 0, tax 22%."
        "  C: income 50%, tax 22%.\ncum short and ran out: case A"
    )
    print(
        "level  weight  wealth med      A      B      C"
        " cum sh ran out"
    )
    for lv in V.LEVELS:
        for w in V.WEIGHTS:
            c = cell_A(LV[lv], IDX, w, S)
            s = saved["A"][lv][V.wtag(w)]
            for key in KEYS:
                for k2 in (
                    "p_short",
                    "cum_short",
                    "ruin",
                    "months_short",
                ):
                    worst = max(worst, abs(c[key][k2] - s[key][k2]))
            worst = max(worst, abs(c["w360_med"] - s["w360_med"]))
            a0, a22, b22 = c["i0_t0"], c["i0_t22"], c["i50_t22"]
            print(
                f"{lv:<8} {w:>4.0%} {c['w360_med']:>10.1f} {a0['p_short']:>8.1%}"
                f" {a22['p_short']:>6.1%} {b22['p_short']:>6.1%}"
                f" {a0['cum_short']:>8.2f} {a0['ruin']:>7.1%}"
            )
    print(
        f"\nlargest gap to stored X_vi.json (exp. A): {worst:.2e}"
    )
    # retirement length: new 840-month draw, seed (43,1,0,0)
    IDX2 = C.sb_index(840, N, 6.0, C.rng_for(43, 1, 0, 0), total=n)
    print(
        "\nretirement length (separate 20,000 lives, no income, no tax):"
        "\n                 30y    35y    40y"
    )
    worst2 = 0.0
    for lv in ("equal", "history"):
        for w in (0.0, 0.05):
            c = cell_A(
                LV[lv], IDX2, w, S, T=840, years=(30, 35, 40)
            )
            s = saved["len"][lv][V.wtag(w)]
            ps = [c["y%d" % y]["p_short"] for y in (30, 35, 40)]
            worst2 = max(
                worst2,
                max(
                    abs(p - s["y%d" % y]["p_short"])
                    for p, y in zip(ps, (30, 35, 40))
                ),
            )
            print(
                f"  {lv:<8} {w:>4.0%} "
                + " ".join(f"{p:>6.1%}" for p in ps)
            )
    print(f"largest gap to stored X_vi.json (len): {worst2:.2e}")
    A = saved["A"]
    same = [
        A[lv][wt][k]["p_short"] == A[lv][wt][k]["ruin"]
        for lv in A
        for wt in A[lv]
        for k in KEYS
    ]
    print(
        f"stored cells where p_short equals ruin: {sum(same)}/{len(same)}"
    )
    print(
        "vi8.check() (stored JSON vs stored JSON, read only):",
        end=" ",
    )
    out = io.StringIO()  # the engine prints in another language
    with contextlib.redirect_stdout(out):
        V.check()
    print("mismatches", out.getvalue().split()[-1])
    print(f"elapsed {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
