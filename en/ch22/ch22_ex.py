"""Chapter 22, exercise answers (standard library).
withdraw_rmd_one is the one in ch22_try.py."""
import contextlib
import os
import runpy
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
# hide ch22_try's printing; only its functions are needed
with open(os.devnull, "w", encoding="utf-8") as _n, \
        contextlib.redirect_stdout(_n):
    T = runpy.run_path(
        str(Path(__file__).with_name("ch22_try.py")))
ULT, one = T["ULT"], T["withdraw_rmd_one"]

# 1. age 73, prior year-end balance $500,000
print(f"1) RMD = 500,000 / {ULT[73]} = ${500000 / ULT[73]:,.2f}")
# 2. that amount missed
m = 500000 / ULT[73]
print(f"2) excise 25% = ${0.25 * m:,.2f}, corrected within two"
      f" years 10% = ${0.10 * m:,.2f}")
# 3. first age at which the RMD share passes 5%
age = next(a for a in sorted(ULT) if 1 / ULT[a] > 0.05)
print(f"3) age {age} (divisor {ULT[age]}, {1 / ULT[age]:.2%})")
# 4. does the RMD change total wealth at zero tax?
#    no rule = RMD age 200
for tau in (0.0, 0.22):
    a1, s1, *_ = one(80.0, 0.005, 3.2, tau, rmd_age=73)
    a0, s0, *_ = one(80.0, 0.005, 3.2, tau, rmd_age=200)
    print(f"4) tax {tau:.0%}: with rule {a1 + s1:.2f}, without"
          f" {a0 + s0:.2f}, gap {a1 + s1 - a0 - s0:+.2f}")
