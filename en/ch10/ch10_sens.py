"""Chapter 10 sensitivity: (1) rerun the three variants of tax8_ph
(post-hoc analysis S4, Appendix E of the main book) without writing,
(2) change the bitcoin weight to 2% and 10%, (3) swap the band
rule's 60/40 baseline for a quarterly rebalanced 60/40.
Nothing is written to the source folder. posthoc8.s4 writes result
files, so the same calculation is done here.
"""

import os
import sys
import tempfile
import time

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
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import tax8 as T  # noqa: E402
import tax8_ph as TP  # noqa: E402


def main():
    t0 = time.time()
    X, cal, _ = R.sample("S1_BTC")
    S, names, pairs = T.q10_specs()
    i, j = np.array(pairs).T
    IDX = C.sb_index(
        len(X), R.B_MAIN, R.L_BLOCK, C.rng_for(10, 0, 0, 0)
    )
    one = np.arange(len(X))[None, :]
    print(
        "(1) Post-hoc variants (as posthoc8.py:77-97). Verdict cells, max"
        " change in d vs main (pp), T2_Q d and interval"
    )
    variants = {
        "main": 0,
        "a_terminal_split": 1,
        "b_dividends_interest_taxed": 2,
        "c_loss_deduction_cap": 4,
        "all_three": 7,
    }
    mainD = None
    for nm, fl in variants.items():
        a = np.empty((1, len(S)))
        TP.tax_batch_ph(X, one, cal, S, fl, a)
        Bm = np.empty((IDX.shape[0], len(S)))
        TP.tax_batch_ph(X, IDX, cal, S, fl, Bm)
        d, D = a[0, i] - a[0, j], Bm[:, i] - Bm[:, j]
        J = C.judge(d, D, R.QS["Q10"]["sesoi"])
        if mainD is None:
            mainD = d
        k = names.index("T2_Q")
        ch = np.abs(d - mainD)
        print(
            f"  {nm:<28} verdicts {int((J['label'] != 0).sum()):>2}  max change"
            f" {ch.max() * 100:.3f}%p ({names[int(ch.argmax())]})  T2_Q"
            f" {d[k] * 100:.2f} [{(d[k] - J['c'] * J['s'][k]) * 100:.2f},"
            f" {(d[k] + J['c'] * J['s'][k]) * 100:.2f}]"
        )
    print(
        "(2) Other weights (actual path; after-tax growth gap, pp)"
    )
    for w in (0.02, 0.05, 0.10):
        row = []
        for rg in ("T0", "T2"):
            lt, st = T.REGIMES[rg]
            sp = np.array(
                [[w, 1, 0.5, lt, st], [0.0, 1, 0.5, lt, st]]
            )
            a = np.empty((1, 2))
            T.tax_batch(X, one, cal, sp, a)
            row.append((a[0, 0] - a[0, 1]) * 100)
        print(
            f"  weight {w * 100:4.0f}%  Q T0 {row[0]:6.2f}   Q T2 {row[1]:6.2f}  "
            f" taken by tax {row[0] - row[1]:5.2f}"
        )
    print("(3) Changing the band rule baseline (actual path)")
    for rg in ("T0", "T2"):
        lt, st = T.REGIMES[rg]
        sp = np.array(
            [
                [0.05, 3, 0.5, lt, st],
                [0.0, 3, 0.5, lt, st],
                [0.0, 1, 0.5, lt, st],
            ]
        )
        a = np.empty((1, 3))
        T.tax_batch(X, one, cal, sp, a)
        print(
            f"  {rg}: band+5% {a[0, 0] * 100:.2f}%  base (held 60/40)"
            f" {a[0, 1] * 100:.2f}% -> gap {(a[0, 0] - a[0, 1]) * 100:.2f}%p |"
            f" base (quarterly 60/40) {a[0, 2] * 100:.2f}% -> gap"
            f" {(a[0, 0] - a[0, 2]) * 100:.2f}%p"
        )
    print(f"Elapsed {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
