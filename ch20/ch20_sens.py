"""20장 민감도: 원본 x8 의 계산 함수만 쓰고 한 가지씩 바꿔 본다(파일은 쓰지 않는다).

(가) 최소 개월 72 를 60 으로 낮추면 들어오는 DOT 의 숫자
(나) 조각 비중 1%·5%·10% 에서 분산의 몫(같은 달 비트코인과 나란히)
(다) 얇은 달 규칙을 느슨하게(일 종가 15개, 공백 7일) 하면 시작 달이 바뀌나
(라) 다시 섞기 범위: 2.5~97.5 백분위(엔진) 대 5~95 백분위, 블록 길이 3·6·12
(마) 각 코인의 달에서 잰 60/40 연 변동성(9.34% 로 고정한 근사와의 차이)
  환경 변수 DIGITAL_ROOT = book8_digital_asset 폴더
"""
import os
import sys
import time

sys.dont_write_bytecode = True
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("DIGITAL_ROOT(book8_digital_asset 폴더)를 찾지 못했다.")
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import x8  # noqa: E402

t0 = time.time()
P, incl, excl = x8.build()
syms = list(incl)


def zmat(r, btc=False):
    d = P.loc[r.index]
    c = d["BTC"].to_numpy() if btc else r.to_numpy()
    return np.column_stack([d["US_EQ"], d["US_BOND"], c, d["BTC"]]).astype(float)


def share_w(Z, w):
    """비중 w 일 때 조각의 분산 몫(x8.stat_vec 의 share 식에서 0.05 만 w 로)."""
    Pm = 0.6 * Z[:, 0] + 0.4 * Z[:, 1]
    c = Z[:, 2]
    mix = (1 - w) * Pm + w * c
    cv = np.cov(Pm, c)[0, 1]
    return (w * w * c.var(ddof=1) + w * (1 - w) * cv) / mix.var(ddof=1)


print("[가] MIN_MONTHS 60 이면 들어오는 코인")
for sym, k in x8.COINS:
    if sym in excl:
        r = x8.coin_returns(k)
        r = r[r.index.isin(P.dropna(subset=["US_EQ", "US_BOND", "BTC"]).index)]
        if len(r) < 60:
            print(f"    {sym}: {len(r)}개월, 60 에도 못 미침")
            continue
        o = x8.summarize(zmat(r), 20)
        b = x8.summarize(zmat(r, True), 20)
        print(f"    {sym}: {len(r)}개월({r.index[0]}~) 변동성 {o['vol']['est']*100:.1f}%"
              f" 몫 {o['share5']['est']*100:.1f}%"
              f" [{o['share5']['lo']*100:.1f}, {o['share5']['hi']*100:.1f}]"
              f" / 같은 달 BTC {b['share5']['est']*100:.1f}%")
        com = None
        for s in syms + [sym]:
            ix = r.index if s == sym else incl[s].index
            com = ix if com is None else com.intersection(ix)
        print(f"    {sym} 를 넣으면 공통 창 {com[0]}~{com[-1]}, {len(com)}개월")

print("[나] 조각 비중별 분산의 몫(%)  코인 / 같은 달 BTC")
print("    코인     1%           5%           10%")
for s in syms:
    Z, Zb = zmat(incl[s]), zmat(incl[s], True)
    cells = "  ".join(f"{share_w(Z, w)*100:5.1f}/{share_w(Zb, w)*100:4.1f}"
                      for w in (0.01, 0.05, 0.10))
    print(f"    {s:5s} {cells}")

print("[다] 얇은 달 규칙(일 종가 n개 미만 또는 공백 g일 초과)별 들어가는 개월 수")
for nmin, gmax in ((20, 3), (15, 7), (25, 2)):
    row = []
    for sym, k in x8.COINS:
        M = x8.D.month_end(x8.D.kraken(k)).loc[:x8.END]
        bad = M[(M["n_days"] < nmin) | (M["max_gap"] > gmax)]
        st = M.index[0] if len(bad) == 0 else max(M.index[0], bad.index[-1] + 1)
        n = len(pd.period_range(st, x8.END, freq="M")) - 1
        row.append(f"{sym}{n}")
    print(f"    ({nmin:2d},{gmax}) " + " ".join(row))

print("[라] 몫5% 범위: 백분위 정의와 블록 길이 L")
print("    코인  L   2.5~97.5     5~95")
for s in ["XRP", "LINK", "DOGE"]:
    Z = zmat(incl[s])
    for L in (3.0, 6.0, 12.0):
        IDX = C.sb_index(len(Z), x8.B_MAIN, L, C.rng_for(x8.QA, 10 + syms.index(s), 0, 0))
        bs = x8.stat_vec(Z[IDX])[:, 4] * 100
        q = np.quantile(bs, [0.025, 0.975, 0.05, 0.95])
        print(f"    {s:5s}{L:3.0f}  {q[0]:4.1f}~{q[1]:4.1f}  {q[2]:4.1f}~{q[3]:4.1f}")
print("[마] 각 코인 달의 60/40 연 변동성(%)과 그 값으로 근사한 몫5% 대 엔진 값")
for s in syms:
    Z = zmat(incl[s])
    pm = 0.6 * Z[:, 0] + 0.4 * Z[:, 1]
    sp = pm.std(ddof=1) * np.sqrt(12)
    sc = Z[:, 2].std(ddof=1) * np.sqrt(12)
    rho = np.corrcoef(pm, Z[:, 2])[0, 1]
    w = x8.W5
    cov = rho * sc * sp
    vm = (1 - w) ** 2 * sp * sp + w * w * sc * sc + 2 * w * (1 - w) * cov
    ap = (w * w * sc * sc + w * (1 - w) * cov) / vm
    print(f"    {s:5s} 60/40 {sp*100:5.2f}  근사 {ap*100:5.1f}  엔진 {share_w(Z, w)*100:5.1f}")
print("[바] 실행 시간", f"{time.time() - t0:.1f}초")
