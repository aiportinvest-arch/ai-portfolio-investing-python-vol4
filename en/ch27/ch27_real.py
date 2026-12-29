"""Chapter 27, run on the real data.

Calls vi8.withdraw (fixed, rate, remaining years), vj8.withdraw_gr
(simple guardrail) and vk8.withdraw_gk (G-K variant and 75% floor)
read only. It recomputes experiment B with the book's 20,000 lives
(seed 43, 0, 0, 0) and the same retirement assets of 80, and compares
with the stored X_vi.json (B), X_vj.json (gr) and X_vk.json (gk).
Then it rebuilds the example paths with vl8.path_one and compares
them with X_vl.json. Only weights 0% and 5%, stable income 0, tax 0
and 22% are computed (the book's other cells are read as stored).
Lives are computed 2,500 at a time. Nothing is written to the
original folder.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch27_real.py
"""

import json
import os
import sys
import time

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
import vj8 as J  # noqa: E402
import vk8 as K  # noqa: E402
import vl8 as L  # noqa: E402

N, CH = 20000, 2500
RULES = ("fixed", "rate", "finite", "gr", "gk", "gk_floor")


def load(name):
    path = os.path.join(ROOT_ENV, "results8", "main_x", name)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run_rule(rule, r, cpi, S, tau):
    W0 = np.full(r.shape[0], V.W0_B)
    if rule in ("fixed", "rate", "finite"):
        return V.withdraw(
            W0, r, rule, S, 0.0, tau, 360
        )  # vi8.py:107
    if rule == "gr":
        return J.withdraw_gr(
            W0, r, S, 0.0, tau, 360, V.W0_B
        )  # vj8.py:98
    fl = K.FLOOR_SHARE * S if rule == "gk_floor" else None
    return K.withdraw_gk(
        W0, r, cpi, S, 0.0, tau, 360, fl
    )  # vk8.py:122


def saved_cell(VI, VJ, VK, lv, wt, rule, tn):
    if rule in ("fixed", "rate", "finite"):
        return VI["B"][lv][wt][f"{rule}_i0_{tn}"]
    if rule == "gr":
        return VJ["gr"][lv][wt][f"i0_{tn}"]
    return VK["gk"][lv][wt][f"{rule}_i0_{tn}"]


def main():
    t0 = time.time()
    VI, VJ, VK, VL = (
        load("X_vi.json"),
        load("X_vj.json"),
        load("X_vk.json"),
        load("X_vl.json"),
    )
    S = VI["S"]
    n, LV, _ = V.level_returns()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    cpi_all = K.cpi_months()
    print(
        f"S = {S:.6f}, start {V.W0_B}, 4% × 80 = {V.S_RULE * V.W0_B:.4f}"
    )
    print(
        f"mean monthly inflation ({n} months): {cpi_all.mean():.4%}"
    )
    worst = 0.0
    for tn, tau in V.TAUS.items():
        rows = []
        for lv in V.LEVELS:
            for w in (0.0, 0.05):
                wt = V.wtag(w)
                acc = {
                    rule: {
                        "cum_short": [],
                        "p_short": [],
                        "ruin": [],
                    }
                    for rule in RULES
                }
                for a in range(0, N, CH):
                    ix = IDX[a : a + CH]
                    r = H.port(LV[lv][ix], np.full(720, w))[:, 360:]
                    cpi = cpi_all[ix][:, 360:]
                    for rule in RULES:
                        sh, Wf = run_rule(rule, r, cpi, S, tau)
                        st = V.shortfall_stats(sh, None)
                        acc[rule]["cum_short"].append(
                            st["cum_short"]
                        )
                        acc[rule]["p_short"].append(st["p_short"])
                        acc[rule]["ruin"].append(
                            float((Wf <= 1e-12).mean())
                        )
                cols = []
                for rule in RULES:
                    m = {
                        k: float(np.mean(v))
                        for k, v in acc[rule].items()
                    }
                    s = saved_cell(VI, VJ, VK, lv, wt, rule, tn)
                    worst = max(
                        [worst] + [abs(m[k] - s[k]) for k in m]
                    )
                    cols.append(
                        f"{m['cum_short']:>6.2f}/{m['p_short']:>6.1%}"
                        f"/{m['ruin']:>6.1%}"
                    )
                rows.append((f"{lv:<8} {w:>4.0%} ", cols))
        for part in (RULES[:3], RULES[3:]):
            print(
                f"\ntax {tau:.0%}, income 0: cum short / lives short / ran out"
            )
            print(
                "level  weight " + "".join(f"{r:>21}" for r in part)
            )
            j = RULES.index(part[0])
            for head, cols in rows:
                print(
                    head
                    + "".join(f"{c:>21}" for c in cols[j : j + 3])
                )
    print(
        f"\nlargest gap to stored X_vi(B), X_vj, X_vk: {worst:.2e}"
    )
    # rebuild the example paths (vl8.py:63-88 and path_one)
    r0 = H.port(LV["equal"][IDX], np.zeros(720))[:, 360:]
    cum = np.prod(1 + r0, axis=1)
    cpi = cpi_all[IDX][:, 360:]
    worst_p, bad = 0.0, 0
    print(
        "\nexample paths: lives closest to the percentiles of the"
        "\nno-bitcoin 60/40 return over the withdrawal months"
    )
    for qn, q in L.QUANT.items():
        i = int(np.argmin(np.abs(cum - np.quantile(cum, q))))
        sel = VL["select"][qn]
        print(
            f"  {qn}: life {i} (stored {sel['life']}), {cum[i]:.3f}x"
        )
        for lv in L.LEVELS:
            for w in L.WEIGHTS:
                wt = "w0" if w == 0.0 else "w5"
                r = H.port(LV[lv][IDX[i : i + 1]], np.full(720, w))[
                    :, 360:
                ]
                for rule in L.RULES:
                    sp, bal = L.path_one(rule, r[0], cpi[i], S)
                    cell = VL["paths"][qn][f"{lv}_{wt}"][rule]
                    worst_p = max(
                        worst_p,
                        float(
                            np.max(
                                np.abs(sp - cell["spend_annual"])
                            )
                        ),
                        float(
                            np.max(np.abs(bal - cell["balance"]))
                        ),
                    )
                    if rule == "gk":
                        sh, Wf = K.withdraw_gk(
                            np.full(1, 80.0),
                            r,
                            cpi[i : i + 1],
                            S,
                            0.0,
                            0.0,
                            360,
                        )
                    else:
                        sh, Wf = V.withdraw(
                            np.full(1, 80.0),
                            r,
                            rule,
                            S,
                            0.0,
                            0.0,
                            360,
                        )
                    ss = float(
                        np.sum(np.maximum(S - sp, 0.0)) / 12.0
                    )
                    bad += (
                        abs(ss - float(sh.sum())) > 1e-9
                        or abs(bal[-1] - float(Wf[0])) > 1e-9
                    )
                    if qn == "p10" and lv == "equal" and w == 0.05:
                        print(
                            f"    equal 5% {rule:<6}: low {sp.min() / S:.3f}×S,"
                            f" end {bal[-1]:.2f},"
                            f" months short {(sp < S * (1 - 1e-9)).sum()}"
                        )
    print(f"largest gap to stored X_vl.json: {worst_p:.2e}")
    print(f"path_one vs vector function, mismatches: {bad}")
    print(f"elapsed {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
