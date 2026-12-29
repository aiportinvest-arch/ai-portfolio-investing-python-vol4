"""Chapter 4, vary it: checks A0 also registered for Q4 (cost 0.10% and 0.50%,
mean block 12 months).

Q4, first sample S1_BTC, B=1999, first 12 months left out (warm=12). Cost checks
use the main-run indices. Source: DIGITAL_ROOT. Writes nothing.
"""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "No original engine: read the output in out/. (DIGITAL_ROOT unset)"
    )
    sys.exit(0)
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba_cache"),
)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import questions8 as Q  # noqa: E402
import run8 as R  # noqa: E402

X, cal, _ = R.sample("S1_BTC")
B, SES = R.B_MAIN, R.QS["Q4"]["sesoi"]
IDX6 = C.sb_index(
    len(X), B, 6.0, C.rng_for(4, 0, 0, 0)
)  # main-run S1_BTC index
IDX12 = C.sb_index(len(X), B, 12.0, C.rng_for(4, 0, 0, 0))


def run(ccost=C.CCOST, IDX=IDX6):
    P, names, pairs = Q.q4_ports()
    P = P.copy()
    P[:, 6] = ccost
    d, D, names = Q.sharpe_stats(
        (P, names, pairs), X, cal, IDX, warm=12
    )
    return names, d, C.judge(d, D, SES)


print(
    "%-10s%7s%5s%6s%17s%18s"
    % ("case", "c", "lab", "ex.0", "M_w5 interval", "M_w3 interval")
)
for tag, kw in (
    ("main run", {}),
    ("cost 0.10%", dict(ccost=0.001)),
    ("cost 0.50%", dict(ccost=0.005)),
    ("block 12", dict(IDX=IDX12)),
):
    names, d, j = run(**kw)
    lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
    ex0 = int(((hi < 0) | (lo > 0)).sum())
    cells = []
    for k in ("M_w5", "M_w3"):
        i = names.index(k)
        cells.append(f"[{lo[i]:+.3f}, {hi[i]:+.3f}]")
    marg = np.abs(d) - j["c"] * j["s"] - SES
    print(
        "%-12s%7.3f%5d%6d%19s%19s"
        % (
            tag,
            j["c"],
            int((j["label"] != 0).sum()),
            ex0,
            cells[0],
            cells[1],
        )
    )
    print(
        "    margin to the yardstick (best cell): %+.3f"
        % marg.max()
    )
    if tag in ("cost 0.10%", "cost 0.50%"):
        m = [d[names.index(f"M_{Q.wtag(w)}")] for w in Q.W6]
        print(
            "    monthly rule, d at six weights:",
            " ".join(f"{x:+.3f}" for x in m),
        )
