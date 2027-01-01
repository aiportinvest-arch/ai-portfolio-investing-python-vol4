"""Capítulo 17, práctica: port_ret, logG, ce, wstar, v7_one de ce8.py y
core8.judge reescritos en Python puro.

Solo biblioteca estándar. Los rendimientos mensuales son sintéticos
(142 meses de normales), no datos de mercado. Bitcoin: correlación 0.3 con
acciones, media mensual 3.5%, desviación mensual 20%, piso de -80%.
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import math
import random
import statistics

SEED = 17
N = 142
CO, CC = 0.0002, 0.002   # por lado: acc./bonos 0.02%, bitcoin 0.2%
YARD = 0.0025
GAMMAS = [0.5, 1.0, 2.0, 4.0, 6.5, 10.0]
W5 = [0.01, 0.03, 0.05, 0.10, 0.15]


def synth(rng):
    rows = []
    for _ in range(N):
        z1, z2, z3 = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
        eq = 0.009 + 0.042 * z1
        bd = 0.002 + 0.018 * z2
        mix = 0.3 * z1 + math.sqrt(1 - 0.09) * z3
        bt = max(0.035 + 0.20 * mix, -0.8)
        rows.append((eq, bd, bt))
    return rows


def port_ret(X, w):
    """Rebalanceo mensual a la meta; costo sobre la brecha frente a los
    pesos desviados al cierre del mes anterior."""
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    out, pe, pb, pc = [], 0.0, 0.0, 0.0   # sin pesos antes del mes 1
    for e, b, c in X:
        gross = te * e + tb * b + tc * c
        cost = CO * (abs(te - pe) + abs(tb - pb)) + CC * abs(tc - pc)
        out.append(gross - cost)
        g1 = 1 + gross
        pe, pb, pc = te * (1 + e) / g1, tb * (1 + b) / g1, tc * (1 + c) / g1
    return out


def logG(r):
    cs = [0.0]
    for x in r:
        cs.append(cs[-1] + math.log1p(x))
    return [cs[i + 12] - cs[i] for i in range(len(r) - 11)]


def ce(lg, g):
    if abs(g - 1.0) < 1e-12:
        return math.expm1(sum(lg) / len(lg))
    a = [(1.0 - g) * x for x in lg]
    m = max(a)
    lse = math.log(sum(math.exp(v - m) for v in a) / len(a)) + m
    return math.expm1(lse / (1.0 - g))


def ce_naive(lg, g):
    s = sum(math.exp((1.0 - g) * x) for x in lg) / len(lg)
    return s ** (1.0 / (1.0 - g)) - 1.0


def sb_index(n, L, rng):
    """Un índice de bootstrap estacionario: bloque nuevo con probabilidad
    1/L, dando la vuelta a la muestra."""
    out, cur = [], 0
    for t in range(n):
        if t == 0 or rng.random() < 1.0 / L:
            cur = rng.randrange(n)
        else:
            cur = (cur + 1) % n
        out.append(cur)
    return out


def cells(X):
    lgs = {w: logG(port_ret(X, w)) for w in [0.0] + W5}
    return [ce(lgs[w], g) - ce(lgs[0.0], g) for g in GAMMAS for w in W5]


rng = random.Random(SEED)
X = synth(rng)

print("(1) A mano: EC de un rendimiento a 12 meses de +40% o -30% (50/50)")
lg2 = [math.log(1.40), math.log(0.70)]
for g in [0.5, 1.0, 1.0001, 2.0, 4.0, 10.0]:
    print(f"   aversión al riesgo {g:<7g} EC =  {ce(lg2, g)*100:+6.2f}%")
print("   (media aritmética +5.00%; más aversión jala el EC hacia -30%)")

print("(2) Desborde: ventana con ln del rend. total -6 (-99.75%), AR 150")
lgx = [0.1] * 9 + [-6.0]
try:
    print(f"   fórmula directa: {ce_naive(lgx, 150.0)*100:+.2f}%")
except OverflowError as e:
    print(f"   fórmula directa: OverflowError ({e})")
print(f"   log-sum-exp: {ce(lgx, 150.0)*100:+.2f}%")

print("(3) 142 meses sintéticos: ganancia de EC sobre 60/40 (puntos al año)")
d = cells(X)
print("   av. riesgo" + "".join(f"  w={w*100:4.1f}%" for w in W5))
for i, g in enumerate(GAMMAS):
    row = d[i * len(W5):(i + 1) * len(W5)]
    print(f"   {g:7g}  " + "".join(f"  {v*100:+7.2f}" for v in row))

print("(4) Mejor peso en retrospectiva (cuadrícula 0-40%, paso 0.5%)")
grid = [i / 200 for i in range(81)]
lgg = [logG(port_ret(X, w)) for w in grid]
for g in GAMMAS:
    c = [ce(l, g) for l in lgg]
    k = max(range(len(c)), key=c.__getitem__)
    print(f"   aversión {g:4g}: w* = {grid[k]*100:4.1f}%  "
          f"(EC {c[k]*100:+.2f}%, vs 0% {(c[k]-c[0])*100:+.2f} pts)")

print("(5) Fuera de muestra: elegir 0-15% con 60 meses, mantener 12")
wg = [i / 200 for i in range(31)]
R = {w: port_ret(X, w) for w in wg}
L = {w: logG(R[w]) for w in wg}
for g in [2.0, 4.0, 6.5, 10.0]:
    seq, picks, t = [], [], 60
    while t < N:
        best = max(wg, key=lambda w: ce(L[w][t - 60:t - 11], g))
        picks.append(best)
        seq += R[best][t:min(N, t + 12)]
        t += 12
    base = ce(logG(R[0.0][60:]), g)
    oos = ce(logG(seq), g) - base
    f5 = ce(logG(R[0.05][60:]), g) - base
    print(f"   av. riesgo {g:4g}: elige " + " ".join(f"{p*100:4.1f}" for p in picks))
    print(f"        -> regla elegida {oos*100:+6.2f}, fijo 5% {f5*100:+6.2f} (pts)")

print("(6) Veredictos: 300 remuestras, banda max-T de 30 celdas, vara ±0.25")
B = 300
Db = []
for _ in range(B):
    ix = sb_index(N, 6.0, rng)
    Db.append(cells([X[i] for i in ix]))
m = len(d)
s = [statistics.stdev([row[i] for row in Db]) for i in range(m)]
med = [statistics.median([row[i] for row in Db]) for i in range(m)]
Mx = sorted(max(abs(row[i] - med[i]) / s[i] for i in range(m)) for row in Db)
c = Mx[math.ceil(0.95 * B) - 1]
lab = []
for i in range(m):
    ok = abs(d[i]) - c * s[i] >= YARD
    lab.append((1 if d[i] > 0 else -1) if ok else 0)
print(f"   c = {c:.3f}, veredictos {sum(1 for x in lab if x)} de {m} celdas")
print("   (estimación [extremo inferior]; * = extremo inferior de 0.25 o más)")
for i, g in enumerate(GAMMAS):
    row = []
    for k in range(5):
        j = i * 5 + k
        star = "*" if lab[j] else " "
        row.append(f"{d[j]*100:+5.2f}[{(d[j]-c*s[j])*100:+6.2f}]{star}")
    print(f"   {g:4g} " + "".join(row))
