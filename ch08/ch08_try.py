"""8장 직접 해 볼 것: 토큰화 머니마켓펀드 공시의 두 조건(태평양시 오후 1시 매수·환매 마감,
은행 이체 환매 2~3영업일)을 datetime 으로 옮겨 주문 시각별 처리일과 현금 도착일을 센다.

조건은 원래 책이 옮긴 공시 문구를 가정으로 쓴 것이고, 날짜는 가상의 주문이다. 휴일은 두 가지로 센다:
주말만 쉬는 경우와, 2026-10-12(콜럼버스 데이, 미국 은행 휴일)도 쉬는 경우. 펀드가 이 날을
영업일로 보는지는 확인하지 않았다(가정).
"""

import sys
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
CUTOFF_H = 13  # 태평양시 오후 1시
WD = "월화수목금토일"
HOLI = {date(2026, 10, 12)}


def is_bday(d, holidays):
    return d.weekday() < 5 and d not in holidays


def next_bday(d, holidays):
    d += timedelta(days=1)
    while not is_bday(d, holidays):
        d += timedelta(days=1)
    return d


def trade_day(t, holidays):
    """마감 전 영업일 주문은 그날, 마감 뒤나 휴일 주문은 다음 영업일."""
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
for label, hol in (("주말만 쉼", set()), ("2026-10-12 도 쉼", HOLI)):
    print(f"[{label}]")
    print(
        "주문 시각(태평양시)        처리일            현금 도착(2~3영업일)              첫 도착까지"
    )
    for t in ORDERS:
        td = trade_day(t, hol)
        a2, a3 = add_bdays(td, 2, hol), add_bdays(td, 3, hol)
        hours = (datetime.combine(a2, datetime.min.time()) - t).total_seconds() / 3600
        print(
            f"{t:%Y-%m-%d %H:%M}({WD[t.weekday()]})  {show(td)}  {show(a2)}~{show(a3)}  약 "
            f"{hours:.0f}시간"
        )
    print()

# 토큰 이전은 달력과 무관하다: 같은 주문 시각에 지갑 사이 이전은 바로 기록된다고 가정
t = ORDERS[3]
print(
    f"금요일 13:00 주문: 지분 처리는 {show(trade_day(t, HOLI))}, 승인 지갑 사이 토큰 이전은 같은 시각"
)
# 1분 차이
a = add_bdays(trade_day(ORDERS[2], set()), 2, set())
b = add_bdays(trade_day(ORDERS[3], set()), 2, set())
print(f"12:59 와 13:00 주문의 첫 현금 도착일 차이(주말만 쉼): {(b - a).days}일")
