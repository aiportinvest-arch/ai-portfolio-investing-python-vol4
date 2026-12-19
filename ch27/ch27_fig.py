"""27장 그림: 27-4 인출 규칙별 평균 누적 부족액,
27-5 예시 경로(10번째 백분위 삶, 주식만큼 번다, 5%).
저장된 X_vi·X_vj·X_vk·X_vl.json 값을 그린다.
사용: DIGITAL_ROOT=<book8_digital_asset 폴더> FONT_DIR=<NotoSansKR 글꼴 폴더>
      python ch27_fig.py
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


def load(name):
    with open(os.path.join(ROOT_ENV, "results8", "main_x", name), encoding="utf-8") as f:
        return json.load(f)


VI, VJ, VK, VL = load("X_vi.json"), load("X_vj.json"), load("X_vk.json"), load("X_vl.json")
S = VI["S"]


def cum(lv, wt, rule):
    if rule in ("fixed", "rate", "finite"):
        return VI["B"][lv][wt][f"{rule}_i0_t0"]["cum_short"]
    if rule == "gr":
        return VJ["gr"][lv][wt]["i0_t0"]["cum_short"]
    return VK["gk"][lv][wt][f"{rule}_i0_t0"]["cum_short"]


RULES = [("fixed", "고정"), ("rate", "정률 4%"), ("finite", "남은 연수"),
         ("gr", "단순 가드레일"), ("gk", "GK 변형"), ("gk_floor", "GK+75% 하한")]
CASES = [("equal", "w0", "비트코인 없음", GRAY), ("equal", "w5", "5%, 주식만큼", OCHRE),
         ("history", "w5", "5%, 과거만큼", BLUE)]
fig, ax = plt.subplots(figsize=(6.4, 4.0))
x = np.arange(len(RULES))
for j, (lv, wt, nm, c) in enumerate(CASES):
    v = [cum(lv, wt, r) for r, _ in RULES]
    ax.bar(x + (j - 1) * 0.27, v, 0.27, color=c, label=nm)
    for xi, vi in zip(x, v):
        ax.text(xi + (j - 1) * 0.27, vi + 0.08, f"{vi:.1f}", ha="center",
                fontsize=7.5, color=c)
ax.set_xticks(x)
ax.set_xticklabels([n for _, n in RULES], fontsize=9)
ax.set_ylabel("누적 부족액(납입액 몇 년치)")
ax.set_xlabel("인출 규칙(출발 자산 80, 세금·안정 소득 없음)")
ax.set_title("인출 규칙별 평균 누적 부족액")
ax.legend(fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch27_1.png"), dpi=200)
plt.close(fig)

P = VL["paths"]["p10"]["equal_w5"]
STY = [("fixed", "고정", GRAY, "-"), ("rate", "정률 4%", GREEN, "-"),
       ("finite", "남은 연수", RED, "--"), ("gk", "GK 변형", BLUE, "-")]
fig, axs = plt.subplots(2, 1, figsize=(6.4, 5.6), sharex=True)
yrs = np.arange(1, 361) / 12
for rule, nm, c, ls in STY:
    axs[0].plot(yrs, P[rule]["balance"], color=c, ls=ls, lw=1.6, label=nm)
    axs[1].plot(yrs, np.array(P[rule]["spend_annual"]) / S, color=c, ls=ls, lw=1.6, label=nm)
axs[0].set_ylabel("계좌 잔액")
axs[0].set_title("한 삶의 예시: 잔액과 실질 지출")
axs[1].axhline(1.0, color="black", lw=0.8)
axs[1].set_ylabel("지출 ÷ 생활비 S")
axs[1].set_xlabel("은퇴 뒤 햇수")
axs[0].legend(fontsize=8.5, frameon=False, ncol=4, loc="lower left")
axs[0].set_ylim(-5, 160)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch27_2.png"), dpi=200)
plt.close(fig)
print("ch27_1.png, ch27_2.png 저장")
