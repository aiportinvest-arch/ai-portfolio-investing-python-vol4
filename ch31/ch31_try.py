"""31장 직접 해 볼 것: 세금과 계좌 위치의 산수를 넓혀 본다.

원래 책 31.1~31.3절의 산수다.

가정(원래 책 31.0절): 급여·인출 세율 22%, 과세 계좌 이익에 15%, 손실 공제 없음,
수수료 없음, 조각은 한 번 g배. 가정한 세율의 산수이며 어느 나라의 세법도 아니다.
"""
T_IN, T_GAIN = 0.22, 0.15


def traditional(g, t_out=T_IN, pre=100.0):
    """전통형(이연): 세전 100을 그대로 넣고, 꺼낼 때 전체에 t_out."""
    return pre * g * (1 - t_out)


def roth(g, t_in=T_IN, pre=100.0):
    """로스형: 먼저 t_in 을 내고 남은 돈을 넣고, 꺼낼 때 세금 없음."""
    return pre * (1 - t_in) * g


def taxable(g, t_in=T_IN, t_gain=T_GAIN, pre=100.0, loss_credit=False):
    """과세 계좌: 먼저 t_in 을 내고 넣고, 끝에 이익에 t_gain.
    loss_credit 이면 손실에 t_gain 만큼 돌려받는다."""
    base = pre * (1 - t_in)
    end = base * g
    gain = end - base
    if gain > 0:
        return end - t_gain * gain
    return end + (t_gain * (-gain) if loss_credit else 0.0)


def main():
    print("31.1 같은 세전 돈 100, 두 배")
    for t in (0.12, 0.22, 0.32):
        print(f"  인출 때 {t * 100:.0f}%: 전통형 {traditional(2, t):.1f},"
              f" 로스형 {roth(2):.1f}, 과세 {taxable(2):.2f}")
    cut, tx = 0.15 * 78, taxable(2)
    print(f"  과세 = 156 - 이익 78 x 15% = 156 - {cut:.2f} = {tx:.2f}")
    tx21 = taxable(2, t_gain=0.22)
    print(f"  21장 과세(이익에 22%): 156 - 78 x 22% = {tx21:.2f}")
    print()
    print("31.2 두 배 / 반 (전통형은 인출 때 22%)")
    for g in (2.0, 0.5):
        lc = taxable(g, loss_credit=True)
        print(f"  x{g}: 전통형 {traditional(g):.2f}, 로스형 {roth(g):.2f},"
              f" 과세 {taxable(g):.2f}, 과세+손실공제 {lc:.2f}")
    print()
    print("배수를 넓혀 보기(전통형 인출 22%, 과세 이익 15%):")
    print("   배수   전통형   로스형     과세  과세+공제  과세-로스")
    for g in (0.25, 0.5, 0.8, 1.0, 1.25, 2.0, 4.0, 10.0):
        a, b = traditional(g), roth(g)
        c, d = taxable(g), taxable(g, loss_credit=True)
        print(f"  {g:>5}{a:>9.2f}{b:>9.2f}{c:>9.2f}{d:>11.2f}{c - b:>10.2f}")
    print("  과세가 로스형보다 덜 남기는 몫 = 0.15 x 78 x (g-1) (g>1일 때)")
    print()
    print("인출 때 세율을 넓혀 보기(두 배): 전통형 - 로스형")
    for t in (0.0, 0.10, 0.15, 0.22, 0.30, 0.40):
        print(f"  {t * 100:>4.0f}%: {traditional(2, t) - roth(2):+7.1f}")
    print("  두 계좌가 같아지는 인출 세율 = 납입 때 세율 22% (배수와 무관)")
    print()
    print("31.3 한국 예시(국세만, 34장의 공제율 15%와 연금소득세 5%)")
    pay = 9_000_000
    credit = round(pay * 0.15)
    net = pay - credit
    end = pay * 2
    tax = round(end * 0.05)
    left = end - tax
    print(f"  납입 {pay:,} 세액공제 {credit:,} 순부담 {net:,}")
    print(f"  두 배 {end:,} 국세 5% {tax:,} 남는 돈 {left:,}")
    print(f"  순부담 대비 {left / net:.2f}배")
    print("  (계좌 밖에서 두 배면 2.00배, 계좌 밖 세금 제외)")
    ages = ((0.05, "70세 미만"), (0.04, "70세 이상 80세 미만"),
            (0.03, "80세 이상"))
    for rate, age in ages:
        v = end * (1 - rate)
        print(f"  연금소득세 {rate * 100:.0f}%({age}): 남는 돈 {v:,.0f},"
              f" 순부담 대비 {v / net:.3f}배")
    net12 = pay - round(pay * 0.12)
    print(f"  공제율 12%(다른 소득 구간): 순부담 {net12:,},"
          f" 순부담 대비 {left / net12:.3f}배")


if __name__ == "__main__":
    main()
