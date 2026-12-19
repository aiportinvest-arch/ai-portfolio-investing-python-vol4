"""24장 그림: 인출 세율(0~40%)에 따른 바닥날 확률. ch24_real_out.txt·ch24_sens_out.txt 를 읽는다."""
import os
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402

FONT = Path(os.environ.get("FONT_DIR", "fonts_static"))   # NotoSansKR-400/700.ttf 폴더
for w in ("400", "700"):
    if (FONT / f"NotoSansKR-{w}.ttf").exists():
        fm.fontManager.addfont(str(FONT / f"NotoSansKR-{w}.ttf"))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 10,
                     "axes.titlesize": 11.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figs"

ruin = {}
for line in (HERE / "ch24_real_out.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\s+(history|equal_mean)\s+([\d.]+)%\s+([\d. ]+?)\s+은퇴", line)
    if m:
        v = [float(x) for x in m.group(3).split()]
        ruin[(m.group(1), float(m.group(2)))] = dict(zip((0, 10, 22, 32), v))
for line in (HERE / "ch24_sens_out.txt").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\s+([\d. ]+?)\s+(history|equal_mean) (\d+)%$", line)
    if m:
        v = [float(x) for x in m.group(1).split()]
        ruin[(m.group(2), float(m.group(3)))].update(zip((5, 15, 25, 30, 35, 40), v))

fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.2), sharey=True)
STY = {0.0: ("#6b7280", "-"), 5.0: ("#9db4d9", "-"), 10.0: ("#4f7cc0", "-"),
       15.0: ("#1f4e9c", "-")}
for ax, s, ttl in ((axes[0], "history", "과거만큼 계속 더 번다"),
                   (axes[1], "equal_mean", "주식만큼만 번다")):
    for w, (c, ls) in STY.items():
        d = ruin[(s, w)]
        xs = sorted(d)
        ax.plot(xs, [d[x] for x in xs], color=c, ls=ls, lw=2 if w else 1.6,
                marker="o", ms=2.5, label="비트코인 없음" if w == 0 else f"{w:g}%")
    ax.axvline(22, color="#c0392b", ls=":", lw=1)
    ax.set_title(ttl)
    ax.set_xlabel("인출 세율(%)")
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("60년 안에 바닥날 확률(%)")
axes[0].legend(fontsize=8, frameon=False, loc="upper left")
fig.suptitle("그림 24-11 인출 세율과 바닥날 확률(실제 자료, 2만 명)", fontsize=11.5,
             fontweight="bold")
fig.tight_layout()
fig.savefig(OUT / "ch24_1.png")
print("saved", len(ruin))
