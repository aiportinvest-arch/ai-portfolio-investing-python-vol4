"""Chapter 1 on real inputs: seal hashes, engine code fingerprints, sample lengths,
expected cells, stored labels.

The source folder (book8_digital_asset) comes from DIGITAL_ROOT. Read only.
run8.py main/null/repro are not called (they write files). aggregate only reads.
"""

import collections
import glob
import hashlib
import json
import os
import re
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "No original engine: read the output in out/. (DIGITAL_ROOT unset)"
    )
    sys.exit(0)
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba_cache"),
)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import run8 as R  # noqa: E402  (also loads core8, questions8, tax8)
import latam8 as L  # noqa: E402


def load(*parts):
    with open(
        os.path.join(ROOT_ENV, *parts), encoding="utf-8"
    ) as fh:
        return json.load(fh)


def short(h):
    return hashlib.sha256(h).hexdigest()[:16]


VALUES = load("writing", "values", "results_values_plus.json")
reg = VALUES["meta"]["reg"]

# ---------------------------------------------------------------- 1. recompute seals
print(
    "1) Registration hashes (sorted keys, ensure_ascii=False, 16 digits)"
)
files = {
    "design": "book8_design_spec_v1.json",
    "A": "book8_addendum_A_v1.json",
    "A0": "book8_addendum_A0_v1.json",
    "A2": "book8_addendum_A2_v1.json",
    "B": "book8_addendum_B_v1.json",
    "B2": "book8_addendum_B2_v1.json",
    "TC": "book8_value_TC_v1.json",
    "TC2": "book8_value_TC2_v1.json",
}
print(
    f"   {'doc':6s} {'recomputed':16s}  {'book meta':16s}  match  file-bytes hash"
)
for k, f in files.items():
    with open(os.path.join(ROOT_ENV, "prereg", f), "rb") as fh:
        raw = fh.read()
    spec = json.loads(raw.decode("utf-8"))
    h = short(
        json.dumps(spec, sort_keys=True, ensure_ascii=False).encode(
            "utf-8"
        )
    )
    book = reg.get(k)
    same = "-" if book is None else str(h == book)
    print(
        f"   {k:6s} {h}  {book or '(none)':16s}  {same:5s}  {short(raw)}"
    )

# ---------------------------------------------------------------- 2. engine fingerprints
print()
print("2) engine8 code now vs code_sha256_now in registration B2")
b2 = load("prereg", "book8_addendum_B2_v1.json")
a1 = load("prereg", "book8_addendum_A_v1.json")
for name, want in sorted(b2["code_sha256_now"].items()):
    p = os.path.join(ROOT_ENV, "engine8", name)
    with open(p, "rb") as fh:
        now = hashlib.sha256(fh.read()).hexdigest()
    inA = a1["code_sha256"].get(name, "")
    note = "  <- changed after A" if inA and inA != want else ""
    print(
        f"   {name:22s} match {now == want!s:5s}  B2 {want[:12]}"
        f"  at A {inA[:12] or '(none)':12s}{note}"
    )

# ---------------------------------------------------------------- 3. questions, samples
print()
print("3) run8.QS and sample lengths")
for q, v in R.QS.items():
    print(
        f"   {q:4s} qi={v['qi']:2d} yardstick={v['sesoi']:<7g} samples={v['samples']}"
    )
p = R.panel()
for sn in R.SAMPLES:
    X, cal, idx = R.sample(sn, p)
    print(
        f"   {sn:7s} {idx[0]:%Y-%m}~{idx[-1]:%Y-%m}  {len(X)} months"
        f"  first month index {cal[0]} (0=Jan)"
    )
stress = int(R.sample("S1_BTC", p)[0][:, 5].sum())
print(
    "   stress months (stocks -10% or more below peak) in S1_BTC:",
    stress,
)

# ---------------------------------------------------------------- 4. expected cells
print()
print("4) Expected-cell check (results8/main is only read)")
e8, e13 = R.expected_cells(), L.expected()
print(
    "   run8.expected_cells():",
    len(e8),
    " latam8.expected():",
    len(e13),
    " total:",
    len(e8) + len(e13),
)
try:
    print("   run8.aggregate('main') ->", R.aggregate("main"))
except SystemExit as ex:
    msg = str(ex)
    print(
        "   run8.aggregate('main') stopped:",
        " ".join(re.sub(r"\[[^\]]*\]", "", msg).split()),
    )
    print(
        "      first extra cell:",
        msg.split("extra")[1].split("'")[1],
    )
print("   latam8.aggregate('main') ->", L.aggregate("main"))
base = os.path.join(ROOT_ENV, "results8", "main")
got = set()
for f in glob.glob(os.path.join(base, "*", "*", "*.json")):
    got.add(os.path.relpath(f, base)[:-5].replace("\\", "/"))
exp = set(e8) | set(e13)
print(
    "   both lists vs folder:",
    len(exp),
    "vs",
    len(got),
    " missing",
    len(exp - got),
    " extra",
    len(got - exp),
)
cnt = sorted(
    collections.Counter(c.split("/")[0] for c in got).items()
)
print("   by group:", ", ".join(f"{k} {n}" for k, n in cnt[:7]))
print("          ", ", ".join(f"{k} {n}" for k, n in cnt[7:]))

# ---------------------------------------------------------------- 5. stored labels
print()
print("5) Stored final labels (final_label in first-sample files)")
tot = collections.Counter()
for q in list(R.QS) + ["Q13"]:
    first = R.QS[q]["samples"][0] if q in R.QS else "S_L2016"
    up = dn = n = 0
    for f in glob.glob(os.path.join(base, q, first, "*.json")):
        with open(f, encoding="utf-8") as fh:
            r = json.load(fh)
        lab = r.get("final_label", r.get("label", 0))
        n += 1
        up += lab > 0
        dn += lab < 0
    tot["n"] += n
    tot["up"] += up
    tot["dn"] += dn
    bk = VALUES["count"][q]
    print(
        f"   {q:4s} cells {n:3d}  up {up}  down {dn}"
        f"   book count: cells {bk['cells']} up {bk['up']} down {bk['down']}"
    )
s1 = VALUES["meta"]["cells"]["s1tests"]
print(
    f"   total: cells {tot['n']}  up {tot['up']}  down {tot['dn']}"
    f"   (book meta s1tests = {s1})"
)

# ---------------------------------------------------------------- 6. null test record
print()
print(
    "6) Null acceptance test (stored): max share of synthetic histories"
    " with any false verdict"
)
for q, v in sorted(VALUES["null"].items()):
    lim = {500: 33, 1000: 62}.get(v["R"])
    print(
        f"   {q:4s} R={v['R']:4d}  max {v['max_k']:2d} = {v['max_rate']:.3f}"
        f"  pass limit {lim}"
    )
nm = VALUES.get("nullmax", {})
print(
    "   nullmax:",
    {
        k: (round(x, 4) if isinstance(x, float) else x)
        for k, x in nm.items()
    },
)
