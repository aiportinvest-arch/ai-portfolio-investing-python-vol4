"""Capítulo 23, respuestas.

1 y 2 usan los supuestos ilustrativos de ch23_try.py. 3 lee los datos
mensuales reales (panel_monthly.csv) y los tipos de cambio de FRED
(data8/latam/fred_DEXMXUS.csv, fred_DEXBZUS.csv), solo lectura.
Sin DIGITAL_ROOT se omite la 3.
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
    import ch23_try as T  # noqa: E402  (se descarta su salida)
    sys.stdout = _old

print("1) Marta: pensión 90 + fuera 10 (bitcoin q=25%),"
      " fondo A→E")
for f in ("A", "E"):
    e = sum(T.FUNDS[f]) / 2
    s, v = T.btc_share(e, 0.25)
    print(f"   fondo {f}: bitcoin 2.5% del total, parte del riesgo"
          f" {s:.1%}, volatilidad {v:.1%}")

print("2) el mismo 2.5% de tres formas (fondo C, supuesto)")
for pen, q in ((0.90, 0.25), (0.80, 0.125), (0.95, 0.50)):
    s, v = T.btc_share(sum(T.FUNDS["C"]) / 2, q, pension=pen)
    print(f"   pensión {pen:.0%} + fuera {1 - pen:.0%}"
          f" (q={q:.1%}): parte {s:.1%}, volatilidad {v:.2%}")

ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
        os.path.join(ROOT_ENV, "data8")):
    print("3) Sin los datos originales, lea la salida guardada.")
    sys.exit(0)

D = Path(ROOT_ENV) / "data8"


def month_end_fx(name, col):
    last = {}
    with open(D / "latam" / name, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row[col] in ("", "."):
                continue
            # último valor de cada mes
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


print("3) bitcoin en moneda local, rendimientos mensuales"
      " (2014-09 a 2026-06, datos reales)")
months = sorted(btc)
usd = stats([btc[m] for m in months])
print(f"   dólar: {len(months)} meses, volatilidad anual"
      f" {usd[0]:.1%}, rend. geométrico anual {usd[1]:.1%}")
for cur, name, col in (
        ("peso (MXN)", "fred_DEXMXUS.csv", "DEXMXUS"),
        ("real (BRL)", "fred_DEXBZUS.csv", "DEXBZUS")):
    fx = month_end_fx(name, col)
    loc, fxr = [], []
    for m in months:
        y, mo = int(m[:4]), int(m[5:])
        prev = f"{y - (mo == 1)}-{12 if mo == 1 else mo - 1:02d}"
        if m in fx and prev in fx:
            g = fx[m] / fx[prev]  # precio local de un dólar
            loc.append((1 + btc[m]) * g - 1)
            fxr.append(g - 1)
    vol, geo = stats(loc)
    print(f"   {cur}: {len(loc)} meses, volatilidad anual"
          f" {vol:.1%}, rend. geométrico anual {geo:.1%},"
          f" volatilidad cambiaria {stats(fxr)[0]:.1%}")
