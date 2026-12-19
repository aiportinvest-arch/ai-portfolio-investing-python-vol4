"""31장 연습문제 풀이.

ch31_try.py 의 함수와, vi8.withdraw 의 세 줄을 옮긴 작은 함수로 확인한다.
"""
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch31_try as T  # noqa: E402


def withdraw(W, rs, need, tau):
    """vi8.py:73-75 를 한 삶에 대해 옮김. 반환: 월별 부족액 목록."""
    short = []
    for r in rs:
        pay = min(need / (1.0 - tau), W)
        short.append(max(need - pay * (1.0 - tau), 0.0))
        W = (W - pay) * (1 + r)
    return short


def main():
    print("연습 1) 두 배에서 전통형이 과세 계좌(144.3)와 같아지는 인출 세율")
    t = 1 - T.taxable(2) / 200
    print(f"  200 x (1 - t) = {T.taxable(2):.1f} -> t = {t * 100:.2f}%")

    print("\n연습 2) 손실 공제가 있는 과세 계좌가 로스형보다 많이 남기는 배수")
    better = []
    for k in range(5, 400, 5):
        g = k / 100
        if T.taxable(g, loss_credit=True) > T.roth(g) + 1e-9:
            better.append(g)
    lo, hi = min(better), max(better)
    print(f"  {lo:.2f} ~ {hi:.2f} (곧 g < 1, 조각이 손실일 때만)")

    print("\n연습 3) 한국 예시: 공제율 12%, 연금소득세 4%")
    pay = 9_000_000
    net = pay - round(pay * 0.12)
    left = pay * 2 * (1 - 0.04)
    print(f"  순부담 {net:,}, 남는 돈 {left:,.0f}, 배수 {left / net:.3f}")

    print("\n연습 4) 전통형 22%와 로스형(잔액 x0.78, 세율 0)의 부족이 같은가")
    print("  (가상 경로 5개)")
    rng = random.Random(31)
    for k in range(5):
        rs = [rng.gauss(0.003, 0.03) for _ in range(360)]
        W = rng.uniform(40, 120)
        a = withdraw(W, rs, 0.27, 0.22)
        b = withdraw(W * 0.78, rs, 0.27, 0.0)
        diff = max(abs(x - y) for x, y in zip(a, b))
        print(f"  경로 {k}: 시작 {W:6.1f}, 부족 합 {sum(a):7.3f}"
              f" / {sum(b):7.3f}, 최대 차이 {diff:.1e}")


if __name__ == "__main__":
    main()
