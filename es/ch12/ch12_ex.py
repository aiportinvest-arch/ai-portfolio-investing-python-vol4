"""Comprobación de ejercicios del capítulo 12 (biblioteca estándar)."""

import datetime as dt
import math
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("Ej. 1  programa (2025-02-26, 40 meses) al 2027-06-30")
a, b = dt.date(2025, 2, 26), dt.date(2027, 6, 30)
m = (
    (b.year - a.year) * 12
    + (b.month - a.month)
    - (1 if b.day < a.day else 0)
)
print(f"  {m} meses transcurridos, {40 - m} restantes")

print("Ej. 2  muestra para un margen 95% de ±2 pp con p=50%")
n = math.ceil((1.96 * 0.5 / 0.02) ** 2)
print(f"  n = {n}, {n / 1266:.2f} veces 1,266")
print(
    "  margen 99% con n=1266, p=8.1%:"
    f" ±{2.576 * math.sqrt(0.081 * 0.919 / 1266) * 100:.2f} pp"
)


def nr(nums):
    if nums == list(range(nums[0], nums[-1] + 1)) and len(nums) > 1:
        return str(nums[0]) + "–" + str(nums[-1])
    return ", ".join(str(x) for x in nums)


print("Ej. 3  salida de nr")
for nums in (
    [11, 12, 13, 14, 23],
    [11, 12, 13, 14],
    [30, 31],
    [33],
    [12, 11],
):
    print(f"  {nums} -> '{nr(nums)}'")

print("Ej. 4  RX_NOTSHOWN sin el ancla ^")
old = re.compile(r"^No se mostr[oó]|^No demostrad", re.I)
new = re.compile(r"no se mostr[oó]|no demostrad", re.I)
facts = re.compile(
    r"sin prueba|^Tabla de hechos|^Resultados de escenarios"
    r"|^Solo descripci",
    re.I,
)
# primeras palabras de la segunda celda en el grupo de riesgo
NS = "No se mostró más allá de la vara"
rows = {
    2: [NS, NS],
    3: [
        "Más del doble de su peso; no se mostró en los menores"
    ],
    5: [NS],
    15: [
        NS,
        "Mayor para ether; no se mostró en 3",
        "Mayor volatilidad; no se mostró",
    ],
}
for name, rx in (("ahora", old), ("cambiado", new)):
    ks = {
        k: [
            (
                "notshown"
                if rx.search(e)
                else "facts" if facts.search(e) else "verdict"
            )
            for e in v
        ]
        for k, v in rows.items()
    }
    vis = [k for k, v in ks.items() if "verdict" in v]
    print(
        f"  {name}: capítulos con filas en la vista {sorted(vis)}"
    )
