"""Capítulo 5, pruébelo: marcas de estrés, episodios, diferencia de
correlación con intervalos y caídas (biblioteca estándar).

Los datos son sintéticos (semilla fija), no precios reales de acciones ni de
bitcoin. En ellos la correlación es igual en los meses de estrés y en los demás
(diferencia verdadera 0). Las últimas líneas imprimen como constantes los
valores guardados del libro.
"""

import math
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
random.seed(20261008)
N_PRE, N = (
    240,
    142,
)  # 20 años previos (solo pico) + 142 meses de muestra
B, L, SESOI = (
    999,
    6.0,
    0.15,
)  # remuestreos (libro: 1999), bloque medio, vara


# ---- rendimientos sintéticos: acciones, bonos, bitcoin (corr. ~0.3)
eq, bd, btc = [], [], []
for t in range(N_PRE + N):
    z1, z2, z3 = (
        random.gauss(0, 1),
        random.gauss(0, 1),
        random.gauss(0, 1),
    )
    e = 0.008 + 0.040 * z1
    eq.append(e)
    bd.append(0.003 + 0.020 * (0.1 * z1 + math.sqrt(1 - 0.01) * z2))
    btc.append(
        0.030 + 0.200 * (0.3 * z1 + math.sqrt(1 - 0.09) * z3)
    )


def stress_flags(r, thr=-0.10):
    """Regla de run8.py:54-58: 1 si el índice acumulado está thr o más
    por debajo de su máximo hasta entonces."""
    v, pk, out = 1.0, 1.0, []
    for x in r:
        v *= 1 + x
        pk = max(pk, v)
        out.append(1 if v / pk - 1 <= thr else 0)
    return out


def episodes(st):
    """questions8.py:110-112: cambios de calma a estrés (más 1 si el primer
    mes es de estrés)."""
    return sum(
        1 for a, b in zip(st[:-1], st[1:]) if b and not a
    ) + (1 if st[0] else 0)


def corr(x, y):
    n = len(x)
    if n < 3:
        return float("nan")
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return (
        sxy / math.sqrt(sxx * syy)
        if sxx > 0 and syy > 0
        else float("nan")
    )


def corr_diff(rows):
    """rows: (acciones, bonos, btc, estrés) -> corr. en estrés menos la de
    los demás meses, para BTC-acciones y BTC-bonos."""
    out = []
    for col in (0, 1):
        g1 = [(r[2], r[col]) for r in rows if r[3]]
        g0 = [(r[2], r[col]) for r in rows if not r[3]]
        out.append(
            corr([a for a, _ in g1], [b for _, b in g1])
            - corr([a for a, _ in g0], [b for _, b in g0])
        )
    return out


def sb_index(n, L, rng):
    """core8.sb_index en breve: bloque nuevo con probabilidad 1/L; si no,
    el mes siguiente (circular)."""
    out = []
    for t in range(n):
        if t == 0 or rng.random() < 1 / L:
            cur = rng.randrange(n)
        else:
            cur = (cur + 1) % n
        out.append(cur)
    return out


def dd_stats(r):
    """Regla de desc8.py:19-30: caída máxima, tiempo más largo bajo el agua,
    marca 'sin recuperar'."""
    v, pk, dd = 1.0, 1.0, []
    for x in r:
        v *= 1 + x
        pk = max(pk, v)
        dd.append(v / pk - 1)
    longest = cur = 0
    for x in dd:
        cur = cur + 1 if x < 0 else 0
        longest = max(longest, cur)
    return min(dd), longest, (dd[-1] < 0 and cur == longest)


# ---- 1) estrés: pico de la historia larga vs. solo de la muestra
st_long = stress_flags(eq)[N_PRE:]
st_in = stress_flags(eq[N_PRE:])
rows = [
    (eq[N_PRE + t], bd[N_PRE + t], btc[N_PRE + t], st_long[t])
    for t in range(N)
]
print(
    f"Sintéticos, {N} meses: estrés {sum(st_long)}, episodios {episodes(st_long)} "
    f"(pico solo de la muestra: {sum(st_in)}, {episodes(st_in)})"
)

