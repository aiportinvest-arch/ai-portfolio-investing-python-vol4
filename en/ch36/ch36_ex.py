"""Chapter 36 exercise answers. 1 and 2 use the standard library, 3 and 4 the
stored results (DIGITAL_ROOT)."""
import json
import math
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# Exercise 1: local-currency return
for r, f, name in ((0.10, -0.02, "yen 2% stronger"), (-0.30, 0.04, "won 4% weaker"),
                   (-0.30, -0.03, "Singapore dollar 3% stronger")):
    print(f"[1] bitcoin {r:+.0%}, {name}: local return {(1 + r) * (1 + f) - 1:+.1%}")

# Exercise 2: approximate volatility difference (yearly, points).
#             sd_b 21.1% a month, correlation -0.12
sb = 0.211
for sf in (0.0259, 0.0518, 0.104, 0.207):
    for rho in (-0.12, 0.0):
        loc = math.sqrt(sb * sb + sf * sf + 2 * rho * sb * sf)
        print(f"[2] FX monthly sd {sf:5.1%}, correlation {rho:+.2f}: "
              f"difference {(loc - sb) * math.sqrt(12) * 100:+6.2f} pts")

DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
VAL = DR / "writing" / "values" / "results_values_plus.json"
if not VAL.is_file():
    print("Without the original engine, read the output in out/.")
    sys.exit(0)
ke = json.loads(VAL.read_text(encoding="utf-8"))["ke"]["KE1"]

# Exercise 3: yardstick multiple needed for the interval to sit inside ±2 points
for cur, r in ke.items():
    need = max(-r["lo"], r["hi"]) / 0.02
    print(f"[3] {cur}: [{r['lo'] * 100:+.2f}, {r['hi'] * 100:+.2f}] pts,"
          f" inside needs yardstick x{need:.2f}")

# Exercise 4: maximum fall, local - dollar, points
for cur, r in ke.items():
    print(f"[4] {cur}: local {r['max_drawdown_local'] * 100:.1f}%, dollar "
          f"{r['max_drawdown_usd'] * 100:.1f}%, difference "
          f"{(r['max_drawdown_local'] - r['max_drawdown_usd']) * 100:+.1f} pts")
