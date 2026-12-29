"""Capítulo 36, respuestas de los ejercicios. 1 y 2 usan la biblioteca
estándar; 3 y 4, los resultados guardados (DIGITAL_ROOT)."""
import json
import math
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# Ejercicio 1: rendimiento en moneda local
for r, f, name in ((0.10, -0.02, "yen 2% más fuerte"), (-0.30, 0.04, "won 4% más débil"),
                   (-0.30, -0.03, "dólar de Singapur 3% más fuerte")):
    print(f"[1] bitcoin {r:+.0%}, {name}:\n    rendimiento local {(1 + r) * (1 + f) - 1:+.1%}")

# Ejercicio 2: diferencia aproximada de volatilidad (anual, puntos).
#              sd_b 21.1% al mes, correlación -0.12
sb = 0.211
for sf in (0.0259, 0.0518, 0.104, 0.207):
    for rho in (-0.12, 0.0):
        loc = math.sqrt(sb * sb + sf * sf + 2 * rho * sb * sf)
        print(f"[2] desv. mensual {sf:5.1%}, correlación {rho:+.2f}: "
              f"diferencia {(loc - sb) * math.sqrt(12) * 100:+6.2f} pts")

DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
VAL = DR / "writing" / "values" / "results_values_plus.json"
if not VAL.is_file():
    print("Sin el motor original, lea la salida en out/.")
    sys.exit(0)
ke = json.loads(VAL.read_text(encoding="utf-8"))["ke"]["KE1"]

# Ejercicio 3: múltiplo de la vara para que el intervalo quepa en ±2 puntos
for cur, r in ke.items():
    need = max(-r["lo"], r["hi"]) / 0.02
    print(f"[3] {cur}: [{r['lo'] * 100:+.2f}, {r['hi'] * 100:+.2f}] pts,"
          f" cabe con la vara x{need:.2f}")

# Ejercicio 4: caída máxima, local - dólar, puntos
for cur, r in ke.items():
    print(f"[4] {cur}: local {r['max_drawdown_local'] * 100:.1f}%, dólar "
          f"{r['max_drawdown_usd'] * 100:.1f}%, diferencia "
          f"{(r['max_drawdown_local'] - r['max_drawdown_usd']) * 100:+.1f} pts")
