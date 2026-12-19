"""6장 그림: 실제 자료와 원본 함수로 그린다. DIGITAL_ROOT 필요, 그림은 이 책의 figs/ 에만 쓴다."""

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
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
X, dt = Xs["S1_BTC"], dates["S1_BTC"]
ph = Q.phases(dt)
lr = np.log1p(X[:, 3])

# 그림: 월 로그 수익을 위상별 색으로
col = {1: BLUE, 2: GRAY, 3: OCHRE, 4: GREEN}
fig, ax = plt.subplots(figsize=(6.4, 3.5))
for k in (1, 2, 3, 4):
    m = ph == k
    ax.bar(
        dt[m],
        lr[m] * 100,
        width=25,
        color=col[k],
        label=f"{k}년차 (평균 {lr[m].mean() * 100:+.1f}%)",
    )
for h in Q.HALVINGS[1:]:
    ax.axvline(pd.Timestamp(h + "-01"), color=RED, lw=1, ls="--")
ax.axhline(0, color="#333", lw=0.6)
ax.set_title("비트코인 월 로그 수익과 반감기 위상")
ax.set_xlabel("월(빨간 점선: 반감기)")
ax.set_ylabel("월 로그 수익(%)")
ax.legend(loc="lower left", fontsize=8.5, ncol=2, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch06_1.png"))
plt.close(fig)

# 그림: 위상 차이와 구간
res = R.stats("Q6a", Xs, cals, dates, R.B_MAIN, C.rng_for(7, 0, 0, 0))
d, D, names = res["S1_BTC"]
j = C.judge(d, D, 0.02)
fig, ax = plt.subplots(figsize=(6.4, 2.9))
ax.axvspan(-2, 2, color=GRAY, alpha=0.2, label="잣대 ±2%p(월)")
for i in range(4):
    lo, hi = (d[i] - j["c"] * j["s"][i]) * 100, (d[i] + j["c"] * j["s"][i]) * 100
    ax.plot([lo, hi], [i, i], color=BLUE, lw=2.2)
    ax.plot(d[i] * 100, i, "o", color=BLUE)
    ax.text(
        hi + 0.4, i, f"{d[i] * 100:+.1f} [{lo:+.1f}, {hi:+.1f}]", va="center", fontsize=9
    )
ax.axvline(0, color="#333", lw=0.8)
ax.set_yticks(range(4))
ax.set_yticklabels([f"{k}년차" for k in (1, 2, 3, 4)])
ax.invert_yaxis()
ax.set_xlim(-18, 30)
ax.set_title("반감기 뒤 각 해 − 나머지 해")
ax.set_xlabel("평균 월 로그 수익 차이(%%p, c = %.2f)" % j["c"])
ax.set_ylabel("위상")
ax.legend(loc="lower right", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch06_2.png"))
plt.close(fig)

# 그림: 16규칙 d 와 구간
res = R.stats("Q6b", Xs, cals, dates, R.B_MAIN, C.rng_for(8, 0, 0, 0))
d, D, names = res["S1"]
j = C.judge(d, D, 0.10)
fig, ax = plt.subplots(figsize=(6.4, 5.0))
ax.axvspan(-0.10, 0.10, color=GRAY, alpha=0.2, label="잣대 ±0.10")
for i, nm in enumerate(names):
    lo, hi = d[i] - j["c"] * j["s"][i], d[i] + j["c"] * j["s"][i]
    c_ = BLUE if nm.startswith("BTC") else OCHRE
    ax.plot([lo, hi], [i, i], color=c_, lw=2)
    ax.plot(d[i], i, "o", color=c_, ms=4)
ax.axvline(0, color="#333", lw=0.8)
ax.set_yticks(range(16))
ax.set_yticklabels(
    [n.replace("BTC_", "비트코인 ").replace("ETH_", "이더 ") for n in names], fontsize=8.5
)
ax.invert_yaxis()
ax.set_title("추세 규칙 샤프 − 무작위 타이밍 중앙값")
ax.set_xlabel("샤프 비율 차이(동시 구간 배수 c = %.2f)" % j["c"])
ax.set_ylabel("규칙")
ax.legend(loc="lower right", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch06_3.png"))
plt.close(fig)

# 그림: BTC_MA6 의 대조군 분포
rng = C.rng_for(8, 0, 0, 0)
U = rng.random((R.B_MAIN, max(len(Xs["S1_BTC"]), len(Xs["S1_ETH"]))))
r, tb = X[:, 3], X[:, 2]
n = len(r)
pos = Q._rule_pos(r, 0, 6, 12)
s_rule = Q._sh(Q._timed(r, tb, pos, 12, C.CCOST), tb, 12, n)
bh = Q._sh(Q._timed(r, tb, np.ones(n), 12, C.CCOST), tb, 12, n)
ctl = np.empty(R.B_MAIN)
Q._controls(r, tb, pos, 12, U[:, :n], C.CCOST, ctl)
fig, ax = plt.subplots(figsize=(6.4, 3.3))
ax.hist(ctl, bins=50, color=GRAY, alpha=0.8, label="무작위 타이밍 1999개")
ax.axvline(
    np.median(ctl), color="#333", lw=1.2, label=f"대조군 중앙값 {np.median(ctl):.3f}"
)
ax.axvline(s_rule, color=BLUE, lw=2, label=f"6개월 이동평균 규칙 {s_rule:.3f}")
ax.axvline(bh, color=RED, lw=1.5, ls="--", label=f"항상 보유 {bh:.3f}")
ax.set_title("비트코인 6개월 이동평균 규칙과 대조군")
ax.set_xlabel("연율 샤프 비율(2015-09~2026-06, 전환 비용 0.2%)")
ax.set_ylabel("대조군 수")
ax.legend(loc="upper left", fontsize=8.5, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, "ch06_4.png"))
plt.close(fig)
print("그림 4개: ch06_1.png ~ ch06_4.png")
