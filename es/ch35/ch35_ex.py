"""Capítulo 35, respuestas de los ejercicios. 1 y 3 usan la biblioteca
estándar; 2 y 4, los resultados guardados (DIGITAL_ROOT)."""
import json
import os
import random
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# Ejercicio 1: rendimiento en wones
for r, f in ((-0.20, 0.05), (-0.08, 0.05), (0.10, -0.03)):
    print(f"[1] dólares {r:+.0%}, KRW/USD {f:+.0%}"
          f" -> wones {(1 + r) * (1 + f) - 1:+.1%}")


# Ejercicio 3: si el tipo sube la misma proporción cada mes
def rm5(e, b, c, w=0.05):
    P = [(1 - w) * (0.6 * x + 0.4 * y) + w * z for x, y, z in zip(e, b, c)]
    mc, mp = sum(c) / len(c), sum(P) / len(P)
    return (sum((z - mc) * (p - mp) for z, p in zip(c, P))
            / sum((p - mp) ** 2 for p in P))


rng = random.Random(3)
e = [rng.gauss(0.01, 0.04) for _ in range(80)]
b = [rng.gauss(0.0, 0.02) for _ in range(80)]
c = [rng.gauss(0.02, 0.2) for _ in range(80)]
k = [lambda r: (1 + r) * 1.01 - 1][0]
d3 = rm5([k(x) for x in e], [k(x) for x in b], [k(x) for x in c]) - rm5(e, b, c)
print(f"[3] tipo fijo +1% al mes: múltiplo KRW - USD (5%) = {d3:+.2e}")

DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
VAL = DR / "writing" / "values" / "results_values_plus.json"
if not VAL.is_file():
    print("Sin el motor original, lea la salida en out/.")
    sys.exit(0)
ke = json.loads(VAL.read_text(encoding="utf-8"))["ke"]["KE2"]

# Ejercicio 2: múltiplo de la vara para que el intervalo quepa en ±0.5
for t in ("w0p5", "w5", "w10", "w15"):
    r = ke[t]
    need = max(-r["lo"], r["hi"]) / 0.5
    print(f"[2] {t:5s} [{r['lo']:+.3f}, {r['hi']:+.3f}] cabe con"
          f" la vara x{need:.2f}")

# Ejercicio 4: parte del riesgo = múltiplo x peso (5%; 4.09 y 3.75)
for name, m in (("USD", 4.09), ("KRW", 3.75)):
    print(f"[4] {name}: parte del riesgo = {m} x 5% = {m * 0.05:.1%}")
