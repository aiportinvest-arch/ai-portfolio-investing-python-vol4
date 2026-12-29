"""Chapter 29 figures: the stored results (X_vj.json) and this book's
sensitivity run (_work/ch29/sens.json).

Use: environment variable DIGITAL_ROOT (book8_digital_asset folder).
The original folder is only read.
"""
import json
import os
import sys

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("Without the original engine, read the saved output"
          " (DIGITAL_ROOT is not set).")
    sys.exit(0)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "..", "figs")
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "figure.dpi": 200})
BLUE, GRAY, RED = "#1f4e9c", "#6b7280", "#c0392b"
GREEN, OCHRE = "#2e8b57", "#b8860b"

vj = json.load(open(os.path.join(
    ROOT_ENV, "results8", "main_x", "X_vj.json"), encoding="utf-8"))
sens = json.load(open(os.path.join(
    HERE, "..", "_work", "ch29", "sens.json"), encoding="utf-8"))

# Figure 29-2: stored results, E level, tax 0
rows = [("none", "btc", "No\nshock"),
        ("m300", "btc", "5 yrs\nbefore,\nbitcoin"),
        ("m300", "joint", "5 yrs\nbefore,\n+ stocks"),
        ("m366", "btc", "First\nyear,\nbitcoin"),
        ("m366", "joint", "First\nyear,\n+ stocks"),
        ("m480", "btc", "Year\nten,\nbitcoin"),
        ("m480", "joint", "Year\nten,\n+ stocks")]
v0 = [vj["shock"][a][b]["equal"]["w0"]["t0"]["p_short"] * 100
      for a, b, _ in rows]
v5 = [vj["shock"][a][b]["equal"]["w5"]["t0"]["p_short"] * 100
      for a, b, _ in rows]
fig, ax = plt.subplots(figsize=(6.4, 4.2))
x = range(len(rows))
ax.bar([i - 0.2 for i in x], v0, 0.4, color=GRAY, label="Bitcoin 0%")
ax.bar([i + 0.2 for i in x], v5, 0.4, color=BLUE, label="Bitcoin 5%")
for i, (a, b) in enumerate(zip(v0, v5)):
    ax.text(i - 0.2, a + 0.3, f"{a:.1f}", ha="center", fontsize=7.5,
            color=GRAY)
    ax.text(i + 0.2, b + 0.3, f"{b:.1f}", ha="center", fontsize=7.5,
            color=BLUE)
ax.set_xticks(list(x))
ax.set_xticklabels([r[2] for r in rows], fontsize=8)
ax.set_ylabel("Share of lives with a shortfall (%)")
ax.set_xlabel("Shock timing and kind")
ax.set_title("A loss at a set time: bitcoin earns what stocks earn",
             fontsize=12.5)
ax.legend(frameon=False, fontsize=9)
ax.set_ylim(0, 25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch29_1.png"))
plt.close(fig)

# Figure 29-4: moving the shock month
m = sens["months"]
yrs = [(k - 360) / 12 for k in m]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.plot(yrs, [v * 100 for v in sens["B"]["joint_w5"]], "o-", color=RED,
        label="With stocks, bitcoin 5%")
ax.plot(yrs, [v * 100 for v in sens["B"]["joint_w0"]], "s-",
        color=OCHRE, label="With stocks, bitcoin 0%")
ax.plot(yrs, [v * 100 for v in sens["B"]["btc_w5"]], "^-", color=BLUE,
        label="Bitcoin only, bitcoin 5%")
ax.axhline(13.13, color=BLUE, lw=0.8, ls=":")
ax.axhline(9.51, color=GRAY, lw=0.8, ls=":")
ax.text(20.5, 12.65, "no shock, 5%", fontsize=8, color=BLUE,
        ha="center")
ax.text(20.5, 9.65, "no shock, 0%", fontsize=8, color=GRAY,
        ha="center")
ax.set_ylim(9, 22.5)
ax.axvline(0, color=GRAY, lw=0.8)
ax.set_xlabel("Shock time (years from retirement; negative = before)")
ax.set_ylabel("Share with a shortfall (%)")
ax.set_title("When the shock comes: it hurts most near retirement",
             fontsize=12.5)
ax.legend(frameon=False, fontsize=8.5, loc="upper right",
          bbox_to_anchor=(1.0, 0.93))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch29_2.png"))
plt.close(fig)

# Figure 29-3: size, length and weight
ws = [w * 100 for w in sens["weights"]]
A = sens["A"]
base = A["No shock"]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
sty = [("BTC -50%", GREEN, "o"), ("BTC -70%", BLUE, "s"),
       ("BTC -90%", OCHRE, "^"), ("BTC -70% 3 months", "#5b3f8c", "D"),
       ("BTC -70%+stocks -20%", RED, "v")]
for nm, c, mk in sty:
    ax.plot(ws, [(a - b) * 100 for a, b in zip(A[nm], base)],
            marker=mk, color=c, label=nm)
ax.set_xlabel("Bitcoin weight (%)")
ax.set_ylabel("Increase over no shock (points)")
ax.set_title("First-year shock: size, length and weight")
ax.legend(frameon=False, fontsize=8.5)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch29_3.png"))
plt.close(fig)
print("Saved 3 figures: ch29_1.png ch29_2.png ch29_3.png")
