"""Chapter 25 exercise check: calls vh8.PATHS and vh8.port read only and
compares with the hand calculations.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch25_ex.py
"""

import os
import sys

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
import vh8 as H  # noqa: E402

t = np.arange(720)
g = np.asarray(H.PATHS["glide10"](t), float)
print(
    "Ex 1  glide10 weight, month 330:",
    round(g[330], 6),
    "| by hand 0.10 × 30/120 =",
    0.10 * 30 / 120,
)

# Ex 2: if draws scale with wealth, its size does not matter
rng = np.random.default_rng(7)
r = rng.normal(0.003, 0.05, (1000, 360))  # synthetic


def ruin(W0):
    wd = 0.04 / 12 * W0
    W = W0.copy()
    bad = np.zeros(len(W0), bool)
    for k in range(360):
        W = (W - wd) * (1 + r[:, k])
        bad |= W <= 0
        W = np.where(bad, 0, W)
    return bad


a, b = ruin(np.full(1000, 80.0)), ruin(np.full(1000, 182.0))
print(
    "Ex 2  ran out, wealth 80 and 182:",
    a.mean(),
    b.mean(),
    "| same life by life:",
    bool((a == b).all()),
)

# Ex 3, 4: with all returns 0, port only subtracts costs
Z = np.zeros((1, 720, 4))
for pn in ("fixed10", "glide10"):
    rr = H.port(Z, np.asarray(H.PATHS[pn](t), float))[0]
    print(
        f"Ex 3  {pn} first-month cost {-rr[0]:.6f}"
        f"\n      by hand 0.0002×0.9 + 0.002×0.1 = {0.0002 * 0.9 + 0.002 * 0.1:.6f}"
    )
    print(
        f"Ex 4  {pn} cost, months 240-359 {abs(rr[240:360].sum()):.6f}"
        f"\n      by hand (0.002 + 0.0002) × 0.10 = {0.0022 * 0.1:.6f}"
    )
