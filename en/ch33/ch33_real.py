"""Chapter 33 on real data: rebuild the 270-cell map from the stored results and count it.

The original folder comes from the environment variable DIGITAL_ROOT
(the book8_digital_asset folder). Nothing is written there.
The site code build_digitallab_data.py is imported read-only from the sibling
folder book8_web (main() is not called, so cells.json is not written).
Cells are built as in lines 63-86 of main(). It also shows (1) label differences
by sample, (2) the margins of the verdicts, (3) the count with the 12 KE cells
of the Korea chapters.
"""
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
WEB = DR.parent / "book8_web"
if not ((DR / "writing" / "values").is_dir()
        and (WEB / "build_digitallab_data.py").is_file()):
    print("Without the original engine, read the output in out/.")
    sys.exit(0)
sys.path.insert(0, str(WEB))
import build_digitallab_data as BD  # noqa: E402  (read-only)

VAL = DR / "writing" / "values" / "results_values_plus.json"
d = json.loads(VAL.read_text(encoding="utf-8"))

# ---- same cell building as main() lines 63-86 (no file is written)
cells, groups = [], []
for g, ch, row, cols in BD.GROUPS:
    if g.startswith("Q"):
        smp = d["r"][g]
        names = list(smp.keys())
        first = smp[names[0]]
        for k in BD.order_keys(g, list(first.keys())):
            by = {s: BD.rec(smp[s][k]) for s in names if k in smp[s]}
            fl = first[k].get("final_label", first[k].get("label", 0))
            cells.append({"g": g, "ch": ch, "k": k, "v": fl, "s": by})
        groups.append((g, ch, names))
    else:
        src = d["v"][g] if g in ("V1", "V2", "V3", "V4", "V5") else d["c"][g]
        for k in BD.order_keys(g, list(src.keys())):
            r = src[k]
            cells.append({"g": g, "ch": ch, "k": k, "v": r.get("label", 0),
                          "s": {"S": BD.rec(r)}})
        groups.append((g, ch, ["S"]))

tot, ver = len(cells), sum(1 for c in cells if c["v"])
same = "match" if (tot, ver) == (270, 32) else "differ from"
print(f"cells {tot}, non-default verdicts {ver}  "
      f"({same} the site's assert 270, 32)")

print("\n[by group]  key  ch  cells  verdicts(+1/-1)")
for g, ch, names in groups:
    cs = [c for c in cells if c["g"] == g]
    up = sum(1 for c in cs if c["v"] > 0)
    dn = sum(1 for c in cs if c["v"] < 0)
    print(f"  {g:4s} {ch:3d}  {len(cs):4d}  {up:3d}/{dn:d}   samples {','.join(names)}")

bych = defaultdict(lambda: [0, 0])
for c in cells:
    bych[c["ch"]][0] += 1
    bych[c["ch"]][1] += bool(c["v"])
print("\n[by chapter] chapter: (cells, verdicts)")
items = [f"{k}: ({v[0]}, {v[1]})" for k, v in sorted(bych.items())]
print("  " + ", ".join(items[:6]))
print("  " + ", ".join(items[6:]))
part1 = sum(v[1] for k, v in bych.items() if k <= 13)
print(f"  Part 1 main questions (ch 2-13): {part1} verdicts;"
      f" ch 15-19 reinforcements: {ver - part1}")

# ---- dl.js cellState: a chosen sample gives label, the default final_label
qcells = [c for c in cells if c["g"].startswith("Q")]
diff_first = sum(1 for c in qcells if c["v"] != next(iter(c["s"].values()))[4])
diff_any = sum(1 for c in qcells
               if any(bool(r[4]) != bool(c["v"]) for r in c["s"].values()))
print(f"\ncells where first-sample label differs from final_label: {diff_first}")
print(f"cells where any sample's verdict status differs from final_label: {diff_any}")


# ---- margin: |d| - c*s - yardstick (= lo - y or -hi - y). >= 0 is a verdict
def margin(r):
    return max(r[1] - r[3], -r[2] - r[3])


def show(m, c):
    r = next(iter(c["s"].values()))
    print(f"  {c['g']:4s} {c['k']:12s} d={r[0]:+.4f} int[{r[1]:+.4f}, {r[2]:+.4f}]"
          f" yd {r[3]:.4f} margin {m:+.4f}")


ms = [(margin(next(iter(c["s"].values()))), c) for c in cells]
print("\n'not shown' cells closest to a verdict (margin nearest 0):")
for m, c in sorted([x for x in ms if not x[1]["v"]], key=lambda x: -x[0])[:6]:
    show(m, c)
print("verdicts with the smallest margin:")
for m, c in sorted([x for x in ms if x[1]["v"]], key=lambda x: x[0])[:5]:
    show(m, c)

# ---- cells whose whole interval lies inside the yardstick band
inside = [c for c in cells
          if (lambda r: r[1] > -r[3] and r[2] < r[3])(next(iter(c["s"].values())))]
cnt = dict(sorted(Counter(c["g"] for c in inside).items()))
print(f"\ncells with the whole interval inside +/-yardstick: {len(inside)}"
      f"  by group {cnt}")

# ---- the 12 KE cells of the Korea chapters
ke = d["ke"]
yard = {"KE1": 0.02, "KE2": 0.5}
ke_cells = [(q, k, r) for q in ("KE1", "KE2") for k, r in ke[q].items()]
kv = sum(1 for q, k, r in ke_cells if r["label"])
print(f"\nKE cells of the Korea chapters {len(ke_cells)} (verdicts {kv}) -> together "
      f"{tot + len(ke_cells)} cells, {ver + kv} verdicts")
ke_in = [f"{q}:{k}" for q, k, r in ke_cells
         if -yard[q] < r["lo"] and r["hi"] < yard[q]]
print(f"KE cells with the whole interval inside +/-yardstick: {len(ke_in)}")
print(f"  {ke_in}")
