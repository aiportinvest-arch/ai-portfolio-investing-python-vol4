"""Chapter 1, try it: sealing a plan (hash), seeded resampling, expected cells.

Standard library only. No network or file reads. It does not call the engine
(core8, run8); it writes the same ideas again from scratch. The resampling uses
random.Random, not numpy, so the indices differ from the engine's (it shows only
that the same seed gives the same indices).
"""

import hashlib
import json
import random


# ---------------------------------------------------------------- 1. seal
def seal(spec):
    """Engine serialization: sorted keys, ensure_ascii=False, default separators,
    then the first 16 hex digits of SHA-256."""
    s = json.dumps(spec, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


plan = {
    "study": "small example plan",
    "questions": {
        "Q2a": {
            "sesoi": 0.10,
            "metric": "annual Sharpe difference",
        },
        "Q3": {"sesoi": 0.5, "metric": "risk multiple − 2"},
    },
    "bootstrap": {"B": 1999, "mean_block_months": 6},
    "cost": {"crypto": 0.002, "stock_bond": 0.0002},
}
h0 = seal(plan)
print("1) Seal")
print("   original plan       :", h0)

p1 = json.loads(json.dumps(plan))
p1["questions"]["Q2a"]["sesoi"] = 0.05
print("   yardstick 0.10->0.05:", seal(p1), "same:", seal(p1) == h0)

p2 = {k: plan[k] for k in reversed(list(plan))}  # key order only
print("   key order changed   :", seal(p2), "same:", seal(p2) == h0)

s_ascii = json.dumps(plan, sort_keys=True, ensure_ascii=True)
s_tight = json.dumps(
    plan, sort_keys=True, ensure_ascii=False, separators=(",", ":")
)
print(
    "   ensure_ascii=True   :",
    hashlib.sha256(s_ascii.encode()).hexdigest()[:16],
)
print(
    "   separators (',',':'):",
    hashlib.sha256(s_tight.encode()).hexdigest()[:16],
)

# how many digits change after a one-character edit (avalanche effect)
diff = sum(a != b for a, b in zip(h0, seal(p1)))
print("   digits changed of 16:", diff)

# ---------------------------------------------------------------- 2. seeds and bootstrap
BASE_SEED = 20261008


def rng_for(q, s, world=0, rep=0):
    """Mimics SeedSequence([BASE_SEED, q, s, world, rep]): five numbers -> one RNG."""
    key = f"{BASE_SEED}-{q}-{s}-{world}-{rep}".encode()
    return random.Random(
        int.from_bytes(hashlib.sha256(key).digest()[:8], "big")
    )


def sb_index(n, L, rng):
    """One row of the stationary bootstrap.

    Each month starts a new block with probability 1/L at a random point;
    the end of the sample wraps to the start.
    """
    out = []
    for t in range(n):
        if t == 0 or rng.random() < 1.0 / L:
            pos = rng.randrange(n)
        else:
            pos = (pos + 1) % n
        out.append(pos)
    return out


print()
print("2) Seeds")
a = sb_index(142, 6.0, rng_for(1, 0))[:8]
b = sb_index(142, 6.0, rng_for(1, 0))[:8]
c = sb_index(142, 6.0, rng_for(3, 0))[:8]
print("   Q2a (qi=1) first eight positions:", a)
print("   same seed again                 :", b, "same:", a == b)
print("   Q3 (qi=3) first eight positions :", c)

# is the mean block length close to L?
rng = rng_for(1, 0, 0, 1)
runs, cur = [], 1
idx = sb_index(200000, 6.0, rng)
for i in range(1, len(idx)):
    if idx[i] == (idx[i - 1] + 1) % 200000:
        cur += 1
    else:
        runs.append(cur)
        cur = 1
print(
    "   mean block length (target 6):",
    round(sum(runs) / len(runs), 2),
    " blocks:",
    len(runs),
)

# ---------------------------------------------------------------- 3. expected cells
W6 = [0.01, 0.02, 0.03, 0.05, 0.075, 0.10]
W8 = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15]
Q4_RULES = ["M", "A", "BAND25", "BAND50", "CAP150", "VOLT", "BH"]
TR_RULES = [
    f"{k}{L}" for k in ("MA", "TSMOM") for L in (3, 6, 9, 12)
]
PAIRS5 = ["BTC-US_EQ", "BTC-US_BOND", "ETH-US_EQ", "ETH-US_BOND"]
wtag = lambda w: f"w{w * 100:g}"

names = {
    "Q2a": [
        f"{wtag(w)}_{rb}" for w in W6 for rb in ("M", "Q", "A")
    ],
    "Q2b": [wtag(w) for w in W6],
    "Q3": [wtag(w) for w in W8],
    "Q4": [f"{r}_{wtag(w)}" for w in W6 for r in Q4_RULES],
    "Q5a": PAIRS5,
    "Q6a": [f"phase{k}" for k in (1, 2, 3, 4)],
    "Q6b": [f"BTC_{x}" for x in TR_RULES]
    + [f"ETH_{x}" for x in TR_RULES],
    "Q10": [
        f"{g}_{r}"
        for g in ("T0", "T1", "T2")
        for r in ("M", "Q", "A", "BAND50", "BH")
    ],
}
samples = {
    "Q2a": ["S1_BTC", "S2"],
    "Q2b": ["S1_ETH", "S2"],
    "Q3": ["S1_BTC", "S2"],
    "Q4": ["S1_BTC", "S2"],
    "Q5a": ["S1_BTC"],
    "Q6a": ["S1_BTC"],
    "Q6b": ["S1"],
    "Q10": ["S1_BTC"],
}
expected = [
    f"{q}/{s}/{n}"
    for q in names
    for s in samples[q]
    for n in names[q]
]
s1 = [e for e in expected if "/S2/" not in e]
print()
print("3) Expected cells")
print(
    "   test cells (both samples):",
    len(expected),
    " first sample:",
    len(s1),
    " second sample:",
    len(expected) - len(s1),
)
for q in names:
    print(
        f"   {q:4s} cells {len(names[q]):2d} x samples {len(samples[q])}"
    )


def aggregate(got):
    exp = set(expected)
    missing, extra = sorted(exp - got), sorted(got - exp)
    if missing or extra:
        raise SystemExit(
            f"EXPECTED-CELL CHECK FAILED: missing {len(missing)} {missing[:1]}"
            f" extra {len(extra)} {extra[:1]}"
        )
    return len(exp)


got = set(expected)
print("   all present       :", aggregate(got))
for label, g in (
    ("one removed", got - {"Q3/S1_BTC/w5"}),
    ("one added", got | {"Q3/S1_BTC/w20"}),
    (
        "one name changed",
        (got - {"Q4/S2/BH_w10"}) | {"Q4/S2/BH_w10b"},
    ),
):
    try:
        aggregate(g)
    except SystemExit as e:
        print(f"   {label}:")
        print("      ", str(e))
