"""Chapter 9, try it: spot ETF versus direct holding
(desc8._q9_path rewritten in pure Python).

Standard library only. Monthly returns are SYNTHETIC data (142
months drawn from normal distributions), not market data. From
those 142 months a stationary block bootstrap (mean block 6
months) draws 10-year (120-month) paths. All six scenarios share
the same paths and the same failure draws (common random numbers).
"""

import random
import sys
import statistics

SEED = 20261008
N_MONTHS, T, NPATHS, L_BLOCK = 142, 120, 3000, 6.0

# (annual fee, crypto one-way cost, annual custody-failure
# probability, loss on failure): same values as desc8.py:70-74
Q9_SCEN = {
    "E1": (0.0025, 0.0002, 0.0, 0.0),
    "E2": (0.0012, 0.0002, 0.0, 0.0),
    "D1": (0.0, 0.005, 0.0, 0.0),
    "D2": (0.0, 0.005, 0.005, 1.0),
    "D3": (0.0, 0.005, 0.02, 0.5),
    "D4": (0.0, 0.005, 0.02, 1.0),
}


def synth(rng):
    """Synthetic monthly returns (stock, bond, bitcoin). Bitcoin is
    cut off so it never falls below -90%."""
    out = []
    for _ in range(N_MONTHS):
        eq = rng.gauss(0.008, 0.043)
        bd = rng.gauss(0.003, 0.020)
        bt = max(rng.gauss(0.040, 0.220), -0.9)
        out.append((eq, bd, bt))
    return out


def sb_index(n, total, rng):
    """One stationary-block-bootstrap index: each month a new block
    starts with probability 1/L (same idea as core8.sb_index)."""
    idx = []
    pos = 0
    for t in range(n):
        if t == 0 or rng.random() < 1.0 / L_BLOCK:
            pos = rng.randrange(total)
        else:
            pos = (pos + 1) % total
        idx.append(pos)
    return idx


def q9_path(X, idx, fee, ccost, pf, lf, U):
    """desc8._q9_path line by line. Month one is January
    (cal = t % 12); at quarter ends (Mar, Jun, Sep, Dec) the mix
    goes back to 57/38/5."""
    h0, h1, h2 = 0.57, 0.38, 0.05
    c0 = 0.95 * 0.0002 + 0.05 * ccost
    h0 *= 1 - c0
    h1 *= 1 - c0
    h2 *= 1 - c0
    nfail = 0
    for t in range(len(idx)):
        r = X[idx[t]]
        h0 *= 1 + r[0]
        h1 *= 1 + r[1]
        h2 *= 1 + r[2] - fee / 12
        if U[t] < pf / 12:
            h2 *= 1 - lf
            nfail += 1
        V = h0 + h1 + h2
        if (t % 12) % 3 == 2:
            n0, n1, n2 = 0.57 * V, 0.38 * V, 0.05 * V
            cost = (abs(n0 - h0) + abs(n1 - h1)) * 0.0002 + abs(
                n2 - h2
            ) * ccost
            sc = (V - cost) / V
            h0, h1, h2 = n0 * sc, n1 * sc, n2 * sc
    return h0 + h1 + h2, nfail


def q05(a):
    s = sorted(a)
    return s[int(0.05 * (len(s) - 1))]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rng = random.Random(SEED)
    X = synth(rng)
    IDX = [sb_index(T, N_MONTHS, rng) for _ in range(NPATHS)]
    U = [[rng.random() for _ in range(T)] for _ in range(NPATHS)]
    W, F = {}, {}
    for k, (fee, cc, pf, lf) in Q9_SCEN.items():
        res = [
            q9_path(X, IDX[b], fee, cc, pf, lf, U[b])
            for b in range(NPATHS)
        ]
        W[k] = [w for w, _ in res]
        F[k] = [n for _, n in res]
    print(
        f"Synthetic data, {N_MONTHS} months; {NPATHS} ten-year paths,"
        f" seed {SEED}"
    )
    print(
        "Scenario  median     5th pct   share of paths with a failure"
    )
    for k in Q9_SCEN:
        ratio = [a / b for a, b in zip(W[k], W["E1"])]
        share = sum(1 for n in F[k] if n > 0) / NPATHS
        print(
            f"{k:<8} {statistics.median(ratio):9.4f} {q05(ratio):9.4f}"
            f" {share * 100:8.1f}%"
        )
    # split D4 by failure count
    ratio4 = [a / b for a, b in zip(W["D4"], W["E1"])]
    print(
        "D4 by failure count: count, share of paths, median ratio"
    )
    for n in range(0, 4):
        grp = [r for r, f in zip(ratio4, F["D4"]) if f == n]
        if grp:
            print(
                f"  {n}x  {len(grp) / NPATHS * 100:5.1f}% "
                f" {statistics.median(grp):.4f}"
            )
    for p in (0.005, 0.02):
        th = 1 - (1 - p / 12) ** T
        print(
            f"{p * 100:g}% a year: chance of at least one failure in 10"
            f" years (theory):"
            f" {th * 100:.1f}%"
        )


if __name__ == "__main__":
    main()
