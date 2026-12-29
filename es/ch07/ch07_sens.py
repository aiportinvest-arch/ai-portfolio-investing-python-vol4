"""Capítulo 7, sensibilidad: (a) ventana del rendimiento de las letras,
(b) celdas sobre tb12 según la fecha, (c) pérdida esperada acumulada
en varios años, (d) recuperación parcial tras una ruptura.

Defina DIGITAL_ROOT (carpeta book8_digital_asset). No escribe allí.
"""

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

PS = (0.005, 0.02, 0.05)
LS = (0.03, 0.10, 0.30, 0.90)
GRID = sorted(p * L for p in PS for L in LS)
X, _, dt = R.sample("S1_BTC")
tbm = X[:, 2]

print(
    "(a) Ventana de las letras (hasta 2026-06, anualizado)"
)
for k in (3, 6, 12, 24, 36):
    g = float(np.prod(1 + tbm[-k:]))
    ann = g ** (12 / k) - 1
    n = sum(1 for v in GRID if v > ann)
    print(
        f"  últimos {k:2d} meses: {ann:.2%} al año, celdas por encima: {n}"
    )

print(
    "\n(b) Celdas sobre tb12 si tb12 se midiera a cada fin de mes"
)
p = R.panel()
roll = (
    (1 + p["TBILL"]).rolling(12).apply(np.prod, raw=True) - 1
).loc["2014-09":"2026-06"]
cnt = roll.apply(lambda v: sum(1 for g in GRID if g > v))
for k in sorted(cnt.unique()):
    months = cnt[cnt == k].index
    print(
        f"  {k:2d} celdas: {len(months):3d} meses "
        f"(p. ej. {months[0]:%Y-%m}, {months[-1]:%Y-%m})"
    )
print(
    "  valores de celda (ascendentes):\n  "
    + ", ".join(f"{g:.3%}" for g in GRID)
)

print(
    "\n(c) Pérdida acumulada 1 - (1 - p·L)^N / suma simple N·p·L"
)
for pp, L in ((0.02, 0.10), (0.05, 0.90), (0.005, 0.90)):
    row = []
    for N in (1, 5, 10, 30):
        row.append(
            f"N={N}: {1 - (1 - pp * L) ** N:.2%} / {N * pp * L:.2%}"
        )
    print(f"  p {pp:.1%} L {L:.0%}")
    print("    " + "  ".join(row[:2]))
    print("    " + "  ".join(row[2:]))
print(
    f"  Letras compuestas en los mismos plazos (tb12 fijo):\n    "
    + "  ".join(
        f"N={N}: {(1 + 0.03808) ** N - 1:.1%}"
        for N in (1, 5, 10, 30)
    )
)

print(
    "\n(d) Si se recupera parte (pérdida final = L x (1 - recup.))"
)
for rec in (0.0, 0.5, 0.9):
    worst = max(pp * L * (1 - rec) for pp in PS for L in LS)
    n = sum(
        1 for pp in PS for L in LS if pp * L * (1 - rec) > 0.03808
    )
    print(
        f"  recuperación {rec:.0%}: peor celda {worst:.2%}, "
        f"celdas sobre tb12: {n}"
    )
