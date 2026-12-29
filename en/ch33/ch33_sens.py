"""Chapter 33 sensitivity: how many of the 270 cells give a verdict if the yardstick changes.

The rule core8.judge gives a verdict when |d| - c*s >= yardstick. The stored
results hold lo = d - c*s, hi = d + c*s and the yardstick, so the verdicts can be
recounted with the yardstick multiplied by k (c is a max-T quantile and does
not depend on the yardstick). Only k = 1 is the registered verdict; the rest is
a 'what if'. Needs DIGITAL_ROOT.
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
WEB = DR.parent / "book8_web"
if not ((DR / "writing" / "values").is_dir()
        and (WEB / "build_digitallab_data.py").is_file()):
    print("Without the original engine, read the output in out/.")
    sys.exit(0)
sys.path.insert(0, str(WEB))
import build_digitallab_data as BD  # noqa: E402

VAL = DR / "writing" / "values" / "results_values_plus.json"
d = json.loads(VAL.read_text(encoding="utf-8"))
rows = []   # (group, chapter, lo, hi, yardstick), first sample (default screen)
for g, ch, row, cols in BD.GROUPS:
    if g.startswith("Q"):
        smp = d["r"][g]
        src = smp[list(smp.keys())[0]]
    else:
        src = d["v"][g] if g in ("V1", "V2", "V3", "V4", "V5") else d["c"][g]
    for k, r in src.items():
        rows.append((g, ch, r["lo"], r["hi"], r["sesoi"]))


def count(k):
    by = defaultdict(int)
    for g, ch, lo, hi, se in rows:
        if lo >= k * se or hi <= -k * se:
            by[ch] += 1
    return by


def inside(k):
    return sum(1 for g, ch, lo, hi, se in rows if lo > -k * se and hi < k * se)


K = [0.0, 0.25, 0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0, 3.0]
chs = sorted({r[1] for r in rows})
print(f"{len(rows)} cells. Verdicts by yardstick multiple k (by chapter) and")
print("cells whose interval lies inside +/- k x yardstick")
print("   k  total | " + " ".join(f"{c:>3d}" for c in chs) + " | inside")
for k in K:
    by = count(k)
    line = " ".join(f"{by.get(c, 0):3d}" for c in chs)
    print(f"{k:5.2f} {sum(by.values()):5d} | {line} | {inside(k):4d}")

v6 = d["c"]["V6"]
print("\nChapter 17 V6: verdict cells by risk aversion")
print("(weights 1, 2, 3, 5, 7.5, 10, 15%)")
for g in sorted({k.split("_")[0] for k in v6}, key=BD.gkey):
    ks = sorted([k for k in v6 if k.startswith(g + "_")], key=BD.wkey)
    print(f"  {g:6s} " + "".join("■" if v6[k]["label"] else "·" for k in ks))
print("■ = verdict, · = not shown")
