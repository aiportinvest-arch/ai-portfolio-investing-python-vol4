"""Capítulo 12, pruébelo: cuente las fechas de la tabla de hechos,
recalcule el margen de error de una encuesta y aplique la regla de
grupos de la pestaña de apéndice.

Solo biblioteca estándar. Las fechas y cifras de la encuesta son las de
la tabla de hechos del capítulo 12 del libro original. De la ley de
bitcoin allí solo consta "septiembre de 2021": se supone el día 1.
"""

import datetime as dt
import math
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

BASE = dt.date(2026, 10, 8)  # fecha de referencia usada aquí
EVENTS = [
    (dt.date(2021, 9, 1), "Ley de bitcoin en vigor (sep 2021)"),
    (dt.date(2025, 1, 29), "Reforma de 2025 (55 a 2)"),
    (dt.date(2025, 2, 26), "Programa del FMI (40 meses)"),
    (dt.date(2026, 10, 1), "Revisiones 2a y 3a completadas"),
]


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return dt.date(d.year + y, mo + 1, d.day)


def months_between(a, b):
    """Meses completos transcurridos de a a b."""
    m = (b.year - a.year) * 12 + (b.month - a.month)
    return m - (1 if b.day < a.day else 0)


print("1) Fechas de la tabla de hechos, contadas al " + BASE.isoformat())
for d, what in EVENTS:
    print(f"  {d}  {what:<34} hace {(BASE - d).days:>5} días")
eff0 = EVENTS[2][0]
eff1 = add_months(eff0, 40)
done = months_between(eff0, BASE)
print(
    f"  Fin del programa (aprobación + 40 meses): {eff1}\n"
    f"  {done} meses transcurridos, {40 - done} restantes"
)
print(
    f"  De la reforma a la aprobación: {(eff0 - EVENTS[1][0]).days} días"
)

print(
    "2) Encuesta: 8.1% de uso, muestra 1,266, margen 2.75 puntos"
)
n = 1266
for p, why in ((0.081, "uso informado"), (0.5, "50%, el más prudente")):
    moe = 1.96 * math.sqrt(p * (1 - p) / n)
    print(f"  margen 95% con p={p:.1%} ({why}): ±{moe * 100:.2f} pp")
lo, hi = 0.081 - 0.0275, 0.081 + 0.0275
print(f"  ±2.75 pp aplicado tal cual: {lo:.1%} a {hi:.1%}")
for prev in (0.257, 0.21, 0.12, 0.075):
    d = 0.081 - prev
    se = math.sqrt(0.081 * 0.919 / n + prev * (1 - prev) / n)
    print(
        f"  8.1% vs {prev:.1%}: brecha {d * 100:+.1f} pp, error estándar"
        f" (igual n) {se * 100:.2f} pp"
    )

print("3) Grupos de la pestaña de apéndice (build_digitallab.py)")
# La lista del sitio tiene un noveno grupo (capítulos 34-36); la
# página en español lo omite.
GROUPS = [
    ("risk", [2, 3, 5, 15]),
    ("last", [16, 17, 19, 20]),
    ("rules", [4, 6, 7, 8, 9, 10]),
    ("latam", [11, 12, 13, 14, 23]),
    ("accts", [18, 21, 22, 24, 25]),
    ("spend", [26, 27, 28, 29]),
    ("law", [30, 31]),
    ("limits", [1, 32, 33]),
]


def nr(nums):
    if nums == list(range(nums[0], nums[-1] + 1)) and len(nums) > 1:
        return str(nums[0]) + "–" + str(nums[-1])
    return ", ".join(str(x) for x in nums)


for k, v in GROUPS:
    print(f"  {k:<7} Capítulo {nr(v)}")
all_n = sorted(x for _, v in GROUPS for x in v)
print(
    f"  capítulos en grupos: {len(all_n)}, faltan:"
    f" {sorted(set(range(1, 34)) - set(all_n))}"
)

print("4) Tipo de fila según la segunda celda de la tabla final")
RX_NOTSHOWN = re.compile(r"^No se mostr[oó]|^No demostrad", re.I)
RX_FACTS = re.compile(
    r"sin prueba|^Tabla de hechos|^Resultados de escenarios"
    r"|^Solo descripci|^Aritm|^Comparaci[oó]n de divulg",
    re.I,
)
SAMPLES = [
    "Tabla de hechos; sin prueba",
    "No se mostró más allá de la vara en las 15 celdas",
    "Resultados de escenarios al tipo oficial; sin prueba",
    "Mayor para ether–acciones; no se mostró en los otros 3",
    "Véanse 33.1 y 33.2",
    "No se mostró; tabla de hechos (oración inventada)",
]
for s in SAMPLES:
    kind = (
        "notshown"
        if RX_NOTSHOWN.search(s)
        else "facts" if RX_FACTS.search(s) else "verdict"
    )
    print(f"  {kind:<8}  {s}")
