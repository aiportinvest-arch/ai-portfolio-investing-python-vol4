"""4장 실제 자료로: Q4(규칙 7 x 비중 6 = 42칸)를 원본 함수로 다시 돌린다.

설계가 '보고만' 하기로 한 부가 지표(거래 횟수·회전율·2배 넘은 달·최대 낙폭·CVaR)를
5% 비중에서 잰다.

본 계산과 같은 씨앗 rng_for(4, 0, 0, 0). 파일을 쓰지 않는다. 원본 경로는 DIGITAL_ROOT.
"""
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "engine8")):
    print("원본 엔진이 없으면 out/ 의 출력을 읽으세요. (DIGITAL_ROOT 미설정)")
    sys.exit(0)
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba_cache"))
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np          # noqa: E402
import core8 as C           # noqa: E402
import questions8 as Q      # noqa: E402
import run8 as R            # noqa: E402

p = R.panel()
Xs, cals, dates = {}, {}, {}
for sn in R.SAMPLES:
    Xs[sn], cals[sn], dates[sn] = R.sample(sn, p)
BASE = os.path.join(ROOT_ENV, "results8", "main", "Q4")


def saved(sn, nm):
    with open(os.path.join(BASE, sn, nm + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------- 1. 본 계산 재현
res = R.stats("Q4", Xs, cals, dates, R.B_MAIN, C.rng_for(4, 0, 0, 0))
J, fin = R.labels_for("Q4", res, Xs)
names = res["S1_BTC"][2]
worst = 0.0
for sn, (d, D, nm) in res.items():
    for i, k in enumerate(nm):
        sv = saved(sn, k)
        worst = max(worst, abs(d[i] - sv["d"]), abs(J[sn]["s"][i] - sv["s"]))
print("1) 재현: 표본별 c =", {sn: round(J[sn]["c"], 4) for sn in J})
print(f"   저장값과의 최대 차이 {worst:.1e}")
print("   최종 라벨이 0 이 아닌 칸:", sum(f[0] != 0 for f in fin), "/", len(fin))
d, j = res["S1_BTC"][0], J["S1_BTC"]
lo, hi = d - j["c"] * j["s"], d + j["c"] * j["s"]
print("   규칙    " + "".join(f"{w:>8s}" for w in ("1%", "2%", "3%", "5%", "7.5%", "10%")))
for r in Q.Q4_RULES:
    row = [d[names.index(f"{r}_{Q.wtag(w)}")] for w in Q.W6]
    print(f"   {r:7s}" + "".join(f"{x:+8.3f}" for x in row))
ex0 = [k for i, k in enumerate(names) if hi[i] < 0 or lo[i] > 0]
for k in ex0:
    i = names.index(k)
    print(f"   구간이 0 을 배제한 칸: {k} [{lo[i]:+.4f}, {hi[i]:+.4f}]")

# ---------------------------------------------------------------- 2. 설계 원문의 옛 라벨 규칙
old = [k for i, k in enumerate(names) if j["p_maxT"][i] < 0.05 and abs(d[i]) >= 0.05]
print()
print("2) 옛 규칙(p_maxT < 0.05 이고 |d| >= 0.05)이었다면 라벨이 붙었을 칸:")
for k in old:
    i = names.index(k)
    i2 = res["S2"][2].index(k)
    print(f"   {k}: d {d[i]:+.4f}, p_maxT {j['p_maxT'][i]:.4f};"
          f" S2 d {res['S2'][0][i2]:+.4f}, p_maxT {J['S2']['p_maxT'][i2]:.4f}")


# ---------------------------------------------------------------- 3. 부가 지표(5% 비중)
def replica(X, cal, te, tb, t1, rule, prm, cc=C.CCOST, tc=C.TCOST):
    """path_ret 를 파이썬으로 옮기고 거래·비중을 함께 적는다(이더 열 0)."""
    wc = t1
    c0 = (te + tb) * tc + wc * cc
    h = np.array([te, tb, t1]) * (1 - c0)
    V, V0, ring, nr = h.sum(), 1.0, np.zeros(12), 0
    out, pre, traded, ntr = [], [], [], 0
    for t in range(len(X)):
        r, m = X[t], cal[t]
        cb = h[2]
        h = h * (1 + r[[0, 1, 3]])
        V = h.sum()
        if cb > 0:
            ring[nr % 12] = h[2] / cb - 1
            nr += 1
        pre.append(h[2] / V)
        tv, full = 0.0, False
        if rule == 0:
            full = True
        elif rule in (1, 5):
            full = m % 3 == 2
        elif rule == 2:
            full = m == 11
        elif rule == 3:
            full = h[2] / V < (1 - prm) * wc or h[2] / V > (1 + prm) * wc
        elif rule == 4:
            if m == 11:
                full = True
            elif h[2] / V > prm * wc:
                ex = h[2] - wc * V
                a0 = h[0] / (h[0] + h[1])
                cost = ex * (cc + tc)
                h = h + np.array([ex * a0, ex * (1 - a0), -ex])
                h, V, tv = h * (V - cost) / V, V - cost, 2 * ex
        if full:
            k = 1.0
            if rule == 5 and nr >= 12:
                vol = ring.std(ddof=1) * 12 ** 0.5
                k = 0.6 / vol if vol > 0.6 else 1.0
            fe = (1 - wc * k) / (1 - wc)
            n = np.array([te * fe, tb * fe, t1 * k]) * V
            cost = np.abs(n[:2] - h[:2]).sum() * tc + abs(n[2] - h[2]) * cc
            tv = np.abs(n - h).sum()
            h, V = n * (V - cost) / V, V - cost
        ntr += tv > 0
        traded.append(tv / V)
        out.append(V / V0 - 1)
        V0 = V
    return np.array(out), np.array(pre), np.array(traded), ntr


X, cal = Xs["S1_BTC"], cals["S1_BTC"]
print()
print("3) 5% 비중, S1_BTC 원 순서, 2015-09부터. 회전율 = 연 거래액 ÷ 가치")
print("   규칙     거래  회전율  거래 전 최대  2배 넘은 달  최대 낙폭  CVaR5%")
gap = 0.0
for r in ["Q"] + Q.Q4_RULES:
    row = C.port_row(0.95, 0.05, 0, r)
    eng = np.empty(len(X))
    C.path_ret(X, np.arange(len(X)), cal, *row[:4], int(row[4]), row[5], row[6],
               C.TCOST, eng)
    ret, pre, tr, n = replica(X, cal, row[0], row[1], row[2], int(row[4]), row[5])
    s = slice(12, None)
    wealth = np.cumprod(1 + ret[s])
    mdd = (wealth / np.maximum.accumulate(wealth) - 1).min()
    q = np.sort(ret[s])[: max(1, int(0.05 * len(ret[s])))]
    turn = tr[s].sum() / (len(X) - 12) * 12
    gap = max(gap, np.abs(ret - eng).max())
    print(f"   {r:7s}{n:5d}{turn:8.3f}{pre.max():12.1%}{(pre[s] > 0.10).mean():12.1%}"
          f"{mdd:11.1%}{q.mean():8.2%}")
print(f"   (파이썬 복제와 엔진 path_ret 의 월 수익 차이: 최대 {gap:.1e})")
