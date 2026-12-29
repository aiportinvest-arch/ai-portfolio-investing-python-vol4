"""Chapter 23, exercise answers.

1 and 2 use the illustrative assumptions of ch23_try.py. 3 reads the
real monthly data (panel_monthly.csv) and FRED exchange rates
(data8/latam/fred_DEXMXUS.csv, fred_DEXBZUS.csv), read only.
Without DIGITAL_ROOT, 3 is skipped.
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
    import ch23_try as T  # noqa: E402  (its printing is dropped)
    sys.stdout = _old

print("1) Marta: pension 90 + outside 10 (bitcoin q=25%),"
      " fund A→E")
for f in ("A", "E"):
    e = sum(T.FUNDS[f]) / 2
    s, v = T.btc_share(e, 0.25)
    print(f"   fund {f}: bitcoin 2.5% of total, risk share"
          f" {s:.1%}, total volatility {v:.1%}")

print("2) the same 2.5% held three ways (fund C, assumed)")
for pen, q in ((0.90, 0.25), (0.80, 0.125), (0.95, 0.50)):
    s, v = T.btc_share(sum(T.FUNDS["C"]) / 2, q, pension=pen)
    print(f"   pension {pen:.0%} + outside {1 - pen:.0%}"
          f" (q={q:.1%}): share {s:.1%}, volatility {v:.2%}")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
        os.path.join(ROOT_ENV, "data8")):
    print("3) Without the original data, read the saved output.")
    sys.exit(0)

D = Path(ROOT_ENV) / "data8"


def month_end_fx(name, col):
    last = {}
    with open(D / "latam" / name, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row[col] in ("", "."):
                continue
            # last value of each month
            last[row["observation_date"][:7]] = float(row[col])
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
    geo = math.exp(sum(math.log1p(x) for x in xs) * 12 / len(xs))
    return sd * math.sqrt(12), geo - 1


print("3) bitcoin monthly returns in local currency"
      " (2014-09 to 2026-06, real data)")
months = sorted(btc)
usd = stats([btc[m] for m in months])
print(f"   dollar: {len(months)} months, annual volatility"
      f" {usd[0]:.1%}, annual geometric return {usd[1]:.1%}")
for cur, name, col in (
        ("peso (MXN)", "fred_DEXMXUS.csv", "DEXMXUS"),
        ("real (BRL)", "fred_DEXBZUS.csv", "DEXBZUS")):
    fx = month_end_fx(name, col)
    loc, fxr = [], []
    for m in months:
        y, mo = int(m[:4]), int(m[5:])
        prev = f"{y - (mo == 1)}-{12 if mo == 1 else mo - 1:02d}"
        if m in fx and prev in fx:
            g = fx[m] / fx[prev]  # local price of one dollar
            loc.append((1 + btc[m]) * g - 1)
            fxr.append(g - 1)
    vol, geo = stats(loc)
    print(f"   {cur}: {len(loc)} months, annual volatility"
          f" {vol:.1%}, annual geometric return {geo:.1%},"
          f" exchange-rate volatility {stats(fxr)[0]:.1%}")
