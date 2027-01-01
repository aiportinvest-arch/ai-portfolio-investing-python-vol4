"""Chapter 26 exercise check: calls vi8.withdraw and vi8.shortfall_stats
read only and compares with the hand calculations.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch26_ex.py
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

# Ex 1: return 0, wealth 10, S 1.2 (0.1 a month), 24 months
r0 = np.zeros((1, 24))
sh, Wf = V.withdraw(
    np.array([10.0]), r0, "fixed", 1.2, 0.0, 0.0, 24
)
print(
    "Ex 1  balance",
    round(float(Wf[0]), 6),
    "| by hand 10 − 0.1×24 = 7.6 | total short",
    sh.sum(),
)
sh, Wf = V.withdraw(
    np.array([10.0]), r0, "fixed", 1.2, 0.6, 0.0, 24
)
print(
    "      with income 0.6, balance",
    round(float(Wf[0]), 6),
    "| by hand 10 − 0.05×24 = 8.8",
)

# Ex 2: shortfall statistics by hand
st = V.shortfall_stats(np.array([[0, 1, 1, 0, 2]], float), None)
print("Ex 2 ", st)

# Ex 3: fixed rule, shortfall only after the account is empty
rng = np.random.default_rng(3)
r = rng.normal(0.002, 0.04, (2000, 360))  # synthetic
sh, Wf = V.withdraw(
    np.full(2000, 60.0), r, "fixed", 3.2, 0.0, 0.0, 360
)
ok = all(
    Wf[i] <= 1e-12 for i in range(2000) if (sh[i] > 1e-12).any()
)
print(
    f"Ex 3  lives short {(sh > 1e-12).any(1).mean():.3f},"
    f" ran out {(Wf <= 1e-12).mean():.3f},"
    f" every short life ran out: {ok}"
)

# Ex 4: tax 22%, return 0, wealth 80, S 3.2: how long?
sh, Wf = V.withdraw(
    np.array([80.0]),
    np.zeros((1, 360)),
    "fixed",
    3.2,
    0.0,
    0.22,
    360,
)
print(
    "Ex 4  tax 22%: months without shortfall",
    int((sh[0] <= 1e-12).sum()),
    "| by hand 80 ÷ (3.2/12/0.78) =",
    round(80 / (3.2 / 12 / 0.78), 1),
)
sh, Wf = V.withdraw(
    np.array([80.0]),
    np.zeros((1, 360)),
    "fixed",
    3.2,
    0.0,
    0.0,
    360,
)
print(
    "      no tax: months without shortfall",
    int((sh[0] <= 1e-12).sum()),
    "| by hand 80 ÷ (3.2/12) = 300",
)
