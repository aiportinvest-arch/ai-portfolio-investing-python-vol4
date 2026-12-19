"""26장 그림: 26-4 수준×비중별 부족 비중 세 판(안정 소득·세금 조건),
26-5 은퇴 기간별 부족 비중.
저장된 X_vi.json 값을 그린다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> FONT_DIR=<NotoSansKR 글꼴 폴더>
      python ch26_fig.py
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

FONTS = os.environ.get("FONT_DIR", "fonts")        # NotoSansKR-400/700.ttf 가 든 폴더
for f in ("NotoSansKR-400.ttf", "NotoSansKR-700.ttf"):
    if os.path.isfile(os.path.join(FONTS, f)):
        fm.fontManager.addfont(os.path.join(FONTS, f))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5,
                     "axes.titleweight": "bold", "axes.unicode_minus": False})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")
with open(os.path.join(ROOT_ENV, "results8", "main_x", "X_vi.json"), encoding="utf-8") as f:
    D = json.load(f)

LVS = ["below", "equal", "half", "history"]
LVN = ["낮음", "같음", "절반", "역사"]
WS = ["w0", "w2", "w5", "w10", "w15"]
WN = ["0%", "2%", "5%", "10%", "15%"]
PANELS = [("i0_t0", "소득 없음·세금 없음"), ("i0_t22", "소득 없음·세금 22%"),
          ("i50_t22", "소득 50%·세금 22%")]
fig, axs = plt.subplots(1, 3, figsize=(6.4, 3.4), sharey=True)
for ax, (key, title) in zip(axs, PANELS):
    M = np.array([[100 * D["A"][lv][w][key]["p_short"] for lv in LVS] for w in WS])
    ax.imshow(M, cmap="Blues", vmin=0, vmax=90, aspect="auto")
    for i in range(len(WS)):
        for j in range(len(LVS)):
            ax.text(j, i, f"{M[i, j]:.1f}", ha="center", va="center", fontsize=7.5,
                    color="white" if M[i, j] > 50 else "black")
    ax.set_xticks(range(4))
    ax.set_xticklabels(LVN, fontsize=8.5)
    ax.set_title(title, fontsize=9.5)
    ax.set_xlabel("기대수익 수준", fontsize=9)
axs[0].set_yticks(range(5))
axs[0].set_yticklabels(WN, fontsize=9)
axs[0].set_ylabel("비트코인 비중")
fig.suptitle("부족이 한 달이라도 있는 삶의 비중(%)", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch26_1.png"), dpi=200)
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 3.6))
yrs = [30, 35, 40]
for lv, w, c, ls, nm in (("equal", "w0", GRAY, "-", "비트코인 없음"),
                         ("equal", "w5", OCHRE, "-", "5%, 주식만큼 번다"),
                         ("history", "w5", BLUE, "--", "5%, 과거만큼 더 번다")):
    v = [100 * D["len"][lv][w]["y%d" % y]["p_short"] for y in yrs]
    ax.plot(yrs, v, color=c, ls=ls, marker="o", lw=2, label=nm)
    for x, y in zip(yrs, v):
        ax.text(x, y + 0.6, f"{y:.1f}", ha="center", fontsize=9, color=c)
ax.set_xticks(yrs)
ax.set_xlabel("은퇴 기간(년)")
ax.set_ylabel("부족이 있는 삶(%)")
ax.set_title("은퇴가 길어질 때 부족이 있는 삶의 비중")
ax.set_ylim(-1, 21)
ax.legend(fontsize=9, frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch26_2.png"), dpi=200)
plt.close(fig)
print("ch26_1.png, ch26_2.png 저장")
