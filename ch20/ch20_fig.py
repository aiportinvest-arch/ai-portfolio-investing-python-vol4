"""20장 그림: 저장된 결과(X_coins.json)를 읽어 그린다. 새 계산 없음.

  환경 변수 DIGITAL_ROOT = book8_digital_asset 폴더
  환경 변수 KR_FONT_DIR  = NotoSansKR-400.ttf, -700.ttf 가 있는 폴더(없으면 기본 글꼴)
그림은 이 파일 기준 ../figs/ 에 저장한다.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402

ROOT = os.environ.get("DIGITAL_ROOT", "")
RES = os.path.join(ROOT, "results8")
if not ROOT or not os.path.isdir(RES):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)를 찾지 못했다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
FONT = os.environ.get("KR_FONT_DIR", "")
for wt in ("400", "700"):
    p = os.path.join(FONT, f"NotoSansKR-{wt}.ttf")
    if os.path.isfile(p):
        fm.fontManager.addfont(p)
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11,
                     "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")


def J(*p):
    with open(os.path.join(RES, *p), encoding="utf-8") as f:
        return json.load(f)


X = J("main_x", "X_coins.json")
R = X["rows"]
coins = X["included"]

# 그림 1: 5% 조각의 분산 몫, 코인(점·범위)과 같은 달 비트코인(막대)
names = ["BTC", "ETH"] + coins + ["바구니"]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
for i, k in enumerate(names):
    o = X["basket"]["own"] if k == "바구니" else R[k]["own"]
    b = X["basket"]["btc_same_months"] if k == "바구니" else R[k].get("btc_same_months")
    if b:
        ax.bar(i, b["share5"]["est"] * 100, width=0.6, color=BLUE, alpha=0.30, lw=0)
    s = o["share5"]
    ax.plot([i, i], [s["lo"] * 100, s["hi"] * 100], color=GRAY, lw=2)
    ax.plot(i, s["est"] * 100, "o", color=RED if k not in ("BTC", "ETH") else BLUE, ms=6)
ax.axhline(5, color=GRAY, ls=":", lw=1)
ax.text(len(names) - 0.6, 6, "돈의 비중 5%", ha="right", va="bottom", fontsize=9, color=GRAY)
ax.set_xticks(range(len(names)))
ax.set_xticklabels(names, fontsize=9.5)
ax.set_ylabel("60/40 분산에서 차지하는 몫(%)")
ax.set_ylim(0, 100)
ax.set_title("5% 조각의 분산 몫: 코인(점)과 같은 달 비트코인(막대)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch20_1.png"), dpi=200)
plt.close(fig)

# 그림 2: 변동성 대 60/40 상관, 점 크기 = 분산 몫
fig, ax = plt.subplots(figsize=(6.4, 3.9))
for k in ["BTC", "ETH"] + coins:
    o = R[k]["own"]
    x, y = o["corr_6040"]["est"], o["vol"]["est"] * 100
    ax.scatter(x, y, s=o["share5"]["est"] * 600, color=BLUE if k in ("BTC", "ETH") else RED,
               alpha=0.55, lw=0)
    ax.annotate(k, (x, y), textcoords="offset points", xytext=(7, 4), fontsize=9)
for k in coins:
    b = R[k]["btc_same_months"]
    ax.scatter(b["corr_6040"]["est"], b["vol"]["est"] * 100, s=b["share5"]["est"] * 600,
               facecolors="none", edgecolors=GRAY, lw=0.8)
ax.set_xlabel("60/40 과의 월 상관")
ax.set_ylabel("연 변동성(%)")
ax.set_xlim(0.0, 0.55)
ax.set_ylim(0, 400)
ax.text(0.53, 380, "빈 원: 각 코인 달의 비트코인\n원 크기: 5% 조각의 분산 몫",
        ha="right", va="top", fontsize=9, color=GRAY)
ax.set_title("상관은 낮아도 변동이 큰 코인이 더 많은 몫")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch20_2.png"), dpi=200)
plt.close(fig)
print("ok")
