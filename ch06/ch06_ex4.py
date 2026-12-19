"""6장 연습문제 4: ch06_try.py 와 같되 보유 신호에 그 달 말 가격 px[t + 1] 을 쓴다(일부러 넣은 미래 정보 누출).

자료는 합성이다(추세가 전혀 없는 독립 월 수익, 난수 씨앗 고정). 실제 비트코인 가격이 아니다.
"""

import math
import random
import sys
from datetime import date

sys.stdout.reconfigure(encoding="utf-8")
random.seed(20261008)
N, WARM, B, COST, SESOI = 142, 12, 999, 0.002, 0.10
r = [
    random.gauss(0.03, 0.20) for _ in range(N)
]  # 추세 없음: 지난달이 다음 달을 알려 주지 않는다
tb = [0.0015] * N


def sharpe(rp, a, b):
    """questions8._sh: 단기채 초과 수익의 연율 샤프(표본 표준편차)."""
    ex = [rp[t] - tb[t] for t in range(a, b)]
    mu = sum(ex) / len(ex)
    sd = math.sqrt(sum((e - mu) ** 2 for e in ex) / (len(ex) - 1))
    return mu / sd * math.sqrt(12) if sd > 0 else float("nan")


def rule_pos(kind, L):
    """잘못된 판: 위치 t 의 보유를 t 달 말 가격(그 달 수익이 이미 반영됨)으로 정한다."""
    px = [1.0]
    for x in r:
        px.append(px[-1] * (1 + x))
    pos = [0.0] * N
    for t in range(WARM, N):
        if kind == "MA":
            pos[t] = 1.0 if px[t + 1] > sum(px[t + 1 - j] for j in range(L)) / L else 0.0
        else:
            pos[t] = 1.0 if px[t + 1] / px[t + 1 - L] - 1 > 0 else 0.0
    return pos


def timed(pos):
    """questions8._timed: 보유면 자산, 아니면 단기채, 보유가 바뀔 때마다 비용."""
    rp, prev = [0.0] * N, 0.0
    for t in range(WARM, N):
        rp[t] = pos[t] * r[t] + (1 - pos[t]) * tb[t] - COST * abs(pos[t] - prev)
        prev = pos[t]
    return rp


def controls(pos, U):
    """questions8._controls: 규칙의 보유 비율 pi, 전환 확률 p01·p10 을 세고 같은 확률의 무작위 경로 샤프를 잰다."""
    m = N - WARM
    pi = sum(pos[WARM:]) / m
    d0 = sum(1 for t in range(WARM, N - 1) if pos[t] == 0)
    d1 = sum(1 for t in range(WARM, N - 1) if pos[t] == 1)
    n01 = sum(1 for t in range(WARM, N - 1) if pos[t] == 0 and pos[t + 1] == 1)
    n10 = sum(1 for t in range(WARM, N - 1) if pos[t] == 1 and pos[t + 1] == 0)
    p01, p10 = (n01 / d0 if d0 else 0.0), (n10 / d1 if d1 else 0.0)
    out = []
    for u in U:
        st, cp = (1.0 if u[WARM] < pi else 0.0), [0.0] * N
        for t in range(WARM, N):
            if t > WARM:
                if st == 1.0 and u[t] < p10:
                    st = 0.0
                elif st == 0.0 and u[t] < p01:
                    st = 1.0
            cp[t] = st
        out.append(sharpe(timed(cp), WARM, N))
    return pi, p01, p10, out


# 1) 반감기 위상(questions8.phases 를 datetime 으로)
HALV = [date(2012, 11, 1), date(2016, 7, 1), date(2020, 5, 1), date(2024, 4, 1)]


def phase(y, m):
    last = max(h for h in HALV if (h.year, h.month) <= (y, m))
    months = (y - last.year) * 12 + (m - last.month)
    return min(months // 12 + 1, 4)


print(
    "위상 예:",
    "  ".join(
        f"{y}-{m:02d} {phase(y, m)}"
        for y, m in ((2014, 9), (2016, 6), (2016, 7), (2017, 12), (2021, 11), (2026, 6))
    ),
)

# 2) 규칙 8개와 대조군(공통 균등 난수 한 줄기)
rng = random.Random(8)
U = [[rng.random() for _ in range(N)] for _ in range(B)]
bh = sharpe(timed([1.0] * N), WARM, N)
print(f"항상 보유 샤프 {bh:.3f}")
print("규칙     보유비율  p01   p10   규칙 샤프  대조 중앙   d      대조 2.5~97.5%")
d, D, names = [], [], []
for kind in ("MA", "TSMOM"):
    for L in (3, 6, 9, 12):
        pos = rule_pos(kind, L)
        s_rule = sharpe(timed(pos), WARM, N)
        pi, p01, p10, ctl = controls(pos, U)
        cs = sorted(ctl)
        med = cs[B // 2]
        d.append(s_rule - med)
        D.append([x - med for x in ctl])
        names.append(f"{kind}{L}")
        print(
            f"{kind + str(L):8s}  {pi:.2f}   {p01:.2f}  {p10:.2f}   {s_rule:+.3f}    "
            f"{med:+.3f}   {s_rule - med:+.3f}  [{cs[int(0.025 * B)]:+.2f}, "
            f"{cs[int(0.975 * B)]:+.2f}]"
        )

# 3) 판정: 규칙별 표준편차 s, 여덟 규칙 가운데 최대 |D|/s 의 95% 분위 c
s = [math.sqrt(sum(x * x for x in col) / (B - 1)) for col in D]  # D 는 이미 중앙값을 뺐다
mx = sorted(max(abs(D[k][b]) / s[k] for k in range(8)) for b in range(B))
c = mx[math.ceil(0.95 * (B - 1))]
lab = [0 if abs(d[k]) - c * s[k] < SESOI else (1 if d[k] > 0 else -1) for k in range(8)]
print(f"동시 구간 배수 c = {c:.2f}, 라벨 {lab}")
print(
    "책의 저장 값: BTC_MA6 d +0.325 [-0.38, +1.03], c 3.36, 16규칙 모두 라벨 0 / 반감기 1년차 +0.0795 "
    "[-0.029, +0.188]"
)
