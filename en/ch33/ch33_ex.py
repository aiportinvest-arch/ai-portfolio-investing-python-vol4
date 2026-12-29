"""Chapter 33 exercise answers. Only reads the stored results (DIGITAL_ROOT)."""
import json
import os
import sys
from pathlib import Path

DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
VAL = DR / "writing" / "values" / "results_values_plus.json"
if not VAL.is_file():
    print("Without the original engine, read the output in out/.")
    sys.exit(0)
d = json.loads(VAL.read_text(encoding="utf-8"))

# Exercise 1: judge the 5% cell of chapter 3 by hand
r = d["r"]["Q3"]["S1_BTC"]["w5"]
lo = r["d"] - r["c"] * r["s"]
print(f"[1] Q3 w5: d={r['d']:.4f}, c={r['c']:.4f}, s={r['s']:.4f}"
      f" -> lo = d - c*s = {lo:.4f}, yardstick {r['sesoi']}")
print(f"    lo >= yardstick ? {lo >= r['sesoi']} (stored label {r['label']});"
      f" verdict vanishes above multiple {lo / r['sesoi']:.3f}")
for w in ("w0p5", "w1", "w2", "w3", "w5", "w7p5", "w10", "w15"):
    x = d["r"]["Q3"]["S1_BTC"][w]
    s2 = d["r"]["Q3"]["S2"][w]["label"]
    print(f"    {w:5s} risk mult. {x['rm']:.2f} [{x['rm_lo']:.2f}, {x['rm_hi']:.2f}]"
          f"  lo-2={x['lo']:+.3f}  label {x['label']}  S2 label {s2}")

# Exercise 2: blue cells if the second sample (S2) label replaces the default
blue_s2 = blue_v = 0
for g in ("Q2a", "Q2b", "Q3", "Q4"):
    smp = d["r"][g]
    for k, x in smp[list(smp.keys())[0]].items():
        blue_v += bool(x.get("final_label", x["label"]))
        if k in smp.get("S2", {}):
            blue_s2 += bool(smp["S2"][k]["label"])
print(f"[2] blue cells in two-sample groups (Q2a, Q2b, Q3, Q4):"
      f" default {blue_v}, S2 chosen {blue_s2}")

# Exercise 3: share of verdicts with the 12 KE cells added
print(f"[3] 32/270 = {32 / 270 * 100:.2f}%, 32/282 = {32 / 282 * 100:.2f}%")

# Exercise 4: margin (lo - yardstick) of the verdict cells of V6, chapter 17
m = sorted(x["lo"] - x["sesoi"] for x in d["c"]["V6"].values() if x["label"])
print(f"[4] margins of the 23 V6 verdicts: minimum {m[0]:.5f},"
      f" median {m[len(m) // 2]:.5f},")
print(f"    maximum {m[-1]:.5f} (yardstick 0.0025)")
print(f"    cells with margin under 10% of the yardstick (0.00025):"
      f" {sum(1 for x in m if x < 0.00025)}")
