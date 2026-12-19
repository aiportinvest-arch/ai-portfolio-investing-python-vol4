"""18장 그림: 저장된 결과(V8_retire.json, X_accounts.json)를 읽어 그린다. 새 계산 없음.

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


V8 = J("main_c", "V8_retire.json")
XA = J("main_x", "X_accounts.json")
WK = ["w0", "w1", "w2", "w3", "w5", "w7p5", "w10", "w15"]
WX = [0, 1, 2, 3, 5, 7.5, 10, 15]
BEL = {"history": "과거만큼 계속 더 번다", "equal_mean": "주식만큼만 번다"}

# 그림 1: 믿음 두 가지 x 인출 세율 네 가지, 비중별 바닥날 확률
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.6), sharey=True)
TAX = (("t0", "세율 없음", BLUE), ("t10", "10%", GREEN),
       ("t22", "22%", OCHRE), ("t32", "32%", RED))
for ax, s in zip(axs, BEL):
    for t, lab, col in TAX:
        ax.plot(WX, [XA[s][k]["ruin_" + t] * 100 for k in WK], "o-", ms=3.5,
                color=col, lw=1.4, label=lab)
    ax.set_title(BEL[s], fontsize=11)
    ax.set_xlabel("비트코인 비중(%)")
    ax.grid(alpha=0.3)
axs[0].set_ylabel("60년 동안 바닥날 확률(%)")
axs[0].legend(fontsize=8.5, loc="upper right", title="인출 세율", title_fontsize=8.5)
fig.suptitle("비중, 믿음, 인출 세율별 바닥날 확률", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch18_1.png"), dpi=200)
plt.close(fig)

# 그림 2: 은퇴 시점 자산(중앙값, 하위 10%)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for s, col in (("history", BLUE), ("equal_mean", OCHRE)):
    ax.plot(WX, [V8[s][k]["w360_med"] for k in WK], "o-", color=col, ms=4,
            label=BEL[s] + ": 중앙값")
    ax.plot(WX, [V8[s][k]["w360_p10"] for k in WK], "s--", color=col, ms=3.5,
            label=BEL[s] + ": 하위 10%")
ax.axhline(30, color=GRAY, lw=0.9, ls=":")
ax.text(0.3, 31.5, "넣은 돈 합계 30", ha="left", fontsize=9, color=GRAY)
ax.set_yscale("log")
ax.set_yticks([30, 50, 100, 200, 400])
ax.set_yticklabels(["30", "50", "100", "200", "400"])
ax.set_xlabel("비트코인 비중(%)")
ax.set_ylabel("은퇴 시점 자산(연 적립액 = 1)")
ax.set_title("30년 적립 뒤 은퇴 시점 자산")
ax.legend(fontsize=8.5, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch18_2.png"), dpi=200)
plt.close(fig)

# 그림 3: 은퇴 직전 5년 최대 낙폭이 30%를 넘을 확률
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for s, col in (("history", BLUE), ("equal_mean", OCHRE)):
    ax.plot(WX, [V8[s][k]["dd_gt30"] * 100 for k in WK], "o-", color=col,
            label=BEL[s])
ax.set_xlabel("비트코인 비중(%)")
ax.set_ylabel("확률(%)")
ax.set_title("은퇴 직전 60개월 낙폭이 30%를 넘을 확률")
ax.legend(fontsize=9, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch18_3.png"), dpi=200)
plt.close(fig)
print("그림 3개 저장: ch18_1.png, ch18_2.png, ch18_3.png")
