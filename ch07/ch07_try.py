"""7장 직접 해 볼 것: 디페그 격자(확률 × 손실), 손익분기 확률, 기대 손실이 같은 두 위험의 10년 분포.

가정의 곱셈과 가상 시뮬레이션이다. 스테이블코인의 실제 가격이나 실제 디페그 역사를 쓰지 않는다.
단기국채 수익률 3.81%는 원래 책의 저장 값(2025-07~2026-06)을 상수로 넣었다.
"""

import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
random.seed(20261008)
PS = (0.005, 0.02, 0.05)  # 1년 안에 페그가 깨질 확률(desc8.q7 과 같음)
LS = (0.03, 0.10, 0.30, 0.90)  # 깨졌을 때 잃는 비율
TB12 = 0.03808  # 원래 책: 표본 마지막 12개월 단기국채 수익률

# 1) 격자: 칸 = p × L (연간 기대 손실)
print("확률\\손실  " + "".join(f"{L:>9.0%}" for L in LS))
for p in PS:
    print(f"  {p:5.1%}  " + "".join(f"{p * L:9.3%}" for L in LS))
worst = max(p * L for p in PS for L in LS)
n_over = sum(1 for p in PS for L in LS if p * L > TB12)
print(
    f"단기국채 {TB12:.2%}보다 큰 칸: {n_over}개, 가장 나쁜 칸 {worst:.1%}(단기국채의 {worst / TB12:.0%})"
)

# 2) 손익분기: 기대 손실이 단기국채 수익률과 같아지는 확률 p* = TB12 / L
print(
    "손익분기 확률 p* = 단기국채 ÷ 손실: "
    + ", ".join(f"손실 {L:.0%} → {TB12 / L:.1%}" for L in LS)
)

# 3) 1만 달러를 1년 들고 있을 때(확률 2%, 손실 10%)
print(
    f"1만 달러, 확률 2%, 손실 10%: 기대 손실 {10000 * 0.02 * 0.10:.0f}달러/년, "
    f"깨진 해의 손실 {10000 * 0.10:.0f}달러, 같은 돈의 단기국채 수익 {10000 * TB12:.0f}달러"
)

# 4) 기대 손실이 같은(연 0.2%) 두 위험을 10년 동안 1만 번 시뮬레이션
for p, L in ((0.02, 0.10), (0.002, 1.00)):
    ends, hit = [], 0
    for _ in range(10000):
        v, broke = 1.0, False
        for year in range(10):
            if random.random() < p:
                v *= 1 - L
                broke = True
        ends.append(v)
        hit += broke
    ends.sort()
    mean_loss = 1 - sum(ends) / len(ends)
    print(
        f"확률 {p:.1%} 손실 {L:.0%}: 10년 무사고 {(1 - p) ** 10:.1%}(모의 {1 - hit / 10000:.1%}), "
        f"평균 손실 {mean_loss:.2%}, 최악 1% 손실 {1 - ends[99]:.0%}"
    )
