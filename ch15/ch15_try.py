"""15장 직접 해 볼 것: 숫자 세 개(60/40 연 변동성, 비트코인 연 변동성, 둘의 상관)로
비중별 변동성 변화와 최소분산 비중을 손으로 계산한다.

표준 라이브러리만 쓴다. [1]~[3]의 세 숫자는 원래 책의 저장 결과에서 옮긴 값이다.
[4]는 가상 자료(정규분포 난수)로 142개월 상관의 표본 오차를 본다.
"""

import math
import random
import statistics as st
import sys

sys.stdout.reconfigure(encoding="utf-8")  # python -I 로 돌려도 출력이 UTF-8 이 되게

SB, SC, RHO = 0.0934, 0.7191, 0.3094      # 60/40, 비트코인 연 변동성, 상관
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]


def port_vol(w, sb=SB, sc=SC, rho=RHO):
    """(1-w)·60/40 + w·비트코인 의 연 변동성(매달 같은 비중)."""
    v = (1 - w) ** 2 * sb ** 2 + w ** 2 * sc ** 2 + 2 * w * (1 - w) * rho * sb * sc
    return math.sqrt(v)


def mv_weight(sb=SB, sc=SC, rho=RHO):
    cv = rho * sb * sc
    return (sb ** 2 - cv) / (sb ** 2 + sc ** 2 - 2 * cv)


def corr(x, y):
    mx, my = st.mean(x), st.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def main():
    print(f"[1] 숫자 세 개: σ(60/40) {SB}, σ(비트코인) {SC} ({SC / SB:.2f}배), 상관 {RHO}")
    print("    비중    포트폴리오 변동성   60/40 대비 변화")
    for w in W8:
        chg = (port_vol(w) - SB) * 100
        print(f"    {w * 100:5.1f}%   {port_vol(w):.4f}             {chg:+.2f}%p")

    print("\n[2] 최소분산 비중")
    print(f"    상관 {RHO}: {mv_weight() * 100:+.2f}%")
    print(f"    상관 0   : {mv_weight(rho=0) * 100:+.2f}%")
    print(f"    작은 비중이 변동성을 낮추려면 상관 < σ(60/40)/σ(비트코인) = {SB / SC:.3f}")

    print("\n[3] 5% 비중의 변동성 변화가 상관에 따라 어떻게 바뀌나")
    for rho in (-0.3, 0.0, 0.1, 0.13, 0.2, 0.3094, 0.5, 1.0):
        print(f"    상관 {rho:+.4f}: {(port_vol(0.05, rho=rho) - SB) * 100:+.2f}%p")

    print("\n[4] 가상 자료: 참 상관 0.31 인 142개월 표본을 2,000번 뽑으면 표본 상관은")
    rng = random.Random(15)
    sm, sc_m = SB / math.sqrt(12), SC / math.sqrt(12)
    rs = []
    for _ in range(2000):
        x, y = [], []
        for _ in range(142):
            z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
            x.append(sm * z1)
            y.append(sc_m * (RHO * z1 + math.sqrt(1 - RHO ** 2) * z2))
        rs.append(corr(x, y))
    rs.sort()
    print(f"    평균 {st.mean(rs):.3f}, 2.5%~97.5% [{rs[50]:.3f}, {rs[1949]:.3f}]"
          f" (정규분포 가정, 두꺼운 꼬리 없음)")


if __name__ == "__main__":
    main()
