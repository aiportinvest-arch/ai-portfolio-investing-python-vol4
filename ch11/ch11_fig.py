"""11장 그림: (1) 여덟 칸의 '스테이블코인이 예금을 이긴 창' 비율(저장 결과),
(2) 시작 월별 1년 실질 수익(예금 대 달러 현금, 실제 자료)."""

import json
import os
import sys

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "원본 엔진이 없으면 out/ 의 출력을 읽으세요. (DIGITAL_ROOT ="
        " book8_digital_asset 폴더)"
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
import latam8 as LA  # noqa: E402
from ch11_real import windows  # noqa: E402

# 한글 글꼴 폴더(NotoSansKR-400.ttf·-700.ttf)는 환경 변수 KR_FONT_DIR 로 받는다
FONT_DIR = os.environ.get("KR_FONT_DIR", "")
for w in ("400", "700"):
    f = os.path.join(FONT_DIR, "NotoSansKR-" + w + ".ttf")
    if os.path.isfile(f):
        fm.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": "Noto Sans KR",
    "font.size": 11,
    "axes.titlesize": 13.5,
    "axes.titleweight": "bold",
    "axes.unicode_minus": False,
    "figure.dpi": 200,
})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(HERE), "figs")

base = os.path.join(ROOT_ENV, "results8", "main", "Q11", "none")
labs, stb, cash = [], [], []
for h in LA.Q11_H:
    for L in LA.Q11_LOSS:
        for c in LA.Q11_COST:
            name = "h%d_loss%d_cost%g" % (h, int(L * 100), c * 100)
            j = json.load(open(os.path.join(base, name + ".json"), encoding="utf-8"))
            labs.append("%d개월\n손실%d%%\n비용%g%%" % (h, L * 100, c * 100))
            stb.append(j["share_stable_beats_deposit"] * 100)
            cash.append(j["share_cash_beats_deposit"] * 100)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
x = np.arange(len(labs))
ax.bar(x, stb, 0.6, color=[BLUE] * 4 + [GREEN] * 4)
ax.plot(x, cash, "_", color=RED, ms=22, mew=2.2, label="달러 현금이 예금을 이긴 비율")
for xi, v in zip(x, stb):
    ax.text(xi, v + 1.5, "%.0f" % v, ha="center", fontsize=9)
ax.axhline(50, color=GRAY, lw=0.8, ls=":")
ax.set_xticks(x)
ax.set_xticklabels(labs, fontsize=7.8)
ax.set_ylim(0, 80)
ax.set_ylabel("이긴 창의 비율(%)")
ax.set_title("스테이블코인이 페소 예금을 이긴 시작 월의 비율")
ax.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch11_1.png"))
plt.close(fig)

df = LA.panel11()
w = windows(df, 12, 0.0, 0.005)
t = [p.to_timestamp() for p, _, _, _ in w]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(t, [x[1] * 100 for x in w], color=OCHRE, label="페소 예금(BADLAR)")
ax.plot(t, [x[3] * 100 for x in w], color=BLUE, label="달러 현금(공식 환율)")
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_title("시작 월별 1년 실질 수익(아르헨티나)")
ax.set_xlabel("보유 시작 월(월말)")
ax.set_ylabel("실질 수익(%)")
ax.legend(frameon=False, fontsize=9.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch11_2.png"))
plt.close(fig)
print("ok")
