"""Capítulo 1, pruébelo: sellar un plan (hash), remuestreo con semilla,
celdas esperadas.

Solo biblioteca estándar. No usa la red ni lee archivos. No llama al motor
(core8, run8); vuelve a escribir las mismas ideas desde cero. El remuestreo usa
random.Random y no numpy, así que los índices difieren de los del motor (solo
muestra que la misma semilla da los mismos índices).
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")
import hashlib
import json
import random


# ---------------------------------------------------------------- 1. sello
def seal(spec):
    """Serialización del motor: claves ordenadas, ensure_ascii=False,
    separadores por defecto y los primeros 16 dígitos hex de SHA-256."""
    s = json.dumps(spec, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


plan = {
    "study": "plan pequeño de ejemplo",
    "questions": {
        "Q2a": {
            "sesoi": 0.10,
            "metric": "diferencia anual de Sharpe",
        },
        "Q3": {"sesoi": 0.5, "metric": "múltiplo de riesgo − 2"},
    },
    "bootstrap": {"B": 1999, "mean_block_months": 6},
    "cost": {"crypto": 0.002, "stock_bond": 0.0002},
}
h0 = seal(plan)
print("1) Sello")
print("   plan original        :", h0)

p1 = json.loads(json.dumps(plan))
p1["questions"]["Q2a"]["sesoi"] = 0.05
print("   vara 0.10->0.05      :", seal(p1), "igual:", seal(p1) == h0)

p2 = {k: plan[k] for k in reversed(list(plan))}  # solo el orden
print("   otro orden de claves :", seal(p2), "igual:", seal(p2) == h0)

s_ascii = json.dumps(plan, sort_keys=True, ensure_ascii=True)
s_tight = json.dumps(
    plan, sort_keys=True, ensure_ascii=False, separators=(",", ":")
)
print(
    "   ensure_ascii=True    :",
    hashlib.sha256(s_ascii.encode()).hexdigest()[:16],
)
print(
    "   separadores (',',':'):",
    hashlib.sha256(s_tight.encode()).hexdigest()[:16],
)

# cuántos dígitos cambian con un solo cambio (efecto avalancha)
diff = sum(a != b for a, b in zip(h0, seal(p1)))
print("   dígitos cambiados de 16:", diff)

# ---------------------------------------------------------------- 2. semillas y bootstrap
BASE_SEED = 20261008


def rng_for(q, s, world=0, rep=0):
    """Imita SeedSequence([BASE_SEED, q, s, world, rep]):
    cinco números -> un generador."""
    key = f"{BASE_SEED}-{q}-{s}-{world}-{rep}".encode()
    return random.Random(
        int.from_bytes(hashlib.sha256(key).digest()[:8], "big")
    )


def sb_index(n, L, rng):
    """Una fila del bootstrap estacionario.

    Cada mes empieza un bloque nuevo con probabilidad 1/L en un punto al
    azar; el final de la muestra da la vuelta al principio.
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
print("2) Semillas")
a = sb_index(142, 6.0, rng_for(1, 0))[:8]
b = sb_index(142, 6.0, rng_for(1, 0))[:8]
c = sb_index(142, 6.0, rng_for(3, 0))[:8]
print("   Q2a (qi=1), ocho primeras posiciones:", a)
print("   otra vez la misma semilla           :", b, "igual:", a == b)
print("   Q3 (qi=3), ocho primeras posiciones :", c)

# ¿la longitud media del bloque es cercana a L?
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
    "   longitud media de bloque (meta 6):",
    round(sum(runs) / len(runs), 2),
    " bloques:",
    len(runs),
)

# ---------------------------------------------------------------- 3. celdas esperadas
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
print("3) Celdas esperadas")
print(
    "   celdas de prueba (2 muestras):",
    len(expected),
    " 1.a muestra:",
    len(s1),
    " 2.a:",
    len(expected) - len(s1),
)
for q in names:
    print(
        f"   {q:4s} celdas {len(names[q]):2d} x muestras {len(samples[q])}"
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
print("   todas presentes   :", aggregate(got))
for label, g in (
    ("una quitada", got - {"Q3/S1_BTC/w5"}),
    ("una agregada", got | {"Q3/S1_BTC/w20"}),
    (
        "un nombre cambiado",
        (got - {"Q4/S2/BH_w10"}) | {"Q4/S2/BH_w10b"},
    ),
):
    try:
        aggregate(g)
    except SystemExit as e:
        print(f"   {label}:")
        print("      ", str(e))
