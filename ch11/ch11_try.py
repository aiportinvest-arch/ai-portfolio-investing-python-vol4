"""11장 직접 해 볼 것: 아르헨티나 창 계산(latam8.py:158-166)을 가상 자료(합성)에 적용한다.

표준 라이브러리만 쓴다. 환율·물가·금리는 가상 자료(합성)(115개월)이며 실제 아르헨티나 자료가 아니다.
월 물가 상승 3.5% 안팎, 환율은 물가를 조금 덜 따라가다 가끔 한 번에 뛴다(평가절하), 금리는 물가보다 조금 낮게 따라간다.
"""

import random
import statistics
import sys

H = [12, 36]
LOSS = [0.0, 0.10]
COST = [0.005, 0.03]


def synth(rng, n=115):
    fx, cpi, bad = [15.0], [100.0], []
    for t in range(n):
        infl = max(rng.gauss(0.035, 0.015), 0.0)
        jump = 0.5 if rng.random() < 0.03 else 0.0  # 달마다 3% 확률로 50% 평가절하
        fx.append(fx[-1] * (1 + infl - 0.008 + rng.gauss(0, 0.02) + jump))
        cpi.append(cpi[-1] * (1 + infl))
        bad.append(
            max((infl - 0.004) * 12 * 100 + rng.gauss(0, 3), 5.0)
        )  # 연 %, 물가보다 조금 낮게
    bad.append(bad[-1])
    return fx[:n], cpi[:n], bad[:n]


def cell(fx, cpi, bad, h, L, c):
    R_dep, R_stb, R_cash = [], [], []
    n = len(fx)
    for s in range(0, n - h):
        if s == 0:
            continue
        e = s + h
        infl = cpi[e] / cpi[s]
        dep = 1.0
        for k in range(s, e):
            dep *= 1 + bad[k] / 100.0 / 12.0
        dep /= infl
        cash = fx[e] / fx[s] / infl
        stb = (1 - c) ** 2 * (1 - L) * fx[e] / fx[s] / infl
        R_dep.append(dep - 1)
        R_stb.append(stb - 1)
        R_cash.append(cash - 1)
    share = lambda a, b: sum(1 for x, y in zip(a, b) if x > y) / len(a)
    return (
        len(R_dep),
        sum(1 for x in R_dep if x < 0) / len(R_dep),
        share(R_stb, R_dep),
        share(R_cash, R_dep),
        statistics.median(R_dep),
    )


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print("손계산(latam8.tests 의 사례): 물가 2배, 환율 2배, 비용·손실 0, 금리 0")
    print(
        f"  스테이블코인 실질 {(1 - 0) ** 2 * (1 - 0) * 2 / 1 / 2 - 1:+.0%}, 금리 0"
        f" 예금 실질 {1 / 2 - 1:+.0%}"
    )
    fx, cpi, bad = synth(random.Random(20261008))
    print(
        f"가상 자료(합성) 115개월: 물가 {cpi[-1] / cpi[0]:.0f}배, 환율 {fx[-1] / fx[0]:.0f}배"
    )
    print("보유  손실  비용   창 수  예금 실질<0  스테이블>예금  현금>예금  예금 중앙")
    for h in H:
        for L in LOSS:
            for c in COST:
                n, neg, sb, cb, med = cell(fx, cpi, bad, h, L, c)
                print(
                    f"{h:>3}  {L * 100:4.0f}%  {c * 100:4.1f}%  {n:>5} "
                    f" {neg * 100:9.1f}%  {sb * 100:11.1f}%  {cb * 100:8.1f}% "
                    f" {med * 100:7.1f}%"
                )
    print(
        "손익분기: 현금이 예금보다 1/((1-c)^2 (1-L)) 배 넘게 벌어야 스테이블코인이 이긴다"
    )
    for L in LOSS:
        for c in COST:
            print(
                f"  c={c * 100:.1f}%, L={L * 100:.0f}% →"
                f" {1 / ((1 - c) ** 2 * (1 - L)):.4f}배"
            )


if __name__ == "__main__":
    main()
