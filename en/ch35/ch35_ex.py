"""Chapter 35 exercise answers. 1 and 3 use the standard library, 2 and 4 the
stored results (DIGITAL_ROOT)."""
import json
import os
import random
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# Exercise 1: won return
for r, f in ((-0.20, 0.05), (-0.08, 0.05), (0.10, -0.03)):
    print(f"[1] dollar {r:+.0%}, KRW/USD {f:+.0%}"
          f" -> won {(1 + r) * (1 + f) - 1:+.1%}")


# Exercise 3: if the rate rises by the same ratio every month
def rm5(e, b, c, w=0.05):
    P = [(1 - w) * (0.6 * x + 0.4 * y) + w * z for x, y, z in zip(e, b, c)]
    mc, mp = sum(c) / len(c), sum(P) / len(P)
    return (sum((z - mc) * (p - mp) for z, p in zip(c, P))
            / sum((p - mp) ** 2 for p in P))


rng = random.Random(3)
e = [rng.gauss(0.01, 0.04) for _ in range(80)]
b = [rng.gauss(0.0, 0.02) for _ in range(80)]
c = [rng.gauss(0.02, 0.2) for _ in range(80)]
k = [lambda r: (1 + r) * 1.01 - 1][0]
d3 = rm5([k(x) for x in e], [k(x) for x in b], [k(x) for x in c]) - rm5(e, b, c)
print(f"[3] rate fixed at +1% a month: KRW - USD risk multiple (5%) = {d3:+.2e}")

DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
VAL = DR / "writing" / "values" / "results_values_plus.json"
if not VAL.is_file():
    print("Without the original engine, read the output in out/.")
    sys.exit(0)
ke = json.loads(VAL.read_text(encoding="utf-8"))["ke"]["KE2"]

# Exercise 2: yardstick multiple needed for the interval to sit inside ±0.5
for t in ("w0p5", "w5", "w10", "w15"):
    r = ke[t]
    need = max(-r["lo"], r["hi"]) / 0.5
    print(f"[2] {t:5s} [{r['lo']:+.3f}, {r['hi']:+.3f}] inside needs"
          f" yardstick x{need:.2f}")

# Exercise 4: risk share = multiple x weight (5%; 4.09 and 3.75 from ch35_real)
for name, m in (("USD", 4.09), ("KRW", 3.75)):
    print(f"[4] {name}: risk share = {m} x 5% = {m * 0.05:.1%}")
