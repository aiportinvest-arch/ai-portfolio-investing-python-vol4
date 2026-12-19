"""20장 실제 자료로 돌려 보기: x8.build(코인 월 수익)와 x8.summarize(통계·다시 섞기)를
그대로 써서 X_coins.json 의 모든 숫자를 다시 만들고 저장 결과와 대조한다.

run_coins() 는 끝에서 JSON 을 쓰므로 부르지 않고 본문(x8.py:128-157)을 옮긴다.
build() 는 원자료 CSV 를 읽기만 한다(data8.kraken, panel_monthly.csv).
  환경 변수 DIGITAL_ROOT = book8_digital_asset 폴더
"""
import json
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
import x8  # noqa: E402

RESX = os.path.join(ROOT, "results8", "main_x")


def load(name):
    with open(os.path.join(RESX, name), encoding="utf-8") as f:
        return json.load(f)


def maxdiff(a, b):
    """두 중첩 사전에서 숫자 칸의 최대 절대 차이와 비교한 칸 수."""
    if isinstance(a, dict):
        m, k = 0.0, 0
        for key in a:
            if key in b:
                mm, kk = maxdiff(a[key], b[key])
                m, k = max(m, mm), k + kk
        return m, k
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)), 1
    return 0.0, 0


t0 = time.time()
P, incl, excl = x8.build()
syms = list(incl)
print("[1] 포함·제외(MIN_MONTHS =", x8.MIN_MONTHS, ")")
print("    포함:", " ".join(f"{s}({len(incl[s])})" for s in syms))
print("    제외:", excl)

# 얇은 달 규칙이 실제로 자른 곳
print("[2] 얇은 달(일 종가 20개 미만 또는 공백 3일 초과) 뒤 첫 정상 달")
for sym, k in x8.COINS:
    M = x8.D.month_end(x8.D.kraken(k)).loc[:x8.END]
    bad = M[(M["n_days"] < 20) | (M["max_gap"] > 3)]
    last = str(bad.index[-1]) if len(bad) else "-"
    print(f"    {sym:4s} 첫 월말 {M.index[0]}  얇은 달 {len(bad):2d}개, 마지막 {last}")

# run_coins 본문(쓰기 제외)
rows = {}
for k, (nm, col) in enumerate((("BTC", "BTC"), ("ETH", "ETH"))):
    d = P.dropna(subset=["US_EQ", "US_BOND", col]).loc[x8.FROZEN_START[nm]:]
    d = d.dropna(subset=["BTC"])
    Z = np.column_stack([d["US_EQ"], d["US_BOND"], d[col], d["BTC"]]).astype(float)
    rows[nm] = {"own": x8.summarize(Z, k), "start": str(d.index[0])}
for k, sym in enumerate(syms):
    r = incl[sym]
    d = P.loc[r.index]
    Z = np.column_stack([d["US_EQ"], d["US_BOND"], r.to_numpy(), d["BTC"]]).astype(float)
    Zb = np.column_stack([d["US_EQ"], d["US_BOND"], d["BTC"], d["BTC"]]).astype(float)
    rows[sym] = {"own": x8.summarize(Z, 10 + k),
                 "btc_same_months": x8.summarize(Zb, 10 + k), "start": str(r.index[0])}
com = None
for sym in syms:
    com = incl[sym].index if com is None else com.intersection(incl[sym].index)
d = P.loc[com]
M = np.column_stack([incl[s].loc[com].to_numpy() for s in syms])
basket = M.mean(1)
Zk = np.column_stack([d["US_EQ"], d["US_BOND"], basket, d["BTC"]]).astype(float)
Zb = np.column_stack([d["US_EQ"], d["US_BOND"], d["BTC"], d["BTC"]]).astype(float)
bk = {"own": x8.summarize(Zk, 30), "btc_same_months": x8.summarize(Zb, 30)}

X = load("X_coins.json")
m1, k1 = maxdiff(rows, X["rows"])
m2, k2 = maxdiff(bk, X["basket"])
print("[3] X_coins.json 대조: 칸", k1 + k2, "최대 차이", f"{max(m1, m2):.2e}")
print("    공통 창", str(com[0]), str(com[-1]), len(com), "저장", X["common_window"])

print("[4] 코인 줄(자기 달) | 같은 달 비트코인   단위: 변동성·성장 %, 몫 %")
print("    코인  개월  변동성  성장  60/40상관  몫5%[95% 범위]   | BTC변동  BTC성장  BTC몫")
for s in ["BTC", "ETH"] + syms:
    o = rows[s]["own"]
    sh = o["share5"]
    line = (f"    {s:4s} {o['n']:4d} {o['vol']['est']*100:7.1f} {o['geo']['est']*100:6.1f}"
            f" {o['corr_6040']['est']:8.2f}   {sh['est']*100:4.1f} [{sh['lo']*100:4.1f},"
            f" {sh['hi']*100:4.1f}]")
    if "btc_same_months" in rows[s]:
        b = rows[s]["btc_same_months"]
        line += (f"  | {b['vol']['est']*100:6.1f} {b['geo']['est']*100:7.1f}"
                 f" {b['share5']['est']*100:6.1f}")
    print(line)
o, b = bk["own"], bk["btc_same_months"]
print(f"    바구니 {o['n']}개월: 몫 {o['share5']['est']*100:.1f}%"
      f" [{o['share5']['lo']*100:.1f}, {o['share5']['hi']*100:.1f}],"
      f" 같은 달 BTC {b['share5']['est']*100:.1f}%")
low = sum(rows[s]["own"]["geo"]["est"] < rows[s]["btc_same_months"]["geo"]["est"]
          for s in syms)
print("    같은 달 BTC 보다 성장이 낮은 코인:", low, "/", len(syms))

print("[5] 낙폭·절반 상관(단위 %, 상관은 앞 절반->뒤 절반)")
print("    코인 최대낙폭 최악12 최대월   60/40상관     BTC상관")
for s in syms:
    o = rows[s]["own"]
    print(f"    {s:4s} {o['max_drawdown']*100:7.1f} {o['worst12']*100:6.1f}"
          f" {o['max_month']*100:6.1f}   {o['half1_corr_6040']:.2f}"
          f"->{o['half2_corr_6040']:.2f}"
          f"   {o['half1_corr_btc']:.2f}->{o['half2_corr_btc']:.2f}")

# 사이트 추가 상자(T-C)의 위험 배수 = 공통 창 77개월에서 몫5% / 0.05 인지 확인
tc = load("X_tc.json")["levels"]["rm"]
print("[6] 공통 창 위험 배수(몫 ÷ 0.05) 대 X_tc.json")
dcom = P.loc[com]
worst = 0.0
for s in ["ETH"] + syms:
    c = dcom["ETH"].to_numpy() if s == "ETH" else incl[s].loc[com].to_numpy()
    Z = np.column_stack([dcom["US_EQ"], dcom["US_BOND"], c, dcom["BTC"]]).astype(float)
    rm = x8.stat_vec(Z)[4] / x8.W5
    worst = max(worst, abs(rm - tc[s]))
    print(f"    {s:4s} 계산 {rm:6.2f}  저장 {tc[s]:6.2f}")
print("    최대 차이", f"{worst:.2e}")
print("[7] 실행 시간", f"{time.time() - t0:.1f}초")
