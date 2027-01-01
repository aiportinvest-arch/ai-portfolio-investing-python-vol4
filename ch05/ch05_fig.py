"""5장 그림: 실제 자료(원본 data8)와 원본 함수로 그린다. DIGITAL_ROOT 필요, 그림은 이 책의 figs/ 에만 쓴다."""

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
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402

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

p = R.panel()
X, cal, dt = R.sample("S1_BTC", p)
st = X[:, 5] > 0.5

# 그림 5-2: 주식 지수의 1934년 이래 고점 대비 낙폭과 스트레스 달
idx = (1 + p["US_EQ"]).cumprod()
dd = (idx / idx.cummax() - 1).loc[dt]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.fill_between(dt, dd.values * 100, 0, color=BLUE, alpha=0.25, step="mid")
ax.plot(
    dt,
    dd.values * 100,
    color=BLUE,
    lw=1.2,
    drawstyle="steps-mid",
    label="주식 지수의 고점 대비(1934년부터 누적)",
)
for i in np.flatnonzero(st):
    ax.axvspan(
        dt[i] - pd.Timedelta(days=14),
        dt[i] + pd.Timedelta(days=14),
        color=RED,
        alpha=0.25,
        lw=0,
    )
ax.axhline(-10, color=RED, lw=1, ls="--", label="스트레스 문턱 −10%")
ax.set_title("스트레스 달: 16개월, 사건 3번(2014-09~2026-06)")
ax.set_xlabel("월")
ax.set_ylabel("고점 대비(%)")
ax.legend(loc="lower left", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch05_1.png"))
plt.close(fig)

# 그림 5-3: 비트코인과 주식의 월 수익 산점도(스트레스 달 강조)
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.scatter(
    X[~st, 0] * 100,
    X[~st, 3] * 100,
    s=14,
    color=GRAY,
    alpha=0.7,
    label=f"평소 달 {int((~st).sum())}개 (상관 {np.corrcoef(X[~st, 0], X[~st, 3])[0, 1]:+.2f})",
)
ax.scatter(
    X[st, 0] * 100,
    X[st, 3] * 100,
    s=26,
    color=RED,
    label=f"스트레스 달 {int(st.sum())}개 (상관 {np.corrcoef(X[st, 0], X[st, 3])[0, 1]:+.2f})",
)
ax.axhline(0, color="#999", lw=0.6)
ax.axvline(0, color="#999", lw=0.6)
ax.set_title("주식과 비트코인의 월 수익률")
ax.set_xlabel("미국 주식 월 수익률(%)")
ax.set_ylabel("비트코인 월 수익률(%)")
ax.legend(loc="upper left", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch05_2.png"))
plt.close(fig)

# 그림 5-4: 네 쌍의 상관 차이와 명목 95% 동시 구간(저장 결과와 같은 재현값), 잣대 띠
res = R.stats(
    "Q5a", {"S1_BTC": X}, {"S1_BTC": cal}, {"S1_BTC": dt}, R.B_MAIN, C.rng_for(5, 0, 0, 0)
)
d, D, names = res["S1_BTC"]
j = C.judge(d, D, 0.15)
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.axvspan(-0.15, 0.15, color=GRAY, alpha=0.2, label="잣대 ±0.15")
lab = {
    "BTC-US_EQ": "비트코인–주식",
    "BTC-US_BOND": "비트코인–채권",
    "ETH-US_EQ": "이더–주식",
    "ETH-US_BOND": "이더–채권",
}
for i, nm in enumerate(names):
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    ax.plot([lo, hi], [i, i], color=BLUE, lw=2.2)
    ax.plot(d[i], i, "o", color=BLUE)
    ax.text(hi + 0.03, i, f"{d[i]:+.2f} [{lo:+.2f}, {hi:+.2f}]", va="center", fontsize=9)
ax.axvline(0, color="#333", lw=0.8)
ax.set_yticks(range(4))
ax.set_yticklabels([lab[n] for n in names])
ax.set_xlim(-1.3, 2.3)
ax.invert_yaxis()
ax.set_title("스트레스 상관 − 평소 상관")
ax.set_xlabel("상관 차이(동시 구간 배수 c = %.2f)" % j["c"])
ax.set_ylabel("쌍", rotation=0, labelpad=12)
ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.30), ncol=3, fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch05_3.png"))
plt.close(fig)

# 그림 5-5: 낙폭 곡선 — 비트코인 일별, 60/40 과 60/40+비트코인 5%(월말)
daily = pd.read_csv(
    os.path.join(ROOT_ENV, "data8", "daily_close.csv"), index_col=0, parse_dates=True
)
b = daily["BTC"].loc["2014-09-01":"2026-06-30"].dropna()
bdd = b / b.cummax() - 1
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.4, 5.0), sharex=True)
a1.fill_between(bdd.index, bdd.values * 100, 0, color=OCHRE, alpha=0.35, lw=0)
a1.plot(bdd.index, bdd.values * 100, color=OCHRE, lw=0.8)
a1.set_title("이전 고점 대비 낙폭")
a1.set_ylabel("비트코인 일별(%)")
for nm, row, col in (
    ("60/40", C.port_row(1.0, 0, 0, "Q"), GRAY),
    ("60/40 + 비트코인 5%", C.port_row(0.95, 0.05, 0, "Q"), BLUE),
):
    o = np.empty(len(X))
    C.path_ret(X, np.arange(len(X)), cal, *row[:5], row[5], row[6], C.TCOST, o)
    v = np.cumprod(1 + o)
    pk = np.maximum.accumulate(np.concatenate([[1.0], v]))[1:]
    a2.plot(
        dt,
        (v / pk - 1) * 100,
        color=col,
        lw=1.4,
        drawstyle="steps-mid",
        label=f"{nm} (최저 {(v / pk - 1).min():.1%})",
    )
a2.set_ylabel("포트폴리오 월말(%)")
a2.set_xlabel("날짜")
a2.legend(loc="lower left", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch05_4.png"))
plt.close(fig)
print("그림 4개: ch05_1.png ~ ch05_4.png")
