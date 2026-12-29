"""Chapter 22, try it: RMD start age, two savers' 5% slice, the RMD
share of the balance, and a one-life withdraw_rmd.

Standard library only. Rule numbers come from the table in section
22.3 of the main book (read 2026-10-10) and vk8.py:23-25.
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")

# vk8.py:23-24 (IRS Publication 590-B Table III, ages 72-100)
ULT = {72: 27.4, 73: 26.5, 74: 25.5, 75: 24.6, 76: 23.7, 77: 22.9,
       78: 22.0, 79: 21.1, 80: 20.2, 81: 19.4, 82: 18.5, 83: 17.7,
       84: 16.8, 85: 16.0, 86: 15.2, 87: 14.4, 88: 13.7, 89: 12.9,
       90: 12.2, 91: 11.5, 92: 10.8, 93: 10.1, 94: 9.5, 95: 8.9,
       96: 8.4, 97: 7.8, 98: 7.3, 99: 6.8, 100: 6.4}


# ---- 1. start age: the table's two conditions, word for word
def rmd_start(birth):
    # reach 72 after 2022 and 73 before 2033
    c73 = birth + 72 > 2022 and birth + 73 < 2033
    c75 = birth + 74 > 2032       # reach 74 after 2032
    if c73 and c75:
        return "73 or 75 (both conditions apply)"
    if c75:
        return "75"
    if c73:
        return "73"
    return "72 (or an earlier rule)"


print("1) first required-withdrawal age by birth year"
      " (both conditions as written)")
for b in (1950, 1951, 1955, 1958, 1959, 1960, 1961, 1964):
    print(f"   born {b}: {rmd_start(b)}")

# ---- 2. two savers
print("2) 2026 limits and a 5% slice")
cases = [("Ana, 45, 401(k)", 24500),
         ("if Ana were 61", 24500 + 11250),
         ("if Ana were 52", 24500 + 8000),
         ("Ben, 62, IRA", 7500 + 1100)]
for who, c in cases:
    print(f"   {who}: contribution ${c:,}, 5% = ${0.05 * c:,.1f}")

# ---- 3. RMD against the balance, return 0% and real 4%
print("3) balance 100 at 73, only the RMD comes out each year"
      " (start of year)")
print("   age   div.  RMD/bal.  | 0%:   RMD   bal. |"
      " real 4%: RMD  bal.")
b0 = b4 = 100.0
for age in range(73, 96):
    d = ULT[age]
    m0, m4 = b0 / d, b4 / d
    if age in (73, 75, 80, 85, 90, 95):
        print(f"   {age:>3}  {d:>4.1f}  {1 / d:>6.2%}    |"
              f"  {m0:>6.2f} {b0:>6.1f} |  {m4:>6.2f} {b4:>6.1f}")
    b0 = b0 - m0
    b4 = (b4 - m4) * 1.04

# ---- 4. excise tax on a missed RMD
print("4) missed $1,000: excise 25% = $", 0.25 * 1000,
      ", corrected within two years 10% = $", 0.10 * 1000)


# ---- 5. vk8.withdraw_rmd for one life (same order of steps)
def withdraw_rmd_one(W0, r_month, S, tau, start_age=65,
                     rmd_age=73, T=360):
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


print("5) start 80, net spending 3.2 (4%), 30 years,"
      " several monthly returns")
print("   return   tax  RMD age  forced  moved(net)  shortfall"
      "  acct+pot at 94")
for rm in (0.0, 0.003, 0.005):
    for tau in (0.0, 0.22):
        for ra in (73, 75):
            a, s, f, m, sh = withdraw_rmd_one(
                80.0, rm, 3.2, tau, rmd_age=ra)
            yn = "yes" if f else "no"
            print(f"   {rm:>5.1%}  {tau:>4.0%}  {ra:>5}    {yn:<6}"
                  f" {m:>8.2f}  {sh:>9.2f}  {a + s:>12.2f}")
