"""Capítulo 18, práctica: el ciclo de ce8.retire en Python puro.

Solo biblioteca estándar. Los rendimientos reales mensuales son
sintéticos (142 meses de normales), no de mercado: acciones media 0.5%,
desv. 4.3%; bonos -0.1%, 1.8%; bitcoin 4%, 20% (corr. ~0.35, piso -85%).
Con ellos un bootstrap por bloques (bloque medio 6 meses) arma 1,500
vidas de 720 meses. Creencias: history (bitcoin sintético tal cual),
equal_mean (media de bitcoin movida a la de acciones, mismas oscilaciones).
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import math
import random

SEED = 18
N_HIST, LIVES, L_BLOCK = 142, 1500, 6.0
CO, CC = 0.0002, 0.002


def synth(rng):
    rows = []
    for _ in range(N_HIST):
        z1, z2, z3 = rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)
        eq = 0.005 + 0.043 * z1
        bd = -0.001 + 0.018 * z2
        mix = 0.35 * z1 + math.sqrt(1 - 0.35 ** 2) * z3
        bt = max(0.04 + 0.20 * mix, -0.85)
        rows.append([eq, bd, bt])
    return rows


def sb_index(T, n, L, rng):
    out, cur = [], 0
    for t in range(T):
        if t == 0 or rng.random() < 1.0 / L:
            cur = rng.randrange(n)
        else:
            cur = (cur + 1) % n
        out.append(cur)
    return out


def port(path, w):
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    r, pe, pb, pc = [], 0.0, 0.0, 0.0
    for e, b, c in path:
        gross = te * e + tb * b + tc * c
        cost = CO * (abs(te - pe) + abs(tb - pb)) + CC * abs(tc - pc)
        r.append(gross - cost)
        g1 = 1 + gross
        pe, pb, pc = te * (1 + e) / g1, tb * (1 + b) / g1, tc * (1 + c) / g1
    return r


def one_life(r, rate=0.04):
    W, ruin, wd, w360 = 0.0, False, 0.0, 0.0
    for t in range(720):
        if t < 360:
            W = (W + 1.0 / 12.0) * (1 + r[t])
        else:
            if t == 360:
                w360 = W
                wd = rate / 12.0 * w360
            W = (W - wd) * (1 + r[t])
            if W <= 0:
                ruin, W = True, 0.0
    idx = [1.0]
    for x in r[300:360]:
        idx.append(idx[-1] * (1 + x))
    peak, dd = idx[1], 0.0
    for v in idx[1:]:
        peak = max(peak, v)
        dd = min(dd, v / peak - 1)
    return ruin, w360, dd


def q(xs, p):
    s = sorted(xs)
    k = (len(s) - 1) * p
    f = math.floor(k)
    return s[f] + (s[min(f + 1, len(s) - 1)] - s[f]) * (k - f)


rng = random.Random(SEED)
H = synth(rng)
mb = sum(h[2] for h in H) / N_HIST
me = sum(h[0] for h in H) / N_HIST
EQM = [[h[0], h[1], h[2] - mb + me] for h in H]
print(f"medias mensuales: acciones {me * 100:.2f}%, bitcoin {mb * 100:.2f}%"
      f" -> equal_mean: bitcoin  {me * 100:.2f}%")

print("(1) A mano: rendimiento real constante de 0.3% al mes")
r0 = 0.003
w360 = (1 / 12) * (1 + r0) * ((1 + r0) ** 360 - 1) / r0
_, w_sim, _ = one_life([r0] * 720)
print(f"   fórmula W360 = (1/12)(1+r)((1+r)^360-1)/r =  {w360:.2f}")
print(f"   con ciclo = {w_sim:.2f},  aportado 30.00")

paths = [sb_index(720, N_HIST, L_BLOCK, rng) for _ in range(LIVES)]
print("(2) 1,500 vidas, retiro de 4%")
print("   escenario  peso     ruina  riqueza al jubilarse(pct 10, mediana)"
      "  caída final")
for name, D in (("history", H), ("equal_mean", EQM)):
    for w in (0.0, 0.05, 0.10, 0.15):
        res = [one_life(port([D[i] for i in p], w)) for p in paths]
        ru = sum(1 for x in res if x[0]) / LIVES
        ws = [x[1] for x in res]
        dds = sum(x[2] for x in res) / LIVES
        print(f"   {name:10s} {w * 100:5.1f}%  {ru * 100:5.1f}%"
              f"  {q(ws, 0.10):8.1f}  {q(ws, 0.5):7.1f}  {dds * 100:7.1f}%")

print("(3) Misma media aritmética, otro crecimiento compuesto (bitcoin, anual)")
for name, D in (("history", H), ("equal_mean", EQM)):
    g = math.exp(sum(math.log1p(d[2]) for d in D) / N_HIST * 12) - 1
    a = sum(d[2] for d in D) / N_HIST * 1200
    print(f"   {name:10s} arit. {a:5.1f}%  geom.  {g * 100:6.1f}%")
ge = math.exp(sum(math.log1p(d[0]) for d in H) / N_HIST * 12) - 1
print(f"   acciones   arit. {me * 1200:5.1f}%  geom.  {ge * 100:6.1f}%")
