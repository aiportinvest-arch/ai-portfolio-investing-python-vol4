"""1장 그림: (1) 질문 하나가 거치는 단계와 각 단계의 코드, (2) 귀무 수락 시험의 최대 거짓 판정률.

그림 2는 저장된 결과(results_values_plus.json 의 null)를 읽는다. 원본 경로는 DIGITAL_ROOT.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

FONT = os.environ.get("FONT_DIR", "")          # NotoSansKR-400/700.ttf 가 있는 폴더
for w in ("400", "700"):
    f = os.path.join(FONT, f"NotoSansKR-{w}.ttf")
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")

# ---------------------------------------------------------------- 그림 1-1
steps = [("등록", "질문·잣대·표본을\n문서로 적는다", "prereg/*.json"),
         ("봉인", "키 정렬 JSON의\nSHA-256 앞 16자리", "a7792827d4924c9b"),
         ("귀무 시험", "효과 없는 세계에서\n거짓 판정률", "run8.py null"),
         ("본 계산", "부트스트랩 1999회\n칸마다 JSON", "run8.py main"),
         ("판정·대조", "|d| − c·s ≥ 잣대\n기대 칸 223개", "core8.judge\nrun8.aggregate")]
fig, ax = plt.subplots(figsize=(6.4, 3.0))
ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")
for i, (h, d, c) in enumerate(steps):
    x = 0.1 + i * 2.0
    ax.add_patch(FancyBboxPatch((x, 1.25), 1.7, 2.1, boxstyle="round,pad=0.03,rounding_size=0.12",
                                fc="#eef2fa", ec=BLUE, lw=1.2))
    ax.text(x + 0.85, 3.0, h, ha="center", va="center", fontsize=10.5, weight="bold", color=BLUE)
    ax.text(x + 0.85, 2.15, d, ha="center", va="center", fontsize=7.6)
    ax.text(x + 0.85, 0.85, c, ha="center", va="center", fontsize=6.8, color=GRAY, family="monospace")
    if i < 4:
        ax.annotate("", xy=(x + 2.0, 2.3), xytext=(x + 1.72, 2.3), arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.2))
ax.text(5, 0.25, "가격 파일은 '봉인' 뒤에 내려받았다. 정정 A0 도 가격을 받기 전이다.",
        ha="center", fontsize=8, color=GRAY)
ax.set_title("질문 하나가 거치는 다섯 단계와 그 코드")
fig.savefig(os.path.join(OUT, "ch01_1.png"), bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- 그림 1-2
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("DIGITAL_ROOT 가 없어 그림 1-2 는 건너뜀"); sys.exit(0)
V = json.load(open(os.path.join(ROOT_ENV, "writing", "values", "results_values_plus.json"), encoding="utf-8"))
order = ["Q2a", "Q2b", "Q3", "Q4", "Q5a", "Q6a", "Q6b", "Q10", "Q13"]
rates = [V["null"][q]["max_rate"] for q in order]
lo = [V["null"][q]["max_lo"] for q in order]
hi = [V["null"][q]["max_hi"] for q in order]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
x = range(len(order))
ax.bar(x, [r * 100 for r in rates], color=BLUE, width=0.6, label="최대 거짓 판정률(점)")
ax.errorbar(x, [r * 100 for r in rates], yerr=[[max(0.0, 100 * (r - l)) for r, l in zip(rates, lo)], [max(0.0, 100 * (h - r)) for r, h in zip(rates, hi)]],
            fmt="none", ecolor=GRAY, capsize=3, lw=1)
ax.axhline(5, color=RED, ls="--", lw=1.2)
ax.text(len(order) - 0.6, 5.2, "목표 5%", color=RED, fontsize=9, ha="right")
ax.axhline(33 / 500 * 100, color=OCHRE, ls=":", lw=1.2)
ax.text(len(order) - 0.6, 33 / 500 * 100 + 0.2, "통과 한도 33/500 = 6.6%", color=OCHRE, fontsize=9, ha="right")
for i, r in enumerate(rates):
    ax.text(i + 0.36, r * 100 + 0.08, f"{r * 100:.1f}", ha="center", fontsize=8.5)
ax.set_xticks(list(x)); ax.set_xticklabels(order)
ax.set_ylabel("합성 역사 중 거짓 판정 비율(%)"); ax.set_xlabel("질문 묶음")
ax.set_ylim(0, 8)
ax.set_title("귀무 수락 시험: 효과가 없는 세계에서의 거짓 판정")
fig.savefig(os.path.join(OUT, "ch01_2.png"), bbox_inches="tight")
plt.close(fig)
print("그림 저장: ch01_1.png, ch01_2.png")
