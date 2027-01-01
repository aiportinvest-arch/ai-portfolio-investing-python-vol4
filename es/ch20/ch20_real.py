"""Capítulo 20 con los datos reales: usar x8.build (rendimientos mensuales
de las monedas) y x8.summarize (estadísticos, remuestreo) para rehacer
cada cifra de X_coins.json y compararla.

run_coins() escribe un JSON al final, así que se reproduce su cuerpo
(x8.py:128-157). build() solo lee los archivos CSV originales.
  DIGITAL_ROOT = la carpeta book8_digital_asset
"""
import json
import os
import sys
import time
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT = os.environ.get("DIGITAL_ROOT", "")
ENGINE = os.path.join(ROOT, "engine8")
if not ROOT or not os.path.isdir(ENGINE):
    print("No se encontró DIGITAL_ROOT (carpeta book8_digital_asset).")
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
sys.path.insert(0, ENGINE)

import numpy as np  # noqa: E402
import x8  # noqa: E402

RESX = os.path.join(ROOT, "results8", "main_x")


def load(name):
    with open(os.path.join(RESX, name), encoding="utf-8") as f:
        return json.load(f)


def maxdiff(a, b):
    """Mayor diferencia absoluta y número de campos numéricos."""
    if isinstance(a, dict):
        m, k = 0.0, 0
        for key in a:
            if key in b:
                mm, kk = maxdiff(a[key], b[key])
                m, k = max(m, mm), k + kk
        return m, k
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)), 1
    return 0.0, 0


t0 = time.time()
P, incl, excl = x8.build()
syms = list(incl)
print("[1] incluidas / excluidas (MIN_MONTHS =", x8.MIN_MONTHS, ")")
print("    incluidas:", " ".join(f"{s}({len(incl[s])})" for s in syms))
print("    excluidas:", excl)

# dónde cortó la regla de meses delgados
print("[2] inicio tras meses delgados (<20 cierres o hueco >3 días)")
for sym, k in x8.COINS:
    M = x8.D.month_end(x8.D.kraken(k)).loc[:x8.END]
    bad = M[(M["n_days"] < 20) | (M["max_gap"] > 3)]
    last = str(bad.index[-1]) if len(bad) else "-"
    print(f"    {sym:4s} primero {M.index[0]}  delgados {len(bad):2d}, último {last}")

# cuerpo de run_coins (sin escribir)
rows = {}
for k, (nm, col) in enumerate((("BTC", "BTC"), ("ETH", "ETH"))):
    d = P.dropna(subset=["US_EQ", "US_BOND", col]).loc[x8.FROZEN_START[nm]:]
    d = d.dropna(subset=["BTC"])
    Z = np.column_stack([d["US_EQ"], d["US_BOND"], d[col], d["BTC"]]).astype(float)
    rows[nm] = {"own": x8.summarize(Z, k), "start": str(d.index[0])}
for k, sym in enumerate(syms):
    r = incl[sym]
    d = P.loc[r.index]
    Z = np.column_stack([d["US_EQ"], d["US_BOND"], r.to_numpy(), d["BTC"]]).astype(float)
    Zb = np.column_stack([d["US_EQ"], d["US_BOND"], d["BTC"], d["BTC"]]).astype(float)
    rows[sym] = {"own": x8.summarize(Z, 10 + k),
                 "btc_same_months": x8.summarize(Zb, 10 + k), "start": str(r.index[0])}
com = None
for sym in syms:
    com = incl[sym].index if com is None else com.intersection(incl[sym].index)
d = P.loc[com]
M = np.column_stack([incl[s].loc[com].to_numpy() for s in syms])
basket = M.mean(1)
Zk = np.column_stack([d["US_EQ"], d["US_BOND"], basket, d["BTC"]]).astype(float)
Zb = np.column_stack([d["US_EQ"], d["US_BOND"], d["BTC"], d["BTC"]]).astype(float)
bk = {"own": x8.summarize(Zk, 30), "btc_same_months": x8.summarize(Zb, 30)}

X = load("X_coins.json")
m1, k1 = maxdiff(rows, X["rows"])
m2, k2 = maxdiff(bk, X["basket"])
print("[3] vs X_coins.json: campos", k1 + k2, "dif. máx.", f"{max(m1, m2):.2e}")
print("    ventana común", str(com[0]), str(com[-1]), len(com),
      "guardado", X["common_window"])

print("[4] moneda (sus meses) | bitcoin en los mismos; vol., crec., parte %")
print("    mon. meses  vol.    crec.  cor60/40 p5%[rango 95%]    | BTCvol   BTCcr    BTCpt")
for s in ["BTC", "ETH"] + syms:
    o = rows[s]["own"]
    sh = o["share5"]
    line = (f"    {s:4s} {o['n']:4d} {o['vol']['est']*100:7.1f} {o['geo']['est']*100:6.1f}"
            f" {o['corr_6040']['est']:8.2f}   {sh['est']*100:4.1f} [{sh['lo']*100:4.1f},"
            f" {sh['hi']*100:4.1f}]")
    if "btc_same_months" in rows[s]:
        b = rows[s]["btc_same_months"]
        line += (f"  | {b['vol']['est']*100:6.1f} {b['geo']['est']*100:7.1f}"
                 f" {b['share5']['est']*100:6.1f}")
    print(line)
o, b = bk["own"], bk["btc_same_months"]
print(f"    canasta {o['n']} meses: parte {o['share5']['est']*100:.1f}%"
      f" [{o['share5']['lo']*100:.1f}, {o['share5']['hi']*100:.1f}],"
      f" BTC mismos meses {b['share5']['est']*100:.1f}%")
low = sum(rows[s]["own"]["geo"]["est"] < rows[s]["btc_same_months"]["geo"]["est"]
          for s in syms)
print("    monedas con menor crecimiento que BTC:", low, "/", len(syms))

print("[5] caída y corr. por mitades (%, corr. 1.ª -> 2.ª mitad)")
print("    mon. caída máx. peor12 mejor m. corr. 60/40  corr. BTC")
for s in syms:
    o = rows[s]["own"]
    print(f"    {s:4s} {o['max_drawdown']*100:7.1f} {o['worst12']*100:6.1f}"
          f" {o['max_month']*100:6.1f}   {o['half1_corr_6040']:.2f}"
          f"->{o['half2_corr_6040']:.2f}"
          f"   {o['half1_corr_btc']:.2f}->{o['half2_corr_btc']:.2f}")

# risk multiple of the site's extra box = share / 0.05 on 77 months?
tc = load("X_tc.json")["levels"]["rm"]
print("[6] múltiplo de riesgo en ventana común (parte/0.05) vs X_tc.json")
dcom = P.loc[com]
worst = 0.0
for s in ["ETH"] + syms:
    c = dcom["ETH"].to_numpy() if s == "ETH" else incl[s].loc[com].to_numpy()
    Z = np.column_stack([dcom["US_EQ"], dcom["US_BOND"], c, dcom["BTC"]]).astype(float)
    rm = x8.stat_vec(Z)[4] / x8.W5
    worst = max(worst, abs(rm - tc[s]))
    print(f"    {s:4s} calc. {rm:6.2f}  guardado {tc[s]:6.2f}")
print("    dif. máx.", f"{worst:.2e}")
print("[7] tiempo", f"{time.time() - t0:.1f} s")
