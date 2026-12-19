"""34장 연습문제 풀이 확인(표준 라이브러리만)."""
import sys

sys.stdout.reconfigure(encoding="utf-8")

# 문제 1: 연금저축 800만 + IRP 200만
rec = min(min(8_000_000, 6_000_000) + 2_000_000, 9_000_000)
print(f"[1] 인정 {rec:,}원, 공제 15% {rec * 0.15:,.0f}원, 12% {rec * 0.12:,.0f}원")


# 문제 2: 수익 0, 은퇴 자산 80, S = 3.2033, 안정 소득 80%, 세금 22%, 30년
def withdraw_fixed(W, r, S, I, tau):
    need = (S - I) / 12.0; short = []
    for rt in r:
        pay = min(need / (1.0 - tau), W)
        short.append(max(need - pay * (1.0 - tau), 0.0))
        W = (W - pay) * (1 + rt)
    return short, W


S = 3.20329408933592
for I in (0.0, 0.5, 0.8):
    sh, Wf = withdraw_fixed(80.0, [0.0] * 360, S, I * S, 0.22)
    first = next((i for i, x in enumerate(sh) if x > 0), None)
    print(f"[2] 안정 소득 {int(I * 100):2d}%: 월 세전 인출 {(S - I * S) / 12 / 0.78:.4f},"
          f" 30년 뒤 잔액 {Wf:6.2f}, 첫 부족 달 {first}")

# 문제 3: 계좌 밖 이익 1,000만원이 해마다 생길 때 10년 세금 합계
#         (공제가 250만원이 아니라 5,000만원이라면)
for ded in (2_500_000, 50_000_000):
    t = sum(max(10_000_000 - ded, 0) * 0.22 for _ in range(10))
    print(f"[3] 공제 {ded:,}원: 10년 세금 합계 {t:,.0f}원")
