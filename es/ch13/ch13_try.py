"""Capítulo 13, pruébelo: volatilidad en moneda local menos en dólares.

Solo biblioteca estándar. Datos sintéticos (semilla fija), no reales.
Las últimas cuatro líneas copian los resultados del libro original.
"""

import math
import random
import statistics as st
import sys

sys.stdout.reconfigure(encoding="utf-8")  # salida UTF-8 también con -I

SQ12 = math.sqrt(12.0)
SESOI = 0.02  # vara: 2 puntos de volatilidad anual


def vol_diff(b, fx):
    """Como latam8.vol_diff: (de local - de en dólares) x raíz(12)."""
    loc = [(1 + x) * (1 + f) - 1 for x, f in zip(b, fx)]
    return (st.stdev(loc) - st.stdev(b)) * SQ12


def corr(x, y):
    """Correlación de Pearson (statistics.correlation pide Python 3.10)."""
    mx, my = st.mean(x), st.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def approx(sb, sf, rho):
    """Sin término producto: raíz(sb^2+sf^2+2 rho sb sf)-sb, anual."""
    return (math.sqrt(sb * sb + sf * sf + 2 * rho * sb * sf) - sb) * SQ12


def make_pair(n, sb, sf, rho, rng):
    """Rendimiento mensual b de BTC y cambio fx del precio local del dólar."""
    z1 = [rng.gauss(0, 1) for _ in range(n)]
    z2 = [rng.gauss(0, 1) for _ in range(n)]
    b = [0.02 + sb * a for a in z1]
    fx = [sf * (rho * a + math.sqrt(1 - rho * rho) * c) for a, c in zip(z1, z2)]
    return b, fx


def sb_index(n, L, rng):
    """Un índice del bootstrap estacionario (como core8.sb_index)."""
    out, cur = [], rng.randrange(n)
    for t in range(n):
        if t == 0 or rng.random() < 1.0 / L:
            cur = rng.randrange(n)
        else:
            cur = (cur + 1) % n
        out.append(cur)
    return out


def judge(d, D, sesoi):
    """Etiqueta de core8.judge: c = cuantil 95% de max-T (higher)."""
    m, B = len(d), len(D)
    s = [st.stdev([row[i] for row in D]) for i in range(m)]
    cen = [st.median([row[i] for row in D]) for i in range(m)]
    mx = sorted(max(abs(row[i] - cen[i]) / s[i] for i in range(m)) for row in D)
    c = mx[math.ceil((B - 1) * 0.95)]
    lab = [
        (1 if d[i] > 0 else -1) if abs(d[i]) - c * s[i] >= sesoi else 0 for i in range(m)
    ]
    return s, c, lab


def main():
    print("[1] Un mes a mano")
    b, f = 0.10, 0.05
    print(
        f"  en dólares {b:+.0%}, precio local del $ {f:+.0%} -> local {(1 + b) * (1 + f) - 1:+.1%}"
    )
    b, f = -0.30, 0.10
    print(
        f"  en dólares {b:+.0%}, precio local del $ {f:+.0%} -> local {(1 + b) * (1 + f) - 1:+.1%}"
    )

    print("\n[2] Ejemplo de tres meses de la prueba del motor (latam8.tests)")
    bb = [0.1, -0.1, 0.1]
    print(f"  cambio de tasa 0     -> brecha {vol_diff(bb, [0, 0, 0]):+.4f}")
    print(
        f"  tasa +10% cada mes   -> brecha {vol_diff(bb, [0.1, 0.1, 0.1]):+.4f}  (depreciar parejo casi "
        f"no suma varianza)"
    )

    print("\n[3] Volatilidad cambiaria x correlación (125 meses sintéticos, BTC 20%)")
    print("     DE tasa     corr  simul.(pp)  aprox.(pp)  corr.real  aprox.(real)")
    for sf in (0.01, 0.03, 0.08):
        for rho in (-0.3, 0.0, 0.3):
            rng = random.Random(13)  # misma semilla: solo cambian sf y rho
            b, fx = make_pair(125, 0.20, sf, rho, rng)
            r_hat = corr(b, fx)
            a_hat = approx(st.stdev(b), st.stdev(fx), r_hat)
            print(
                f"  {sf:>10.0%}     {rho:+.1f}  {vol_diff(b, fx) * 100:+8.2f}     "
                f"{approx(0.20, sf, rho) * 100:+8.2f}"
                f"      {r_hat:+.3f}     {a_hat * 100:+8.2f}"
            )
    print("  Con correlación negativa la brecha puede ser chica o negativa.")
    print(
        f"  Correlación con brecha 0 (aprox.): sf=3% -> rho = {-0.03 / (2 * 0.20):+.3f}, sf=8% -> rho "
        f"= {-0.08 / (2 * 0.20):+.3f}"
    )

    print("\n[4] Cuatro países ficticios (sintéticos) + bootstrap(L=6, B=499) + max-T")
    spec = {
        "AR": (0.060, 0.10),
        "BR": (0.035, -0.20),
        "MX": (0.030, -0.10),
        "CO": (0.035, -0.10),
    }
    rng = random.Random(2016)
    z1 = [rng.gauss(0, 1) for _ in range(125)]
    btc = [0.03 + 0.20 * a for a in z1]
    cols = {}
    for k, (sf, rho) in spec.items():
        cols[k] = [
            sf * (rho * a + math.sqrt(1 - rho * rho) * rng.gauss(0, 1)) for a in z1
        ]
    names = list(spec)
    d = [vol_diff(btc, cols[k]) for k in names]
    D = []
    for _ in range(499):
        ii = sb_index(125, 6.0, rng)
        bb = [btc[i] for i in ii]
        D.append([vol_diff(bb, [cols[k][i] for i in ii]) for k in names])
    s, c, lab = judge(d, D, SESOI)
    print(f"  valor crítico de la familia c = {c:.3f}")
    for i, k in enumerate(names):
        lo, hi = d[i] - c * s[i], d[i] + c * s[i]
        print(
            f"  {k}: {d[i] * 100:+6.2f} [{lo * 100:+6.2f}, {hi * 100:+6.2f}]  "
            f"s={s[i] * 100:.2f}  etiqueta {lab[i]:+d}"
        )

    print("\n[5] Resultados guardados del libro original (puntos por año)")
    book = {
        "AR": (10.75, -7.89, 29.39),
        "BR": (-0.79, -3.59, 2.00),
        "MX": (0.30, -2.43, 3.04),
        "CO": (0.20, -2.60, 3.00),
    }
    for k, (dd, lo, hi) in book.items():
        print(f"  {k}: {dd:+6.2f} [{lo:+6.2f}, {hi:+6.2f}]  etiqueta +0")


if __name__ == "__main__":
    main()
