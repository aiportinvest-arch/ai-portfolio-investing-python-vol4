"""10장 직접 해 볼 것: FIFO 로트 장부와 12월 상계를 작은 숫자로 따라가고, tax8.tax_path 를 순수 파이썬으로 옮겨 돌린다.

표준 라이브러리만 쓴다. 2부의 월 수익은 가상 자료(합성)(정규분포 142개월)이며 실제 시장 자료가 아니다.
"""

import random
import sys

REGIMES = {
    "T0": (0.0, 0.0),
    "T1": (0.15, 0.24),
    "T2": (0.238, 0.408),
}  # (장기, 단기) — tax8.py:12
RULES = {"M": 0, "Q": 1, "A": 2, "BAND50": 3, "BH": 6}  # tax8.py:150 의 rmap


def sell(lots, head, value, t, gains):
    """tax8._sell: 오래된 로트부터 value 만큼 판다. 로트 = [현재 가치, 취득원가, 매수 달]. gains[0]=단기, [1]=장기."""
    need, h = value, head
    while need > 1e-15 and h < len(lots):
        a = lots[h][0]
        if a <= 1e-18:
            h += 1
            continue
        take = a if a <= need else need
        bas = lots[h][1] * take / a
        gains[1 if t - lots[h][2] >= 12 else 0] += take - bas
        lots[h][0] -= take
        lots[h][1] -= bas
        need -= take
        if lots[h][0] <= 1e-18:
            h += 1
    return h


def december(gains, carry, lt, st):
    """tax8.py:101-113: 올해 실현 손익 상계 → 이월 → 세금. (세금, 새 이월) 을 돌려준다."""
    sg, lg = gains[0], gains[1] + carry
    if sg < 0 and lg > 0:
        x = min(-sg, lg)
        sg += x
        lg -= x
    elif lg < 0 and sg > 0:
        x = min(-lg, sg)
        lg += x
        sg -= x
    carry = min(sg, 0.0) + min(lg, 0.0) if (sg < 0 or lg < 0) else 0.0
    return st * max(sg, 0.0) + lt * max(lg, 0.0), carry


def part1():
    print("1부: 손으로 따라가는 로트 장부")
    lots = [[100.0, 100.0, 0]]  # 0월에 100 매수
    for l in lots:
        l[0] *= 1.5  # 6월까지 50% 상승 → 150
    lots.append([50.0, 50.0, 6])  # 6월에 50 추가 매수
    for l in lots:
        l[0] *= 0.8  # 11월까지 20% 하락 → 120, 40
    gains = [0.0, 0.0]
    head = sell(lots, 0, 130.0, 11, gains)  # 11월(12월 말)에 130 매도
    print(
        "  1년차 실현:",
        {"ST": round(gains[0], 2), "LT": round(gains[1], 2)},
        "남은 로트:",
        [[round(a, 2), round(b, 2), m] for a, b, m in lots[head:]],
    )
    for k, (lt, st) in REGIMES.items():
        tax, carry = december(gains, 0.0, lt, st)
        print(f"  {k}: 세금 {tax:.2f}, 이월 손실 {carry:.2f}")
    lt, st = REGIMES["T2"]
    tax, carry = december([-15.0, 10.0], 0.0, lt, st)
    print(f"  T2, 단기 -15·장기 +10 인 해 → 세금 {tax:.2f}, 이월 {carry:.2f}")
    tax, carry = december([0.0, 8.0], carry, lt, st)
    print(f"  T2, 다음 해 장기 +8 → 세금 {tax:.3f}, 이월 {carry:.2f}")


def tax_path(X, w, rule, prm, lt, st):
    """tax8.tax_path(tax8.py:42-135)를 줄 순서대로 옮김. 반환: 세후 연 성장률."""
    n = len(X)
    tgt = [0.6 * (1 - w), 0.4 * (1 - w), w]
    cst = [0.0002, 0.0002, 0.002]
    c0 = sum(tgt[a] * cst[a] for a in range(3))
    lots = [
        [[tgt[a] * (1 - c0), tgt[a] * (1 - c0), 0]] if tgt[a] > 0 else []
        for a in range(3)
    ]
    head = [0, 0, 0]
    gains, carry = [0.0, 0.0], 0.0
    for t in range(n):
        m = t % 12
        for a in range(3):
            for l in lots[a][head[a] :]:
                l[0] *= 1 + X[t][a]
        hv = [sum(l[0] for l in lots[a][head[a] :]) for a in range(3)]
        V = sum(hv)
        full = rule == 0 or (rule == 1 and m % 3 == 2) or (rule == 2 and m == 11)
        if rule == 3 and w > 0:
            cw = hv[2] / V
            full = cw < (1 - prm) * w or cw > (1 + prm) * w
        if full:
            buys, cost = [0.0, 0.0, 0.0], 0.0
            for a in range(3):
                dlt = tgt[a] * V - hv[a]
                cost += abs(dlt) * cst[a]
                if dlt < 0:
                    head[a] = sell(lots[a], head[a], -dlt, t, gains)
                else:
                    buys[a] = dlt
            tb = sum(buys)
            for a in range(3):
                if buys[a] > 0:
                    v = buys[a] - cost * buys[a] / tb
                    lots[a].append([v, v, t])
        if m == 11 and (lt > 0 or st > 0):
            tax, carry = december(gains, carry, lt, st)
            gains[0] = gains[1] = 0.0
            if tax > 0:
                hv2 = [sum(l[0] for l in lots[a][head[a] :]) for a in range(3)]
                V2 = sum(hv2)
                for a in range(3):
                    if hv2[a] > 0:
                        head[a] = sell(lots[a], head[a], tax * hv2[a] / V2, t, gains)
    V = 0.0
    for a in range(3):
        for l in lots[a][head[a] :]:
            V += l[0]
            gains[1] += l[0] - l[1]
    if lt > 0 or st > 0:
        V -= lt * max(gains[0] + gains[1] + carry, 0.0)
    return V ** (12.0 / n) - 1


def part2():
    rng = random.Random(20261008)
    X = [
        (
            rng.gauss(0.008, 0.043),
            rng.gauss(0.003, 0.020),
            max(rng.gauss(0.040, 0.220), -0.9),
        )
        for _ in range(142)
    ]
    print(
        "2부: 가상 자료(합성) 142개월 한 경로, 비트코인 5% 더한 60/40 − 60/40 의 세후 연"
        " 성장률 차(%포인트)"
    )
    print("  체제     " + "".join(f"{r:>9}" for r in RULES))
    for k, (lt, st) in REGIMES.items():
        row = []
        for r, code in RULES.items():
            d = tax_path(X, 0.05, code, 0.5, lt, st) - tax_path(
                X, 0.0, code, 0.5, lt, st
            )
            row.append(d * 100)
        print(f"  {k:<7}" + "".join(f"{v:9.2f}" for v in row))
    print("  60/40 혼자의 세후 연 성장률(%):")
    for k, (lt, st) in REGIMES.items():
        print(
            f"  {k:<7}"
            + "".join(
                f"{tax_path(X, 0.0, c, 0.5, lt, st) * 100:9.2f}" for c in RULES.values()
            )
        )
    same = tax_path(X, 0.0, 3, 0.5, 0.238, 0.408) == tax_path(
        X, 0.0, 6, 0.5, 0.238, 0.408
    )
    print("  w=0 에서 BAND50 과 BH 가 같은가:", same)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    part1()
    part2()
