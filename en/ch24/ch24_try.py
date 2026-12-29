"""Chapter 24, try it: put a tax on fixed withdrawals and compare
with a remaining-years withdrawal.

Standard library only. The 142-month 'history' is synthetic data
drawn from normal distributions, not real performance. The
structure follows x8.retire_accounts: 30 years of saving (1/12 a
month), then 30 years of withdrawals.
"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
rng = random.Random(43)
M, LIVES, L = 142, 1000, 6.0
# synthetic real monthly returns (stocks, bonds, bitcoin)
HIST = [(rng.gauss(0.006, 0.043), rng.gauss(0.001, 0.015),
         rng.gauss(0.035, 0.20)) for _ in range(M)]
mean_eq = sum(h[0] for h in HIST) / M
mean_bt = sum(h[2] for h in HIST) / M
# bitcoin mean = stock mean
EQUAL = [(e, b, c - mean_bt + mean_eq) for e, b, c in HIST]


def sb_path(n=720):
    """Stationary bootstrap: blocks of mean length L."""
    out, pos = [], rng.randrange(M)
    for t in range(n):
        if t > 0 and rng.random() < 1.0 / L:
            pos = rng.randrange(M)
        out.append(pos)
        pos = (pos + 1) % M
    return out


PATHS = [sb_path() for _ in range(LIVES)]


def life(hist, path, w, taus):
    r = [0.6 * (1 - w) * hist[i][0] + 0.4 * (1 - w) * hist[i][1]
         + w * hist[i][2] for i in path]
    W = 0.0
    for t in range(360):
        W = (W + 1 / 12) * (1 + r[t])
    w360, ruined = W, []
    for tau in taus:          # fixed: 4% net = 4%/(1-tax) gross
        Wf, wd = w360, 0.04 / 12 * w360 / (1 - tau)
        for t in range(360, 720):
            Wf = (Wf - wd) * (1 + r[t])
            if Wf <= 0:
                break
        ruined.append(Wf <= 0)
    Wp, spend = w360, []      # remaining-years rule
    for k in range(30):
        a = Wp / (30 - k)
        spend.append(a)
        for m in range(12):
            Wp = max((Wp - a / 12) * (1 + r[360 + 12 * k + m]),
                     0.0)
    return w360, ruined, min(s / spend[0] for s in spend)


def p10(xs):
    return sorted(xs)[len(xs) // 10]


print("1) gross amount needed for 4% net"
      " (share of wealth at retirement)")
for tau in (0.0, 0.10, 0.22, 0.32):
    print(f"   tax {tau:>4.0%}: {0.04 / (1 - tau):.2%}")

print("2) synthetic data, 1,000 people: lives run out (%) and"
      " lowest spending / first year")
print("   scenario   weight  tax0 tax22 tax32 |"
      " rule, worst 10%  median at retirement")
for name, hist in (("history", HIST), ("equal_mean", EQUAL)):
    for w in (0.0, 0.10):
        res = [life(hist, p, w, (0.0, 0.22, 0.32))
               for p in PATHS]
        rr = [100 * sum(x[1][j] for x in res) / LIVES
              for j in range(3)]
        med = sorted(x[0] for x in res)[LIVES // 2]
        print(f"   {name:<10} {w:>4.0%}  {rr[0]:>5.1f}"
              f" {rr[1]:>5.1f} {rr[2]:>5.1f} |"
              f"       {p10([x[2] for x in res]):>6.1%}"
              f"       {med:>7.1f}")

print("3) main book results (real data, 20,000 people;"
      " recomputed in 24.5)")
BOOK = {("history", 0): (1.7, 11.0, 86.4),
        ("history", 10): (0.2, 1.3, 85.7),
        ("equal_mean", 0): (1.7, 11.0, 86.4),
        ("equal_mean", 10): (8.8, 22.3, 70.0)}
for (name, w), (a, b, c) in BOOK.items():
    print(f"   {name:<10} w{w:<3} tax0 {a:>4.1f}%"
          f"  tax22 {b:>4.1f}%  rule, worst 10% {c}%")
