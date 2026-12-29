"""Chapter 28 sensitivity: (a) split the sample into three parts (47,
47, 48 months), use one part only and see how the answer splits; (b)
with the same generator (mean block 6, full sample), change only the
seed and see how much the result moves.
Original vh8.port and vi8.withdraw, 20,000 lives, no tax, living cost
S as in the book. The seeds rng_for(43, 20+j, 0, 0) and
rng_for(43, 30+j, 0, 0) are new in this edition.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch28_sens.py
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
S = 3.20329408933592


def cell(Z, w):
    shorts, Ws = [], []
    for a in range(0, N, CH):
        r = H.port(Z[a : a + CH], np.full(720, w))
        Wc = np.zeros(r.shape[0])
        for k in range(360):
            Wc = (Wc + 1.0 / 12.0) * (1 + r[:, k])
        sh, _ = V.withdraw(
            Wc.copy(), r[:, 360:], "fixed", S, 0.0, 0.0, 360
        )
        shorts.append((sh > 1e-12).any(1).mean())
        Ws.append(Wc)
    return float(np.mean(shorts)), float(
        np.median(np.concatenate(Ws))
    )


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    cuts = [0, 47, 94, n]
    print(
        "(a) three parts, mean block 6: lives short /"
        " median wealth without bitcoin"
    )
    print(
        "part (months) stock mean  equal w0     equal w5"
        "      hist w5    wealth"
    )
    for j in range(3):
        a, b = cuts[j], cuts[j + 1]
        IDX = (
            C.sb_index(
                720,
                N,
                6.0,
                C.rng_for(43, 20 + j, 0, 0),
                total=b - a,
            )
            + a
        )
        p0, med = cell(LV["equal"][IDX], 0.0)
        p5, _ = cell(LV["equal"][IDX], 0.05)
        ph, _ = cell(LV["history"][IDX], 0.05)
        eq = LV["history"][a:b, 0].mean()
        print(
            f"{a:>3}-{b - 1:<3}      {eq:>+8.3%} {p0:>9.2%} {p5:>12.2%}"
            f" {ph:>12.2%} {med:>9.1f}"
        )
    print(
        "\n(b) block 6, full sample, seed changed: equal w0 lives short"
    )
    vals = []
    for j in range(5):
        IDX = C.sb_index(
            720, N, 6.0, C.rng_for(43, 30 + j, 0, 0), total=n
        )
        p0, _ = cell(LV["equal"][IDX], 0.0)
        vals.append(p0)
        print(f"  seed (43, {30 + j}, 0, 0): {p0:.2%}")
    print(
        f"  range over five seeds {min(vals):.2%} to {max(vals):.2%}"
    )
    print(f"elapsed {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
