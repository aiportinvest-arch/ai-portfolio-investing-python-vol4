"""Chapter 11 sensitivity: holding period, timing of the deposit
rate, household deposit rate (BADLAR minus x), first start month.
Nothing is written to the source folder. Windows come from
ch11_real.windows (= latam8.py:158-166).
"""

import os
import sys

sys.dont_write_bytecode = True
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
import latam8 as LA  # noqa: E402
from ch11_real import windows  # noqa: E402


def row(label, w):
    dep = np.array([x[1] for x in w])
    stb = np.array([x[2] for x in w])
    cash = np.array([x[3] for x in w])
    print(
        f"  {label:<34} n {len(w):>3}  dep med {np.median(dep) * 100:6.1f}% "
        f" stable>dep {np.mean(stb > dep) * 100:5.1f}%  cash>dep"
        f" {np.mean(cash > dep) * 100:5.1f}%  dep<0"
        f" {np.mean(dep < 0) * 100:5.1f}%"
    )


def main():
    df = LA.panel11()
    print("(1) Holding period (loss 0, cost 0.5%)")
    for h in (6, 12, 24, 36, 48):
        row(f"{h} months", windows(df, h, 0.0, 0.005))
    print(
        "(2) When the deposit rate applies (12 months, loss 0, cost 0.5%)"
    )
    row(
        "book: month-end rate, next month",
        windows(df, 12, 0.0, 0.005, lag=0),
    )
    row("changed: same month", windows(df, 12, 0.0, 0.005, lag=1))
    print(
        "(3) Household rate = BADLAR − x pp (12 months, loss 0, cost 0.5%)"
    )
    for hc in (0.0, 2.0, 5.0, 10.0):
        row(
            f"BADLAR − {hc:g}%p",
            windows(df, 12, 0.0, 0.005, haircut=hc),
        )
    print(
        "(4) Including the first start month, end of 2016-12 (12 months)"
    )
    row("from end of 2017-01 (book)", windows(df, 12, 0.0, 0.005))
    row(
        "from end of 2016-12",
        windows(df, 12, 0.0, 0.005, skip0=False),
    )
    print(
        "(5) Peg loss x access cost grid (12 months): stable>deposit share"
    )
    print("        cost  0%    0.5%    1%     3%     5%")
    for L in (0.0, 0.02, 0.05, 0.10, 0.20):
        vals = []
        for c in (0.0, 0.005, 0.01, 0.03, 0.05):
            w = windows(df, 12, L, c)
            vals.append(np.mean([x[2] > x[1] for x in w]) * 100)
        print(
            f"  loss {L * 100:4.0f}% "
            + " ".join(f"{v:6.1f}" for v in vals)
        )


if __name__ == "__main__":
    main()
