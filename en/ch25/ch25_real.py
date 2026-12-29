"""Chapter 25, run on the real data.

Calls vh8.port, vh8.PATHS, vh8.scenarios and core8.sb_index from the
original engine8, read only. It recomputes the five weight paths with
the book's seed (43, 0, 0, 0) and 20,000 lives, and compares them with
the stored X_vh.json. To save memory, lives are computed 2,500 at a
time (lives are independent, so the result is the same). Nothing is
written to the original folder.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch25_real.py
"""

import contextlib
import io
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

N, CH = 20000, 2500
TAUS = {"t0": 0.0, "t22": 0.22}
NAMES = {
    "fixed0": "none",
    "fixed5": "5% held",
    "glide5": "5%→0",
    "fixed10": "10% held",
    "glide10": "10%→0",
}


def one_path(R4, IDX, w):
    """One path: wealth, worst fall before retiring, running out."""
    Ws, dds, ruins = [], [], {tn: [] for tn in TAUS}
    for a in range(0, N, CH):
        Z = R4[IDX[a : a + CH]]
        r = H.port(Z, w)  # vh8.py:45-54 as is
        W = np.zeros(Z.shape[0])
        for k in range(360):  # vh8.py:89-91 saving
            W = (W + 1.0 / 12.0) * (1 + r[:, k])
        idxr = np.cumprod(
            1 + r[:, 300:360], 1
        )  # vh8.py:92 last 5 years
        dd = (idxr / np.maximum.accumulate(idxr, 1) - 1).min(1)
        for tn, tau in TAUS.items():  # vh8.py:94-101 4% draw
            wd = 0.04 / 12.0 * W / (1.0 - tau)
            Wf = W.copy()
            ruin = np.zeros(Z.shape[0], bool)
            for k in range(360, 720):
                Wf = (Wf - wd) * (1 + r[:, k])
                ruin |= Wf <= 0
                Wf = np.where(ruin, 0.0, Wf)
            ruins[tn].append(ruin)
        Ws.append(W)
        dds.append(dd)
    W = np.concatenate(Ws)
    dd = np.concatenate(dds)
    cell = {
        "w360_p10": float(np.quantile(W, 0.10)),
        "w360_med": float(np.median(W)),
        "dd_mean": float(dd.mean()),
        "dd_gt30": float((dd < -0.30).mean()),
    }
    for tn in TAUS:
        cell["ruin_" + tn] = float(np.concatenate(ruins[tn]).mean())
    return cell, W


def main():
    t0 = time.time()
    n, scen = H.scenarios()  # 142 months, real
    hist = scen["history"]
    print(
        f"sample {n} months, real monthly mean: bitcoin"
        f" {hist[:, 3].mean():.4%}, stocks {hist[:, 0].mean():.4%}"
    )
    IDX = C.sb_index(
        720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n
    )  # same lives
    t = np.arange(720)
    g = np.asarray(H.PATHS["glide10"](t), float)
    print(
        "glide10 weight: m0 %.3f | m239 %.3f | m300 %.3f"
        " | m359 %.5f | m360 %.3f"
        % (g[0], g[239], g[300], g[359], g[360])
    )
    path = os.path.join(ROOT_ENV, "results8", "main_x", "X_vh.json")
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)["paths"]
    worst = 0.0
    keep = {}
    for sname, R4 in scen.items():
        print(
            f"\n[{sname}] path      out t0 out t22"
            f"    p10    med avg fall f>30%"
        )
        for pn in (
            "fixed0",
            "fixed5",
            "glide5",
            "fixed10",
            "glide10",
        ):
            cell, W = one_path(
                R4, IDX, np.asarray(H.PATHS[pn](t), float)
            )
            keep[(sname, pn)] = W
            worst = max(
                worst,
                max(
                    abs(cell[k] - saved[sname][pn][k]) for k in cell
                ),
            )
            print(
                f"  {NAMES[pn]:<9} {cell['ruin_t0']:>8.2%} {cell['ruin_t22']:>7.2%}"
                f" {cell['w360_p10']:>7.1f} {cell['w360_med']:>6.1f}"
                f" {cell['dd_mean']:>7.1%} {cell['dd_gt30']:>7.1%}"
            )
    print(f"\nlargest gap to the stored X_vh.json: {worst:.2e}")
    # draws scale with W, so running out ignores its size
    a, b = keep[("history", "glide10")], keep[("history", "fixed0")]
    print(
        f"history: glide10 wealthier than fixed0 in"
        f" {np.mean(a > b):.1%} of lives, median ratio"
        f" {np.median(a / b):.2f}x"
    )
    print(
        "vh8.check() (stored JSON vs stored JSON, read only):",
        end=" ",
    )
    out = io.StringIO()  # the engine prints in another language
    with contextlib.redirect_stdout(out):
        H.check()
    print("mismatches", out.getvalue().split()[-1])
    print(f"elapsed {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
