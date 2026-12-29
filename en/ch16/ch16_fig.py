"""Chapter 16 figures: ch16_1.png (autocorrelation), ch16_2.png (walk-forward).

Set DIGITAL_ROOT. Saved results and data are only read; figures go to ../figs.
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
import numpy as np  # noqa: E402
import v8  # noqa: E402

plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.titlesize": 13.5,
                     "axes.titleweight": "bold", "axes.unicode_minus": False,
                     "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
FIGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")
SAVED = os.path.join(ROOT_ENV, "results8", "main_v")


def fig1():
    names = [("BTC-ret", "bitcoin\nreturn"), ("BTC-abs", "bitcoin\nabsolute"),
             ("ETH-ret", "ether\nreturn"), ("ETH-abs", "ether\nabsolute")]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.axhspan(-0.10, 0.10, color=GRAY, alpha=0.15, lw=0)
    ax.axhline(0, color=GRAY, lw=0.8)
    for i, (k, lab) in enumerate(names):
        with open(os.path.join(SAVED, "V4", k + ".json"), encoding="utf-8") as f:
            r = json.load(f)
        ax.plot([i, i], [r["lo"], r["hi"]], color=GRAY, lw=2.4)
        ax.plot(i, r["d"], "o", color=GRAY, ms=6)
        ax.text(i + 0.08, r["d"], f"{r['d']:+.2f}", va="center", fontsize=9)
    ax.set_xticks(range(4))
    ax.set_xticklabels([x[1] for x in names])
    ax.text(-0.45, -0.095, "yardstick ±0.10", color=GRAY, fontsize=9, ha="left", va="bottom")
    ax.set_xlim(-0.5, 3.5)
    ax.set_title("Lag-1 autocorrelation of returns and their size")
    ax.set_ylabel("autocorrelation")
    ax.set_xlabel("asset and measure (none shown beyond the yardstick)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "ch16_1.png"))
    plt.close(fig)


def fig2():
    X, cal = v8.sample("BTC")
    cols = ["US_EQ", "US_BOND", "TBILL", "BTC"]
    ix = v8.panel().loc["2014-09":"2026-06", cols].dropna().index
    ts = [t for t in range(v8.TRAIN, len(X)) if t == v8.TRAIN or cal[t] == 0]
    raw = np.array([v8.mv_weight(X[t - v8.TRAIN:t]) for t in ts]) * 100
    pick = np.clip(raw, 0, 15)
    lab = [f"{ix[t]:%Y-%m}" for t in ts]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    xs = np.arange(len(ts))
    ax.bar(xs, raw, color=[OCHRE if v < 0 else GRAY for v in raw], width=0.6,
           label="window min-variance weight")
    ax.plot(xs, pick, "s", color=BLUE, ms=5, label="chosen (clipped to 0-15%)")
    ax.axhline(5, color=GREEN, lw=1.2, ls="--", label="fixed 5% rule (F5)")
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.set_xticks(xs)
    ax.set_xticklabels(lab, rotation=45, ha="right", fontsize=9)
    ax.set_ylim(-9, 6.5)
    ax.set_title("Bitcoin weight at each walk-forward decision")
    ax.set_ylabel("weight (%)")
    ax.set_xlabel("decision month (36 months before it)")
    ax.legend(loc="lower left", fontsize=8.5, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "ch16_2.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    print("ok")
