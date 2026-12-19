"""22장 직접 해 볼 것: RMD 시작 나이, 두 저축자의 5% 조각, RMD 비율, 작은 withdraw_rmd.

표준 라이브러리만 쓴다. 규칙 숫자는 원래 책 22.3절 표(2026-10-10 열람)와
vk8.py:23-25 의 값을 옮겼다.
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")

# vk8.py:23-24 (국세청 출판물 590-B Table III, 나이 72~100)
ULT = {72: 27.4, 73: 26.5, 74: 25.5, 75: 24.6, 76: 23.7, 77: 22.9, 78: 22.0,
       79: 21.1, 80: 20.2, 81: 19.4, 82: 18.5, 83: 17.7, 84: 16.8, 85: 16.0,
       86: 15.2, 87: 14.4, 88: 13.7, 89: 12.9, 90: 12.2, 91: 11.5, 92: 10.8,
       93: 10.1, 94: 9.5, 95: 8.9, 96: 8.4, 97: 7.8, 98: 7.3, 99: 6.8, 100: 6.4}


# ------------------------------------------------ 1. 시작 나이: 표의 두 조건을 글자 그대로
def rmd_start(birth):
    c73 = birth + 72 > 2022 and birth + 73 < 2033   # 2022년 뒤 72세, 2033년 전 73세
    c75 = birth + 74 > 2032                          # 2032년 뒤 74세
    if c73 and c75:
        return "73 또는 75(두 조건 모두 해당)"
    if c75:
        return "75"
    if c73:
        return "73"
    return "72(또는 그 이전 규칙)"


print("1) 출생연도별 필수 인출 시작 나이(표의 두 조건을 그대로 적용)")
for b in (1950, 1951, 1955, 1958, 1959, 1960, 1961, 1964):
    print(f"   {b}년생: {rmd_start(b)}")

# ------------------------------------------------ 2. 두 저축자
print("2) 2026년 한도와 5% 조각")
cases = [("아나, 45세, 401(k)", 24500),
         ("아나가 61세라면", 24500 + 11250),
         ("아나가 52세라면", 24500 + 8000),
         ("벤, 62세, IRA", 7500 + 1100)]
for who, c in cases:
    print(f"   {who}: 납입 {c:,}달러, 5% = {0.05 * c:,.1f}달러")

# ------------------------------------------------ 3. 잔액 대비 RMD, 수익 0% 와 실질 4%
print("3) 73세 잔액 100, 해마다 RMD 만 꺼낼 때(연초 인출, 그해 수익 적용)")
print("   나이  제수  RMD/잔액 | 수익0%: RMD  잔액 | 실질4%: RMD  잔액")
b0 = b4 = 100.0
for age in range(73, 96):
    d = ULT[age]
    m0, m4 = b0 / d, b4 / d
    if age in (73, 75, 80, 85, 90, 95):
        print(f"   {age:>3}  {d:>4.1f}  {1 / d:>6.2%}  |"
              f"  {m0:>6.2f} {b0:>6.1f} |  {m4:>6.2f} {b4:>6.1f}")
    b0 = b0 - m0
    b4 = (b4 - m4) * 1.04

# ------------------------------------------------ 4. 놓친 RMD 의 소비세
print("4) 놓친 금액 1,000달러: 소비세 25% =", 0.25 * 1000,
      "달러, 2년 안에 바로잡으면 10% =", 0.10 * 1000, "달러")


# ------------------------------------------------ 5. vk8.withdraw_rmd 를 삶 하나로(같은 순서)
def withdraw_rmd_one(W0, r_month, S, tau, start_age=65, rmd_age=73, T=360):
    acct, side, need = W0, 0.0, S / 12.0
    forced, moved, short = False, 0.0, 0.0
    for t in range(T):
        k = t // 12
        if t % 12 == 0 and start_age + k >= rmd_age:
            rmd = acct / ULT[min(start_age + k, 100)]
            gross_year = need * 12.0 / (1.0 - tau)
            extra = min(max(rmd - gross_year, 0.0), acct)
            acct -= extra
            side += extra * (1.0 - tau)
            forced = forced or extra > 1e-12
            moved += extra * (1.0 - tau)
        pay = min(need / (1.0 - tau), acct)
        rest = need - pay * (1.0 - tau)
        from_side = min(rest, side)
        short += max(rest - from_side, 0.0)
        acct = (acct - pay) * (1 + r_month)
        side = (side - from_side) * (1 + r_month)
    return acct, side, forced, moved, short


print("5) 시작 자산 80, 세후 생활비 3.2(4%), 30년, 월 수익을 바꿔 가며")
print("   월수익  세율  RMD나이  강제   옮긴 세후  부족 합계  94세 계좌+별도")
for rm in (0.0, 0.003, 0.005):
    for tau in (0.0, 0.22):
        for ra in (73, 75):
            a, s, f, m, sh = withdraw_rmd_one(80.0, rm, 3.2, tau, rmd_age=ra)
            yn = "예" if f else "아니오"
            print(f"   {rm:>5.1%}  {tau:>4.0%}  {ra:>5}   {yn:<4} {m:>8.2f}"
                  f"  {sh:>8.2f}  {a + s:>10.2f}")
