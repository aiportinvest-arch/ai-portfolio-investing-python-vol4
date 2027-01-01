"""Práctica del capítulo 20: calcular a mano la parte de la varianza del
60/40 que lleva una porción de 5% (descomposición de Euler); por qué
crece con la volatilidad aun con baja correlación; qué quita una canasta
de pesos iguales; el arrastre de la volatilidad.

Solo biblioteca estándar. La volatilidad del 60/40 de 9.34% en (1)(2)
se copia de los resultados guardados del libro original; los
rendimientos mensuales de (3)(4)(5) son extracciones normales
sintéticas, no datos de mercado.
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import math
import random
import statistics as st

W = 0.05
SP = 0.0934          # volatilidad anual del 60/40 (V9, redondeada)


def share(sc, rho, w=W, sp=SP):
    """Parte de la varianza: porción w, volatilidad sc, corr. rho."""
    cov = rho * sc * sp
    var_mix = (1 - w) ** 2 * sp * sp + w * w * sc * sc + 2 * w * (1 - w) * cov
    return (w * w * sc * sc + w * (1 - w) * cov) / var_mix


print("(1) parte = [w²sc² + w(1-w)cov] / var. mezcla, vol. 60/40 9.34%")
print("   vol. moneda   corr 0.0  corr 0.1  corr 0.2  corr 0.3")
for sc in (0.70, 1.00, 1.50, 2.90, 3.60):
    cells = "  ".join(f"{share(sc, r) * 100:7.1f}" for r in (0.0, 0.1, 0.2, 0.3))
    print(f"   {sc * 100:8.0f}%   {cells}")
print(f"   tipo bitcoin (72%, 0.31) {share(0.72, 0.31) * 100:.1f}%"
      f"  tipo XRP (288%, 0.10) {share(2.88, 0.10) * 100:.1f}%")

print("(2) Correlación necesaria para la misma parte (20.5%) por vol.")
target = share(0.72, 0.31)
for sc in (0.72, 0.85, 1.00, 1.20):
    lo, hi = -0.6, 1.0
    if share(sc, lo) > target:
        print(f"   vol. {sc * 100:4.0f}%: aun con corr. -0.6 parte {share(sc, lo) * 100:.1f}%")
        continue
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if share(sc, mid) < target else (lo, mid)
    print(f"   vol. {sc * 100:4.0f}%: requiere corr. {lo:+.3f} para esa parte")

rng = random.Random(20)
N = 120
print("(3) 120 meses sintéticos: ¿las dos partes de Euler suman 1?")
p = [rng.gauss(0.006, SP / math.sqrt(12)) for _ in range(N)]
c = [0.03 + 1.5 / math.sqrt(12) * (0.2 * (x - 0.006) / (SP / math.sqrt(12))
     + math.sqrt(1 - 0.04) * rng.gauss(0, 1)) for x in p]
mix = [(1 - W) * a + W * b for a, b in zip(p, c)]
vm = st.variance(mix)
cv = st.covariance(p, c)
s_c = (W * W * st.variance(c) + W * (1 - W) * cv) / vm
s_p = ((1 - W) ** 2 * st.variance(p) + W * (1 - W) * cv) / vm
print(f"   moneda {s_c:.4f} + 60/40 {s_p:.4f} = {s_c + s_p:.12f}")
print(f"   corr. muestral {st.correlation(p, c):.3f},"
      f" vol. de la moneda {st.stdev(c) * math.sqrt(12) * 100:.0f}%")
dv = (st.stdev(mix) - st.stdev(p)) * math.sqrt(12) * 100
print(f"   volatilidad añadida {dv:.2f} pts, múltiplo de riesgo {s_c / W:.2f}")

print("(4) Sintético: canasta de siete monedas, cada una 150% de vol.")
for rho in (0.3, 0.5, 0.7):
    f = math.sqrt((1 + 6 * rho) / 7)
    print(f"   corr. {rho}: teoría {f:.3f} -> canasta {150 * f:.0f}%,"
          f" parte {share(1.5 * f, 0.25) * 100:.1f}%")
sims = []
for _ in range(400):
    z0 = [rng.gauss(0, 1) for _ in range(N)]
    coins = [[1.5 / math.sqrt(12) * (math.sqrt(0.5) * z0[t]
              + math.sqrt(0.5) * rng.gauss(0, 1)) for t in range(N)] for _ in range(7)]
    bsk = [sum(col) / 7 for col in zip(*coins)]
    sims.append(st.stdev(bsk) * math.sqrt(12) / 1.5)
print(f"   400 sorteos, corr. 0.5: razón media {st.mean(sims):.3f},"
      f" 5~95% {sorted(sims)[20]:.3f}~{sorted(sims)[379]:.3f}")

print("(5) Sintético: media mensual 4%, crecimiento compuesto mediano")
for sig in (0.70, 1.50, 3.00):
    g = []
    for _ in range(300):
        r = [max(-0.95, rng.gauss(0.04, sig / math.sqrt(12))) for _ in range(N)]
        g.append(math.exp(sum(math.log1p(x) for x in r) * 12 / N) - 1)
    g.sort()
    print(f"   volatilidad {sig * 100:4.0f}%: mediana {g[150] * 100:7.1f}%,"
          f" 5~95% {g[15] * 100:6.1f}~{g[284] * 100:7.1f}%")
