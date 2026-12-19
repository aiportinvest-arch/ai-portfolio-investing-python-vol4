"""10장 연습문제 풀이 확인(표준 라이브러리만). ch10_try.py 의 sell·december 를 그대로 쓴다."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ch10_try import REGIMES, december, sell  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

print("문제 1  1만 달러 → 2만 5천 달러 매도, 이익 1만 5천")
for k, (lt, st) in REGIMES.items():
    print(f"  {k}: 장기로 {15000 * lt:,.0f}달러, 단기였다면 {15000 * st:,.0f}달러")

print("문제 2  T1, 1년차 단기 +20·장기 -30, 2년차 단기 +12")
lt, st = REGIMES["T1"]
tax1, carry = december([20.0, -30.0], 0.0, lt, st)
tax2, carry2 = december([12.0, 0.0], carry, lt, st)
print(
    f"  1년차 세금 {tax1:.2f}, 이월 {carry:.2f} / 2년차 세금 {tax2:.2f}, 이월"
    f" {carry2:.2f}"
)

print("문제 3  잣대 연 0.25%p 가 30년 복리로 만드는 차이")
print(f"  1.0025^30 = {1.0025 ** 30:.4f}")

print("문제 4  T2_Q 구간 = d ± c·s (저장 결과 d=0.031275, s=0.013275, c=2.651495)")
d, s, c = 0.03127461925578978, 0.013275315800909326, 2.6514954738557788
print(
    f"  [{(d - c * s) * 100:.2f}, {(d + c * s) * 100:.2f}]%p, |d| - c·s ="
    f" {(abs(d) - c * s) * 100:.2f}%p (잣대 0.25%p 이상이면 판정)"
)

print("문제 5  0월에 산 로트를 11월과 12월에 팔면")
for t in (11, 12):
    g = [0.0, 0.0]
    sell([[110.0, 100.0, 0]], 0, 110.0, t, g)
    print(f"  {t}월 매도: 단기 {g[0]:.1f}, 장기 {g[1]:.1f}")
