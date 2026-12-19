"""17장 직접 해 볼 것: ce8.py 의 port_ret, logG, ce, wstar, v7_one 과
core8.judge 를 순수 파이썬으로 옮김.

표준 라이브러리만 쓴다. 월 수익은 가상 자료(정규분포로 만든 142개월)이며
실제 시장 자료가 아니다. 비트코인 열은 주식과 상관 0.3, 월 평균 3.5%,
월 표준편차 20%로 만들고 -80% 아래는 자른다.
"""
import math
import random
import statistics

SEED = 17
N = 142
CO, CC = 0.0002, 0.002   # 주식·채권 편도 0.02%, 비트코인 편도 0.2%
YARD = 0.0025
GAMMAS = [0.5, 1.0, 2.0, 4.0, 6.5, 10.0]
W5 = [0.01, 0.03, 0.05, 0.10, 0.15]


def synth(rng):
    rows = []
    for _ in range(N):
        z1, z2, z3 = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
        eq = 0.009 + 0.042 * z1
        bd = 0.002 + 0.018 * z2
        mix = 0.3 * z1 + math.sqrt(1 - 0.09) * z3
        bt = max(0.035 + 0.20 * mix, -0.8)
        rows.append((eq, bd, bt))
    return rows


def port_ret(X, w):
    """매달 목표 비중으로 되돌리고, 지난달 말 표류한 비중과의 차이에 비용."""
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    out, pe, pb, pc = [], 0.0, 0.0, 0.0   # 첫 달 이전 비중 0 -> 첫 매수 비용
    for e, b, c in X:
        gross = te * e + tb * b + tc * c
        cost = CO * (abs(te - pe) + abs(tb - pb)) + CC * abs(tc - pc)
        out.append(gross - cost)
        g1 = 1 + gross
        pe, pb, pc = te * (1 + e) / g1, tb * (1 + b) / g1, tc * (1 + c) / g1
    return out


def logG(r):
    cs = [0.0]
    for x in r:
        cs.append(cs[-1] + math.log1p(x))
    return [cs[i + 12] - cs[i] for i in range(len(r) - 11)]


def ce(lg, g):
    if abs(g - 1.0) < 1e-12:
        return math.expm1(sum(lg) / len(lg))
    a = [(1.0 - g) * x for x in lg]
    m = max(a)
    lse = math.log(sum(math.exp(v - m) for v in a) / len(a)) + m
    return math.expm1(lse / (1.0 - g))


def ce_naive(lg, g):
    s = sum(math.exp((1.0 - g) * x) for x in lg) / len(lg)
    return s ** (1.0 / (1.0 - g)) - 1.0


def sb_index(n, L, rng):
    """정상 부트스트랩 지수 하나: 확률 1/L 로 새 블록, 원 표본에서 순환."""
    out, cur = [], 0
    for t in range(n):
        if t == 0 or rng.random() < 1.0 / L:
            cur = rng.randrange(n)
        else:
            cur = (cur + 1) % n
        out.append(cur)
    return out


def cells(X):
    lgs = {w: logG(port_ret(X, w)) for w in [0.0] + W5}
    return [ce(lgs[w], g) - ce(lgs[0.0], g) for g in GAMMAS for w in W5]


rng = random.Random(SEED)
X = synth(rng)

print("① 손계산: 12개월 수익이 +40% 또는 -30%(반반)인 자산의 CE")
lg2 = [math.log(1.40), math.log(0.70)]
for g in [0.5, 1.0, 1.0001, 2.0, 4.0, 10.0]:
    print(f"   위험회피 {g:<7g} CE = {ce(lg2, g)*100:+6.2f}%")
print("   (산술 평균 +5.00%, 위험회피가 클수록 CE 는 -30% 로 다가감)")

print("② 넘침: ln 총수익 -6(-99.75%)이 섞인 창, 위험회피 150")
lgx = [0.1] * 9 + [-6.0]
try:
    print(f"   그대로 계산: {ce_naive(lgx, 150.0)*100:+.2f}%")
except OverflowError as e:
    print(f"   그대로 계산: OverflowError ({e})")
print(f"   log-sum-exp: {ce(lgx, 150.0)*100:+.2f}%")

print("③ 가상 142개월, 60/40 대비 CE 이득(연 %p)")
d = cells(X)
print("   위험회피 " + "".join(f"  w={w*100:4.1f}%" for w in W5))
for i, g in enumerate(GAMMAS):
    row = d[i * len(W5):(i + 1) * len(W5)]
    print(f"   {g:7g}  " + "".join(f"  {v*100:+7.2f}" for v in row))

print("④ 사후 최적 비중(격자 0~40%, 0.5% 간격)")
grid = [i / 200 for i in range(81)]
lgg = [logG(port_ret(X, w)) for w in grid]
for g in GAMMAS:
    c = [ce(l, g) for l in lgg]
    k = max(range(len(c)), key=c.__getitem__)
    print(f"   위험회피 {g:4g}: w* = {grid[k]*100:4.1f}%  "
          f"(CE {c[k]*100:+.2f}%, 0% 대비 {(c[k]-c[0])*100:+.2f}%p)")

print("⑤ 표본 밖 규칙: 직전 60개월 창으로 비중(0~15%) 고르고 12개월 들기")
wg = [i / 200 for i in range(31)]
R = {w: port_ret(X, w) for w in wg}
L = {w: logG(R[w]) for w in wg}
for g in [2.0, 4.0, 6.5, 10.0]:
    seq, picks, t = [], [], 60
    while t < N:
        best = max(wg, key=lambda w: ce(L[w][t - 60:t - 11], g))
        picks.append(best)
        seq += R[best][t:min(N, t + 12)]
        t += 12
    base = ce(logG(R[0.0][60:]), g)
    oos = ce(logG(seq), g) - base
    f5 = ce(logG(R[0.05][60:]), g) - base
    print(f"   위험회피 {g:4g}: 고른 비중 " + " ".join(f"{p*100:4.1f}" for p in picks))
    print(f"        -> 고른 규칙 {oos*100:+6.2f}, 고정 5% {f5*100:+6.2f} (%p)")

print("⑥ 판정: 부트스트랩 300개, 30칸 max-T 동시 구간, 잣대 ±0.25%p")
B = 300
Db = []
for _ in range(B):
    ix = sb_index(N, 6.0, rng)
    Db.append(cells([X[i] for i in ix]))
m = len(d)
s = [statistics.stdev([row[i] for row in Db]) for i in range(m)]
med = [statistics.median([row[i] for row in Db]) for i in range(m)]
Mx = sorted(max(abs(row[i] - med[i]) / s[i] for i in range(m)) for row in Db)
c = Mx[math.ceil(0.95 * B) - 1]
lab = []
for i in range(m):
    ok = abs(d[i]) - c * s[i] >= YARD
    lab.append((1 if d[i] > 0 else -1) if ok else 0)
print(f"   c = {c:.3f}, 판정 {sum(1 for x in lab if x)}칸 / {m}칸")
print("   (각 칸: 추정[구간 하한], * = 하한이 잣대 0.25 이상)")
for i, g in enumerate(GAMMAS):
    row = []
    for k in range(5):
        j = i * 5 + k
        star = "*" if lab[j] else " "
        row.append(f"{d[j]*100:+5.2f}[{(d[j]-c*s[j])*100:+6.2f}]{star}")
    print(f"   {g:4g} " + "".join(row))
