"""Chapter 13 exercise answers. Reads DIGITAL_ROOT only."""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "DIGITAL_ROOT (the book8_digital_asset folder) is not set. Read the saved output."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
import latam8 as L  # noqa: E402
import ch13_sens as S  # noqa: E402

print("[Ex.1] dollar return +20%, local price of a dollar +30%")
print(
    f"  local return = {(1.2 * 1.3 - 1):+.1%}, plain sum = {0.2 + 0.3:+.1%}, product = {0.2 * 0.3:+.1%}"
)
sb = 0.732 / np.sqrt(12)
for sf, rho in ((0.04, 0.0), (0.04, -0.15)):
    ap = (np.sqrt(sb**2 + sf**2 + 2 * rho * sb * sf) - sb) * np.sqrt(12)
    print(
        f"  approx.: BTC monthly sd {sb:.3f}, FX sd {sf}, corr {rho:+.2f} -> gap {ap * 100:+.2f}pp"
    )

print(
    "\n[Ex.2] shuffle FX columns to cut dependence on BTC (corrected, 1,000x)"
)
fix = S.panel_fixed()
X = fix.to_numpy(float)
d0 = L.vol_diff(X)
rng = np.random.default_rng(13)
sims = []
for _ in range(1000):
    Xs = X.copy()
    Xs[:, 1:] = X[rng.permutation(len(X))][:, 1:]
    sims.append(L.vol_diff(Xs))
sims = np.array(sims)
for i, k in enumerate(L.COUNTRIES):
    print(
        f"  {k}: actual {d0[i] * 100:+6.2f}   shuffled mean {sims[:, i].mean() * 100:+6.2f}  "
        f"(5%~95%: {np.quantile(sims[:, i], 0.05) * 100:+.2f} ~ "
        f"{np.quantile(sims[:, i], 0.95) * 100:+.2f})"
    )

print("\n[Ex.3] one line that checks column order")
raw = L.panel13()
ok = list(raw.columns[1:]) == L.COUNTRIES
print(
    f"  assert list(df.columns[1:]) == COUNTRIES -> {'passes' if ok else 'fails'}: "
    f"{list(raw.columns[1:])} vs {L.COUNTRIES}"
)

print(
    "\n[Ex.4] estimate Argentina needs for a verdict at 2pp (half-width c*s fixed)"
)
for tag, Xm in (("main book", raw.to_numpy(float)), ("corrected", X)):
    d, lo, hi, lab, c = S.run(Xm)
    half = d[0] - lo[0]
    print(
        f"  {tag}: half-width {half * 100:.2f}pp -> needs {(half + 0.02) * 100:.2f}pp, actual "
        f"{d[0] * 100:.2f}%p"
    )
