"""Capítulo 8, pruébelo: dos condiciones publicadas de un fondo
monetario tokenizado (corte a la 1 p.m. del Pacífico y rescate por
transferencia bancaria en 2-3 días hábiles) puestas en datetime: día de
operación y llegada del efectivo según la hora de la orden.

Las condiciones son supuestos tomados de la redacción que cita el libro;
las órdenes son inventadas. Los feriados se cuentan de dos maneras: solo
fines de semana, y además 2026-10-12 (Columbus Day, feriado bancario de
EE. UU.). No se comprobó si el fondo lo trata como día hábil (supuesto).
"""

import sys
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
CUTOFF_H = 13  # 1 p.m. del Pacífico
WD = "lun mar mié jue vie sáb dom".split()
HOLI = {date(2026, 10, 12)}


def is_bday(d, holidays):
    return d.weekday() < 5 and d not in holidays


def next_bday(d, holidays):
    d += timedelta(days=1)
    while not is_bday(d, holidays):
        d += timedelta(days=1)
    return d


def trade_day(t, holidays):
    """Orden en día hábil antes del corte: ese día; si no, el
    siguiente día hábil."""
    d = t.date()
    if is_bday(d, holidays) and t.hour < CUTOFF_H:
        return d
    return next_bday(d, holidays)


def add_bdays(d, n, holidays):
    for _ in range(n):
        d = next_bday(d, holidays)
    return d


def show(d):
    return f"{d:%Y-%m-%d}({WD[d.weekday()]})"


ORDERS = [
    datetime(2026, 10, 5, 9, 0),
    datetime(2026, 10, 5, 14, 30),
    datetime(2026, 10, 9, 12, 59),
    datetime(2026, 10, 9, 13, 0),
    datetime(2026, 10, 10, 10, 0),
]
for label, hol in (
    ("solo fines de semana", set()),
    ("2026-10-12 también cerrado", HOLI),
):
    print(f"[{label}]")
    print(
        "orden (Pacífico)       día de operación  efectivo (2-3 días hábiles)\n"
        "                                          hasta el primero"
    )
    for t in ORDERS:
        td = trade_day(t, hol)
        a2, a3 = add_bdays(td, 2, hol), add_bdays(td, 3, hol)
        hours = (
            datetime.combine(a2, datetime.min.time()) - t
        ).total_seconds() / 3600
        print(
            f"{t:%Y-%m-%d %H:%M}({WD[t.weekday()]})  {show(td)}\n"
            f"    {show(a2)}~{show(a3)}  unas {hours:.0f} h"
        )
    print()

# la transferencia de tokens ignora el calendario: se supone
# registrada al instante entre carteras
t = ORDERS[3]
print(
    f"Orden del viernes 13:00: se procesa el {show(trade_day(t, HOLI))};\n"
    "  transferencia de tokens entre carteras aprobadas: al instante"
)
# un minuto de diferencia
a = add_bdays(trade_day(ORDERS[2], set()), 2, set())
b = add_bdays(trade_day(ORDERS[3], set()), 2, set())
print(
    f"Primera llegada, órdenes de 12:59 y 13:00 (solo fines de semana):\n"
    f"  {(b - a).days} día(s) de diferencia"
)
