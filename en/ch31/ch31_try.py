"""Chapter 31, try it yourself: widen the arithmetic of taxes and
account location (Sections 31.1-31.3 of the main book).

Assumptions (Section 31.0 of the main book): 22% tax on pay and on
withdrawals, 15% on the gain of a taxable account, no loss deduction,
no fees, the slice grows g-fold once. Arithmetic on assumed rates, not
the tax rules of any country.
"""
T_IN, T_GAIN = 0.22, 0.15


def traditional(g, t_out=T_IN, pre=100.0):
    """Traditional (deferred): put in the pre-tax 100 as it is, pay
    t_out on the whole amount when taken out."""
    return pre * g * (1 - t_out)


def roth(g, t_in=T_IN, pre=100.0):
    """Roth type: pay t_in first, invest the rest, no tax later."""
    return pre * (1 - t_in) * g


def taxable(g, t_in=T_IN, t_gain=T_GAIN, pre=100.0,
            loss_credit=False):
    """Taxable: pay t_in first, then t_gain on the gain at the end.
    With loss_credit, t_gain of a loss is given back."""
    base = pre * (1 - t_in)
    end = base * g
    gain = end - base
    if gain > 0:
        return end - t_gain * gain
    return end + (t_gain * (-gain) if loss_credit else 0.0)


def main():
    print("31.1 The same pre-tax 100, doubled")
    for t in (0.12, 0.22, 0.32):
        print(f"  {t * 100:.0f}% at withdrawal: traditional"
              f" {traditional(2, t):.1f}, Roth {roth(2):.1f},"
              f" taxable {taxable(2):.2f}")
    cut, tx = 0.15 * 78, taxable(2)
    print(f"  taxable = 156 - gain 78 x 15% = 156 - {cut:.2f}"
          f" = {tx:.2f}")
    tx21 = taxable(2, t_gain=0.22)
    print(f"  chapter 21 taxable (22% on gain): 156 - 78 x 22%"
          f" = {tx21:.2f}")
    print()
    print("31.2 Doubled / halved (traditional pays 22% at withdrawal)")
    for g in (2.0, 0.5):
        lc = taxable(g, loss_credit=True)
        print(f"  x{g}: traditional {traditional(g):.2f},"
              f" Roth {roth(g):.2f}, taxable {taxable(g):.2f},\n"
              f"        taxable + loss deduction {lc:.2f}")
    print()
    print("Wider multiples (traditional 22% out, taxable 15% on gain):")
    print("  multiple  trad.    Roth  taxable  tax+ded  taxable-Roth")
    for g in (0.25, 0.5, 0.8, 1.0, 1.25, 2.0, 4.0, 10.0):
        a, b = traditional(g), roth(g)
        c, d = taxable(g), taxable(g, loss_credit=True)
        print(f"  {g:>6}{a:>9.2f}{b:>8.2f}{c:>9.2f}{d:>9.2f}"
              f"{c - b:>10.2f}")
    print("  Taxable leaves less than Roth by 0.15 x 78 x (g-1)"
          " when g>1")
    print()
    print("Wider withdrawal rates (doubled): traditional - Roth")
    for t in (0.0, 0.10, 0.15, 0.22, 0.30, 0.40):
        gap = traditional(2, t) - roth(2)
        print(f"  {t * 100:>4.0f}%: {gap:+7.1f}")
    print("  The two are equal at a withdrawal rate of 22%, the rate"
          " paid in\n  (whatever the multiple)")
    print()
    print("31.3 Korean example (national tax only: 15% credit rate and"
          " 5%\n     pension income tax, chapter 34)")
    pay = 9_000_000
    credit = round(pay * 0.15)
    net = pay - credit
    end = pay * 2
    tax = round(end * 0.05)
    left = end - tax
    print(f"  contribution {pay:,}, tax credit {credit:,},"
          f" net cost {net:,}")
    print(f"  doubled {end:,}, 5% national tax {tax:,},"
          f" left {left:,}")
    print(f"  {left / net:.2f} times the net cost")
    print("  (doubled outside the account: 2.00 times,"
          " before that tax)")
    ages = ((0.05, "under 70"), (0.04, "70 to under 80"),
            (0.03, "80 and over"))
    for rate, age in ages:
        v = end * (1 - rate)
        print(f"  pension tax {rate * 100:.0f}% ({age}): left"
              f" {v:,.0f}, {v / net:.3f} times")
    net12 = pay - round(pay * 0.12)
    print(f"  12% credit (another income band): net cost {net12:,},\n"
          f"  {left / net12:.3f} times")


if __name__ == "__main__":
    main()
