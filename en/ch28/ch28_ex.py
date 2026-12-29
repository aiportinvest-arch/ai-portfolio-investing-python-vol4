"""Chapter 28 exercise check: calls core8.sb_index and vi8.level_returns
read only.
Use: DIGITAL_ROOT=<book8_digital_asset folder> python ch28_ex.py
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
import core8 as C  # noqa: E402
import vi8 as V  # noqa: E402

n = 142
# Ex 1: are all second-half indices inside 71-141?
IDX = (
    C.sb_index(
        720, 2000, 6.0, C.rng_for(43, 15, 0, 0), total=n - n // 2
    )
    + n // 2
)
print(f"Ex 1  second-half index min {IDX.min()}, max {IDX.max()}")

# Ex 2: how often does a new block start in 720 months?
#       (a join = the index does not move by +1)
for L in (1.0, 3.0, 6.0, 12.0):
    I = C.sb_index(720, 2000, L, C.rng_for(43, 99, 0, 0), total=n)
    jumps = (np.diff(I, axis=1) % n != 1).sum(1).mean() + 1
    print(
        f"Ex 2  L={L:>4}: new blocks {jumps:6.1f}"
        f" (by hand about 720/L = {720 / L:.0f})"
    )

# Ex 3: real monthly means of the two halves
_, LV, _ = V.level_returns()
for nm, sl in (
    ("first half ", slice(0, 71)),
    ("second half", slice(71, n)),
):
    print(
        f"Ex 3  {nm}: stocks {LV['history'][sl, 0].mean():+.3%},"
        f" bonds {LV['history'][sl, 1].mean():+.3%},"
        f" btc(equal) {LV['equal'][sl, 3].mean():+.3%}"
    )
