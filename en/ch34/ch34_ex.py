"""Chapter 34 exercise answers (standard library only)."""
import sys

sys.stdout.reconfigure(encoding="utf-8")

# Exercise 1: pension savings 8 million + IRP 2 million (KRW)
rec = min(min(8_000_000, 6_000_000) + 2_000_000, 9_000_000)
print(f"[1] counted KRW {rec:,}, credit at 15% KRW {rec * 0.15:,.0f},"
      f" at 12% KRW {rec * 0.12:,.0f}")


# Exercise 2: zero return, wealth 80, S = 3.2033, income, tax 22%, 30 years
def withdraw_fixed(W, r, S, I, tau):
    need = (S - I) / 12.0
    short = []
    for rt in r:
        pay = min(need / (1.0 - tau), W)
        short.append(max(need - pay * (1.0 - tau), 0.0))
        W = (W - pay) * (1 + rt)
    return short, W


S = 3.20329408933592
for I in (0.0, 0.5, 0.8):
    sh, Wf = withdraw_fixed(80.0, [0.0] * 360, S, I * S, 0.22)
    first = next((i for i, x in enumerate(sh) if x > 0), None)
    print(f"[2] income {int(I * 100):2d}%: monthly pre-tax draw"
          f" {(S - I * S) / 12 / 0.78:.4f}, balance after 30 years {Wf:6.2f},"
          f"\n    first short month {first}")

# Exercise 3: KRW 10 million of gain outside accounts every year for 10 years
#             (and if the deduction were 50 million instead of 2.5 million)
for ded in (2_500_000, 50_000_000):
    t = sum(max(10_000_000 - ded, 0) * 0.22 for _ in range(10))
    print(f"[3] deduction KRW {ded:,}: total tax over 10 years KRW {t:,.0f}")
