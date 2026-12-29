"""Chapter 15 figures: ch15_1.png (rolling correlation), ch15_2.png (volatility).

Set DIGITAL_ROOT. Saved results are only read; figures go to ../figs.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
ENGINE = os.path.join(ROOT_ENV or "", "engine8")
if not ROOT_ENV or not os.path.isfile(os.path.join(ENGINE, "v8.py")):
    print("DIGITAL_ROOT (the book8_digital_asset folder) is not set."
          " Read the saved output.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import v8  # noqa: E402

plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.titlesize": 13.5,
                     "axes.titleweight": "bold", "axes.unicode_minus": False,
                     "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
FIGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")
SAVED = os.path.join(ROOT_ENV, "results8", "main_v")


def fig1():
    with open(os.path.join(SAVED, "V_desc.json"), encoding="utf-8") as f:
        desc = json.load(f)
    p = v8.panel()
    ix = p.loc["2014-09":"2026-06", ["US_EQ", "US_BOND", "TBILL", "BTC"]].dropna().index[35:]
    eq, bd = desc["rolling36_corr_eq_path"], desc["rolling36_corr_bond_path"]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(ix, eq, color=BLUE, lw=1.8, label="bitcoin and U.S. stocks")
    ax.plot(ix, bd, color=OCHRE, lw=1.8, label="bitcoin and U.S. bonds")
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.axhline(0.34, color=BLUE, lw=0.8, ls="--")
    ax.text(ix[2], 0.36, "full-sample stock correlation 0.34", color=BLUE, fontsize=9)
    ax.set_title("36-month rolling correlation (by window end)")
    ax.set_ylabel("correlation")
    ax.set_xlabel("last month of the window")
    ax.set_ylim(-0.45, 0.75)
    ax.legend(loc="lower right", fontsize=9, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "ch15_1.png"))
    plt.close(fig)


def fig2():
    d, lo, hi, lab = [], [], [], []
    for w in v8.W8:
        with open(os.path.join(SAVED, "V3", v8.wtag(w) + ".json"), encoding="utf-8") as f:
            r = json.load(f)
        d.append(r["d"] * 100)
        lo.append(r["lo"] * 100)
        hi.append(r["hi"] * 100)
        lab.append(r["label"])
    xs = [w * 100 for w in v8.W8]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.axhspan(-0.5, 0.5, color=GRAY, alpha=0.15, lw=0)
    for x, a, b, c, k in zip(xs, lo, hi, d, lab):
        col = BLUE if k else GRAY
        ax.plot([x, x], [a, b], color=col, lw=2.2)
        ax.plot(x, c, "o", color=col, ms=5)
    ax.text(11.3, -0.35, "yardstick ±0.5pp", color=GRAY, fontsize=9)
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{x:g}" for x in xs])
    ax.set_title("Change in 60/40 volatility by bitcoin weight")
    ax.set_xlabel("bitcoin weight (%)")
    ax.set_ylabel("change in yearly volatility (points)")
    ax.plot([], [], color=BLUE, lw=2.2, label="increase beyond the yardstick")
    ax.plot([], [], color=GRAY, lw=2.2, label="not shown beyond the yardstick")
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "ch15_2.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    print("ok")
