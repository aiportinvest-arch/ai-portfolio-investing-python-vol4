"""Capítulo 34, pruébelo usted mismo: las cuentas de las secciones
34.1-34.3 y dónde entra un ingreso estable en los retiros.

Solo biblioteca estándar. No lee ningún archivo.
(1) Crédito tributario, límite de activos de riesgo, retención de la
    pensión e impuesto de los activos virtuales fuera de las cuentas.
    Tasas y límites de la tabla de la sección 34.2 del libro original
    (Corea, en KRW).
(2) La regla 'fixed' de vi8.withdraw, trasladada y comprobada en
    ejemplos a mano (los mismos valores de vi8.tests).
(3) Datos sintéticos (142 meses de números normales, no datos reales):
    1,000 vidas de 60 años (720 meses) con bootstrap estacionario de
    bloques, mismo ahorro y costo de vida, ingreso estable de 0%, 50% u
    80%; se cuentan las vidas con un faltante. Sin costos ni inflación.
"""
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")


def won(x):
    return f"KRW {x:,.0f}"


# ---------------------------------------------------------------- (1) cuentas
print("(1) Cuentas de las secciones 34.1-34.3")
for saving, irp in ((9_000_000, 0), (7_000_000, 3_000_000), (4_000_000, 6_000_000)):
    rec = min(min(saving, 6_000_000) + irp, 9_000_000)
    print(f"    ahorro de pensión {saving // 1000:,}k + IRP {irp // 1000:,}k"
          f" -> computa {rec // 1000:,}k,")
    print(f"        crédito al 15% {won(rec * 0.15)}, al 12% {won(rec * 0.12)}")
print(f"    límite de 70% en riesgo sobre KRW 100 millones: {won(1e8 * 0.70)}"
      "\n        (activos virtuales fuera de la lista: KRW 0 en la cuenta)")
for age, rate in (("menos de 70", 0.05), ("70-79", 0.04), ("80 o más", 0.03)):
    print(f"    pensión de KRW 12 millones al año, {age}:"
          f"\n        impuesto nacional retenido {won(12_000_000 * rate)}")


def crypto_tax(gain, deduction=2_500_000, rate=0.22):
    """Regla prevista desde 2027-01-01: 22% de la ganancia neta anual
    sobre KRW 2.5 millones."""
    return max(gain - deduction, 0) * rate


for g in (2_000_000, 10_000_000, 30_000_000):
    t = crypto_tax(g)
    print(f"    ganancia fuera de las cuentas {won(g)}:\n"
          f"        impuesto {won(t)}, después {won(g - t)}")
print(f"    mismo año moneda A +15 millones, B -7 millones (neto):\n"
      f"        impuesto {won(crypto_tax(15_000_000 - 7_000_000))}")


# ---------------------------------------------------------------- (2) vi8.withdraw
def withdraw_fixed(W, r, S, I, tau):
    """W patrimonio inicial, r rendimientos mensuales, S costo de vida
    anual, I ingreso estable anual, tau tasa de impuesto al retirar.
    Devuelve los faltantes mensuales y el saldo final."""
    need = (S - I) / 12.0
    short = []
    for rt in r:
        pay = min(need / (1.0 - tau), W)          # retiro bruto, tope el saldo
        short.append(max(need - pay * (1.0 - tau), 0.0))
        W = (W - pay) * (1 + rt)
    return short, W


def n_short(sh):
    return sum(1 for x in sh if x > 0)


print("\n(2) Ejemplos a mano (valores de las pruebas, vi8.py:143-153)")
sh, Wf = withdraw_fixed(10.0, [0.0] * 24, 1.2, 0.0, 0.0)
print(f"    patrimonio 10, costo 1.2, rendimiento cero, 24 meses:"
      f"\n        saldo {Wf:.2f}, meses con faltante {n_short(sh)}")
sh, Wf = withdraw_fixed(1.0, [0.0] * 24, 1.2, 0.0, 0.0)
print(f"    con patrimonio 1.0: saldo {Wf:.2f}, meses con faltante"
      f" {n_short(sh)}\n        (vacío a los 10 meses)")
sh, Wf = withdraw_fixed(10.0, [0.0] * 24, 1.2, 0.6, 0.0)
print(f"    ingreso estable de la mitad del costo (0.6): saldo {Wf:.2f}"
      "\n        (0.05 al mes)")
sh, Wf = withdraw_fixed(10.0, [0.0] * 12, 1.0, 0.0, 0.5)
print(f"    impuesto 50%, costo 1.0, 12 meses: saldo {Wf:.2f}"
      " (retiro bruto 2.0)")

# -------------------------------------------------------------- (3) vidas
rng = random.Random(20261008)
N_MONTHS, LIVES, L = 142, 1000, 6.0
panel = [(rng.gauss(0.0075, 0.043), rng.gauss(0.0025, 0.020),
          max(rng.gauss(0.030, 0.200), -0.85)) for _ in range(N_MONTHS)]
eq_mean = statistics.fmean(p[0] for p in panel)
btc_mean = statistics.fmean(p[2] for p in panel)
# desplazamiento de la media de bitcoin (como vi8.level_returns)
LEVEL = {"como acc.": eq_mean - btc_mean, "hist. sint.": 0.0}


def life_index(rng):
    out, pos = [], rng.randrange(N_MONTHS)
    for t in range(720):
        if t > 0 and rng.random() < 1.0 / L:
            pos = rng.randrange(N_MONTHS)
        out.append(pos % N_MONTHS)
        pos += 1
    return out


LIVES_IDX = [life_index(rng) for _ in range(LIVES)]


def port_returns(idx, w, shift):
    return [(1 - w) * (0.6 * panel[i][0] + 0.4 * panel[i][1]) + w * (panel[i][2] + shift)
            for i in idx]


def save(r):
    W = 0.0
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    return W


R0 = [port_returns(ix, 0.0, 0.0) for ix in LIVES_IDX]
W0s = [save(r) for r in R0]
med = statistics.median(W0s)
S = 0.04 * med
print(f"\n(3) {LIVES} vidas sintéticas: ahorrar 1 al año 30 años y luego"
      " retirar\n    una suma fija.")
print(f"    costo de vida S = 4% de la mediana sin bitcoin al jubilarse"
      f"\n    {med:.1f} = {S:.3f}")
print("    vidas con faltante (impuesto 22%, datos sintéticos)")
for lv, shift in LEVEL.items():
    for w in (0.0, 0.05):
        if w == 0.0 and lv != "como acc.":
            continue
        Rs = R0 if w == 0.0 else [port_returns(ix, w, shift) for ix in LIVES_IDX]
        Ws = W0s if w == 0.0 else [save(r) for r in Rs]
        cells = []
        for I in (0.0, 0.5, 0.8):
            k = sum(1 for W, r in zip(Ws, Rs)
                    if n_short(withdraw_fixed(W, r[360:], S, I * S, 0.22)[0]))
            cells.append(f"ing {int(I * 100):2d}% {k / LIVES * 100:5.1f}%")
        name = "sin bitcoin" if w == 0 else "5%, " + lv
        print(f"    {name:18s} " + "  ".join(cells))
