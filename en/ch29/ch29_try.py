"""Chapter 29, try it yourself: a loss at a set time
(the vj8.py shock experiment with the standard library only).

Monthly returns are synthetic (142 months drawn from normal
distributions, not market data).
1) Show the portfolio return of the shock month by arithmetic
   (other assets at 0).
2) From the synthetic 142 months draw 800 lives x 720 months with a
   stationary block bootstrap (mean 6 months). Thirty years of saving
   (1/12 a month), then thirty years of fixed withdrawals.
   Living cost S = 4% of median retirement wealth without bitcoin.
   Bitcoin's mean is moved to the stock mean (the engine's 'equal'
   level). The shock replaces that month's return; it is not added.
"""
import random
import statistics

SEED = 20261008
N_HIST, T, LIVES, L_BLOCK = 142, 720, 800, 6.0
CO, CC = 0.0002, 0.002     # vh8.py:19 turnover cost (stocks and
                           # bonds, bitcoin)
SHOCKS = {"none": None, "m300": 300, "m366": 366, "m480": 480}


def synth(rng):
    """Synthetic real monthly returns (stocks, bonds, bitcoin).
    Bitcoin is cut off at -80%."""
    h = []
    for _ in range(N_HIST):
        h.append([rng.gauss(0.007, 0.042), rng.gauss(0.001, 0.018),
                  max(rng.gauss(0.045, 0.21), -0.8)])
    eq_mean = statistics.fmean(x[0] for x in h)
    bt_mean = statistics.fmean(x[2] for x in h)
    # bitcoin's mean -> stock mean (vi8.level_returns, 'equal')
    for x in h:
        x[2] = x[2] - bt_mean + eq_mean
    return h


def sb_index(rng):
    """One row of stationary block bootstrap indices (core8.sb_index).
    Each month starts a new block with probability 1/L."""
    out, pos = [], 0
    for t in range(T):
        if t == 0 or rng.random() < 1.0 / L_BLOCK:
            pos = rng.randrange(N_HIST)
        else:
            pos = (pos + 1) % N_HIST
        out.append(pos)
    return out


def port(path, w):
    """Monthly returns of one life (vh8.port).
    Each month reset to 60/40 x (1-w) plus bitcoin w, less costs."""
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    pe = pb = pc = 0.0
    out = []
    for e, b, c in path:
        gross = te * e + tb * b + tc * c
        cost = CO * (abs(te - pe) + abs(tb - pb)) + CC * abs(tc - pc)
        out.append(gross - cost)
        g1 = 1 + gross
        pe = te * (1 + e) / g1
        pb = tb * (1 + b) / g1
        pc = tc * (1 + c) / g1
    return out


def save(r):
    W = 0.0
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    return W


def short_any(W, r, S):
    need = S / 12.0
    for t in range(360, 720):
        pay = min(need, W)
        if need - pay > 1e-12:
            return True
        W = (W - pay) * (1 + r[t])
    return False


def main():
    rng = random.Random(SEED)
    print("1) Shock-month portfolio return (other assets set to 0):")
    for w in (0.0, 0.05, 0.10, 0.15):
        btc_only = w * -0.70 + 0.0
        joint = 0.6 * (1 - w) * -0.20 + w * -0.70
        print(f"  weight {w * 100:4.0f}%: bitcoin only"
              f" {btc_only * 100:6.1f}%"
              f"   with stocks {joint * 100:6.1f}%")
    hist = synth(rng)
    paths = [[hist[i] for i in sb_index(rng)] for _ in range(LIVES)]
    W0 = sorted(save(port(p, 0.0)) for p in paths)
    S = 0.04 * statistics.median(W0)
    print(f"\n2) Synthetic data, {LIVES} lives: median wealth at"
          " retirement without\n"
          f"   bitcoin {statistics.median(W0):.2f},"
          f" living cost S = {S:.3f}")
    print("(share of lives with a shortfall)")
    print("shock  kind      weight 0% weight 5%")
    res = {}
    for sn, m in SHOCKS.items():
        for kind in ("btc", "joint"):
            if m is None and kind == "joint":
                continue
            row = []
            for w in (0.0, 0.05):
                cnt = 0
                for p in paths:
                    q = list(p)
                    if m is not None:
                        e, b, c = q[m]
                        e2 = -0.20 if kind == "joint" else e
                        q[m] = (e2, b, -0.70)
                    r = port(q, w)
                    cnt += short_any(save(r), r, S)
                row.append(cnt / LIVES)
            res[(sn, kind)] = row
            a, b = row[0] * 100, row[1] * 100
            print(f"{sn:<6} {kind:<7}{a:>10.1f}%{b:>9.1f}%")
    base = res[("none", "btc")]
    print("\nIncrease over no shock (points):")
    for (sn, kind), row in res.items():
        if sn == "none":
            continue
        d0, d5 = (row[0] - base[0]) * 100, (row[1] - base[1]) * 100
        print(f"  {sn:<6}{kind:<7}{d0:+6.1f} {d5:+6.1f}")


if __name__ == "__main__":
    main()
