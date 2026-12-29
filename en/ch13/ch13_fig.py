"""Chapter 13 figures: ch13_1.png (gaps), ch13_2.png (FX), ch13_3.png (Argentina).

Set DIGITAL_ROOT (read only). Figures go to ../figs next to this script.
"""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "DIGITAL_ROOT (the book8_digital_asset folder) is not set. Read the saved output."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import latam8 as L  # noqa: E402
import ch13_sens as S  # noqa: E402

plt.rcParams.update(
    {
        "font.family": "Segoe UI",
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
        "savefig.dpi": 200,
    }
)
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")
KO = {"AR": "Argentina", "BR": "Brazil", "MX": "Mexico", "CO": "Colombia"}


def fig1():
    raw = L.panel13().to_numpy(float)
    eng = S.run(raw)  # engine as is (engine labels)
    fix = S.run(S.panel_fixed().to_numpy(float))  # order and dates corrected
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    ax.axhspan(-2, 2, color=GRAY, alpha=0.18, lw=0, label="yardstick ±2 points")
    ax.axhline(0, color=GRAY, lw=0.8)
    x = np.arange(4)
    for off, r, col, lab in (
        (-0.14, eng, GRAY, "main book (saved labels)"),
        (0.14, fix, BLUE, "this edition (labels and dates corrected)"),
    ):
        d, lo, hi, _, _ = r
        ax.errorbar(
            x + off,
            d * 100,
            yerr=[(d - lo) * 100, (hi - d) * 100],
            fmt="o",
            color=col,
            capsize=3,
            lw=1.4,
            label=lab,
        )
    ax.set_xticks(x, [KO[k] for k in L.COUNTRIES])
    ax.set_ylabel("local − dollar, volatility, points per year")
    ax.set_title("Volatility gap of bitcoin in local currency")
    ax.legend(fontsize=8.5, loc="upper right", frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch13_1.png"))
    plt.close(fig)


def fig2():
    fix = S.panel_fixed()
    b = fix["BTC"].to_numpy()
    sb = b.std(ddof=1)
    sf = np.linspace(0, 0.13, 200)
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.axhspan(-2, 2, color=GRAY, alpha=0.18, lw=0)
    for rho, col in ((-0.3, GREEN), (0.0, GRAY), (0.3, RED)):
        y = (np.sqrt(sb**2 + sf**2 + 2 * rho * sb * sf) - sb) * np.sqrt(12) * 100
        ax.plot(sf * 100, y, color=col, lw=1.8, label=f"correlation {rho:+.1f} (approx.)")
    for k in L.COUNTRIES:
        f = fix[k].to_numpy()
        loc = (1 + b) * (1 + f) - 1
        dd = (loc.std(ddof=1) - sb) * np.sqrt(12) * 100
        ax.plot(f.std(ddof=1) * 100, dd, "o", color=BLUE, ms=7)
        off = {"AR": (-150, -4), "BR": (10, 6), "MX": (-95, 10), "CO": (10, -14)}[k]
        ax.annotate(
            f"{KO[k]} (corr {np.corrcoef(b, f)[0, 1]:+.2f})",
            (f.std(ddof=1) * 100, dd),
            textcoords="offset points",
            xytext=off,
            fontsize=8.5,
        )
    ax.set_xlabel("sd of monthly change in the local price of a dollar, %")
    ax.set_ylabel("gap, points per year")
    ax.set_title("The gap grows with FX swings and correlation")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch13_2.png"))
    plt.close(fig)


def fig3():
    fix = S.panel_fixed()
    idx = fix.index.to_timestamp()
    b, f = fix["BTC"].to_numpy(), fix["AR"].to_numpy()
    fig, (a1, a2) = plt.subplots(
        2, 1, figsize=(6.4, 5.2), sharex=True, gridspec_kw={"height_ratios": [1, 1.3]}
    )
    a1.bar(idx, f * 100, width=25, color=OCHRE)
    a1.set_ylabel("monthly change, %")
    a1.set_title("Argentina: peso price of a dollar (official) and bitcoin")
    a1.annotate(
        "2023-12 +124%",
        (idx[list(fix.index.astype(str)).index("2023-12")], 124),
        xytext=(-110, -10),
        textcoords="offset points",
        fontsize=9,
    )
    usd = np.cumprod(1 + b)
    ars = np.cumprod((1 + b) * (1 + f))
    a2.plot(idx, usd, color=BLUE, lw=1.6, label="bitcoin in dollars")
    a2.plot(idx, ars, color=RED, lw=1.6, label="bitcoin in pesos")
    a2.set_yscale("log")
    a2.set_ylabel("end of 2016-01 = 1 (log)")
    a2.set_xlabel("month")
    a2.legend(fontsize=9, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "ch13_3.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("ok")
