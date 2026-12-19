"""3장 직접 해 볼 것: 두 자산 공식으로 위험 배수를 만들고, 저장값으로 판정을 다시 낸다.

표준 라이브러리만. 파일·네트워크를 쓰지 않는다.
(1) 비트코인과 60/40 의 연 변동성·상관(ch03_real.py 가 실제 자료에서 잰 값을 옮겨 적음)으로
    위험 배수 m(w) = cov(c, P) / var(P) 를 비중 여덟 개에서 계산한다.
(2) 저장된 d(= m - 2)·s 와 가족 임계값 c 로 구간과 라벨을 다시 계산한다.
(3) 가상 자료(합성) 120개월로 오일러 분해의 합이 1 이 되는지, 배수와 변동성 비율이 다른지 본다.
"""
import math
import random
import statistics as st

# ---------------------------------------------------------------- (1) 두 자산 공식
SC, S0, RHO = 0.7191, 0.0934, 0.3094   # 비트코인·60/40 연 변동성, 상관 (S1_BTC, 142개월)
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]


def multiple(w, sc=SC, s0=S0, rho=RHO):
    """P = (1-w)·60/40 + w·BTC 일 때 cov(c, P) / var(P)."""
    cov_cp = (1 - w) * rho * sc * s0 + w * sc * sc
    var_p = (1 - w) ** 2 * s0 * s0 + 2 * w * (1 - w) * rho * sc * s0 + (w * sc) ** 2
    return cov_cp / var_p


print("(1) 두 자산 공식: 비트코인 연 변동성 %.3f, 60/40 %.3f, 상관 %.3f" % (SC, S0, RHO))
print("    비중    배수   위험 몫(=비중x배수)")
for w in W8:
    m = multiple(w)
    print(f"    {w:5.1%}  {m:5.2f}   {w * m:6.1%}")
peak = max((multiple(k / 1000), k / 1000) for k in range(1, 400))
print("    배수가 가장 큰 비중: %.1f%% (배수 %.2f)" % (peak[1] * 100, peak[0]))

# ---------------------------------------------------------------- (2) 저장값으로 판정
C_FAM, SESOI = 2.44107, 0.5      # 저장된 가족 임계값(S1_BTC), 잣대
SAVED = {  # 칸: (d, s) — results8/main/Q3/S1_BTC/*.json 에서 옮겨 적음
    "w0.5": (0.62713, 0.43054), "w1": (0.85677, 0.42271), "w2": (1.26740, 0.44464),
    "w3": (1.60987, 0.48951), "w5": (2.09360, 0.56159), "w7.5": (2.37613, 0.56941),
    "w10": (2.40730, 0.51601), "w15": (2.09841, 0.36708),
}
print()
print("(2) 저장값으로 다시 계산한 판정 (d = 배수 - 2, c = %.3f, 잣대 ±%.1f)" % (C_FAM, SESOI))
print("    칸      배수    lo(d)   hi(d)  라벨  아래 끝 - 잣대")
for k, (d, s) in SAVED.items():
    lo, hi = d - C_FAM * s, d + C_FAM * s
    lab = (1 if d > 0 else -1) if abs(d) - C_FAM * s >= SESOI else 0
    print(f"    {k:6s}{d + 2:6.2f}  {lo:+6.2f}  {hi:+6.2f}  {lab:3d}   {lo - SESOI:+6.3f}")

# ---------------------------------------------------------------- (3) 가상 자료
rng = random.Random(3)
N = 120
eq, bd, bt = [], [], []
for _ in range(N):
    z1, z2, z3 = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
    eq.append(0.007 + 0.042 * z1)
    bd.append(0.002 + 0.018 * z2)
    bt.append(0.03 + 0.20 * (0.3 * z1 + math.sqrt(0.91) * z3))


def cov(a, b):
    ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (len(a) - 1)


w = 0.05
P = [(1 - w) * (0.6 * e + 0.4 * b) + w * c for e, b, c in zip(eq, bd, bt)]
vp = cov(P, P)
share_e = (1 - w) * 0.6 * cov(eq, P) / vp
share_b = (1 - w) * 0.4 * cov(bd, P) / vp
share_c = w * cov(bt, P) / vp
P0 = [0.6 * e + 0.4 * b for e, b in zip(eq, bd)]
print()
print("(3) 가상 자료(합성) 120개월, 비트코인 5%")
print(f"    분산 몫: 주식 {share_e:.3f}  채권 {share_b:.3f}  비트코인 {share_c:.3f}"
      f"  합 {share_e + share_b + share_c:.3f}")
print(f"    비트코인 배수 {share_c / w:.2f}  /  60/40 대비 변동성 비율"
      f" {math.sqrt(vp / cov(P0, P0)):.3f}")
