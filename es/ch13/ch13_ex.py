"""Capítulo 13, soluciones. Solo lee DIGITAL_ROOT."""

import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR", os.path.join(tempfile.gettempdir(), "vol04_numba")
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV:
    print(
        "Falta DIGITAL_ROOT (book8_digital_asset). Lea la salida guardada."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
import latam8 as L  # noqa: E402
import ch13_sens as S  # noqa: E402

print("[Ej.1] rendimiento en dólares +20%, precio local del dólar +30%")
print(
    f"  rend. local = {(1.2 * 1.3 - 1):+.1%}, suma simple = {0.2 + 0.3:+.1%}, producto = {0.2 * 0.3:+.1%}"
)
sb = 0.732 / np.sqrt(12)
for sf, rho in ((0.04, 0.0), (0.04, -0.15)):
    ap = (np.sqrt(sb**2 + sf**2 + 2 * rho * sb * sf) - sb) * np.sqrt(12)
    print(
        f"  aprox.: DE mensual BTC {sb:.3f}, DE tasa {sf}, corr {rho:+.2f} -> brecha {ap * 100:+.2f}pp"
    )

print(
    "\n[Ej.2] revolver las tasas para cortar la dependencia (1,000 veces)"
)
fix = S.panel_fixed()
X = fix.to_numpy(float)
d0 = L.vol_diff(X)
rng = np.random.default_rng(13)
sims = []
for _ in range(1000):
    Xs = X.copy()
    Xs[:, 1:] = X[rng.permutation(len(X))][:, 1:]
    sims.append(L.vol_diff(Xs))
sims = np.array(sims)
for i, k in enumerate(L.COUNTRIES):
    print(
        f"  {k}: real {d0[i] * 100:+6.2f}   media revuelta {sims[:, i].mean() * 100:+6.2f}  "
        f"(5%~95%: {np.quantile(sims[:, i], 0.05) * 100:+.2f} ~ "
        f"{np.quantile(sims[:, i], 0.95) * 100:+.2f})"
    )

print("\n[Ej.3] una línea que verifica el orden de las columnas")
raw = L.panel13()
ok = list(raw.columns[1:]) == L.COUNTRIES
print(
    f"  assert list(df.columns[1:]) == COUNTRIES -> {'pasa' if ok else 'falla'}: "
    f"{list(raw.columns[1:])} vs {L.COUNTRIES}"
)

print(
    "\n[Ej.4] estimación que Argentina necesita para un veredicto (c*s fijo)"
)
for tag, Xm in (("libro original", raw.to_numpy(float)), ("corregida", X)):
    d, lo, hi, lab, c = S.run(Xm)
    half = d[0] - lo[0]
    print(
        f"  {tag}: semiancho {half * 100:.2f}pp -> requiere {(half + 0.02) * 100:.2f}pp, real "
        f"{d[0] * 100:.2f}pp"
    )
