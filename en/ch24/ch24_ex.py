"""Chapter 24, exercise answers.

1, 2 and 4 only read ch24_real_out.txt and ch24_sens_out.txt
(real data, 20,000 people). 3 uses the synthetic data of
ch24_try.py (made-up history from normal distributions), not real
performance.
"""
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TAX = [0.0, 0.05, 0.10, 0.15, 0.22, 0.25, 0.30, 0.32, 0.35, 0.40]


def read(name):
    return (HERE / name).read_text(encoding="utf-8").splitlines()


ruin = {}
for line in read("ch24_real_out.txt"):
    m = re.match(r"\s+(history|equal_mean)\s+([\d.]+)%\s+"
                 r"([\d. ]+?)\s+median at", line)
    if m:
        v = [float(x) for x in m.group(3).split()]
        ruin[(m.group(1), float(m.group(2)))] = dict(
            zip((0.0, 0.10, 0.22, 0.32), v))
for line in read("ch24_sens_out.txt"):
    m = re.match(r"\s+([\d. ]+?)\s+(history|equal_mean) (\d+)%$",
                 line)
    if m:
        v = [float(x) for x in m.group(1).split()]
        ruin[(m.group(2), float(m.group(3)))].update(
            zip((0.05, 0.15, 0.25, 0.30, 0.35, 0.40), v))

# ratios use the unrounded values (Chapter 18 stored output, two decimals)
P18 = next(p for p in (HERE / "ch18_real_out.txt", HERE.parent / "ch18" / "out" / "ch18_real_out.txt",
                       HERE.parent / "ch18" / "ch18_real_out.txt") if p.exists())
m = re.search(r"history\s+0\.0%\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)",
              P18.read_text(encoding="utf-8"))
raw = dict(zip((0.0, 0.10, 0.22, 0.32), map(float, m.groups())))

print("1) gross is 1/(1-tax) times; how many times is the chance"
      " (no bitcoin)")
for t in (0.10, 0.22, 0.32):
    r0 = ruin[("history", 0.0)]
    print(f"   tax {t:.0%}: gross x{1 / (1 - t):.3f}, chance"
          f" {r0[0.0]:.1f}% → {r0[t]:.1f}%"
          f" (x{raw[t] / raw[0.0]:.1f})")

print("2) same tax cells: what 10% bitcoin changes"
      " (pp, 10% cell minus none)")
print("   tax       " + " ".join(f"{t:>5.0%}" for t in TAX))
for s in ("history", "equal_mean"):
    d = [ruin[(s, 10.0)][t] - ruin[(s, 0.0)][t] for t in TAX]
    print(f"   {s:<10}" + " ".join(f"{x:>+5.1f}" for x in d))

with open(os.devnull, "w", encoding="utf-8") as null:
    old, sys.stdout = sys.stdout, null
    sys.path.insert(0, str(HERE))
    import ch24_try as T  # noqa: E402  (its printing is dropped)
    sys.stdout = old


def roth_life(hist, path, w, tau):
    """Roth-type: put in after-tax money (1-tax), take out the
    same net amount as the traditional saver, untaxed."""
    r = [0.6 * (1 - w) * hist[i][0] + 0.4 * (1 - w) * hist[i][1]
         + w * hist[i][2] for i in path]
    W = 0.0
    for t in range(360):
        W = (W + (1 - tau) / 12) * (1 + r[t])
    wd = 0.04 / 12 * W / (1 - tau)   # same net spending
    for t in range(360, 720):
        W = (W - wd) * (1 + r[t])
        if W <= 0:
            return True
    return False


print("3) synthetic data, 1,000 people, 22%: traditional and a"
      " Roth with the same net spending")
for name, hist in (("history", T.HIST), ("equal_mean", T.EQUAL)):
    for w in (0.0, 0.10):
        trad = sum(T.life(hist, p, w, (0.22,))[1][0]
                   for p in T.PATHS) / 10
        roth = sum(roth_life(hist, p, w, 0.22)
                   for p in T.PATHS) / 10
        zero = sum(T.life(hist, p, w, (0.0,))[1][0]
                   for p in T.PATHS) / 10
        print(f"   {name:<10} {w:>4.0%}: traditional {trad:>4.1f}%"
              f"  Roth {roth:>4.1f}%  (tax-0 cell {zero:.1f}%)")

print("4) no bitcoin: tax rate where the chance passes 20%"
      " (linear interpolation)")
r0 = ruin[("history", 0.0)]
for a, b in zip(TAX, TAX[1:]):
    if r0[a] < 20 <= r0[b]:
        x = a + (20 - r0[a]) / (r0[b] - r0[a]) * (b - a)
        print(f"   between {a:.0%} ({r0[a]}%) and {b:.0%}"
              f" ({r0[b]}%), about {x:.1%}")
