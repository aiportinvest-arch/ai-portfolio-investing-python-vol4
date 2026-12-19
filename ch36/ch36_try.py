"""36장 직접 해 볼 것: 현지 통화로 세면 비트코인의 변동성이 얼마나 달라지나.

표준 라이브러리만 쓴다. 파일을 읽지 않는다.
(1) 엔화 환산 한 달 손계산: (1 + 0.10) x (1 - 0.02) - 1 = 7.8%.
(2) ke8.vol_diff 를 한 통화로 옮긴다: (현지 통화 연 변동성 - 달러 연 변동성).
(3) 가상 자료(정규분포로 만든 125개월, 실제 시장 자료 아님)에서
    비트코인과 환율 변화의 상관, 환율 변동의 크기를 바꿔 차이를 본다.
(4) 근사식 sd_local^2 = sd_b^2 + sd_f^2 + 2 rho sd_b sd_f 와 견준다.
"""
import math
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")

print(f"(1) 달러 +10%, 엔 2% 강세(엔/달러 -2%) -> 엔화 수익 {(1.10) * (1 - 0.02) - 1:.1%}")


def sd(x):
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def vol_diff1(b, f):
    """ke8.vol_diff 를 한 통화로 옮김. b, f: 월 수익·환율 변화 목록."""
    local = [(1 + bi) * (1 + fi) - 1 for bi, fi in zip(b, f)]
    return (sd(local) - sd(b)) * math.sqrt(12.0)


rng = random.Random(20261008)
N = 125
z1 = [rng.gauss(0, 1) for _ in range(N)]
z2 = [rng.gauss(0, 1) for _ in range(N)]
b = [0.04 + 0.21 * z for z in z1]
print(f"\n(2)(3) 가상 125개월, 비트코인 달러 연 변동성 {sd(b) * math.sqrt(12):.1%}")
print("   환율 월 변동  상관   차이(%포인트)  근사식")
for sf in (0.025, 0.10):
    for rho in (-0.4, -0.2, 0.0, 0.2, 0.4):
        f = [sf * (rho * a + math.sqrt(1 - rho * rho) * c) for a, c in zip(z1, z2)]
        d = vol_diff1(b, f) * 100
        sb, s_f = sd(b), sd(f)
        r = sum((x - sum(b) / N) * (y - sum(f) / N) for x, y in zip(b, f)) / (N - 1) / sb / s_f
        approx = (math.sqrt(sb * sb + s_f * s_f + 2 * r * sb * s_f) - sb) * math.sqrt(12) * 100
        print(f"   {sf:6.1%}       {rho:+.1f}   {d:+7.2f}        {approx:+7.2f}")
print("   잣대는 ±2%포인트")
