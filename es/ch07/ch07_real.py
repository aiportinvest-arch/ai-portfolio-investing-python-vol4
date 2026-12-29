"""Capítulo 7, datos reales: recalcula el rendimiento de 12 meses de las
letras del Tesoro (tb12) de desc8.q7 con la muestra original y lo
compara con las 12 celdas Q7 guardadas (results8/main/Q7/none).
También imprime la historia de ese rendimiento.

desc8.q7 escribe archivos, así que aquí se repiten sus líneas.
Defina DIGITAL_ROOT (carpeta book8_digital_asset). No escribe allí.
"""

import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.setdefault(
    "NUMBA_CACHE_DIR",
    os.path.join(tempfile.gettempdir(), "vol04_numba"),
)
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "Falta DIGITAL_ROOT (carpeta book8_digital_asset). Sin el motor, lea la salida guardada en out/."
    )
    sys.exit(0)
sys.path.insert(0, os.path.join(ROOT_ENV, "engine8"))

import numpy as np  # noqa: E402
import run8 as R  # noqa: E402
import desc8 as D  # noqa: E402

RES = os.path.join(ROOT_ENV, "results8", "main", "Q7", "none")

# 1) el mismo cálculo que desc8.py:60-61
X, _, dt = R.sample("S1_BTC")
tb12 = float(np.prod(1 + X[-12:, 2]) - 1)
print(
    f"Muestra S1_BTC: {dt[0]:%Y-%m} a {dt[-1]:%Y-%m}, {len(dt)} meses"
)
print(
    f"Últimos 12 meses ({dt[-12]:%Y-%m} a {dt[-1]:%Y-%m}), "
    f"rendimiento compuesto tb12 = {tb12:.6f}"
)
print(
    "Rendimientos mensuales, 12 últimos (%):\n  "
    + " ".join(f"{v * 100:.3f}" for v in X[-12:, 2])
)
Xe, _, de = R.sample("S1_ETH")
print(
    f"Con S1_ETH: {float(np.prod(1 + Xe[-12:, 2]) - 1):.6f} "
    "(igual, las muestras terminan juntas)"
)

# 2) comparar con las 12 celdas guardadas
names = [
    c.split("/")[-1] for c in D.DESC_CELLS if c.startswith("Q7/")
]
print(
    f"\nCeldas Q7 en DESC_CELLS: {len(names)}, "
    f"archivos en la carpeta: {len(os.listdir(RES))}"
)
print(
    "celda              p       L     pxL guard.  pxL ahora  =tb12  > tb12"
)
ok = 0
for nm in names:
    with open(
        os.path.join(RES, nm + ".json"), encoding="utf-8"
    ) as f:
        rec = json.load(f)
    p, L = rec["annual_depeg_probability"], rec["loss_given_depeg"]
    same = (
        abs(rec["expected_annual_loss"] - p * L) < 1e-15
        and rec["tbill_last_12m_return"] == tb12
    )
    ok += same
    print(
        f"{nm:18s} {p:6.3f}  {L:5.2f}   {rec['expected_annual_loss']:.5f}     {p * L:.5f}"
        f"      {str(rec['tbill_last_12m_return'] == tb12):5s}  {p * L > tb12}"
    )
print(f"Celdas iguales a las guardadas: {ok}/{len(names)}")

# 3) el formato :g en los nombres de archivo
print(
    "\nFormato de nombres:\n  "
    + ",\n  ".join(
        f"{v}*100 = {v * 100!r} -> '{v * 100:g}'"
        for v in (0.005, 0.02, 0.1, 0.07)
    )
)

# 4) historia del rendimiento de 12 meses (todo el panel)
p = R.panel()
tb = p["TBILL"].dropna()
roll = (1 + tb).rolling(12).apply(np.prod, raw=True) - 1
roll = roll.dropna()
print(
    f"\nColumna de letras: {tb.index[0]:%Y-%m} a {tb.index[-1]:%Y-%m}, "
    f"{len(tb)} meses"
)
for y in (
    1981,
    2000,
    2008,
    2015,
    2019,
    2021,
    2023,
    2024,
    2025,
    2026,
):
    s = roll[roll.index.year == y]
    if len(s):
        print(
            f"  12 meses, último mes de {y}: {s.iloc[-1]:.2%}"
        )
mx = roll.idxmax()
print(
    f"  máximo {roll.max():.2%} ({mx:%Y-%m}), "
    f"mínimo {roll.min():.2%} ({roll.idxmin():%Y-%m})"
)
s1 = roll.loc["2014-09":"2026-06"]
print(
    f"  Muestra bitcoin (2014-09 a 2026-06): {s1.min():.2%} a "
    f"{s1.max():.2%}, mediana {s1.median():.2%}"
)
print(
    f"  Meses con rendimiento de 12 meses bajo 0.5%: "
    f"{(s1 < 0.005).sum()} / {len(s1)}"
)
for L in (0.03, 0.10, 0.30, 0.90):
    print(
        f"  pérdida {L:.0%}: equilibrio tb12/L = {tb12 / L:.1%}, "
        f"con el de 2021-12 = "
        f"{s1.loc['2021-12'].iloc[0] / L:.2%}"
    )
