"""Chapter 8, try it: two disclosed terms of a tokenised money fund (1 p.m. Pacific cut-off, bank-wire
redemption in 2-3 business days) put into datetime: trade day and cash arrival by order time.

The terms are assumptions taken from the wording the book quotes; the orders are made up. Holidays are
counted two ways: weekends only, and also 2026-10-12 (Columbus Day, a U.S. bank holiday). Whether the
fund treats that day as a business day was not checked (an assumption).
"""

import sys
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
CUTOFF_H = 13  # 1 p.m. Pacific
WD = "Mon Tue Wed Thu Fri Sat Sun".split()
HOLI = {date(2026, 10, 12)}


def is_bday(d, holidays):
    return d.weekday() < 5 and d not in holidays


def next_bday(d, holidays):
    d += timedelta(days=1)
    while not is_bday(d, holidays):
        d += timedelta(days=1)
    return d


def trade_day(t, holidays):
    """Business-day order before the cut-off: same day; else the next business day."""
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
    ("weekends only", set()),
    ("2026-10-12 also closed", HOLI),
):
    print(f"[{label}]")
    print(
        "order time (Pacific)      trade day         cash arrives (2-3 business days)  to first"
    )
    for t in ORDERS:
        td = trade_day(t, hol)
        a2, a3 = add_bdays(td, 2, hol), add_bdays(td, 3, hol)
        hours = (
            datetime.combine(a2, datetime.min.time()) - t
        ).total_seconds() / 3600
        print(
            f"{t:%Y-%m-%d %H:%M}({WD[t.weekday()]})  {show(td)}  {show(a2)}~{show(a3)}  about "
            f"{hours:.0f} h"
        )
    print()

# a token transfer ignores the calendar: assumed recorded at once between wallets
t = ORDERS[3]
print(
    f"Friday 13:00 order: shares processed {show(trade_day(t, HOLI))}; token transfer between approved wallets: same moment"
)
# one minute apart
a = add_bdays(trade_day(ORDERS[2], set()), 2, set())
b = add_bdays(trade_day(ORDERS[3], set()), 2, set())
print(
    f"First cash arrival, 12:59 vs. 13:00 orders (weekends only): {(b - a).days} day(s) apart"
)
