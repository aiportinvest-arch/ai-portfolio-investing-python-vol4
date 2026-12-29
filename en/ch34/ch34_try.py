"""Chapter 34, try it yourself: the sums of Sections 34.1-34.3 and where a steady income
enters the withdrawals.

Standard library only. Reads no file.
(1) Tax credit, risk-asset limit, pension withholding and the tax on virtual
    assets held outside the accounts. Rates and limits are those of the table in
    Section 34.2 of the main book (Korea, in KRW).
(2) The 'fixed' rule of vi8.withdraw, ported and checked on hand examples
    (the same values as vi8.tests).
(3) Synthetic data (142 months from normal numbers, not real market data):
    1,000 lives of 60 years (720 months) by the stationary block bootstrap,
    same saving and living cost, steady income of 0%, 50% or 80%; count the
    lives with a shortfall. No costs or inflation.
"""
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")


def won(x):
    return f"KRW {x:,.0f}"


# ---------------------------------------------------------------- (1) sums
print("(1) Sums of Sections 34.1-34.3")
for saving, irp in ((9_000_000, 0), (7_000_000, 3_000_000), (4_000_000, 6_000_000)):
    rec = min(min(saving, 6_000_000) + irp, 9_000_000)
    print(f"    pension savings {saving // 1000:,}k + IRP {irp // 1000:,}k"
          f" -> counted {rec // 1000:,}k,")
    print(f"        credit at 15% {won(rec * 0.15)}, at 12% {won(rec * 0.12)}")
print(f"    70% risk-asset limit on KRW 100 million: {won(1e8 * 0.70)}"
      "\n        (virtual assets are not listed: KRW 0 inside the account)")
for age, rate in (("under 70", 0.05), ("70-79", 0.04), ("80 and over", 0.03)):
    print(f"    pension of KRW 12 million a year, {age}:"
          f" national tax withheld {won(12_000_000 * rate)}")


def crypto_tax(gain, deduction=2_500_000, rate=0.22):
    """Rule due 2027-01-01: 22% of the yearly net gain above KRW 2.5 million."""
    return max(gain - deduction, 0) * rate


for g in (2_000_000, 10_000_000, 30_000_000):
    t = crypto_tax(g)
    print(f"    gain outside accounts {won(g)}:\n"
          f"        tax {won(t)}, after tax {won(g - t)}")
print(f"    same year coin A +15 million, coin B -7 million (one person, net):\n"
      f"        tax {won(crypto_tax(15_000_000 - 7_000_000))}")


# ---------------------------------------------------------------- (2) vi8.withdraw
def withdraw_fixed(W, r, S, I, tau):
    """W starting wealth, r monthly returns, S yearly living cost,
    I yearly steady income, tau withdrawal tax rate.
    Returns the monthly shortfalls and the final balance."""
    need = (S - I) / 12.0
    short = []
    for rt in r:
        pay = min(need / (1.0 - tau), W)          # pre-tax draw, capped by balance
        short.append(max(need - pay * (1.0 - tau), 0.0))
        W = (W - pay) * (1 + rt)
    return short, W


def n_short(sh):
    return sum(1 for x in sh if x > 0)


print("\n(2) Hand examples (the values tested at vi8.py:143-153)")
sh, Wf = withdraw_fixed(10.0, [0.0] * 24, 1.2, 0.0, 0.0)
print(f"    wealth 10, cost 1.2, zero return, 24 months:"
      f" balance {Wf:.2f}, short months {n_short(sh)}")
sh, Wf = withdraw_fixed(1.0, [0.0] * 24, 1.2, 0.0, 0.0)
print(f"    with wealth 1.0: balance {Wf:.2f}, short months {n_short(sh)}"
      " (empty after 10 months)")
sh, Wf = withdraw_fixed(10.0, [0.0] * 24, 1.2, 0.6, 0.0)
print(f"    steady income half the cost (0.6): balance {Wf:.2f}"
      " (0.05 a month)")
sh, Wf = withdraw_fixed(10.0, [0.0] * 12, 1.0, 0.0, 0.5)
print(f"    tax 50%, cost 1.0, 12 months: balance {Wf:.2f} (2.0 drawn pre-tax)")

# ---------------------------------------------------------------- (3) synthetic lives
rng = random.Random(20261008)
N_MONTHS, LIVES, L = 142, 1000, 6.0
panel = [(rng.gauss(0.0075, 0.043), rng.gauss(0.0025, 0.020),
          max(rng.gauss(0.030, 0.200), -0.85)) for _ in range(N_MONTHS)]
eq_mean = statistics.fmean(p[0] for p in panel)
btc_mean = statistics.fmean(p[2] for p in panel)
# shift of the bitcoin mean (same idea as vi8.level_returns)
LEVEL = {"as stocks": eq_mean - btc_mean, "synth. history": 0.0}


def life_index(rng):
    out, pos = [], rng.randrange(N_MONTHS)
    for t in range(720):
        if t > 0 and rng.random() < 1.0 / L:
            pos = rng.randrange(N_MONTHS)
        out.append(pos % N_MONTHS)
        pos += 1
    return out


LIVES_IDX = [life_index(rng) for _ in range(LIVES)]


def port_returns(idx, w, shift):
    return [(1 - w) * (0.6 * panel[i][0] + 0.4 * panel[i][1]) + w * (panel[i][2] + shift)
            for i in idx]


def save(r):
    W = 0.0
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    return W


R0 = [port_returns(ix, 0.0, 0.0) for ix in LIVES_IDX]
W0s = [save(r) for r in R0]
med = statistics.median(W0s)
S = 0.04 * med
print(f"\n(3) {LIVES} synthetic lives: save 1 a year for 30 years, then draw"
      " a fixed sum.")
print(f"    living cost S = 4% of the no-bitcoin median at retirement"
      f" {med:.1f} = {S:.3f}")
print("    share of lives with a shortfall (tax 22%, synthetic data)")
for lv, shift in LEVEL.items():
    for w in (0.0, 0.05):
        if w == 0.0 and lv != "as stocks":
            continue
        Rs = R0 if w == 0.0 else [port_returns(ix, w, shift) for ix in LIVES_IDX]
        Ws = W0s if w == 0.0 else [save(r) for r in Rs]
        cells = []
        for I in (0.0, 0.5, 0.8):
            k = sum(1 for W, r in zip(Ws, Rs)
                    if n_short(withdraw_fixed(W, r[360:], S, I * S, 0.22)[0]))
            cells.append(f"inc {int(I * 100):2d}% {k / LIVES * 100:5.1f}%")
        name = "no bitcoin" if w == 0 else "5%, " + lv
        print(f"    {name:18s} " + "  ".join(cells))
