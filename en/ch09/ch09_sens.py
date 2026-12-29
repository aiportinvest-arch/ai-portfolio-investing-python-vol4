"""Chapter 9 sensitivity: rerun desc8._q9_path while changing the
failure probability and loss, the direct-holding cost, a failure
risk for the ETF, and the random seed.

All comparisons use the same paths and failure draws; the base is E1
(fee 0.25%, no failure). Nothing is written to the source folder.
"""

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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
from ch09_real import run_q9  # noqa: E402

E1 = (0.0025, 0.0002, 0.0, 0.0)


def table(title, scen, seed=(9, 0, 0, 0), npaths=20000):
    W, U, _, _ = run_q9(
        npaths=npaths, seed=seed, scen=dict({"E1": E1}, **scen)
    )
    print(title)
    print(
        "  scenario                        median    5th pct   1st pct"
    )
    for k in scen:
        r = W[k] / W["E1"]
        print(
            f"  {k:<28} {np.median(r):9.4f} {np.quantile(r, 0.05):9.4f}"
            f" {np.quantile(r, 0.01):9.4f}"
        )


def main():
    # (1) failure probability x loss (direct-holding cost 0.5%)
    s1 = {}
    for pf in (0.0, 0.005, 0.01, 0.02, 0.05):
        for lf in (0.5, 1.0):
            if pf == 0 and lf == 0.5:
                continue
            s1[f"{pf * 100:g}% a year, loss {lf * 100:g}%"] = (
                0.0,
                0.005,
                pf,
                lf,
            )
    table("(1) Direct: annual failure chance x loss on failure", s1)
    for pf in (0.005, 0.01, 0.02, 0.05):
        print(
            f"  {pf * 100:g}% a year: theoretical chance of a failure in 10 years"
            f" {(1 - (1 - pf / 12) ** 120) * 100:.1f}%"
        )
    # (2) one-way cost of direct holding
    s2 = {
        f"direct, one-way {c * 100:g}%": (0.0, c, 0.0, 0.0)
        for c in (0.001, 0.005, 0.01, 0.02)
    }
    table(
        "(2) Direct holding: one-way trading cost (no failure)", s2
    )
    # (3) give the ETF a failure risk too (the asymmetry left out)
    s3 = {
        "ETF 0.1% a year, loss 100%": (0.0025, 0.0002, 0.001, 1.0),
        "ETF 0.5% a year, loss 100%": (0.0025, 0.0002, 0.005, 1.0),
        "direct D2 (0.5%, 100%)": (0.0, 0.005, 0.005, 1.0),
    }
    table(
        "(3) With a failure chance for the ETF too (same draws)", s3
    )
    # (4) how much the D4 5th percentile moves with the seed
    print("(4) D4 5th percentile by seed (20,000 paths)")
    vals = []
    for rep in range(0, 6):
        W, _, _, _ = run_q9(
            seed=(9, 0, 0, rep),
            scen={"E1": E1, "D4": (0.0, 0.005, 0.02, 1.0)},
        )
        v = np.quantile(W["D4"] / W["E1"], 0.05)
        vals.append(v)
        print(
            f"  seed (9,0,0,{rep}): {v:.4f}"
            + ("  <- book seed" if rep == 0 else "")
        )
    print(f"  range {min(vals):.4f} to {max(vals):.4f}")
    print("(5) D4 5th percentile by number of paths (book seed)")
    for n in (2000, 5000, 10000, 20000):
        W, _, _, _ = run_q9(
            npaths=n, scen={"E1": E1, "D4": (0.0, 0.005, 0.02, 1.0)}
        )
        print(
            f"  {n:>6} paths: {np.quantile(W['D4'] / W['E1'], 0.05):.4f}"
        )


if __name__ == "__main__":
    main()
