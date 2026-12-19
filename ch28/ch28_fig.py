"""28장 그림: 28-4 생성기 여섯의 부족 있는 삶(세금 0),
28-5 생성기별 비트코인 없는 은퇴 자산 중앙값.
저장된 X_vj.json(gen) 값을 그린다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> FONT_DIR=<NotoSansKR 글꼴 폴더>
      python ch28_fig.py
"""
import json
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)가 없습니다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402

FONTS = os.environ.get("FONT_DIR", "fonts")
for f in ("NotoSansKR-400.ttf", "NotoSansKR-700.ttf"):
    if os.path.isfile(os.path.join(FONTS, f)):
        fm.fontManager.addfont(os.path.join(FONTS, f))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5,
                     "axes.titleweight": "bold", "axes.unicode_minus": False})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")
with open(os.path.join(ROOT_ENV, "results8", "main_x", "X_vj.json"), encoding="utf-8") as f:
    G = json.load(f)["gen"]

GENS = [("block1", "블록 1"), ("block3", "블록 3"), ("block6", "블록 6"),
        ("block12", "블록 12"),
        ("first_half", "앞 절반"), ("second_half", "뒤 절반")]
CASES = [("equal", "w0", "비트코인 없음", GRAY), ("equal", "w5", "5%, 주식만큼", OCHRE),
         ("history", "w5", "5%, 과거만큼", BLUE)]
fig, ax = plt.subplots(figsize=(6.4, 4.0))
x = np.arange(len(GENS))
for j, (lv, wt, nm, c) in enumerate(CASES):
    v = [100 * G[g][lv][wt]["t0"]["p_short"] for g, _ in GENS]
    ax.bar(x + (j - 1) * 0.27, v, 0.27, color=c, label=nm)
    for xi, vi in zip(x, v):
        ax.text(xi + (j - 1) * 0.27, vi + 0.8, f"{vi:.1f}", ha="center",
                fontsize=7.5, color=c)
ax.axvline(3.5, color="black", lw=0.8, ls=":")
ax.set_xticks(x)
ax.set_xticklabels([n for _, n in GENS], fontsize=9.5)
ax.set_xlabel("생성기(평균 블록 개월 / 쓰는 달)")
ax.set_ylabel("부족이 있는 삶(%)")
ax.set_title("생성기를 바꿀 때 부족이 있는 삶의 비중")
ax.legend(fontsize=9, frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch28_1.png"), dpi=200)
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 3.3))
v = [G[g]["equal"]["w0"]["t0"]["w360_med"] for g, _ in GENS]
p = [G[g]["equal"]["w0"]["t0"]["w360_p10"] for g, _ in GENS]
ax.bar(x - 0.2, v, 0.4, color=GRAY, label="중앙값")
ax.bar(x + 0.2, p, 0.4, color=RED, label="하위 10%")
for xi, a, b in zip(x, v, p):
    ax.text(xi - 0.2, a + 1.5, f"{a:.1f}", ha="center", fontsize=8, color=GRAY)
    ax.text(xi + 0.2, b + 1.5, f"{b:.1f}", ha="center", fontsize=8, color=RED)
ax.axvline(3.5, color="black", lw=0.8, ls=":")
ax.set_xticks(x)
ax.set_xticklabels([n for _, n in GENS], fontsize=9.5)
ax.set_ylabel("납입액 몇 년치")
ax.set_title("비트코인 없는 은퇴 자산(30년 적립 뒤)")
ax.set_ylim(0, 125)
ax.legend(fontsize=9, frameon=False, loc="upper left", ncol=2)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch28_2.png"), dpi=200)
plt.close(fig)
print("ch28_1.png, ch28_2.png 저장")
