"""19장 그림: 저장된 결과(V9_believe.json, V10/*.json)를 읽어 그린다. 새 계산 없음.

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


V9 = J("main_c", "V9_believe.json")
G = [0.5, 0.66, 1, 1.05, 1.5, 1.67, 2, 2.35, 3, 3.3, 4, 4.57, 5, 6.33, 6.5, 8, 10]


def gt(g):
    return "g" + f"{g:g}".replace(".", "p")


# 그림 1: 손익분기 초과 수익과 관측값
fig, ax = plt.subplots(figsize=(6.4, 3.8))
lo, hi, ob = V9["gap_boot_lo"] * 100, V9["gap_boot_hi"] * 100, V9["observed_gap"] * 100
ax.axhspan(lo, hi, color=BLUE, alpha=0.10, lw=0)
ax.axhline(ob, color=BLUE, lw=1.4)
ax.text(10, ob + 2, f"관측 초과 수익 {ob:.1f}%p", ha="right", fontsize=9, color=BLUE)
ax.text(0.5, hi - 6, f"부트스트랩 95% 범위 {lo:.1f}~{hi:.1f}", ha="left", fontsize=8.5,
        color=BLUE)
for k, lab, col in (("rho0", "상관 0", GREEN), ("sample", f"표본 상관 {V9['rho']:.2f}", OCHRE),
                    ("rho0p6", "상관 0.6", RED)):
    ax.plot(G, [V9["rows"][gt(g)][k]["required_gap"] * 100 for g in G], "o-", ms=3,
            color=col, label=lab)
ax.axhline(0, color=GRAY, lw=0.8)
ax.set_xlabel("위험회피")
ax.set_ylabel("연 초과 수익(%p)")
ax.set_ylim(-12, 115)
ax.set_title("첫 조각의 손익분기 초과 수익과 관측값")
ax.legend(fontsize=9, loc="center left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch19_1.png"), dpi=200)
plt.close(fig)

# 그림 2: V10 18칸의 동시 구간
fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.8), sharey=True)
AS = (("btc", "비트코인", BLUE), ("small", "소형주 틸트", OCHRE),
      ("value", "가치주 틸트", GREEN))
for ax, w in zip(axs, ("w5", "w10")):
    for k, (a, lab, col) in enumerate(AS):
        for i, g in enumerate(("g2", "g4", "g8")):
            r = J("main_c", "V10", f"{a}_{g}_{w}.json")
            x = i + (k - 1) * 0.22
            ax.vlines(x, r["lo"] * 100, r["hi"] * 100, color=col, lw=2)
            ax.scatter(x, r["d"] * 100, color="white", edgecolor=col, s=26, zorder=3,
                       label=lab if i == 0 else None)
    ax.axhspan(-0.25, 0.25, color=GRAY, alpha=0.3, lw=0)
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.set_xticks(range(3))
    ax.set_xticklabels(["위험회피 2", "4", "8"])
    ax.set_title(f"비중 {w[1:]}%", fontsize=11)
axs[0].set_ylabel("60/40 대비 CE 이득(연 %p)")
axs[0].legend(fontsize=8.5, loc="lower left")
fig.suptitle("비트코인과 두 주식 틸트, 18칸의 동시 95% 구간", fontsize=13.5,
             fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch19_2.png"), dpi=200)
plt.close(fig)
print("그림 2개 저장: ch19_1.png, ch19_2.png")
