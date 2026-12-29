"""Chapter 7, real data: recompute the 12-month T-bill return (tb12) of desc8.q7 from the original sample
and compare the 12 stored Q7 cells (results8/main/Q7/none). Also print the history of that return.

desc8.q7 writes result files, so its lines are repeated here instead of calling it.
Set DIGITAL_ROOT to the book8_digital_asset folder. Nothing is written there.
"""

import json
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
import desc8 as D  # noqa: E402

RES = os.path.join(ROOT_ENV, "results8", "main", "Q7", "none")

# 1) same calculation as desc8.py:60-61
X, _, dt = R.sample("S1_BTC")
tb12 = float(np.prod(1 + X[-12:, 2]) - 1)
print(
    f"Sample S1_BTC: {dt[0]:%Y-%m} to {dt[-1]:%Y-%m}, {len(dt)} months"
)
print(
    f"Last 12 months ({dt[-12]:%Y-%m} to {dt[-1]:%Y-%m}), compounded T-bill return tb12 = {tb12:.6f}"
)
print(
    "Monthly returns, last 12 (%): "
    + " ".join(f"{v * 100:.3f}" for v in X[-12:, 2])
)
Xe, _, de = R.sample("S1_ETH")
print(
    f"From S1_ETH: {float(np.prod(1 + Xe[-12:, 2]) - 1):.6f} (same, the samples end together)"
)

# 2) compare with the 12 stored cells
names = [
    c.split("/")[-1] for c in D.DESC_CELLS if c.startswith("Q7/")
]
print(
    f"\nQ7 cells in DESC_CELLS: {len(names)}, files in the folder: {len(os.listdir(RES))}"
)
print(
    "cell               p       L      pxL stored  pxL again  tb12 same  above tb12"
)
ok = 0
for nm in names:
    with open(
        os.path.join(RES, nm + ".json"), encoding="utf-8"
    ) as f:
        rec = json.load(f)
    p, L = rec["annual_depeg_probability"], rec["loss_given_depeg"]
    same = (
        abs(rec["expected_annual_loss"] - p * L) < 1e-15
        and rec["tbill_last_12m_return"] == tb12
    )
    ok += same
    print(
        f"{nm:18s} {p:6.3f}  {L:5.2f}   {rec['expected_annual_loss']:.5f}     {p * L:.5f}"
        f"      {str(rec['tbill_last_12m_return'] == tb12):5s}     {p * L > tb12}"
    )
print(f"Cells equal to stored: {ok}/{len(names)}")

# 3) the :g format in file names
print(
    "\nFile-name format: "
    + ", ".join(
        f"{v}*100 = {v * 100!r} -> '{v * 100:g}'"
        for v in (0.005, 0.02, 0.1, 0.07)
    )
)

# 4) history of the 12-month T-bill return (whole panel, rolling month-end)
p = R.panel()
tb = p["TBILL"].dropna()
roll = (1 + tb).rolling(12).apply(np.prod, raw=True) - 1
roll = roll.dropna()
print(
    f"\nT-bill column: {tb.index[0]:%Y-%m} to {tb.index[-1]:%Y-%m}, {len(tb)} months"
)
for y in (
    1981,
    2000,
    2008,
    2015,
    2019,
    2021,
    2023,
    2024,
    2025,
    2026,
):
    s = roll[roll.index.year == y]
    if len(s):
        print(
            f"  12-month return, last month of {y}: {s.iloc[-1]:.2%}"
        )
mx = roll.idxmax()
print(
    f"  high {roll.max():.2%} ({mx:%Y-%m}), low {roll.min():.2%} ({roll.idxmin():%Y-%m})"
)
s1 = roll.loc["2014-09":"2026-06"]
print(
    f"  Bitcoin sample (2014-09 to 2026-06): {s1.min():.2%} to {s1.max():.2%}, median {s1.median():.2%}"
)
print(
    f"  Months there with a 12-month return under 0.5%: {(s1 < 0.005).sum()} / {len(s1)}"
)
for L in (0.03, 0.10, 0.30, 0.90):
    print(
        f"  loss {L:.0%}: break-even tb12/L = {tb12 / L:.1%}, at the 2021-12 return = "
        f"{s1.loc['2021-12'].iloc[0] / L:.2%}"
    )
