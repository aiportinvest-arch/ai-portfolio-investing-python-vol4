"""21장 그림: (1) 일곱 제도에서 누가 무엇을 정하나(21.1절 표를 칸으로 옮긴 설명도), (2) 인출 때 세율에 따른 세 계좌의 값과 총인출률."""
import sys
from pathlib import Path

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

FONT = Path(os.environ.get("FONT_DIR", "fonts_static"))   # NotoSansKR-400/700.ttf 가 있는 폴더
for w in ("400", "700"):
    if (FONT / f"NotoSansKR-{w}.ttf").exists():
        fm.fontManager.addfont(str(FONT / f"NotoSansKR-{w}.ttf"))
plt.rcParams.update({"font.family": "Noto Sans KR", "font.size": 11, "axes.titlesize": 13.5, "axes.titleweight": "bold",
                     "axes.unicode_minus": False, "savefig.dpi": 200})
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"
OUT = Path(__file__).resolve().parent.parent / "figs"

# ---------------------------------------------------------------- 그림 21-1
systems = ["미국 401(k)", "미국 IRA", "한국 DC·IRP", "칠레 AFP", "멕시코 Afore", "콜롬비아·페루", "브라질 폐쇄형"]
layers = ["법·감독기관이\n목록을 정함", "계획·수탁사가\n제공 범위를 정함", "저축자가\n고르는 것", "디지털 자산\n(읽은 본문)"]
# 칸 값: (글자, 색)
cells = [
    [("세법만", GRAY), ("계획 메뉴", BLUE), ("메뉴 안 펀드", GREEN), ("메뉴에 있을 때만", OCHRE)],
    [("세법만", GRAY), ("수탁사", BLUE), ("수탁사 상품", GREEN), ("막는 조항 못 찾음", OCHRE)],
    [("시행령 열거", BLUE), ("금융회사", GRAY), ("열거된 상품", GREEN), ("열거에 없음", RED)],
    [("법·감독청 목록", BLUE), ("AFP", GRAY), ("펀드 A~E", GREEN), ("이름 없음", RED)],
    [("감독기관 제도", BLUE), ("Afore", GRAY), ("나이로 정해짐", GRAY), ("이름 없음", RED)],
    [("법·감독기관", BLUE), ("운용사", GRAY), ("펀드 유형", GREEN), ("목록 못 엶", GRAY)],
    [("통화위원회 결의", BLUE), ("기금", GRAY), ("고르지 않음", GRAY), ("2025-03 금지", RED)],
]
fig, ax = plt.subplots(figsize=(6.4, 4.6))
for i, row in enumerate(cells):
    for j, (t, c) in enumerate(row):
        ax.add_patch(plt.Rectangle((j + 0.04, -i - 0.92), 0.92, 0.84, color=c, alpha=0.16 if c == GRAY else 0.28, lw=0))
        ax.text(j + 0.5, -i - 0.5, t, ha="center", va="center", fontsize=8.6, color="#111")
for i, s in enumerate(systems):
    ax.text(-0.06, -i - 0.5, s, ha="right", va="center", fontsize=9.2, fontweight="bold")
for j, l in enumerate(layers):
    ax.text(j + 0.5, 0.12, l, ha="center", va="bottom", fontsize=8.8)
ax.set_xlim(-1.45, 4); ax.set_ylim(-7.1, 1.05); ax.axis("off")
ax.set_title("그림 21-1 규칙에서 저축자까지 누가 무엇을 정하나", pad=4)
fig.text(0.5, 0.01, "21.1절 표(기준일 2026-10-10)를 칸으로 옮긴 설명도. 결과가 아니다. 진한 칸이 결정하는 곳.", ha="center", fontsize=8.2, color=GRAY)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUT / "ch21_1.png"); plt.close(fig)

# ---------------------------------------------------------------- 그림 21-2
ts = [x / 100 for x in range(0, 41)]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 3.3))
a1.plot([t * 100 for t in ts], [200 * (1 - t) for t in ts], color=BLUE, lw=2, label="전통형(이연)")
a1.plot([t * 100 for t in ts], [156 for _ in ts], color=GREEN, lw=2, ls="--", label="로스형(22% 먼저)")
a1.plot([t * 100 for t in ts], [78 + 78 * (1 - 0.22) for _ in ts], color=GRAY, lw=1.6, ls=":", label="과세 계좌(이익 22%)")
a1.axvline(22, color=RED, lw=0.8); a1.text(23, 122, "저축 때 22%", color=RED, fontsize=8.4)
a1.set_xlabel("인출 때 세율(%)"); a1.set_ylabel("쓸 수 있는 금액(세전 100 저축)")
a1.set_title("세 계좌의 값", fontsize=11.5); a1.legend(fontsize=8, frameon=False, loc="upper right")
a2.plot([t * 100 for t in ts], [4 / (1 - t) for t in ts], color=BLUE, lw=2)
for t in (0.10, 0.22, 0.32):
    a2.scatter([t * 100], [4 / (1 - t)], color=OCHRE, zorder=3)
    a2.text(t * 100 + 1, 4 / (1 - t) - 0.25, f"{4 / (1 - t):.2f}%", fontsize=8.6)
a2.set_xlabel("인출 때 세율(%)"); a2.set_ylabel("총인출률(%)")
a2.set_title("세후 4%에 필요한 총인출", fontsize=11.5)
fig.suptitle("그림 21-8 일정한 세율의 산수", fontsize=13.5, fontweight="bold")
fig.tight_layout()
fig.savefig(OUT / "ch21_2.png"); plt.close(fig)
print("saved", OUT / "ch21_1.png", OUT / "ch21_2.png")
