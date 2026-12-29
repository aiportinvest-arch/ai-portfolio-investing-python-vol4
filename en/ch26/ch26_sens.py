"""Chapter 26 sensitivity: change the living-cost target S to 3.5%, 4%,
4.5% of median wealth and add a 25% stable-income cell.
Original vi8.withdraw and vh8.port, same seed (43, 0, 0, 0), 20,000
lives, no tax. The 4%, income 0 column must equal the book. The other
columns are new variants of this edition.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch26_sens.py
"""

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

N, CH = 20000, 2500
CASES = [
    ("S=3.5%", 0.035, 0.0),
    ("S=4%(book)", 0.04, 0.0),
    ("S=4.5%", 0.045, 0.0),
    ("4%,inc.25%", 0.04, 0.25),
]


def accumulate(r):
    W = np.zeros(r.shape[0])
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[:, k])
    return W


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    W0 = [
        accumulate(
            H.port(LV["equal"][IDX[a : a + CH]], np.zeros(720))
        )
        for a in range(0, N, CH)
    ]
    med = float(np.median(np.concatenate(W0)))
    print(
        f"median wealth without bitcoin {med:.2f}: S at"
        f" 3.5% {0.035 * med:.2f}, 4% {0.04 * med:.2f},"
        f" 4.5% {0.045 * med:.2f}"
    )
    print("share of lives with any shortfall (no tax)")
    print("level  weight" + "".join(f"{c[0]:>14}" for c in CASES))
    for lv in ("below", "equal", "half", "history"):
        for w in (0.0, 0.05):
            acc = {c[0]: [] for c in CASES}
            for a in range(0, N, CH):
                r = H.port(LV[lv][IDX[a : a + CH]], np.full(720, w))
                W = accumulate(r)
                for nm, rate, inc in CASES:
                    S = rate * med
                    sh, _ = V.withdraw(
                        W.copy(),
                        r[:, 360:],
                        "fixed",
                        S,
                        inc * S,
                        0.0,
                        360,
                    )
                    acc[nm].append((sh > 1e-12).any(1).mean())
            cols = "".join(
                f"{np.mean(acc[c[0]]):>14.1%}" for c in CASES
            )
            print(f"{lv:<8} {w:>4.0%} " + cols)
    print(f"elapsed {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
