"""Chapter 21, try it: arithmetic of three accounts, the gross rate
for 4% after tax, and the site's region patterns.

Standard library only. Reads no file and no network.
Numbers follow section 21.2 (pre-tax 100, doubling, 22% tax).
"""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")  # -I ignores PYTHONIOENCODING


# ---- 1. three ways to save the same pre-tax 100
def traditional(pre, growth, t_out):
    """Traditional (deferred): all goes in, all is taxed on the way out."""
    return pre * growth * (1 - t_out)


def roth(pre, growth, t_in):
    """Roth-type: tax first, no tax on the way out."""
    return pre * (1 - t_in) * growth


def taxable_end(pre, growth, t_in, t_gain):
    """Taxable: after-tax money goes in, gain is taxed at the end."""
    base = pre * (1 - t_in)
    gain = base * (growth - 1)
    return base + gain * (1 - t_gain)


def taxable_yearly(pre, r, years, t_in, t_gain):
    """Taxable, each year's gain taxed (tax eats compounding)."""
    w = pre * (1 - t_in)
    for _ in range(years):
        w *= 1 + r * (1 - t_gain)
    return w


print("1) pre-tax 100, doubles by retirement, 22% tax")
print(f"   traditional {traditional(100, 2, 0.22):.1f},"
      f" Roth-type {roth(100, 2, 0.22):.1f},"
      f" taxable (gain taxed at end) "
      f"{taxable_end(100, 2, 0.22, 0.22):.2f}")

print("2) 22% when saving, another rate at withdrawal")
for t_out in (0.12, 0.22, 0.32):
    print(f"   at withdrawal {t_out:.0%}:"
          f" traditional {traditional(100, 2, t_out):.0f},"
          f" Roth-type {roth(100, 2, 0.22):.0f}")

print("3) longer horizons (2x, 4x, 8x): gap to the taxable account")
for g in (2, 4, 8):
    a, c = roth(100, g, 0.22), taxable_end(100, g, 0.22, 0.22)
    print(f"   {g}x: Roth-type {a:.1f}, taxable {c:.1f},"
          f" gap {a - c:.1f} ({(a - c) / a:.1%})")

print("4) taxed every year: 7.2% for 10 years (about 2x), 22% tax")
g10 = 1.072 ** 10
end_tax = taxable_end(100, g10, 0.22, 0.22)
yr_tax = taxable_yearly(100, 0.072, 10, 0.22, 0.22)
print(f"   once at the end {end_tax:.1f}, every year {yr_tax:.1f},"
      f" Roth-type {roth(100, g10, 0.22):.1f}")

# ---- 2. gross withdrawal rate that leaves 4% after tax
print("5) gross rate from a deferred account for 4% net"
      " = 4% / (1 - tax)")
for tau in (0.0, 0.10, 0.22, 0.32):
    gross = 0.04 / (1 - tau)
    print(f"   tax {tau:>4.0%}: gross {gross:.2%},"
          f" of which tax {gross - 0.04:.2%}")

# ---- 3. the site's region patterns
#   (build_digitallab.py:189-190; non-English words are written
#    as \u escapes, which match the same text)
RX_US = re.compile(r"United States|\ubbf8\uad6d|Estados Unidos"
                   r"|401\(k\)|\bIRA\b")
RX_KR = re.compile(r"Korea|\ud55c\uad6d|Corea|\ud1f4\uc9c1"
                   r"|\bIRP\b|\bDC\b|\uc5f0\uae08\uc800\ucd95")


def region(name):
    if RX_US.search(name):
        return "us"
    return "kr" if RX_KR.search(name) else "la"


rows = ["United States — 401(k)", "United States — IRA",
        "Korea — DC and IRP", "Chile — AFP", "Mexico — Afore",
        "Colombia, Peru", "Brazil — closed pension entities"]
print("6) seven system names -> data-region")
for r in rows:
    print(f"   {r} → {region(r)}")

tricky = ["Washington DC — public plan", "Puerto Rico — IRA",
          "Korean American 401(k)", "IRAN — pension",
          "Brasil — PGBL", "IRP fund", "Canada — RRSP"]
print("7) made-up names (where the patterns are weak)")
for r in tricky:
    print(f"   {r} → {region(r)}")

# ---- 4. imitate the chip filter (applyReg in merge_dl.py)
table = [(r, region(r)) for r in rows]
for pick in ("all", "us", "kr", "la"):
    shown = [r for r, g in table if pick == "all" or g == pick]
    print(f"8) chip {pick}: rows shown {len(shown)}")

# aria-pressed update: chips inside the table box vs. moved out
in_box = {"all": True, "us": False, "kr": False, "la": False}
in_side = dict(in_box)
pick = "kr"
for k in in_box:          # applyReg only fixes buttons in the box
    in_box[k] = (k == pick)
print("9) pressed state after clicking kr")
print("   buttons inside the box:",
      [k for k, v in in_box.items() if v])
print("   buttons in the side panel:",
      [k for k, v in in_side.items() if v])
