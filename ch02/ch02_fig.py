"""2장 그림: (1) 18칸의 샤프 차이와 동시 구간(두 표본), (2) 바꿔 돌리기(비용·블록·중심화)에서 분기 칸의 구간.

(1) 은 results_values_plus.json(DIGITAL_ROOT), (2) 는 ch02_sens.py 가 남긴 _work/ch02/sens.json 을 읽는다.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = os.environ.get("FONT_DIR", "")          # NotoSansKR-400/700.ttf 가 있는 폴더
for w in ("400", "700"):
    f = os.path.join(FONT, f"NotoSansKR-{w}.ttf")
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figs")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("DIGITAL_ROOT 가 필요합니다."); sys.exit(0)
V = json.load(open(os.path.join(ROOT_ENV, "writing", "values", "results_values_plus.json"), encoding="utf-8"))
r = V["r"]["Q2a"]
W = ["w1", "w2", "w3", "w5", "w7p5", "w10"]
WL = ["1%", "2%", "3%", "5%", "7.5%", "10%"]

fig, ax = plt.subplots(figsize=(6.4, 4.0))
cols = {"M": GREEN, "Q": BLUE, "A": OCHRE}
off = {"M": -0.22, "Q": 0.0, "A": 0.22}
ax.axhspan(-0.10, 0.10, color="#e5e7eb", zorder=0)
ax.axhline(0, color=GRAY, lw=0.8)
for rb in ("M", "Q", "A"):
    for i, w in enumerate(W):
        z = r["S1_BTC"][f"{w}_{rb}"]
        ax.plot([i + off[rb]] * 2, [z["lo"], z["hi"]], color=cols[rb], lw=2.2)
        ax.plot(i + off[rb], z["d"], "o", color=cols[rb], ms=4.5)
        z2 = r["S2"][f"{w}_{rb}"]
        ax.plot(i + off[rb] + 0.07, z2["d"], "x", color=cols[rb], ms=4, alpha=0.7)
for rb, nm in (("M", "매월"), ("Q", "분기"), ("A", "연 1회")):
    ax.plot([], [], color=cols[rb], lw=2.2, marker="o", label=nm)
ax.plot([], [], "x", color=GRAY, label="2018년부터(점추정)")
ax.set_xticks(range(6)); ax.set_xticklabels(WL)
ax.set_xlabel("비트코인 비중"); ax.set_ylabel("연 샤프 비율 차이(60/40 대비)")
ax.text(-0.45, -0.092, "잣대 ±0.10", ha="left", fontsize=9, color=GRAY)
ax.legend(fontsize=8.5, loc="upper left", ncol=2, frameon=False)
ax.set_title("비트코인 18칸: 점추정과 명목 95% 동시 구간")
fig.savefig(os.path.join(OUT, "ch02_1.png"), bbox_inches="tight"); plt.close(fig)

sp = os.path.join(HERE, "..", "_work", "ch02", "sens.json")
if os.path.exists(sp):
    S = json.load(open(sp, encoding="utf-8"))
    tags = list(S)
    short = ["본 계산", "비용 0.10%", "비용 0.50%", "블록 12개월", "평균 중심화"]
    cl = [BLUE, GREEN, RED, OCHRE, GRAY]
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.axhspan(-0.10, 0.10, color="#e5e7eb", zorder=0); ax.axhline(0, color=GRAY, lw=0.8)
    names = S[tags[0]]["names"]
    qi = [names.index(f"{w.replace('p', '.')}_Q") for w in W]
    for k, t in enumerate(tags):
        for i, j in enumerate(qi):
            x = i + (k - 2) * 0.13
            ax.plot([x, x], [S[t]["lo"][j], S[t]["hi"][j]], color=cl[k], lw=1.8)
            ax.plot(x, S[t]["d"][j], "o", color=cl[k], ms=3.5)
        ax.plot([], [], color=cl[k], lw=1.8, marker="o", ms=3.5, label=short[k])
    ax.set_xticks(range(6)); ax.set_xticklabels(WL)
    ax.set_xlabel("비트코인 비중(분기 리밸런싱)"); ax.set_ylabel("연 샤프 비율 차이")
    ax.legend(fontsize=8, ncol=3, loc="upper left", frameon=False)
    ax.set_title("바꿔 돌려도 구간은 거의 그대로다")
    fig.savefig(os.path.join(OUT, "ch02_2.png"), bbox_inches="tight"); plt.close(fig)
print("그림 저장: ch02_1.png, ch02_2.png")
