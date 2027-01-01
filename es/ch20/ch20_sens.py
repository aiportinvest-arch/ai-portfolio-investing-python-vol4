"""Sensibilidad del capítulo 20: solo funciones de x8, un cambio a la vez.

(a) Bajar el mínimo de 72 meses a 60: entra DOT
(b) Porción de 1%, 5%, 10%: parte de la varianza (junto a BTC)
(c) Regla de meses delgados más laxa: ¿se mueve el inicio?
(d) Rango: 2.5-97.5 (motor) contra 5-95, bloques 3, 6, 12
(e) Volatilidad del 60/40 en los meses de cada moneda (vs 9.34%)
  DIGITAL_ROOT = la carpeta book8_digital_asset
"""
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
import pandas as pd  # noqa: E402
import core8 as C  # noqa: E402
import x8  # noqa: E402

t0 = time.time()
P, incl, excl = x8.build()
syms = list(incl)


def zmat(r, btc=False):
    d = P.loc[r.index]
    c = d["BTC"].to_numpy() if btc else r.to_numpy()
    return np.column_stack([d["US_EQ"], d["US_BOND"], c, d["BTC"]]).astype(float)


def share_w(Z, w):
    """Parte con peso w (fórmula de x8.stat_vec con w por 0.05)."""
    Pm = 0.6 * Z[:, 0] + 0.4 * Z[:, 1]
    c = Z[:, 2]
    mix = (1 - w) * Pm + w * c
    cv = np.cov(Pm, c)[0, 1]
    return (w * w * c.var(ddof=1) + w * (1 - w) * cv) / mix.var(ddof=1)


print("[a] monedas que entran con MIN_MONTHS 60")
for sym, k in x8.COINS:
    if sym in excl:
        r = x8.coin_returns(k)
        r = r[r.index.isin(P.dropna(subset=["US_EQ", "US_BOND", "BTC"]).index)]
        if len(r) < 60:
            print(f"    {sym}: {len(r)} meses, no llega a 60")
            continue
        o = x8.summarize(zmat(r), 20)
        b = x8.summarize(zmat(r, True), 20)
        print(f"    {sym}: {len(r)} meses ({r.index[0]}~) vol. {o['vol']['est']*100:.1f}%"
              f" parte {o['share5']['est']*100:.1f}%"
              f" [{o['share5']['lo']*100:.1f}, {o['share5']['hi']*100:.1f}]"
              f" / BTC {b['share5']['est']*100:.1f}%")
        com = None
        for s in syms + [sym]:
            ix = r.index if s == sym else incl[s].index
            com = ix if com is None else com.intersection(ix)
        print(f"    con {sym}: ventana común {com[0]}~{com[-1]}, {len(com)} meses")

print("[b] parte de la varianza (%) por peso: moneda / BTC mismos meses")
print("    mon.     1%           5%           10%")
for s in syms:
    Z, Zb = zmat(incl[s]), zmat(incl[s], True)
    cells = "  ".join(f"{share_w(Z, w)*100:5.1f}/{share_w(Zb, w)*100:4.1f}"
                      for w in (0.01, 0.05, 0.10))
    print(f"    {s:5s} {cells}")

print("[c] meses que entran según la regla (<n cierres o hueco >g días)")
for nmin, gmax in ((20, 3), (15, 7), (25, 2)):
    row = []
    for sym, k in x8.COINS:
        M = x8.D.month_end(x8.D.kraken(k)).loc[:x8.END]
        bad = M[(M["n_days"] < nmin) | (M["max_gap"] > gmax)]
        st = M.index[0] if len(bad) == 0 else max(M.index[0], bad.index[-1] + 1)
        n = len(pd.period_range(st, x8.END, freq="M")) - 1
        row.append(f"{sym}{n}")
    print(f"    ({nmin:2d},{gmax}) " + " ".join(row))

print("[d] rango de la parte 5%: percentiles y longitud de bloque L")
print("    mon.  L   2.5-97.5     5-95")
for s in ["XRP", "LINK", "DOGE"]:
    Z = zmat(incl[s])
    for L in (3.0, 6.0, 12.0):
        IDX = C.sb_index(len(Z), x8.B_MAIN, L, C.rng_for(x8.QA, 10 + syms.index(s), 0, 0))
        bs = x8.stat_vec(Z[IDX])[:, 4] * 100
        q = np.quantile(bs, [0.025, 0.975, 0.05, 0.95])
        print(f"    {s:5s}{L:3.0f}  {q[0]:4.1f}~{q[1]:4.1f}  {q[2]:4.1f}~{q[3]:4.1f}")
print("[e] vol. 60/40 (%) en los meses de cada moneda; aprox. vs motor")
for s in syms:
    Z = zmat(incl[s])
    pm = 0.6 * Z[:, 0] + 0.4 * Z[:, 1]
    sp = pm.std(ddof=1) * np.sqrt(12)
    sc = Z[:, 2].std(ddof=1) * np.sqrt(12)
    rho = np.corrcoef(pm, Z[:, 2])[0, 1]
    w = x8.W5
    cov = rho * sc * sp
    vm = (1 - w) ** 2 * sp * sp + w * w * sc * sc + 2 * w * (1 - w) * cov
    ap = (w * w * sc * sc + w * (1 - w) * cov) / vm
    print(f"    {s:5s} 60/40 {sp*100:5.2f}  aprox. {ap*100:5.1f}  motor {share_w(Z, w)*100:5.1f}")
print("[f] tiempo", f"{time.time() - t0:.1f} s")
