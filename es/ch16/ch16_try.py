"""Capítulo 16, pruébelo: (1) autocorrelación de rendimientos y de su valor
absoluto, (2) nivel de azar de la correlación de rangos, (3) walk-forward.

Solo biblioteca estándar. [1]-[3] usan datos sintéticos, no desempeño.
Solo [4] copia resultados guardados del libro original.
"""

import math
import random
import statistics as st
import sys

sys.stdout.reconfigure(encoding="utf-8")  # salida UTF-8 también con -I


def ac1(x):
    m = st.mean(x)
    d = [v - m for v in x]
    return sum(a * b for a, b in zip(d[1:], d[:-1])) / sum(v * v for v in d)


def ranks(a):
    order = sorted(range(len(a)), key=lambda i: a[i])
    r = [0.0] * len(a)
    for k, i in enumerate(order):
        r[i] = k + 1.0
    return r


def pearson(x, y):
    mx, my = st.mean(x), st.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def spearman_next(a):
    """Como rank_persist: correlación de rangos de a[:-1], a[1:] (sin empates)."""
    return pearson(ranks(a[:-1]), ranks(a[1:]))


def garch_path(n, rng, a=0.15, b=0.80, s=0.20):
    """Rendimientos sintéticos con agrupamiento de volatilidad (tipo GARCH(1,1))."""
    w = s * s * (1 - a - b)
    h, out = s * s, []
    for _ in range(n):
        r = math.sqrt(h) * rng.gauss(0, 1)
        out.append(r)
        h = w + a * r * r + b * h
    return out


def mv_weight(base, c):
    mb, mc = st.mean(base), st.mean(c)
    vb, vc = st.variance(base), st.variance(c)
    cv = sum((x - mb) * (y - mc) for x, y in zip(base, c)) / (len(base) - 1)
    return (vb - cv) / (vb + vc - 2 * cv)


def main():
    rng = random.Random(16)
    print("[1] 142 meses sintéticos: autocorrelación de orden 1 (media de 200)")
    for nm, kw in (("vol constante", {"a": 0.0, "b": 0.0}), ("vol agrupada", {})):
        r1, r2 = [], []
        for _ in range(200):
            x = garch_path(142, rng, **kw)
            r1.append(ac1(x))
            r2.append(ac1([abs(v) for v in x]))
        print(f"    {nm:13s}: rend. {st.mean(r1):+.3f}, absoluto {st.mean(r2):+.3f}"
              f" (absoluto, rango {min(r2):+.2f}~{max(r2):+.2f})")

    print("\n[2] 11 periodos, 10 pares vecinos: ¿cuánto sale por azar?")
    sims = []
    for _ in range(20000):
        v = list(range(11))
        rng.shuffle(v)
        sims.append(spearman_next(v))
    sims.sort()
    print(f"    11 valores revueltos: pct 95 {sims[18999]:.3f}, pct 97.5 {sims[19499]:.3f}")
    ind = []
    for _ in range(20000):
        x = [rng.random() for _ in range(10)]
        y = [rng.random() for _ in range(10)]
        ind.append(pearson(ranks(x), ranks(y)))
    ind.sort()
    print(f"    10 pares independientes (tabla usual): pct 97.5 {ind[19499]:.3f}")

    print("\n[3] Walk-forward sintético: peso de mínima varianza 36 m, 0-15%")
    sb, sc, rho = 0.027, 0.21, 0.31          # vol mensual (60/40, moneda), corr; inventados
    base, coin = [], []
    for _ in range(142):
        z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
        base.append(0.005 + sb * z1)
        coin.append(0.03 + sc * (rho * z1 + math.sqrt(1 - rho * rho) * z2))
    zero = 0
    for t in range(36, 142, 12):
        m = mv_weight(base[t - 36:t], coin[t - 36:t])
        w = min(max(m, 0.0), 0.15)
        zero += w == 0
        print(f"    mes de decisión {t:3d}: mín. var. {m * 100:+6.2f}% -> elegido {w * 100:.2f}%")
    print(f"    decisiones recortadas a 0: {zero} / {len(range(36, 142, 12))}")

    print("\n[4] Resultados guardados del libro original")
    print("    autocorrelación mensual: rend. BTC +0.158 [-0.027, +0.343], BTC abs +0.071,"
          " rend. ETH +0.266, ETH abs +0.293 (etiqueta 0)")
    print("    persistencia de rangos (volatilidad) 0.430, rend. -0.164 (10 pares)")
    print("    walk-forward: 0 en 9 de 10 decisiones, mayor peso 0.53%")
    print("    brecha de Sharpe fuera de muestra MV +0.007 [-0.028, +0.041], F5 +0.113 [-0.212, +0.438]")


if __name__ == "__main__":
    main()
