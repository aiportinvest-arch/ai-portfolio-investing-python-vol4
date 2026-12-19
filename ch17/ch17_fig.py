"""17장 그림: 저장된 결과(results8/main_c)를 읽어 그린다. 새 계산 없음.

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
RES = os.path.join(ROOT, "results8", "main_c")
if not ROOT or not os.path.isdir(RES):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)를 찾지 못했다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
FONT = os.environ.get("KR_FONT_DIR", "")
for w in ("400", "700"):
    p = os.path.join(FONT, f"NotoSansKR-{w}.ttf")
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


def wt(w):
    return "w" + f"{w:g}".replace(".", "p")


W7 = [1, 2, 3, 5, 7.5, 10, 15]

# 그림 1: 위험회피 1, 2, 4, 6.5 의 비중별 CE 이득과 동시 구간
fig, ax = plt.subplots(figsize=(6.4, 4.2))
LINES = (("g1", BLUE, -0.3), ("g2", GREEN, -0.1), ("g4", OCHRE, 0.1),
         ("g6p5", RED, 0.3))
for g, col, off in LINES:
    rs = [J("V6", f"{g}_{wt(w)}.json") for w in W7]
    xs = [w + off for w in W7]
    ds = [r["d"] * 100 for r in rs]
    ax.vlines(xs, [r["lo"] * 100 for r in rs], [r["hi"] * 100 for r in rs],
              color=col, lw=1.4, alpha=0.75)
    ax.plot(xs, ds, "-", color=col, lw=1.2,
            label="위험회피 " + g[1:].replace("p", "."))
    for x, dv, r in zip(xs, ds, rs):
        face = col if r["label"] else "white"
        ax.scatter(x, dv, facecolor=face, edgecolor=col, s=32, zorder=3)
ax.axhspan(-0.25, 0.25, color=GRAY, alpha=0.25, lw=0)
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_xlabel("비트코인 비중(%)")
ax.set_ylabel("60/40 대비 확실성등가 이득(연 %p)")
ax.set_title("비중별 확실성등가 이득과 동시 95% 구간")
ax.legend(fontsize=9, loc="upper left")
ax.text(15.3, -0.25, "잣대 ±0.25", fontsize=8.5, color=GRAY, va="top", ha="right")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch17_1.png"), dpi=200)
plt.close(fig)

# 그림 2: 사후 최적 비중과 부트스트랩 범위
d = J("V6_desc.json")
g = d["gammas"]
x = range(len(g))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.fill_between(x, [v * 100 for v in d["wstar_lo"]],
                [v * 100 for v in d["wstar_hi"]], color=BLUE, alpha=0.15,
                lw=0, label="부트스트랩 95% 범위")
ax.plot(x, [v * 100 for v in d["wstar"]], "o-", color=BLUE,
        label="이 역사의 사후 최적 비중")
ax.axhline(40, color=GRAY, ls="--", lw=0.9)
ax.text(len(g) - 1, 41, "격자 상한 40%", ha="right", fontsize=9, color=GRAY)
ax.set_xticks(list(x))
ax.set_xticklabels([f"{v:g}" for v in g], fontsize=8.5, rotation=45)
ax.set_xlabel("위험회피")
ax.set_ylabel("비트코인 비중(%)")
ax.set_ylim(-2, 46)
ax.set_title("위험회피별 사후 최적 비중(서술)")
ax.legend(fontsize=9, loc="lower left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch17_2.png"), dpi=200)
plt.close(fig)

# 그림 3: 표본 밖 두 규칙
fig, ax = plt.subplots(figsize=(6.4, 3.6))
gs = ["g2", "g4", "g6p5", "g10"]
RULES = (("choose", BLUE, -0.12, "직전 60개월로 고른 비중"),
         ("fixed5", OCHRE, 0.12, "고정 5%"))
for rule, col, off, name in RULES:
    for i, gg in enumerate(gs):
        r = J("V7", f"{rule}_{gg}.json")
        ax.vlines(i + off, r["lo"] * 100, r["hi"] * 100, color=col, lw=2)
        ax.scatter(i + off, r["d"] * 100, facecolor="white", edgecolor=col,
                   s=36, zorder=3, label=name if i == 0 else None)
ax.axhspan(-0.25, 0.25, color=GRAY, alpha=0.3, lw=0)
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_xticks(range(4))
ax.set_xticklabels(["위험회피 2", "4", "6.5", "10"])
ax.set_ylabel("표본 밖 CE − 60/40(연 %p)")
ax.set_ylim(-21, 23)
ax.set_title("표본 밖 확실성등가 차이와 동시 95% 구간")
ax.legend(fontsize=9, loc="lower left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch17_3.png"), dpi=200)
plt.close(fig)
print("그림 3개 저장: ch17_1.png, ch17_2.png, ch17_3.png")
