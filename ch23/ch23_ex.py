"""23장 연습문제 풀이.

1·2번은 ch23_try.py 의 가상 가정(설명용)으로 푼다. 3번은 실제 월 자료(panel_monthly.csv)와
FRED 환율(data8/latam/fred_DEXMXUS.csv, fred_DEXBZUS.csv)을 읽기만 한다.
환경 변수 DIGITAL_ROOT 가 없으면 3번은 건너뛴다.
"""
import csv
import math
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
with open(os.devnull, "w", encoding="utf-8") as _null:
    _old, sys.stdout = sys.stdout, _null
    import ch23_try as T  # noqa: E402  (모듈의 인쇄는 버린다)
    sys.stdout = _old

print("1) 마르타: 연금 90 + 연금 밖 10(비트코인 q=25%), 펀드만 A→E")
for f in ("A", "E"):
    e = sum(T.FUNDS[f]) / 2
    s, v = T.btc_share(e, 0.25)
    print(f"   펀드 {f}: 전체 중 비트코인 2.5%, 위험 몫 {s:.1%}, 전체 변동성 {v:.1%}")

print("2) 같은 2.5% 를 다르게 담기(펀드 C, 가상 가정)")
for pen, q in ((0.90, 0.25), (0.80, 0.125), (0.95, 0.50)):
    s, v = T.btc_share(sum(T.FUNDS["C"]) / 2, q, pension=pen)
    print(f"   연금 {pen:.0%} + 밖 {1 - pen:.0%}(q={q:.1%}): 몫 {s:.1%}, 변동성 {v:.2%}")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(os.path.join(ROOT_ENV, "data8")):
    print("3) 원본 자료가 없으면 out/ 의 출력을 읽으세요.")
    sys.exit(0)

D = Path(ROOT_ENV) / "data8"


def month_end_fx(name, col):
    last = {}
    with open(D / "latam" / name, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row[col] in ("", "."):
                continue
            last[row["observation_date"][:7]] = float(row[col])   # 달마다 마지막 값
    return last


btc = {}
with open(D / "panel_monthly.csv", encoding="utf-8") as fh:
    for row in csv.DictReader(fh):
        ym = row[next(iter(row))][:7]
        if "2014-09" <= ym <= "2026-06" and row["BTC"]:
            btc[ym] = float(row["BTC"])


def stats(xs):
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    return sd * math.sqrt(12), math.exp(sum(math.log1p(x) for x in xs) * 12 / len(xs)) - 1


print("3) 비트코인 월 수익을 현지 통화로(2014-09~2026-06, 실제 자료)")
months = sorted(btc)
print(f"   달러: {len(months)}개월, 연 변동성 {stats([btc[m] for m in months])[0]:.1%},"
      f" 연 기하 수익 {stats([btc[m] for m in months])[1]:.1%}")
for cur, name, col in (("페소(MXN)", "fred_DEXMXUS.csv", "DEXMXUS"),
                       ("헤알(BRL)", "fred_DEXBZUS.csv", "DEXBZUS")):
    fx = month_end_fx(name, col)
    loc, fxr = [], []
    for m in months:
        y, mo = int(m[:4]), int(m[5:])
        prev = f"{y - (mo == 1)}-{12 if mo == 1 else mo - 1:02d}"
        if m in fx and prev in fx:
            g = fx[m] / fx[prev]                       # 달러 1개의 현지 가격 변화
            loc.append((1 + btc[m]) * g - 1)
            fxr.append(g - 1)
    vol, geo = stats(loc)
    print(f"   {cur}: {len(loc)}개월, 연 변동성 {vol:.1%}, 연 기하 수익 {geo:.1%},"
          f" 환율 자체 연 변동성 {stats(fxr)[0]:.1%}")
