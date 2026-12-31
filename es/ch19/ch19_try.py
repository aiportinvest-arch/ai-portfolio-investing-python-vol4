"""Práctica del capítulo 19: recalcular a mano el exceso de rendimiento
de equilibrio gamma(rho*sb*sP - sP^2), comprobar de dónde sale con una
derivada numérica y compararlo con un equivalente de certeza CRRA.

Solo biblioteca estándar. sP, sb y rho de (1)(2) se copian de los
resultados guardados del libro original (V9_believe.json). Los
rendimientos mensuales de (3)(4) son sintéticos (normales, y normales
con desplomes), no datos de mercado.
"""
import math
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")

SP, SB, RHO = 0.09339815541657717, 0.7191454747022523, 0.3094349586643589
GAP_OBS = 0.5591535507041989
GAMMAS = [0.5, 1.0, 2.0, 4.0, 6.5, 10.0]


def req(g, r, sp=SP, sb=SB):
    return g * (r * sb * sp - sp * sp)


print("(1) Exceso de equilibrio (puntos al año) a partir de sP, sb, rho")
print(f"   sP {SP * 100:.2f}%, sb {SB * 100:.1f}%, corr. muestral {RHO:.4f},"
      f" exceso observado {GAP_OBS * 100:.1f} pts")
print("   aversión   corr. 0    muestral   corr. 0.6")
for g in GAMMAS:
    print(f"   {g:7g}  {req(g, 0) * 100:+7.2f}  {req(g, RHO) * 100:+8.2f}"
          f"   {req(g, 0.6) * 100:+8.2f}")
print(f"   la barra es negativa si la corr. es menor que sP/sb = {SP / SB:.3f}")

print("(2) Origen: pendiente en w=0 de U(w) = mu(w) - (g/2) sigma^2(w)")
g = 4.0
mu_p = 0.08
for gap in (req(g, RHO), req(g, RHO) + 0.01):
    mu_b = mu_p + gap

    def U(w):
        mu = (1 - w) * mu_p + w * mu_b
        var = ((1 - w) * SP) ** 2 + (w * SB) ** 2 + 2 * w * (1 - w) * RHO * SP * SB
        return mu - g / 2 * var

    h = 1e-6
    print(f"   exceso {gap * 100:5.2f} pts: dU/dw(0) = {(U(h) - U(0)) / h:+.6f},"
          f" U(5%) − U(0) = {(U(0.05) - U(0)) * 100:+.4f}%p")
extra = g * 0.05 / 2 * (SB ** 2 + SP ** 2 - 2 * RHO * SB * SP)
print(f"   para subir U con 5%, sume g*w/2*Var(b-P) = {extra * 100:.2f} pts")


def synth(n, rng, jump):
    """Rendimientos mensuales (60/40, bitcoin). jump=True: desplomes."""
    sp, sb = SP / math.sqrt(12), SB / math.sqrt(12)
    out = []
    for _ in range(n):
        z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
        p = 0.006 + sp * z1
        if jump:
            zb = RHO * z1 + math.sqrt(1 - RHO ** 2) * z2
            bt = 0.05 + sb * 0.7 * zb
            if rng.random() < 0.03:
                bt -= 0.45
        else:
            bt = 0.04 + sb * (RHO * z1 + math.sqrt(1 - RHO ** 2) * z2)
        out.append((p, max(bt, -0.95)))
    return out


def ce12(series, g):
    cs = [0.0]
    for x in series:
        cs.append(cs[-1] + math.log1p(x))
    lg = [cs[i + 12] - cs[i] for i in range(len(series) - 11)]
    a = [(1 - g) * x for x in lg]
    m = max(a)
    return math.expm1((math.log(sum(math.exp(v - m) for v in a) / len(a)) + m) / (1 - g))


def be(data, w, g):
    """Exceso de rendimiento con ganancia de EC igual a 0, tras restar
    s a bitcoin cada mes."""
    P = [p for p, _ in data]
    base = ce12(P, g)
    gap = (sum(b for _, b in data) - sum(P)) / len(data) * 12
    lo, hi = -0.1, 0.3
    for _ in range(40):
        s = (lo + hi) / 2
        mix = [(1 - w) * p + w * (b - s) for p, b in data]
        if ce12(mix, g) - base > 0:
            lo = s
        else:
            hi = s
    return gap - lo * 12


def stats(data):
    P = [p for p, _ in data]
    B = [b for _, b in data]
    mp, mb = sum(P) / len(P), sum(B) / len(B)
    vp = sum((x - mp) ** 2 for x in P) / (len(P) - 1)
    vb = sum((x - mb) ** 2 for x in B) / (len(B) - 1)
    cv = sum((x - mp) * (y - mb) for x, y in zip(P, B)) / (len(P) - 1)
    sp, sb = math.sqrt(vp * 12), math.sqrt(vb * 12)
    return sp, sb, cv / math.sqrt(vp * vb)


rng = random.Random(19)
for label, jump in (("(3) Sintético, normal, 6,000 meses", False),
                    ("(4) Sintético, con desplomes, 6,000 meses", True)):
    D = synth(6000, rng, jump)
    sp, sb, r = stats(D)
    print(f"{label}: σP {sp * 100:.1f}%, σb {sb * 100:.1f}%, ρ {r:.3f}")
    print("   aversión   fórmula(w->0) EC w=1%  EC w=5%")
    for g in (2.0, 4.0, 10.0):
        f = g * (r * sb * sp - sp * sp)
        print(f"   {g:7g}   {f * 100:+8.2f}   {be(D, 0.01, g) * 100:+7.2f}"
              f"   {be(D, 0.05, g) * 100:+7.2f}")
