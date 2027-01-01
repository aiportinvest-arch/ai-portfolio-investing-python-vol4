"""Sensibilidad del capítulo 19: comparar el equilibrio de media-varianza
con uno de equivalente de certeza CRRA, y cambiar mitades de la muestra
y longitud de bloque.

(a) Restar una constante a los rendimientos mensuales de bitcoin hasta
    que la ganancia de EC sobre 60/40 sea 0 (bisección), con
    ce8.port_ret, logG, ce.
(b) Fórmula con volatilidad y correlación de cada mitad de la muestra.
(c) Rango bootstrap del exceso observado según la longitud de bloque.
  DIGITAL_ROOT = la carpeta book8_digital_asset
"""
import os
import sys
import tempfile
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
os.environ.setdefault("NUMBA_CACHE_DIR",
                      os.path.join(tempfile.gettempdir(), "vol04_numba"))
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("No se encontró DIGITAL_ROOT (carpeta book8_digital_asset).")
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import core8 as C  # noqa: E402
import ce8 as E  # noqa: E402

t0 = time.time()
X, cal, idx = E.panel()
n = len(X)
P = 0.6 * X[:, 0] + 0.4 * X[:, 1]
b = X[:, 4]
gap_obs = (b.mean() - P.mean()) * 12


def moments(Pp, bb):
    sP = Pp.std(ddof=1) * np.sqrt(12)
    sb = bb.std(ddof=1) * np.sqrt(12)
    return sP, sb, np.corrcoef(Pp, bb)[0, 1]


sP, sb, rho = moments(P, b)


def ce_gain(shift_m, w, g):
    """Ganancia de EC (anual) con peso w y bitcoin menos shift_m."""
    Y = X.copy()
    Y[:, 4] = X[:, 4] - shift_m
    r = E.port_ret(Y, [0.0, w])
    c = E.ce(E.logG(r), g)
    return float(c[1] - c[0])


def breakeven(w, g):
    lo, hi = -0.1, 0.2          # busca entre +10% y -20% al mes
    for _ in range(50):
        mid = (lo + hi) / 2
        if ce_gain(mid, w, g) > 0:
            lo = mid
        else:
            hi = mid
    return gap_obs - lo * 12    # exceso con ganancia cero


print("(a) Exceso de equilibrio (puntos al año): fórmula y cálculo de EC")
print(f"    observado {gap_obs * 100:.1f} pts, fórmula = g(rho*sb*sP - sP^2)")
print("    aversión   fórmula EC w=1%   EC w=5%   EC w=10%")
for g in (2.0, 4.0, 6.5, 10.0):
    f = g * (rho * sb * sP - sP * sP)
    v = [breakeven(w, g) for w in (0.01, 0.05, 0.10)]
    print(f"    {g:6g}  {f * 100:+6.2f}   " + "   ".join(f"{x * 100:+7.2f}" for x in v))

print("(b) Mitades: vol., corr. y equilibrio con aversión al riesgo 4")
h = n // 2
for name, sl in (("1.ª mitad", slice(0, h)), ("2.ª mitad", slice(h, n)),
                 ("completa", slice(0, n))):
    a, bb_, r = moments(P[sl], b[sl])
    gp = (b[sl].mean() - P[sl].mean()) * 12
    print(f"    {name} {idx[sl][0]:%Y-%m}~{idx[sl][-1]:%Y-%m}: σP {a * 100:5.2f}%"
          f" σb {bb_ * 100:5.1f}% ρ {r:+.3f}"
          f" -> barra {4 * (r * bb_ * a - a * a) * 100:+6.2f},"
          f" visto {gp * 100:6.1f}")

print("(c) Rango bootstrap 95% del exceso observado por bloque (1999)")
for L in (1.0, 3.0, 6.0, 12.0, 24.0):
    I2 = C.sb_index(n, 1999, L, C.rng_for(E.QI["V9"], 0, 0, 0))
    gs = (b[I2].mean(1) - P[I2].mean(1)) * 12
    req = 4 * (rho * sb * sP - sP * sP)
    print(f"    L={L:4.0f}: [{np.quantile(gs, 0.025) * 100:5.1f}, "
          f"{np.quantile(gs, 0.975) * 100:6.1f}], sobre barra av. 4: "
          f"{(gs >= req).mean() * 100:5.1f}%")
print(f"tiempo {time.time() - t0:.0f} s")
