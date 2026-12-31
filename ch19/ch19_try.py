"""19장 직접 해 볼 것: 손익분기 초과 수익 공식 γ(ρσbσP − σP²)를 손으로 다시
계산하고, 그 공식이 어디서 나오는지 수치 미분으로 확인한 뒤, 가상 자료로
확실성등가(CRRA) 계산과 견준다.

표준 라이브러리만 쓴다. ①②의 σP, σb, ρ 는 원래 책의 저장 결과
(V9_believe.json)에 적힌 값을 숫자로 옮겨 적은 것이다. ③④의 월 수익은
정규분포와 급락 섞음으로 만든 가상 자료이며 실제 시장 자료가 아니다.
"""
import math
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")

SP, SB, RHO = 0.09339815541657717, 0.7191454747022523, 0.3094349586643589
GAP_OBS = 0.5591535507041989
GAMMAS = [0.5, 1.0, 2.0, 4.0, 6.5, 10.0]


def req(g, r, sp=SP, sb=SB):
    return g * (r * sb * sp - sp * sp)


print("① 손익분기 초과 수익(연 %p), 저장된 σP, σb, ρ 로 다시 계산")
print(f"   σP {SP * 100:.2f}%, σb {SB * 100:.1f}%, 표본 상관 {RHO:.4f},"
      f" 관측 초과 수익 {GAP_OBS * 100:.1f}%p")
print("   위험회피   상관 0   표본 상관   상관 0.6")
for g in GAMMAS:
    print(f"   {g:7g}  {req(g, 0) * 100:+7.2f}  {req(g, RHO) * 100:+8.2f}"
          f"   {req(g, 0.6) * 100:+8.2f}")
print(f"   상관이 σP/σb = {SP / SB:.3f} 보다 작으면 기준이 음수다")

print("② 공식의 출처: 평균·분산 효용 U(w) = μ(w) − (γ/2)σ²(w) 의 w=0 기울기")
g = 4.0
mu_p = 0.08
for gap in (req(g, RHO), req(g, RHO) + 0.01):
    mu_b = mu_p + gap

    def U(w):
        mu = (1 - w) * mu_p + w * mu_b
        var = ((1 - w) * SP) ** 2 + (w * SB) ** 2 + 2 * w * (1 - w) * RHO * SP * SB
        return mu - g / 2 * var

    h = 1e-6
    print(f"   초과 수익 {gap * 100:5.2f}%p: dU/dw(0) = {(U(h) - U(0)) / h:+.6f},"
          f" U(5%) − U(0) = {(U(0.05) - U(0)) * 100:+.4f}%p")
extra = g * 0.05 / 2 * (SB ** 2 + SP ** 2 - 2 * RHO * SB * SP)
print(f"   비중 5%에서 U 가 늘려면 기준에 γ·w/2·Var(b−P) = {extra * 100:.2f}%p 를 더해야 한다")


def synth(n, rng, jump):
    """월 수익 (60/40, 비트코인). jump=True 면 비트코인에 가끔 큰 급락을 섞는다."""
    sp, sb = SP / math.sqrt(12), SB / math.sqrt(12)
    out = []
    for _ in range(n):
        z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
        p = 0.006 + sp * z1
        if jump:
            zb = RHO * z1 + math.sqrt(1 - RHO ** 2) * z2
            bt = 0.05 + sb * 0.7 * zb
            if rng.random() < 0.03:
                bt -= 0.45
        else:
            bt = 0.04 + sb * (RHO * z1 + math.sqrt(1 - RHO ** 2) * z2)
        out.append((p, max(bt, -0.95)))
    return out


def ce12(series, g):
    cs = [0.0]
    for x in series:
        cs.append(cs[-1] + math.log1p(x))
    lg = [cs[i + 12] - cs[i] for i in range(len(series) - 11)]
    a = [(1 - g) * x for x in lg]
    m = max(a)
    return math.expm1((math.log(sum(math.exp(v - m) for v in a) / len(a)) + m) / (1 - g))


def be(data, w, g):
    """비트코인을 매달 s 만큼 낮춰 CE 이득이 0 이 되는 연 초과 수익."""
    P = [p for p, _ in data]
    base = ce12(P, g)
    gap = (sum(b for _, b in data) - sum(P)) / len(data) * 12
    lo, hi = -0.1, 0.3
    for _ in range(40):
        s = (lo + hi) / 2
        mix = [(1 - w) * p + w * (b - s) for p, b in data]
        if ce12(mix, g) - base > 0:
            lo = s
        else:
            hi = s
    return gap - lo * 12


def stats(data):
    P = [p for p, _ in data]
    B = [b for _, b in data]
    mp, mb = sum(P) / len(P), sum(B) / len(B)
    vp = sum((x - mp) ** 2 for x in P) / (len(P) - 1)
    vb = sum((x - mb) ** 2 for x in B) / (len(B) - 1)
    cv = sum((x - mp) * (y - mb) for x, y in zip(P, B)) / (len(P) - 1)
    sp, sb = math.sqrt(vp * 12), math.sqrt(vb * 12)
    return sp, sb, cv / math.sqrt(vp * vb)


rng = random.Random(19)
for label, jump in (("③ 가상 자료, 정규분포 6,000개월", False),
                    ("④ 가상 자료, 급락 섞음 6,000개월", True)):
    D = synth(6000, rng, jump)
    sp, sb, r = stats(D)
    print(f"{label}: σP {sp * 100:.1f}%, σb {sb * 100:.1f}%, ρ {r:.3f}")
    print("   위험회피   공식(w→0)   CE w=1%   CE w=5%")
    for g in (2.0, 4.0, 10.0):
        f = g * (r * sb * sp - sp * sp)
        print(f"   {g:7g}   {f * 100:+8.2f}   {be(D, 0.01, g) * 100:+7.2f}"
              f"   {be(D, 0.05, g) * 100:+7.2f}")