# ---- 2) diferencia y veredicto (max-T con mediana, core8.judge breve)
d = corr_diff(rows)
rng = random.Random(5)
D = []
for b in range(B):
    ix = sb_index(N, L, rng)
    D.append(corr_diff([rows[i] for i in ix]))
names = ["BTC-acciones", "BTC-bonos"]
ok = [row for row in D if not any(math.isnan(x) for x in row)]
nanfrac = 1 - len(ok) / B
s = [
    math.sqrt(
        sum(
            (row[k] - sum(r[k] for r in ok) / len(ok)) ** 2
            for row in ok
        )
        / (len(ok) - 1)
    )
    for k in (0, 1)
]
cen = [sorted(r[k] for r in ok)[len(ok) // 2] for k in (0, 1)]
mx = sorted(
    max(abs(row[k] - cen[k]) / s[k] for k in (0, 1)) for row in ok
)
c = mx[
    math.ceil(0.95 * (len(mx) - 1))
]  # percentil 95 (valor superior)
print(
    f"{B} remuestreos, NaN {nanfrac:.1%}, multiplicador simultáneo c = {c:.2f}"
)
for k in (0, 1):
    g1 = [(r[2], r[k]) for r in rows if r[3]]
    g0 = [(r[2], r[k]) for r in rows if not r[3]]
    r1 = corr([a for a, _ in g1], [b for _, b in g1])
    r0 = corr([a for a, _ in g0], [b for _, b in g0])
    lo, hi = d[k] - c * s[k], d[k] + c * s[k]
    lab = (
        0
        if abs(d[k]) - c * s[k] < SESOI
        else (1 if d[k] > 0 else -1)
    )
    print(
        f"  {names[k]}: estrés {r1:+.2f}, resto {r0:+.2f}, dif. {d[k]:+.2f} [{lo:+.2f}, {hi:+.2f}]  "
        f"etiq. {lab:+d}"
    )

# ---- 3) caídas: acciones, bitcoin, 95% acc. + 5% bitcoin (mensual)
mix = [0.95 * r[0] + 0.05 * r[2] for r in rows]
for nm, ser in (
    ("acciones", [r[0] for r in rows]),
    ("bitcoin", [r[2] for r in rows]),
    ("95% acc + 5% BTC", mix),
):
    dep, ln, un = dd_stats(ser)
    print(
        f"  {nm:16s} caída máx. {dep:+6.1%}  bajo agua {ln:3d} meses  sin recup. {un}"
    )

# ---- 4) trampa: bajo el agua al final, sin ser el tramo más largo -> False
toy = [-0.3, 0.1, 0.1, 0.1, 0.2] + [0.01] * 3 + [-0.05, 0.01]
print(
    "  serie de juguete:", [round(x, 2) for x in toy], "->", dd_stats(toy)
)

# ---- 5) valores guardados del libro (results8/main), como constantes
print("Libro: meses de estrés 16, episodios 3, c = 2.92")
for nm, dd_, s_ in (
    ("BTC-US_EQ", 0.3977, 0.1857),
    ("BTC-US_BOND", 0.2118, 0.3594),
    ("ETH-US_EQ", 0.5532, 0.2554),
    ("ETH-US_BOND", 0.0487, 0.3943),
):
    print(
        f"  {nm:12s} dif. {dd_:+.2f} [{dd_ - 2.9219 * s_:+.2f}, {dd_ + 2.9219 * s_:+.2f}]"
    )
for nm, dep, ln, u in (
    ("BTC_daily", -0.834, 1079, " días"),
    ("60_40", -0.204, 26, " meses"),
    ("60_40+BTC5%", -0.222, 25, " meses"),
):
    print(f"  {nm:12s} caída máx. {dep:+.1%}  bajo el agua {ln}{u}")
