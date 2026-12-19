"""5장 민감도: 스트레스 문턱, 고점을 잡는 시작점, 블록 길이, 비트코인 비중을 바꿔 원본 함수로 다시 돌린다.

봉인한 설계는 '1934년 이래 고점 대비 -10%, 평균 블록 6개월, 5% 조각'이다. 아래는 그 선택이 결과를 얼마나
움직이는지 보는 이 판의 추가 실행이며, 책의 판정을 바꾸지 않는다. DIGITAL_ROOT 필요, 원본 폴더에 쓰지 않는다.
"""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba"))
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print(
        "환경 변수 DIGITAL_ROOT(book8_digital_asset 폴더)가 없다. 원본 엔진이 없으면 out/ 의 출력을 읽으세요."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import warnings  # noqa: E402

warnings.filterwarnings(
    "ignore", category=RuntimeWarning
)  # -20% 문턱에서 모든 재표집이 NaN 이 되며 나는 경고
import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402
import desc8 as Dq  # noqa: E402

SESOI = R.QS["Q5a"]["sesoi"]
B = R.B_MAIN


def run(X, L=R.L_BLOCK):
    """run8.stats('Q5a') 와 같은 순서: 같은 씨앗에서 지수를 뽑고 corr_stats → judge → 사건 수 규칙."""
    rng = C.rng_for(R.QS["Q5a"]["qi"], 0, 0, 0)
    IDX = C.sb_index(len(X), B, L, rng)
    d, D, names = Q.corr_stats(X, IDX)
    j = C.judge(d, D, SESOI)
    lab = j["label"].copy()
    for k, (_, col, _) in enumerate(Q.PAIRS5):
        if Q.episodes(X, col) < 3:
            lab[k] = 0
    return j, lab


p0 = R.panel()
idx = (1 + p0["US_EQ"]).cumprod()
print("(가) 스트레스 문턱과 고점 시작점 — BTC-주식 쌍의 차이와 구간, 네 쌍의 라벨")
print(
    "정의                         스트레스 달  사건  BTC-주식 d  [구간]             c      라벨(4쌍)"
)
for name, thr, start in (
    ("1934 고점, -5%", -0.05, None),
    ("1934 고점, -10% (봉인)", -0.10, None),
    ("1934 고점, -15%", -0.15, None),
    ("1934 고점, -20%", -0.20, None),
    ("표본 안 고점, -10%", -0.10, "2014-09"),
):
    p = p0.copy()
    base = (
        idx
        if start is None
        else (1 + p0["US_EQ"].loc[start + "-01" :]).cumprod().reindex(p0.index)
    )
    p["STRESS"] = (base / base.cummax() - 1 <= thr).astype(float)
    X, _, _ = R.sample("S1_BTC", p)
    j, lab = run(X)
    d, s, c = j["d"][0], j["s"][0], j["c"]
    lo, hi = d - c * s, d + c * s
    print(
        f"{name:24s}  {int(X[:, 5].sum()):6d}   {Q.episodes(X, 3):3d}   {d:+.3f}   "
        f"[{lo:+.3f}, {hi:+.3f}]  {c:.2f}   {list(int(x) for x in lab)}"
    )

X, cal, dt = R.sample("S1_BTC", p0)
print("\n(나) 평균 블록 길이(봉인 6개월) — 같은 씨앗, BTC-주식 쌍")
print("블록  s       c      구간                NaN 비율")
for L in (3.0, 6.0, 12.0, 24.0):
    j, lab = run(X, L)
    d, s, c = j["d"][0], j["s"][0], j["c"]
    print(
        f"{L:4.0f}  {s:.4f}  {c:.2f}  [{d - c * s:+.3f}, {d + c * s:+.3f}]  "
        f"{j['nan_frac'][0]:.4f}"
    )

print("\n(다) NaN 이 생기는 까닭(봉인 설정의 재표집 1999개)")
IDX = C.sb_index(len(X), B, R.L_BLOCK, C.rng_for(5, 0, 0, 0))
cnt = np.array([(X[ix, 5] > 0.5).sum() for ix in IDX])
uniq = np.array([len(set(ix[X[ix, 5] > 0.5])) for ix in IDX])
print(
    f"스트레스 달 3개 미만: {int((cnt < 3).sum())}개 / 3개 이상인데 서로 다른 달이 1개뿐(분산 0): "
    f"{int(((cnt >= 3) & (uniq == 1)).sum())}개"
)
D = Q.corr_stats(X, IDX)[1]
print(f"NaN 인 재표집: {int(np.isnan(D[:, 0]).sum())}개 = {np.isnan(D[:, 0]).mean():.4f}")

print("\n(라) 비트코인 비중별 60/40 의 최대 낙폭과 최장 물밑(분기 재조정, 비용 포함, 월말)")
print("비중    최대 낙폭  최장 물밑  끝에 물밑")
for w in (0.0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15):
    row = C.port_row(1 - w, w, 0, "Q")
    o = np.empty(len(X))
    C.path_ret(X, np.arange(len(X)), cal, *row[:5], row[5], row[6], C.TCOST, o)
    dep, ln, un = Dq.dd_stats(o)
    print(f"{w:5.1%}   {dep:+7.1%}   {ln:4d}개월   {un}")
