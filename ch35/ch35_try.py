"""35장 직접 해 볼 것: 미국 자산을 원화로 세면 비트코인의 위험 배수가 바뀌는가.

표준 라이브러리만 쓴다. 파일을 읽지 않는다.
(1) 원화 환산 한 달 손계산: (1 + 0.10) x (1 + 0.03) - 1 = 13.3%.
(2) ke8._rm, ke8.rm_diff 를 옮긴다. 위험 배수 = cov(비트코인, 포트폴리오) / var(포트폴리오).
(3) 가상 자료(정규분포로 만든 142개월, 실제 시장 자료 아님)에서 환율 변화가
    주식과 어떻게 움직이느냐에 따라 원화 - 달러 차이의 부호와 크기가 바뀌는 것을 본다.
(4) 비중 5% 칸에 단순 부트스트랩 구간(B=300, 블록 없음)을 붙여 잣대 0.5 와 견준다.
"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]

# (1) 한 달 손계산
r_usd, f = 0.10, 0.03
print(f"(1) 달러 수익 {r_usd:.0%}, 원/달러 환율 +{f:.0%} -> 원화 수익 "
      f"{(1 + r_usd) * (1 + f) - 1:.1%}")


def mean(x):
    return sum(x) / len(x)


def rm(e, b, c):
    """ke8._rm 을 옮김: 비중마다 포트폴리오 P 를 만들고 cov(c, P) / var(P)."""
    out = []
    mc = mean(c)
    for w in W8:
        P = [(1 - w) * (0.6 * ei + 0.4 * bi) + w * ci for ei, bi, ci in zip(e, b, c)]
        mp = mean(P)
        cp = sum((ci - mc) * (pi - mp) for ci, pi in zip(c, P))
        vp = sum((pi - mp) ** 2 for pi in P)
        out.append(cp / vp)
    return out


def rm_diff(e, b, c, f):
    """ke8.rm_diff 를 옮김: 세 자산 모두 (1 + r)(1 + f) - 1 로 원화 환산."""
    k = [lambda r, fi=fi: (1 + r) * (1 + fi) - 1 for fi in f]
    ek = [k[i](x) for i, x in enumerate(e)]
    bk = [k[i](x) for i, x in enumerate(b)]
    ck = [k[i](x) for i, x in enumerate(c)]
    usd, krw = rm(e, b, c), rm(ek, bk, ck)
    return usd, krw, [a - u for a, u in zip(krw, usd)]


rng = random.Random(20261008)
N = 142
e = [rng.gauss(0.009, 0.042) for _ in range(N)]
b = [rng.gauss(0.002, 0.015) for _ in range(N)]
c = [0.03 + 1.6 * (ei - 0.009) + rng.gauss(0, 0.20) for ei in e]
noise = [rng.gauss(0, 0.022) for _ in range(N)]

print("\n(2)(3) 가상 142개월. 환율 변화 f = beta x (주식 충격) + 잡음(월 2.2%)")
print("      beta < 0 이면 주식이 떨어질 때 원화가 약해진다(f 가 오른다).")
for beta in (0.0, -0.2, -0.4):
    fx = [beta * (ei - 0.009) + ni for ei, ni in zip(e, noise)]
    usd, krw, d = rm_diff(e, b, c, fx)
    print(f"\n  beta = {beta:+.1f}")
    print("    비중    달러 배수  원화 배수   차이")
    for w, u, k, x in zip(W8, usd, krw, d):
        print(f"   {w * 100:5.1f}%   {u:8.2f}  {k:8.2f}  {x:+7.2f}")

# (4) 비중 5% 칸의 단순 부트스트랩 구간(beta = -0.4)
fx = [-0.4 * (ei - 0.009) + ni for ei, ni in zip(e, noise)]
d5 = rm_diff(e, b, c, fx)[2][4]
boot = []
for _ in range(300):
    ix = [rng.randrange(N) for _ in range(N)]
    boot.append(rm_diff([e[i] for i in ix], [b[i] for i in ix],
                        [c[i] for i in ix], [fx[i] for i in ix])[2][4])
boot.sort()
lo, hi = boot[7], boot[292]
inside = "예" if -0.5 < lo and hi < 0.5 else "아니오"
print(f"\n(4) beta = -0.4, 비중 5%: 차이 {d5:+.2f}, 단순 부트스트랩 95% 구간 "
      f"[{lo:+.2f}, {hi:+.2f}]")
print(f"    잣대 0.5 를 넘는 판정? {'예' if lo >= 0.5 or hi <= -0.5 else '아니오'}"
      f"   구간 전체가 ±0.5 안? {inside}")
