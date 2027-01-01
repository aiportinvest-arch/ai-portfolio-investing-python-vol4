"""Chapter 27 exercise check: calls vi8.withdraw and vl8.path_one read
only and compares with the hand calculations.
All problems use a world with return 0 and inflation 0 (synthetic),
starting assets 80 and living cost S = 3.2033.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch27_ex.py
"""

import os
import sys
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
import vi8 as V  # noqa: E402
import vl8 as L  # noqa: E402

S, W0 = 3.2033, 80.0
r0 = np.zeros((1, 360))

# Ex 1: rate rule, year-one and 30-year shortfall
sh, Wf = V.withdraw(np.array([W0]), r0, "rate", S, 0.0, 0.0, 360)
print(
    f"Ex 1  year-one short {sh[0, :12].sum():.4f}"
    f" (by hand S − 0.04×80 = {S - 3.2:.4f})"
)
print(
    f"      30-year total {sh.sum():.2f}, balance left {Wf[0]:.2f}"
)

# Ex 2: remaining years ends at zero by definition
sh, Wf = V.withdraw(np.array([W0]), r0, "finite", S, 0.0, 0.0, 360)
print(
    f"Ex 2  balance {Wf[0]:.2e},"
    f" counted as ran out (<=1e-12) {bool(Wf[0] <= 1e-12)}"
)
print(
    f"      total short {sh.sum():.2f}"
    f" (by hand 30 × (S − 80/30) = {30 * (S - W0 / 30):.2f})"
)

# Ex 3: 22% tax, gross draw is 1/0.78 times, empties early
sh, Wf = V.withdraw(np.array([W0]), r0, "finite", S, 0.0, 0.22, 360)
empty = int(np.argmax(sh[0] >= S / 12.0 - 1e-12))
print(
    f"Ex 3  tax 22%: first month with no pay {empty},"
    f" final balance {Wf[0]:.2e}"
)

# Ex 4: G-K variant, return 0: cuts stop in the last 15 years
sp, bal = L.path_one("gk", np.zeros(360), np.zeros(360), S)
yearly = [sp[12 * k] / S for k in range(30)]
print(
    "Ex 4  yearly spending ÷ S:",
    " ".join(f"{y:.2f}" for y in yearly[:12]),
    "...",
)
cuts = [
    k for k in range(1, 30) if yearly[k] < yearly[k - 1] - 1e-12
]
print(f"      years with a cut {cuts}, final balance {bal[-1]:.2f}")
