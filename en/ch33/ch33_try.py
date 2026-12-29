"""Chapter 33, try it yourself: count the 270 cells, then follow the screen's colour rule
and the skeleton of the verdict rule.

Standard library only. Reads no file.
(1) Cells and verdicts per group are copied from the count that ch33_real.py
    makes of the stored results.
(2) cellState (dl.js:115-118) and final_label (core8.py:192-200) are ported to
    see what colour appears when two samples disagree.
(3) The rule of core8.judge (|d| - c*s >= yardstick, c = max-T 95% quantile)
    is ported in small form and run on synthetic data (normal random numbers).
    It is not real market data.
"""
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")

# (1) group: (key, book chapter, cells, verdicts)
#     in the order of build_digitallab_data.py:22-25
GROUPS = [("Q2a", 2, 18, 0), ("Q2b", 2, 6, 0), ("Q3", 3, 8, 4), ("Q4", 4, 42, 0),
          ("Q5a", 5, 4, 0), ("Q6a", 6, 4, 0), ("Q6b", 6, 16, 0), ("Q10", 10, 15, 0),
          ("Q13", 13, 4, 0), ("V1", 15, 4, 0), ("V2", 15, 4, 1), ("V3", 15, 8, 4),
          ("V4", 16, 4, 0), ("V5", 16, 2, 0), ("V6", 17, 105, 23), ("V7", 17, 8, 0),
          ("V10", 19, 18, 0)]
tot = sum(g[2] for g in GROUPS)
ver = sum(g[3] for g in GROUPS)
ok = "passes" if (tot, ver) == (270, 32) else "fails"
print(f"(1) Total: cells {tot}, non-default verdicts {ver}  -> assert(270, 32) {ok}")
bych = {}
for g, ch, n, v in GROUPS:
    a = bych.setdefault(ch, [0, 0])
    a[0] += n
    a[1] += v
items = [f"{c}:({a[0]},{a[1]})" for c, a in sorted(bych.items())]
print("    by chapter (cells, verdicts):", ", ".join(items[:6]))
print("                    ", ", ".join(items[6:]))
share = {g: v / ver for g, ch, n, v in GROUPS if v}
print("    source of the 32 verdicts:",
      ", ".join(f"{g} {v * 100:.0f}%" for g, v in share.items()))
print(f"    share of verdicts: all {ver / tot * 100:.1f}%, "
      f"without V6 of chapter 17 {(ver - 23) / (tot - 105) * 100:.1f}%")


# (2) colour of a square on screen
def final_label(l1, l2=None):
    """Port of core8.py:192-200: 0 if S2 is opposite,
    S1 is kept if S2 cannot tell."""
    if l2 is None:
        return l1
    if l1 != 0 and l2 == -l1:
        return 0
    return l1


def cell_state(cell, choice):
    """Port of dl.js:115-118. 'v' is the default screen (final_label);
    a sample name gives that sample's label."""
    if choice == "v":
        return cell["v"]
    r = cell["s"].get(choice)
    return None if r is None else r[4]


def colour(l):
    if l is None:
        return "empty"
    return "blue" if l > 0 else "orange" if l < 0 else "gray"


print("\n(2) Screen colour for each pair of sample labels")
for l1, l2 in [(1, 1), (1, 0), (1, -1), (0, 1), (0, 0)]:
    cell = {"v": final_label(l1, l2),
            "s": {"S1": [0, 0, 0, 0, l1], "S2": [0, 0, 0, 0, l2]}}
    cols = [colour(cell_state(cell, k)) for k in ("v", "S1", "S2", "S9")]
    print(f"    S1={l1:+d} S2={l2:+d} | default {cols[0]}, S1 chosen {cols[1]}, "
          f"S2 chosen {cols[2]}, no sample {cols[3]}")


# (3) skeleton of the rule: one family of m comparisons, bootstrap of
#     mean differences, max-T critical value
def judge(d, D, sesoi):
    m, B = len(d), len(D)
    s = [statistics.stdev([D[b][i] for b in range(B)]) for i in range(m)]
    cen = [statistics.median([D[b][i] for b in range(B)]) for i in range(m)]
    mx = sorted(max(abs(D[b][i] - cen[i]) / s[i] for i in range(m)) for b in range(B))
    c = mx[min(B - 1, int(0.95 * (B - 1) + 0.999999))]      # 95% quantile (higher)
    lab = [0] * m
    for i in range(m):
        if abs(d[i]) - c * s[i] >= sesoi:
            lab[i] = 1 if d[i] > 0 else -1
    return lab, c, s


def one_world(rng, effects, n=60, B=199, sd=0.04, sesoi=0.004):
    m = len(effects)
    X = [[rng.gauss(e, sd) for e in effects] for _ in range(n)]
    d = [statistics.fmean(row[i] for row in X) for i in range(m)]
    D = []
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        D.append([statistics.fmean(X[j][i] for j in idx) for i in range(m)])
    return judge(d, D, sesoi), d


rng = random.Random(20261008)
(lab, c, s), d = one_world(rng, [0.0, 0.004, 0.008, 0.016])
print("\n(3) One synthetic world (true effects 0, 0.4, 0.8, 1.6 points,")
print("    yardstick 0.4 points, 60 months, B=199)")
print(f"    c = {c:.3f}  (max-T 95% quantile of 4 cells, above 1.96 for one cell)")
for i in range(4):
    lo, hi = (d[i] - c * s[i]) * 100, (d[i] + c * s[i]) * 100
    print(f"    cell {i + 1}: d={d[i] * 100:+.2f}  interval [{lo:+.2f}, {hi:+.2f}]"
          f"  label {lab[i]:+d}")

CASES = [("all true effects 0", [0.0] * 4),
         ("all true effects = yardstick (0.4)", [0.004] * 4),
         ("all true effects 4x yardstick (1.6)", [0.016] * 4)]
for name, eff in CASES:
    R, anyv, cells_v = 60, 0, 0
    for _ in range(R):
        (lab, c, s), d = one_world(rng, eff)
        anyv += any(lab)
        cells_v += sum(1 for x in lab if x)
    print(f"    {name}:\n        worlds with any verdict {anyv}/{R}, "
          f"share of cells with a verdict {cells_v / (4 * R) * 100:.1f}%")
