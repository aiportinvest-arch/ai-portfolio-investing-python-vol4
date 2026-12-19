"""3장 그림: (1) 비중별 위험 배수와 동시 구간(두 표본), (2) 돈의 비중 대 위험 몫.

저장된 결과 results_values_plus.json(DIGITAL_ROOT)만 읽는다. 글꼴 폴더는 FONT_DIR.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = os.environ.get("FONT_DIR", "")
for wt in ("400", "700"):
    f = os.path.join(FONT, f"NotoSansKR-{wt}.ttf")
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5,
                     "axes.titleweight": "bold", "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print("DIGITAL_ROOT 가 필요합니다.")
    sys.exit(0)
with open(os.path.join(ROOT_ENV, "writing", "values", "results_values_plus.json"),
          encoding="utf-8") as fh:
    r = json.load(fh)["r"]["Q3"]
K = ["w0p5", "w1", "w2", "w3", "w5", "w7p5", "w10", "w15"]
WV = [0.5, 1, 2, 3, 5, 7.5, 10, 15]
x = range(len(K))

fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.axhspan(1.5, 2.5, color="#e5e7eb", zorder=0)
ax.axhline(2, color=GRAY, lw=0.8)
for sn, off, col, nm in (("S1_BTC", -0.12, BLUE, "2014-09부터"), ("S2", 0.12, OCHRE, "2018-01부터")):
    for i, k in enumerate(K):
        z = r[sn][k]
        lab = z.get("label", 0)
        ax.plot([i + off] * 2, [z["lo"] + 2, z["hi"] + 2], color=col, lw=2.2,
                alpha=1 if lab else 0.45)
        ax.plot(i + off, z["d"] + 2, "o", color=col, ms=4.5)
    ax.plot([], [], color=col, lw=2.2, marker="o", label=nm)
ax.set_xticks(list(x)); ax.set_xticklabels([f"{v:g}%" for v in WV])
ax.set_xlabel("비트코인 비중"); ax.set_ylabel("위험 배수(위험 몫 ÷ 비중)")
ax.text(5.5, 1.6, "기준 2, 잣대 ±0.5", fontsize=9, color=GRAY)
ax.legend(fontsize=9, loc="upper left", frameon=False)
ax.set_title("위험 배수와 명목 95% 동시 구간(흐린 막대는 판정 없음)")
fig.savefig(os.path.join(OUT, "ch03_1.png"), bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 3.6))
share = [w * (r["S1_BTC"][k]["d"] + 2) for w, k in zip(WV, K)]
lo = [w * (r["S1_BTC"][k]["lo"] + 2) for w, k in zip(WV, K)]
hi = [w * (r["S1_BTC"][k]["hi"] + 2) for w, k in zip(WV, K)]
ax.fill_between(WV, lo, hi, color=BLUE, alpha=0.15, label="동시 구간에서 나온 범위")
ax.plot(WV, share, "o-", color=BLUE, label="위험 몫(분산 기준)")
ax.plot(WV, WV, "--", color=GRAY, label="돈의 비중")
ax.plot(WV, [2 * w for w in WV], ":", color=RED, label="돈의 비중 x 2")
for w, s in zip(WV, share):
    if w in (5, 10, 15):
        ax.annotate(f"{s:.0f}%", (w, s), textcoords="offset points", xytext=(-6, 7), fontsize=9)
ax.set_xlabel("비트코인 비중(%)"); ax.set_ylabel("포트폴리오 분산 중 몫(%)")
ax.legend(fontsize=8.5, loc="upper left", frameon=False)
ax.set_title("돈 5%가 분산의 약 20%를 진다(2014-09~2026-06)")
fig.savefig(os.path.join(OUT, "ch03_2.png"), bbox_inches="tight"); plt.close(fig)
print("그림 저장: ch03_1.png, ch03_2.png")
