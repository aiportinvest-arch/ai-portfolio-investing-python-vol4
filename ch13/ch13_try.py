"""13장 직접 해 볼 것: 현지 통화로 잰 비트코인 변동성과 달러 기준 변동성의 차이.

표준 라이브러리만 쓴다. 자료는 모두 합성(난수 씨앗 고정)이며 실제 가격이 아니다.
마지막 네 줄만 원래 책의 저장된 결과(원래 책의 값)를 옮겨 적은 것이다.
"""

import math
import random
import statistics as st
import sys

sys.stdout.reconfigure(encoding="utf-8")  # python -I 로 돌려도 출력이 UTF-8 이 되게

SQ12 = math.sqrt(12.0)
SESOI = 0.02  # 잣대: 연 변동성 2%포인트 (latam8.SESOI13)


def vol_diff(b, fx):
    """latam8.vol_diff 와 같은 식: (현지 통화 수익 표준편차 - 달러 수익 표준편차) x sqrt(12)."""
    loc = [(1 + x) * (1 + f) - 1 for x, f in zip(b, fx)]
    return (st.stdev(loc) - st.stdev(b)) * SQ12


def corr(x, y):
    """피어슨 상관(statistics.correlation 은 3.10부터라 직접 쓴다)."""
    mx, my = st.mean(x), st.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def approx(sb, sf, rho):
    """곱셈항을 무시한 근사: sqrt(sb^2 + sf^2 + 2 rho sb sf) - sb, 연율."""
    return (math.sqrt(sb * sb + sf * sf + 2 * rho * sb * sf) - sb) * SQ12


def make_pair(n, sb, sf, rho, rng):
    """비트코인 월 수익 b 와 '달러의 현지 가격 변화율' fx. 같은 z 를 써서 칸끼리 비교가 공정하다."""
    z1 = [rng.gauss(0, 1) for _ in range(n)]
    z2 = [rng.gauss(0, 1) for _ in range(n)]
    b = [0.02 + sb * a for a in z1]
    fx = [sf * (rho * a + math.sqrt(1 - rho * rho) * c) for a, c in zip(z1, z2)]
    return b, fx


def sb_index(n, L, rng):
    """정상 부트스트랩 지수 하나(core8.sb_index 와 같은 규칙: 확률 1/L 로 새 블록, 순환)."""
    out, cur = [], rng.randrange(n)
    for t in range(n):
        if t == 0 or rng.random() < 1.0 / L:
            cur = rng.randrange(n)
        else:
            cur = (cur + 1) % n
        out.append(cur)
    return out


def judge(d, D, sesoi):
    """core8.judge 의 라벨 부분: c = 가족 max-T 의 95% 분위수(higher), 라벨 = |d| - c*s >= 잣대."""
    m, B = len(d), len(D)
    s = [st.stdev([row[i] for row in D]) for i in range(m)]
    cen = [st.median([row[i] for row in D]) for i in range(m)]
    mx = sorted(max(abs(row[i] - cen[i]) / s[i] for i in range(m)) for row in D)
    c = mx[math.ceil((B - 1) * 0.95)]
    lab = [
        (1 if d[i] > 0 else -1) if abs(d[i]) - c * s[i] >= sesoi else 0 for i in range(m)
    ]
    return s, c, lab


def main():
    print("[1] 한 달 손계산")
    b, f = 0.10, 0.05
    print(
        f"  달러 수익 {b:+.0%}, 달러의 현지 가격 {f:+.0%} -> 현지 통화 수익 {(1 + b) * (1 + f) - 1:+.1%}"
    )
    b, f = -0.30, 0.10
    print(
        f"  달러 수익 {b:+.0%}, 달러의 현지 가격 {f:+.0%} -> 현지 통화 수익 {(1 + b) * (1 + f) - 1:+.1%}"
    )

    print("\n[2] 엔진 시험과 같은 세 달짜리 예(latam8.tests)")
    bb = [0.1, -0.1, 0.1]
    print(f"  환율 변화 0          -> 차이 {vol_diff(bb, [0, 0, 0]):+.4f}")
    print(
        f"  환율 매달 +10% 일정  -> 차이 {vol_diff(bb, [0.1, 0.1, 0.1]):+.4f}  (일정한 절하는 분산을 거의 "
        f"더하지 않는다)"
    )

    print("\n[3] 환율 변동성 x 상관 격자 (합성 125개월, 비트코인 월 표준편차 20%)")
    print("  환율 월 변동성  상관  모의(연 %p)  근사식(연 %p)  실현 상관  근사식(실현값)")
    for sf in (0.01, 0.03, 0.08):
        for rho in (-0.3, 0.0, 0.3):
            rng = random.Random(13)  # 칸마다 같은 씨앗: 같은 z 에서 sf, rho 만 바뀐다
            b, fx = make_pair(125, 0.20, sf, rho, rng)
            r_hat = corr(b, fx)
            a_hat = approx(st.stdev(b), st.stdev(fx), r_hat)
            print(
                f"  {sf:>10.0%}     {rho:+.1f}  {vol_diff(b, fx) * 100:+8.2f}     "
                f"{approx(0.20, sf, rho) * 100:+8.2f}"
                f"      {r_hat:+.3f}     {a_hat * 100:+8.2f}"
            )
    print("  상관이 음수이면 sf 가 커도 차이가 작거나 음수가 될 수 있다.")
    print(
        f"  차이가 0 이 되는 상관(근사식): sf=3% -> rho = {-0.03 / (2 * 0.20):+.3f}, sf=8% -> rho "
        f"= {-0.08 / (2 * 0.20):+.3f}"
    )

    print("\n[4] 네 나라 흉내(합성) + 정상 부트스트랩(L=6, B=499) + max-T 판정")
    spec = {
        "AR": (0.060, 0.10),
        "BR": (0.035, -0.20),
        "MX": (0.030, -0.10),
        "CO": (0.035, -0.10),
    }
    rng = random.Random(2016)
    z1 = [rng.gauss(0, 1) for _ in range(125)]
    btc = [0.03 + 0.20 * a for a in z1]
    cols = {}
    for k, (sf, rho) in spec.items():
        cols[k] = [
            sf * (rho * a + math.sqrt(1 - rho * rho) * rng.gauss(0, 1)) for a in z1
        ]
    names = list(spec)
    d = [vol_diff(btc, cols[k]) for k in names]
    D = []
    for _ in range(499):
        ii = sb_index(125, 6.0, rng)
        bb = [btc[i] for i in ii]
        D.append([vol_diff(bb, [cols[k][i] for i in ii]) for k in names])
    s, c, lab = judge(d, D, SESOI)
    print(f"  가족 임계값 c = {c:.3f}")
    for i, k in enumerate(names):
        lo, hi = d[i] - c * s[i], d[i] + c * s[i]
        print(
            f"  {k}: {d[i] * 100:+6.2f} [{lo * 100:+6.2f}, {hi * 100:+6.2f}]  "
            f"s={s[i] * 100:.2f}  라벨 {lab[i]:+d}"
        )

    print("\n[5] 원래 책의 저장된 결과(원래 책의 값, 연 %p)")
    book = {
        "AR": (10.75, -7.89, 29.39),
        "BR": (-0.79, -3.59, 2.00),
        "MX": (0.30, -2.43, 3.04),
        "CO": (0.20, -2.60, 3.00),
    }
    for k, (dd, lo, hi) in book.items():
        print(f"  {k}: {dd:+6.2f} [{lo:+6.2f}, {hi:+6.2f}]  라벨 +0")


if __name__ == "__main__":
    main()
