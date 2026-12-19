"""16장 직접 해 볼 것: (1) 수익과 절댓값의 1차 자기상관, (2) 이웃한 해 순위 상관의 우연 문턱,
(3) 36개월 창의 최소분산 비중을 0~15% 로 자르는 walk-forward 결정.

표준 라이브러리만 쓴다. [1]~[3]은 모두 가상 자료(난수)이며 실제 성과가 아니다.
[4]만 원래 책의 저장 결과를 옮겨 적은 값이다.
"""

import math
import random
import statistics as st
import sys

sys.stdout.reconfigure(encoding="utf-8")  # python -I 로 돌려도 출력이 UTF-8 이 되게


def ac1(x):
    m = st.mean(x)
    d = [v - m for v in x]
    return sum(a * b for a, b in zip(d[1:], d[:-1])) / sum(v * v for v in d)


def ranks(a):
    order = sorted(range(len(a)), key=lambda i: a[i])
    r = [0.0] * len(a)
    for k, i in enumerate(order):
        r[i] = k + 1.0
    return r


def pearson(x, y):
    mx, my = st.mean(x), st.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def spearman_next(a):
    """엔진의 rank_persist 와 같이 a[:-1] 과 a[1:] 의 순위 상관(동순위 없음 가정)."""
    return pearson(ranks(a[:-1]), ranks(a[1:]))


def garch_path(n, rng, a=0.15, b=0.80, s=0.20):
    """변동성이 뭉치는 가상 월 수익(GARCH(1,1) 꼴). 평균 0, 장기 월 변동성 s."""
    w = s * s * (1 - a - b)
    h, out = s * s, []
    for _ in range(n):
        r = math.sqrt(h) * rng.gauss(0, 1)
        out.append(r)
        h = w + a * r * r + b * h
    return out


def mv_weight(base, c):
    mb, mc = st.mean(base), st.mean(c)
    vb, vc = st.variance(base), st.variance(c)
    cv = sum((x - mb) * (y - mc) for x, y in zip(base, c)) / (len(base) - 1)
    return (vb - cv) / (vb + vc - 2 * cv)


def main():
    rng = random.Random(16)
    print("[1] 가상 자료 142개월: 수익과 절댓값의 1차 자기상관(경로 200개 평균)")
    for nm, kw in (("변동성 일정", {"a": 0.0, "b": 0.0}), ("변동성이 뭉침", {})):
        r1, r2 = [], []
        for _ in range(200):
            x = garch_path(142, rng, **kw)
            r1.append(ac1(x))
            r2.append(ac1([abs(v) for v in x]))
        print(f"    {nm:8s}: 수익 {st.mean(r1):+.3f}, 절댓값 {st.mean(r2):+.3f}"
              f" (절댓값 경로별 범위 {min(r2):+.2f}~{max(r2):+.2f})")

    print("\n[2] 12개월 구간 11개, 이웃한 해 10쌍의 순위 상관이 우연히 얼마나 커지나")
    sims = []
    for _ in range(20000):
        v = list(range(11))
        rng.shuffle(v)
        sims.append(spearman_next(v))
    sims.sort()
    print(f"    순서를 섞은 11개 값: 95% 분위 {sims[18999]:.3f}, 97.5% 분위 {sims[19499]:.3f}")
    ind = []
    for _ in range(20000):
        x = [rng.random() for _ in range(10)]
        y = [rng.random() for _ in range(10)]
        ind.append(pearson(ranks(x), ranks(y)))
    ind.sort()
    print(f"    서로 독립인 10쌍(보통의 순위 상관 표): 97.5% 분위 {ind[19499]:.3f}")

    print("\n[3] 가상 자료로 walk-forward 결정: 36개월 창의 최소분산 비중을 0~15% 로 자르기")
    sb, sc, rho = 0.027, 0.21, 0.31          # 월 변동성(60/40, 코인)과 상관, 가상 값
    base, coin = [], []
    for _ in range(142):
        z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
        base.append(0.005 + sb * z1)
        coin.append(0.03 + sc * (rho * z1 + math.sqrt(1 - rho * rho) * z2))
    zero = 0
    for t in range(36, 142, 12):
        m = mv_weight(base[t - 36:t], coin[t - 36:t])
        w = min(max(m, 0.0), 0.15)
        zero += w == 0
        print(f"    결정 달 {t:3d}: 창의 최소분산 {m * 100:+6.2f}% -> 고른 비중 {w * 100:.2f}%")
    print(f"    0 으로 잘린 결정 {zero} / {len(range(36, 142, 12))}")

    print("\n[4] 원래 책의 저장 결과")
    print("    월 자기상관 BTC 수익 +0.158 [-0.027, +0.343], BTC 절댓값 +0.071,"
          " ETH 수익 +0.266, ETH 절댓값 +0.293 (모두 라벨 0)")
    print("    순위 지속(변동성) 0.430, 수익 -0.164 (10쌍)")
    print("    walk-forward 결정 10번 중 0 인 해 9번, 가장 큰 비중 0.53%")
    print("    표본 밖 샤프 차이 MV +0.007 [-0.028, +0.041], F5 +0.113 [-0.212, +0.438]")


if __name__ == "__main__":
    main()
