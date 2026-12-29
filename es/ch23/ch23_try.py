"""Capítulo 23, pruébelo: rangos de acciones de los cinco fondos de
Chile y peso en el riesgo de una porción de activos digitales fuera
de la pensión.

Solo biblioteca estándar. Rangos: la tabla de la sección 23.1 del
libro original (leída el 2026-10-10). Las volatilidades y
correlaciones de 3) y 4) son supuestos ilustrativos, no datos reales.
"""
import math
import sys

sys.stdout.reconfigure(encoding="utf-8")

FUNDS = {"A": (0.40, 0.80), "B": (0.25, 0.60),
         "C": (0.15, 0.40), "D": (0.05, 0.20),
         "E": (0.00, 0.05)}

# --- 1. equity range of each fund
print("1) rango de acciones y punto medio por fondo"
      " (activos digitales fuera de lista: 0%)")
for f, (lo, hi) in FUNDS.items():
    print(f"   {f}: {lo:.0%}~{hi:.0%},"
          f" punto medio {(lo + hi) / 2:.1%}")
print("   pasar de A a E recorta el máximo de acciones",
      f"{FUNDS['A'][1]:.0%} → {FUNDS['E'][1]:.0%}")

# --- 2. digital assets as a share of everything
print("2) pensión 90 + fuera 10: parte q del dinero de fuera"
      " en activos digitales")
for q in (0.05, 0.25, 0.50, 1.00):
    print(f"   q = {q:>4.0%} → del total {0.10 * q:.1%}")

# --- 3. parte del riesgo (cifras supuestas)
VOL = {"eq": 0.16, "bd": 0.06, "btc": 0.70, "tb": 0.0}
COR = {("eq", "bd"): 0.10, ("eq", "btc"): 0.30,
       ("bd", "btc"): 0.05}


def cov(a, b):
    if a == b:
        return VOL[a] ** 2
    r = COR.get((a, b), COR.get((b, a), 0.0))
    return r * VOL[a] * VOL[b]


def btc_share(eq_share, q, pension=0.90):
    """pensión (acciones e, bonos 1-e) + fuera (btc q, efectivo)."""
    w = {"eq": pension * eq_share,
         "bd": pension * (1 - eq_share),
         "btc": (1 - pension) * q,
         "tb": (1 - pension) * (1 - q)}
    var = sum(w[a] * w[b] * cov(a, b) for a in w for b in w)
    contrib = sum(w["btc"] * w[b] * cov("btc", b) for b in w)
    return contrib / var, math.sqrt(var)


print("3) supuesto: acciones 16%, bonos 6%, bitcoin 70%,"
      " correlaciones 0.1/0.3/0.05")
print("   fondo q=5%:parte vol | q=25%:parte vol |"
      " q=50%:parte vol")
for f, (lo, hi) in FUNDS.items():
    e = (lo + hi) / 2
    cells = []
    for q in (0.05, 0.25, 0.50):
        s, v = btc_share(e, q)
        cells.append(f"{s:>6.1%} {v:>6.1%}")
    print(f"   {f}    " + " | ".join(cells))

# --- 4. la q que da la misma parte
print("4) q con la que bitcoin es 20% de la varianza (supuesto)")
for f in ("A", "C", "E"):
    e = sum(FUNDS[f]) / 2
    lo, hi = 0.0, 1.0
    for _ in range(60):                       # bisección
        mid = (lo + hi) / 2
        if btc_share(e, mid)[0] < 0.20:
            lo = mid
        else:
            hi = mid
    print(f"   fondo {f}: q = {lo:.1%},"
          f" bitcoin en el total {0.10 * lo:.2%}")
