"""4장 직접 해 볼 것: core8.path_ret 의 규칙 부분을 표준 라이브러리로 옮겨 가상 자료에 돌린다.

표준 라이브러리만. 파일·네트워크를 쓰지 않는다. 자료는 가상 자료(합성) 130개월이고
실제 성과가 아니다. 목표 비중 5%, 비용은 엔진과 같다(암호자산 0.20%, 주식·채권 0.02%).
"""
import math
import random
import statistics as st

CCOST, TCOST = 0.002, 0.0002
RULES = {"Q": 1, "M": 0, "A": 2, "BAND25": 3, "BAND50": 3, "CAP150": 4, "VOLT": 5, "BH": 6}
PRM = {"BAND25": 0.25, "BAND50": 0.50, "CAP150": 1.5}

rng = random.Random(4)
N = 130
X, CAL = [], []
for t in range(N):
    z1, z2, z3 = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
    vol_c = 0.25 if (t // 24) % 2 == 0 else 0.12          # 가상 비트코인: 거친 해와 잔잔한 해
    X.append((0.007 + 0.042 * z1, 0.002 + 0.018 * z2, 0.0012,
              0.03 + vol_c * (0.3 * z1 + math.sqrt(0.91) * z3)))
    CAL.append(t % 12)                                    # 0 = 1월


def path(rule, prm, w=0.05):
    """엔진 path_ret 를 줄여 옮긴 것(이더 열 없음). 월 수익, 거래 횟수, 비용 합, 월말 비중."""
    te, tb, wc = 0.6 * (1 - w), 0.4 * (1 - w), w
    c0 = (te + tb) * TCOST + wc * CCOST
    h = [te * (1 - c0), tb * (1 - c0), wc * (1 - c0)]
    V, V0, ring, nr = sum(h), 1.0, [0.0] * 12, 0
    out, trades, costs, wts = [], 0, c0, []
    for t in range(N):
        r, m = X[t], CAL[t]
        cb = h[2]
        h = [h[0] * (1 + r[0]), h[1] * (1 + r[1]), h[2] * (1 + r[3])]
        V = sum(h)
        if cb > 0:
            ring[nr % 12] = h[2] / cb - 1
            nr += 1
        full = False
        if rule == 0:
            full = True
        elif rule in (1, 5):
            full = m % 3 == 2
        elif rule == 2:
            full = m == 11
        elif rule == 3:
            full = not (1 - prm) * wc <= h[2] / V <= (1 + prm) * wc
        elif rule == 4:
            if m == 11:
                full = True
            elif h[2] / V > prm * wc:                     # 넘친 만큼만 팔아 60/40 에 비율대로
                ex = h[2] - wc * V
                a0 = h[0] / (h[0] + h[1])
                cost = ex * (CCOST + TCOST)
                h = [h[0] + ex * a0, h[1] + ex * (1 - a0), h[2] - ex]
                h = [x * (V - cost) / V for x in h]
                V -= cost; trades += 1; costs += cost
        if full:
            k = 1.0
            if rule == 5 and nr >= 12:
                vol = st.stdev(ring) * math.sqrt(12)
                if vol > 0.6:
                    k = 0.6 / vol
            wct = wc * k
            fe = (1 - wct) / (1 - wc)
            n = [te * fe * V, tb * fe * V, wct * V]
            cost = (abs(n[0] - h[0]) + abs(n[1] - h[1])) * TCOST + abs(n[2] - h[2]) * CCOST
            h = [x * (V - cost) / V for x in n]
            V -= cost; trades += 1; costs += cost
        out.append(V / V0 - 1)
        V0 = V
        wts.append(h[2] / V)
    return out, trades, costs, wts


def sharpe(rets, warm=12):
    ex = [a - X[t][2] for t, a in enumerate(rets) if t >= warm]
    return st.mean(ex) / st.stdev(ex) * math.sqrt(12)


base = sharpe(path(1, 0.0)[0])
print("가상 자료(합성) 130개월, 목표 비중 5%. 샤프는 13개월째부터(엔진의 warm=12)")
print("규칙     거래 횟수  비용 합(%)  월말 최대  2배 넘은 달  샤프   Q 대비")
for nm, code in RULES.items():
    rets, n, cst, wts = path(code, PRM.get(nm, 0.0))
    s = sharpe(rets)
    over = sum(x > 0.10 for x in wts)
    print(f"{nm:8s}{n:8d}{cst * 100:11.3f}{max(wts):10.1%}{over:10d}"
          f"{s:9.3f}{s - base:+8.3f}")
