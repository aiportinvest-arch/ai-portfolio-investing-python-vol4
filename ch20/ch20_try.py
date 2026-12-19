"""20장 직접 해 볼 것: 5% 조각이 60/40 분산에서 차지하는 몫(오일러 분해)을 손으로
계산하고, 상관이 낮아도 변동이 크면 몫이 커지는 까닭, 동일가중 바구니가 위험을
얼마나 줄이는지, 변동이 기하 성장을 얼마나 깎는지를 확인한다.

표준 라이브러리만 쓴다. ①②의 60/40 변동성 9.34% 는 원래 책 저장 결과의 숫자를
옮겨 적은 것이고, ③④⑤의 월 수익은 정규분포로 만든 가상 자료이며 실제 시장
자료가 아니다.
"""
import math
import random
import statistics as st

W = 0.05
SP = 0.0934          # 60/40 연 변동성(원래 책 V9 저장값, 반올림)


def share(sc, rho, w=W, sp=SP):
    """조각 비중 w, 코인 연 변동성 sc, 60/40 과의 상관 rho 일 때 분산의 몫."""
    cov = rho * sc * sp
    var_mix = (1 - w) ** 2 * sp * sp + w * w * sc * sc + 2 * w * (1 - w) * cov
    return (w * w * sc * sc + w * (1 - w) * cov) / var_mix


print("① 분산의 몫 = [w²σc² + w(1-w)·cov] / 혼합 분산, 60/40 변동성 9.34%")
print("   코인 변동성   상관 0.0  상관 0.1  상관 0.2  상관 0.3")
for sc in (0.70, 1.00, 1.50, 2.90, 3.60):
    cells = "  ".join(f"{share(sc, r) * 100:7.1f}" for r in (0.0, 0.1, 0.2, 0.3))
    print(f"   {sc * 100:8.0f}%   {cells}")
print(f"   비트코인형(72%, 0.31) {share(0.72, 0.31) * 100:.1f}%"
      f"  XRP형(288%, 0.10) {share(2.88, 0.10) * 100:.1f}%")

print("② 같은 몫을 내는 상관과 변동성의 짝(몫 20.5% 고정)")
target = share(0.72, 0.31)
for sc in (0.72, 0.85, 1.00, 1.20):
    lo, hi = -0.6, 1.0
    if share(sc, lo) > target:
        print(f"   변동성 {sc * 100:4.0f}%: 상관 -0.6 에서도 몫 {share(sc, lo) * 100:.1f}%")
        continue
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if share(sc, mid) < target else (lo, mid)
    print(f"   변동성 {sc * 100:4.0f}%: 상관 {lo:+.3f} 이어야 같은 몫")

rng = random.Random(20)
N = 120
print("③ 가상 자료 120개월: 오일러 분해 두 몫의 합이 1인지")
p = [rng.gauss(0.006, SP / math.sqrt(12)) for _ in range(N)]
c = [0.03 + 1.5 / math.sqrt(12) * (0.2 * (x - 0.006) / (SP / math.sqrt(12))
     + math.sqrt(1 - 0.04) * rng.gauss(0, 1)) for x in p]
mix = [(1 - W) * a + W * b for a, b in zip(p, c)]
vm = st.variance(mix)
cv = st.covariance(p, c)
s_c = (W * W * st.variance(c) + W * (1 - W) * cv) / vm
s_p = ((1 - W) ** 2 * st.variance(p) + W * (1 - W) * cv) / vm
print(f"   코인 몫 {s_c:.4f} + 60/40 몫 {s_p:.4f} = {s_c + s_p:.12f}")
print(f"   표본 상관 {st.correlation(p, c):.3f},"
      f" 코인 연 변동성 {st.stdev(c) * math.sqrt(12) * 100:.0f}%")
dv = (st.stdev(mix) - st.stdev(p)) * math.sqrt(12) * 100
print(f"   5% 조각이 더한 변동성 {dv:.2f}%p, 위험 배수(몫/비중) {s_c / W:.2f}")

print("④ 가상 자료: 일곱 코인 동일가중 바구니의 변동성(코인마다 연 150%)")
for rho in (0.3, 0.5, 0.7):
    f = math.sqrt((1 + 6 * rho) / 7)
    print(f"   코인끼리 상관 {rho}: 이론 비율 {f:.3f} -> 바구니 {150 * f:.0f}%,"
          f" 몫 {share(1.5 * f, 0.25) * 100:.1f}%")
sims = []
for _ in range(400):
    z0 = [rng.gauss(0, 1) for _ in range(N)]
    coins = [[1.5 / math.sqrt(12) * (math.sqrt(0.5) * z0[t]
              + math.sqrt(0.5) * rng.gauss(0, 1)) for t in range(N)] for _ in range(7)]
    bsk = [sum(col) / 7 for col in zip(*coins)]
    sims.append(st.stdev(bsk) * math.sqrt(12) / 1.5)
print(f"   상관 0.5 모의 400번: 비율 평균 {st.mean(sims):.3f},"
      f" 5~95% {sorted(sims)[20]:.3f}~{sorted(sims)[379]:.3f}")

print("⑤ 가상 자료: 월 평균 4% 로 뽑아도 변동이 크면 기하 성장이 낮다(한 달 -95% 하한)")
for sig in (0.70, 1.50, 3.00):
    g = []
    for _ in range(300):
        r = [max(-0.95, rng.gauss(0.04, sig / math.sqrt(12))) for _ in range(N)]
        g.append(math.exp(sum(math.log1p(x) for x in r) * 12 / N) - 1)
    g.sort()
    print(f"   연 변동성 {sig * 100:4.0f}%: 기하 성장 중앙값 {g[150] * 100:7.1f}%,"
          f" 5~95% {g[15] * 100:6.1f}~{g[284] * 100:7.1f}%")
