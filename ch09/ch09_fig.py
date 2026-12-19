"""9장 그림: (1) D2·D4 비율의 분포, (2) 연 실패 확률별 5% 비율. 실제 자료(S1_BTC)로 desc8._q9_path 를 돌린다."""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "원본 엔진이 없으면 out/ 의 출력을 읽으세요. (환경 변수 DIGITAL_ROOT ="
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
from ch09_real import run_q9  # noqa: E402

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

W, U, _, _ = run_q9()
fig, ax = plt.subplots(figsize=(6.4, 3.9))
bins = np.linspace(0.78, 1.005, 91)
for k, c, lab in (
    ("D2", BLUE, "D2 연 0.5% 실패·전액"),
    ("D4", RED, "D4 연 2% 실패·전액"),
):
    r = W[k] / W["E1"]
    ax.hist(r, bins=bins, color=c, alpha=0.55, label=lab)
    ax.axvline(np.quantile(r, 0.05), color=c, ls="--", lw=1.2)
ax.set_yscale("log")
ax.set_title("ETF(E1) 대비 10년 끝 자산 비율의 분포")
ax.set_xlabel("포트폴리오 끝 자산 ÷ E1 끝 자산 (점선 = 5% 분위)")
ax.set_ylabel("경로 수(로그 눈금)")
ax.legend(frameon=False, fontsize=9.5, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch09_1.png"))
plt.close(fig)

pfs = [0.0, 0.0025, 0.005, 0.01, 0.02, 0.03, 0.05]
res = {0.5: [], 1.0: []}
for pf in pfs:
    sc = {
        "E1": (0.0025, 0.0002, 0.0, 0.0),
        "A": (0.0, 0.005, pf, 0.5),
        "B": (0.0, 0.005, pf, 1.0),
    }
    Wx, _, _, _ = run_q9(scen=sc)
    res[0.5].append(np.quantile(Wx["A"] / Wx["E1"], 0.05))
    res[1.0].append(np.quantile(Wx["B"] / Wx["E1"], 0.05))
fig, ax = plt.subplots(figsize=(6.4, 3.7))
x = [p * 100 for p in pfs]
ax.plot(x, res[0.5], "o-", color=OCHRE, label="실패 시 손실 50%")
ax.plot(x, res[1.0], "o-", color=RED, label="실패 시 손실 100%")
ax.axhline(1.0, color=GRAY, lw=0.8)
ax.set_title("연 실패 확률별 5% 분위 비율(E1 대비)")
ax.set_xlabel("직접 보유의 연 보관 실패 확률(%)")
ax.set_ylabel("5% 분위 비율")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "ch09_2.png"))
plt.close(fig)
for lf in (0.5, 1.0):
    print(lf, [round(v, 4) for v in res[lf]])
