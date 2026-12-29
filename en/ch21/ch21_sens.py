"""Chapter 21, vary it: tax rate when saving and withdrawing, the
horizon, and how a taxable account is taxed (standard library only,
illustrative assumptions)."""
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("A) traditional / Roth = (1 - rate out) / (1 - rate in)"
      "  (no return, no horizon)")
outs = (0.0, 0.12, 0.22, 0.32)
print("   in\\out    " + "".join(f"{t:>8.0%}" for t in outs))
for t_in in (0.12, 0.22, 0.32):
    print(f"   {t_in:>8.0%}  " + "".join(
        f"{(1 - t_out) / (1 - t_in):>8.3f}" for t_out in outs))

print("B) 5% a year, 22% tax (in, out and gains):"
      " spendable from pre-tax 100")
print("   years   trad.     Roth  taxable(end)  taxable(yearly)")
for yrs in (10, 20, 30, 40):
    g = 1.05 ** yrs
    trad, roth = 100 * g * 0.78, 78 * g
    end = 78 + 78 * (g - 1) * 0.78
    yearly = 78 * (1 + 0.05 * 0.78) ** yrs
    print(f"   {yrs:>3}y  {trad:>7.1f}  {roth:>7.1f}  {end:>11.1f}"
          f"  {yearly:>14.1f}")

print("C) gross rate for 3, 4, 5% net (tax 0, 10, 22, 32%)")
for net in (0.03, 0.04, 0.05):
    print(f"   net {net:.0%}: " + ", ".join(
        f"{t:.0%}→{net / (1 - t):.2%}"
        for t in (0.0, 0.10, 0.22, 0.32)))
