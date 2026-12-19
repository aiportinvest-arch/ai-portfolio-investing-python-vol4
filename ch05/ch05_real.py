"""5장 실제 자료: 스트레스 표시(run8.panel), 사건 수(questions8.episodes), 상관 차이(Q5a)와
낙폭(desc8.dd_stats)을 원본 함수로 다시 돌려 저장 결과(results8/main/Q5a, Q5b)와 대조한다.

환경 변수 DIGITAL_ROOT 에 book8_digital_asset 폴더를 지정한다. 원본 폴더에는 아무것도 쓰지 않는다
(numba 캐시는 임시 폴더로 돌린다). desc8.q5b 는 결과 파일을 쓰므로 부르지 않고 같은 줄을 여기서 다시 쓴다.
"""

import json
import os
import sys
import tempfile
import time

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

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import run8 as R  # noqa: E402
import questions8 as Q  # noqa: E402
import desc8 as Dq  # noqa: E402

t0 = time.time()
RES = os.path.join(ROOT_ENV, "results8", "main")


def stored(qid, sn, name):
    with open(os.path.join(RES, qid, sn, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


# 1) 스트레스 표시: 1934년부터 누적한 주식 지수의 고점 대비 -10% 이하
p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
X, dt = Xs["S1_BTC"], dates["S1_BTC"]
st = X[:, 5] > 0.5
print(
    f"패널 {p.index[0]:%Y-%m} ~ {p.index[-1]:%Y-%m}, {len(p)}개월 / 비트코인 표본 {dt[0]:%Y-%m} ~ "
    f"{dt[-1]:%Y-%m}, {len(X)}개월"
)
print(
    f"스트레스 달 {int(st.sum())}개, 사건 수 BTC 열 {Q.episodes(X, 3)}번, ETH 열 {Q.episodes(X, 4)}번"
)
runs, cur = [], None
for i, s in enumerate(st):
    if s and cur is None:
        cur = i
    if not s and cur is not None:
        runs.append((cur, i - 1))
        cur = None
if cur is not None:
    runs.append((cur, len(st) - 1))
idx = (1 + p["US_EQ"]).cumprod()
ddp = (idx / idx.cummax() - 1).loc[dt]
for a, b in runs:
    print(
        f"  사건 {dt[a]:%Y-%m} ~ {dt[b]:%Y-%m}  {b - a + 1:2d}개월  가장 깊은 달 고점 대비 "
        f"{ddp.iloc[a:b + 1].min():+.1%}"
    )

# 2) 무리별 상관(저장되지 않은 중간값)과 Q5a 본 계산 재현
print("\n쌍            스트레스 상관  평소 상관   차이")
for nm, a, b in Q.PAIRS5:
    ok = np.isfinite(X[:, a]) & np.isfinite(X[:, b])
    r1 = np.corrcoef(X[ok & st, a], X[ok & st, b])[0, 1]
    r0 = np.corrcoef(X[ok & ~st, a], X[ok & ~st, b])[0, 1]
    print(
        f"{nm:12s}  {r1:+.3f} ({int((ok & st).sum())}개월)  {r0:+.3f} "
        f"({int((ok & ~st).sum())}개월)  {r1 - r0:+.3f}"
    )

res = R.stats("Q5a", Xs, cals, dates, R.B_MAIN, C.rng_for(R.QS["Q5a"]["qi"], 0, 0, 0))
J, fin = R.labels_for("Q5a", res, Xs)
j = J["S1_BTC"]
print(
    f"\nQ5a 재현(B={R.B_MAIN}, 블록 평균 {R.L_BLOCK:g}개월): 동시 구간 배수 c = {j['c']:.4f}"
)
print("쌍            d       s       구간 [d-cs, d+cs]     라벨  NaN 비율  저장 d 와 차이")
mx = 0.0
for i, (nm, _, _) in enumerate(Q.PAIRS5):
    d, s, c = j["d"][i], j["s"][i], j["c"]
    sv = stored("Q5a", "S1_BTC", nm)
    mx = max(mx, abs(d - sv["d"]), abs(s - sv["s"]), abs(c - sv["c"]))
    print(
        f"{nm:12s} {d:+.4f} {s:.4f}  [{d - c * s:+.3f}, {d + c * s:+.3f}]   {fin[i][0]:+d}    "
        f"{j['nan_frac'][i]:.4f}   {abs(d - sv['d']):.1e}"
    )
print(f"d·s·c 의 저장 값과 최대 차이: {mx:.1e}")
D = res["S1_BTC"][1]
nst = np.array(
    [
        np.sum(X[ix, 5] > 0.5)
        for ix in C.sb_index(len(X), R.B_MAIN, R.L_BLOCK, C.rng_for(5, 0, 0, 0))
    ]
)
print(
    f"재표집 1999개 안의 스트레스 달 수: 최소 {nst.min()}, 중앙 {int(np.median(nst))}, 최대 {nst.max()}, 3개 미만 "
    f"{int((nst < 3).sum())}개"
)

# 3) 낙폭: desc8.q5b 와 같은 계열, 같은 씨앗(파일 쓰기만 뺐다)
daily = pd.read_csv(
    os.path.join(ROOT_ENV, "data8", "daily_close.csv"), index_col=0, parse_dates=True
)
out = {}
for nm, col, start in (
    ("BTC_daily", "BTC", R.SAMPLES["S1_BTC"]),
    ("ETH_daily", "ETH", R.SAMPLES["S1_ETH"]),
):
    s = daily[col].loc[start + "-01" : R.END + "-30"].dropna()
    out[nm] = (s.pct_change().dropna().to_numpy(), 126.0, "일")
rq = {}
for nm, row in (
    ("60_40", C.port_row(1.0, 0, 0, "Q")),
    ("60_40_plus_5pct_BTC", C.port_row(0.95, 0.05, 0, "Q")),
):
    o = np.empty(len(X))
    C.path_ret(X, np.arange(len(X)), cals["S1_BTC"], *row[:5], row[5], row[6], C.TCOST, o)
    rq[nm] = o
out["US_EQ"] = (X[:, 0], 6.0, "개월")
out["US_BOND"] = (X[:, 1], 6.0, "개월")
out["60_40"] = (rq["60_40"], 6.0, "개월")
out["60_40_plus_5pct_BTC"] = (rq["60_40_plus_5pct_BTC"], 6.0, "개월")
print(
    "\n계열                  최대 낙폭  최장 물밑   끝에 물밑  다시 섞은 5~95%(깊이)   저장 값과 같은가"
)
for k, (nm, (r, L, unit)) in enumerate(out.items()):
    depth, length, unrec = Dq.dd_stats(r)
    IDX = C.sb_index(len(r), Dq.B_DESC, L, C.rng_for(6, 0, 0, k))
    bs = np.array([Dq.dd_stats(r[i])[:2] for i in IDX])
    p05, p95 = np.quantile(bs[:, 0], 0.05), np.quantile(bs[:, 0], 0.95)
    sv = stored("Q5b", "S1_BTC", nm)
    same = (
        abs(depth - sv["max_drawdown"]) < 1e-12
        and length == sv["longest_underwater"]
        and abs(p05 - sv["reshuffle_p05_depth"]) < 1e-12
    )
    print(
        f"{nm:20s}  {depth:+7.1%}  {length:5d}{unit}  {str(bool(unrec)):5s}    [{p05:+.1%}, "
        f"{p95:+.1%}]      {same}"
    )

# 4) 표본 끝의 상태: '끝에 물밑' 표시는 마지막 물밑이 최장일 때만 True 다(desc8.py:29)
print("\n계열                  표본 끝 고점 대비  끝의 물밑 길이  최장 물밑  표시")
for nm, (r, L, unit) in out.items():
    v = np.cumprod(1 + r)
    pk = np.maximum.accumulate(np.concatenate([[1.0], v]))[1:]
    dd = v / pk - 1
    cur = 0
    for x in dd:
        cur = cur + 1 if x < 0 else 0
    dep, ln, un = Dq.dd_stats(r)
    print(f"{nm:20s}  {dd[-1]:+8.1%}        {cur:5d}{unit}     {ln:5d}{unit}  {bool(un)}")
print(f"걸린 시간 {time.time() - t0:.1f}초")
