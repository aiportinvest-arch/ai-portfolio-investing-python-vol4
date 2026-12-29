"""Chapter 27 sensitivity: turn two knobs of the G-K variant guardrail.
(a) essential-spending floor FLOOR_SHARE: none, 60%, 75% (book), 90%
(b) band GK_BAND: 15%, 20% (book), 25% (no floor)
Original vk8.withdraw_gk, same 20,000 lives (seed 43, 0, 0, 0),
starting assets 80, no tax, no stable income. The band is changed only
in memory and restored afterwards (the file is not edited).
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch27_sens.py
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
import vk8 as K  # noqa: E402

N, CH = 20000, 2500
S = 3.20329408933592
CASES = [
    ("equal", 0.0, "no bitcoin"),
    ("equal", 0.05, "5%, like stocks"),
    ("history", 0.05, "5%, past extra"),
]
VARIANTS = [
    ("no floor", None, 0.20),
    ("floor 60%", 0.60, 0.20),
    ("floor 75% (book)", 0.75, 0.20),
    ("floor 90%", 0.90, 0.20),
    ("band 15%", None, 0.15),
    ("band 25%", None, 0.25),
]


def main():
    t0 = time.time()
    n, LV, _ = V.level_returns()
    IDX = C.sb_index(720, N, 6.0, C.rng_for(43, 0, 0, 0), total=n)
    cpi_all = K.cpi_months()
    band0 = K.GK_BAND
    print(
        "cum short / lives short / ran out"
        " (start 80, no tax, no income)"
    )
    print(
        f"{'variant':<16}" + "".join(f"{c[2]:>20}" for c in CASES)
    )
    res = {v[0]: [] for v in VARIANTS}
    for lv, w, _ in CASES:
        acc = {v[0]: ([], [], []) for v in VARIANTS}
        for a in range(0, N, CH):
            ix = IDX[a : a + CH]
            r = H.port(LV[lv][ix], np.full(720, w))[:, 360:]
            cpi = cpi_all[ix][:, 360:]
            for name, fs, band in VARIANTS:
                K.GK_BAND = band
                fl = None if fs is None else fs * S
                sh, Wf = K.withdraw_gk(
                    np.full(len(ix), V.W0_B),
                    r,
                    cpi,
                    S,
                    0.0,
                    0.0,
                    360,
                    fl,
                )
                K.GK_BAND = band0
                acc[name][0].append(sh.sum(1).mean())
                acc[name][1].append((sh > 1e-12).any(1).mean())
                acc[name][2].append((Wf <= 1e-12).mean())
        for name in acc:
            res[name].append(tuple(np.mean(x) for x in acc[name]))
    for name, *_ in VARIANTS:
        cols = "".join(
            f"{c:>8.2f}/{p:>4.0%}/{q:>5.1%}"
            for c, p, q in res[name]
        )
        print(f"{name:<16}" + cols)
    print(f"elapsed {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
