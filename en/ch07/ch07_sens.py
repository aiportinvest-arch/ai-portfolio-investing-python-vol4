"""Chapter 7 sensitivity: (a) window of the T-bill return, (b) cells above tb12 by date,
(c) cumulative expected loss over several years, (d) partial recovery after a break.

Set DIGITAL_ROOT to the book8_digital_asset folder. Nothing is written there.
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
        "DIGITAL_ROOT (the book8_digital_asset folder) is not set. Without the engine, read the saved output in out/."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import run8 as R  # noqa: E402

PS = (0.005, 0.02, 0.05)
LS = (0.03, 0.10, 0.30, 0.90)
GRID = sorted(p * L for p in PS for L in LS)
X, _, dt = R.sample("S1_BTC")
tbm = X[:, 2]

print(
    "(a) Window of the T-bill return (ending 2026-06, annualized)"
)
for k in (3, 6, 12, 24, 36):
    g = float(np.prod(1 + tbm[-k:]))
    ann = g ** (12 / k) - 1
    n = sum(1 for v in GRID if v > ann)
    print(
        f"  last {k:2d} months: {ann:.2%} a year, grid cells above it: {n}"
    )

print(
    "\n(b) Grid cells above tb12 if tb12 were measured at each month-end of the sample"
)
p = R.panel()
roll = (
    (1 + p["TBILL"]).rolling(12).apply(np.prod, raw=True) - 1
).loc["2014-09":"2026-06"]
cnt = roll.apply(lambda v: sum(1 for g in GRID if g > v))
for k in sorted(cnt.unique()):
    months = cnt[cnt == k].index
    print(
        f"  {k:2d} cells: {len(months):3d} months (e.g. {months[0]:%Y-%m}, {months[-1]:%Y-%m})"
    )
print(
    "  cell values (ascending): "
    + ", ".join(f"{g:.3%}" for g in GRID)
)

print(
    "\n(c) Cumulative expected loss 1 - (1 - p·L)^N and the simple sum N·p·L"
)
for pp, L in ((0.02, 0.10), (0.05, 0.90), (0.005, 0.90)):
    row = []
    for N in (1, 5, 10, 30):
        row.append(
            f"N={N}: {1 - (1 - pp * L) ** N:.2%} / {N * pp * L:.2%}"
        )
    print(f"  p {pp:.1%} L {L:.0%}  " + "  ".join(row))
print(
    f"  T-bills compounded over the same spans (tb12 fixed): "
    + "  ".join(
        f"N={N}: {(1 + 0.03808) ** N - 1:.1%}"
        for N in (1, 5, 10, 30)
    )
)

print(
    "\n(d) If part of the loss is recovered (final loss = L x (1 - recovery))"
)
for rec in (0.0, 0.5, 0.9):
    worst = max(pp * L * (1 - rec) for pp in PS for L in LS)
    n = sum(
        1 for pp in PS for L in LS if pp * L * (1 - rec) > 0.03808
    )
    print(
        f"  recovery {rec:.0%}: worst cell {worst:.2%}, cells above tb12: {n}"
    )
