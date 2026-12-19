"""7장 그림: 디페그 격자 열지도와 단기국채 12개월 수익률의 추이. DIGITAL_ROOT 필요, 그림은 이 책의 figs/ 에만 쓴다."""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
FIGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
import numpy as np  # noqa: E402
import run8 as R  # noqa: E402

FD = os.environ.get(
    "NOTO_KR_DIR", ""
)  # NotoSansKR-400.ttf·-700.ttf 가 있는 폴더(없으면 기본 글꼴)
for w in ("400", "700"):
    if os.path.isfile(os.path.join(FD, f"NotoSansKR-{w}.ttf")):
        fm.fontManager.addfont(os.path.join(FD, f"NotoSansKR-{w}.ttf"))
plt.rcParams.update(
    {
        "font.family": "Noto Sans KR",
        "font.size": 11,
        "axes.titlesize": 13.5,
        "axes.titleweight": "bold",
        "axes.unicode_minus": False,
        "figure.dpi": 200,
    }
)
BLUE, GRAY, RED, GREEN, OCHRE = "#1f4e9c", "#6b7280", "#c0392b", "#2e8b57", "#b8860b"

X, _, dt = R.sample("S1_BTC")
tb12 = float(np.prod(1 + X[-12:, 2]) - 1)
PS = (0.005, 0.02, 0.05)
LS = (0.03, 0.10, 0.30, 0.90)
M = np.array([[p * L for L in LS] for p in PS])

# 그림 7-1: 격자 열지도
fig, ax = plt.subplots(figsize=(6.4, 3.6))
cm = LinearSegmentedColormap.from_list("b", ["#eef2fa", BLUE])
ax.imshow(M / tb12, cmap=cm, vmin=0, vmax=1.2, aspect="auto")
for i in range(3):
    for j in range(4):
        v = M[i, j]
        ax.text(
            j,
            i,
            f"{v:.3%}\n(단기국채의 {v / tb12:.0%})",
            ha="center",
            va="center",
            fontsize=9.5,
            color="white" if v / tb12 > 0.6 else "#1a1a1a",
            fontweight="bold" if v > tb12 else "normal",
        )
ax.set_xticks(range(4), [f"{L:.0%}" for L in LS])
ax.set_yticks(range(3), [f"{p:.1%}" for p in PS])
ax.set_xlabel("깨졌을 때 손실 L")
ax.set_ylabel("1년 안에\n깨질 확률 p", rotation=0, labelpad=40, va="center")
ax.set_title(f"연간 기대 손실 p × L (단기국채 12개월 {tb12:.2%})")
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch07_1.png"))
plt.close(fig)

# 그림 7-2: 단기국채 12개월 수익률(1990~)과 격자 칸 값
p = R.panel()
roll = ((1 + p["TBILL"]).rolling(12).apply(np.prod, raw=True) - 1).loc["1995-01":"2026-06"]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.axvspan(
    np.datetime64("2014-09-01"), np.datetime64("2026-06-30"), color="#f1f3f7", zorder=0
)
ax.plot(roll.index, roll.values * 100, color=BLUE, lw=1.6, label="단기국채 12개월 수익률")
for g, c, lab in (
    (0.045, RED, "가장 나쁜 칸 4.5%"),
    (0.018, OCHRE, "p 2%·L 90% 칸 1.8%"),
    (0.002, GREEN, "p 2%·L 10% 칸 0.2%"),
):
    ax.axhline(g * 100, color=c, ls="--", lw=1.1, label=lab)
ax.text(np.datetime64("2015-03-01"), 6.3, "비트코인 표본 기간", color=GRAY, fontsize=9.5)
ax.set_ylabel("%", rotation=0, labelpad=10)
ax.set_xlabel("월말")
ax.set_ylim(0, 9.8)
ax.set_title("단기국채 12개월 수익률과 격자 칸의 높이")
ax.legend(loc="upper center", ncol=2, fontsize=8.5, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch07_2.png"))
plt.close(fig)
print("저장: ch07_1.png, ch07_2.png")
