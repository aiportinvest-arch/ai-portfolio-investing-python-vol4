"""25장 그림: 25-4 다섯 비중 경로(vh8.PATHS),
25-5 경로별 은퇴 자산과 은퇴 전 낙폭(저장된 X_vh.json).

사용: DIGITAL_ROOT=<book8_digital_asset 폴더> FONT_DIR=<NotoSansKR 글꼴 폴더>
      python ch25_fig.py
결과: figs/ch25_1.png, figs/ch25_2.png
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
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
import vh8 as H  # noqa: E402

FONTS = os.environ.get("FONT_DIR", "fonts")        # NotoSansKR-400/700.ttf 가 든 폴더
for f in ("NotoSansKR-400.ttf", "NotoSansKR-700.ttf"):
    if os.path.isfile(os.path.join(FONTS, f)):
        fm.fontManager.addfont(os.path.join(FONTS, f))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5,
                     "axes.titleweight": "bold", "axes.unicode_minus": False})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")

t = np.arange(720)
fig, ax = plt.subplots(figsize=(6.4, 4.4))
sty = {"fixed0": (GRAY, "-", "비트코인 없음"), "fixed5": (GREEN, "-", "5% 고정"),
       "fixed10": (BLUE, "-", "10% 고정"), "glide5": (OCHRE, "--", "5%→0 (은퇴 10년 전부터)"),
       "glide10": (RED, "--", "10%→0 (은퇴 10년 전부터)")}
for pn, (c, ls, lab) in sty.items():
    ax.plot(t / 12.0, 100 * np.asarray(H.PATHS[pn](t), float), color=c, ls=ls, lw=2, label=lab)
ax.axvline(30, color="#999", lw=1)
ax.text(30.4, 10.6, "은퇴", color="#555", fontsize=10)
ax.set_title("60년 동안의 비트코인 목표 비중")
ax.set_xlabel("저축 시작 뒤 햇수")
ax.set_ylabel("비트코인 비중(%)")
ax.set_ylim(-0.5, 12)
ax.legend(fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch25_1.png"), dpi=200)
plt.close(fig)

with open(os.path.join(ROOT_ENV, "results8", "main_x", "X_vh.json"), encoding="utf-8") as f:
    P = json.load(f)["paths"]
order = ["fixed0", "glide5", "fixed5", "glide10", "fixed10"]
labs = ["없음", "5%→0", "5% 고정", "10%→0", "10% 고정"]
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.6))
x = np.arange(len(order))
wd = 0.38
beliefs = (("history", BLUE, "과거만큼 더 번다"), ("equal_mean", OCHRE, "주식만큼만 번다"))
for i, (sn, c, nm) in enumerate(beliefs):
    med = [P[sn][p]["w360_med"] for p in order]
    axs[0].bar(x + (i - 0.5) * wd, med, wd, color=c, label=nm)
    axs[1].bar(x + (i - 0.5) * wd, [100 * P[sn][p]["dd_gt30"] for p in order], wd, color=c)
axs[0].set_title("은퇴 시점 자산 중앙값", fontsize=12)
axs[0].set_ylabel("납입액 몇 년치")
axs[1].set_title("은퇴 전 5년 낙폭 30% 초과", fontsize=12)
axs[1].set_ylabel("삶의 비중(%)")
for a in axs:
    a.set_xticks(x)
    a.set_xticklabels(labs, rotation=35, fontsize=9)
    a.set_xlabel("비중 경로")
axs[0].legend(fontsize=8.5, frameon=False)
fig.suptitle("경로별 은퇴 자산과 은퇴 직전 낙폭(2만 명)", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch25_2.png"), dpi=200)
plt.close(fig)
print("ch25_1.png, ch25_2.png 저장")
