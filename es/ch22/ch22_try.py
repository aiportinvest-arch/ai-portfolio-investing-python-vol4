"""Capítulo 22, pruébelo: edad de inicio de la distribución mínima, la
porción de 5% de dos ahorradores, la parte del saldo y un
withdraw_rmd para una sola vida.

Solo biblioteca estándar. Las cifras de las reglas salen de la tabla de
la sección 22.3 del libro original (leída el 2026-10-10) y de
vk8.py:23-25.
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")

# vk8.py:23-24 (IRS Publication 590-B, Tabla III, edades 72-100)
ULT = {72: 27.4, 73: 26.5, 74: 25.5, 75: 24.6, 76: 23.7, 77: 22.9,
       78: 22.0, 79: 21.1, 80: 20.2, 81: 19.4, 82: 18.5, 83: 17.7,
       84: 16.8, 85: 16.0, 86: 15.2, 87: 14.4, 88: 13.7, 89: 12.9,
       90: 12.2, 91: 11.5, 92: 10.8, 93: 10.1, 94: 9.5, 95: 8.9,
       96: 8.4, 97: 7.8, 98: 7.3, 99: 6.8, 100: 6.4}


# ---- 1. edad de inicio: las dos condiciones, palabra por palabra
def rmd_start(birth):
    # cumplir 72 después de 2022 y 73 antes de 2033
    c73 = birth + 72 > 2022 and birth + 73 < 2033
    c75 = birth + 74 > 2032       # cumplir 74 después de 2032
    if c73 and c75:
        return "73 o 75 (se cumplen las dos condiciones)"
    if c75:
        return "75"
    if c73:
        return "73"
    return "72 (o una regla anterior)"


print("1) edad del primer retiro obligatorio por año de nacimiento"
      " (tal como está escrito)")
for b in (1950, 1951, 1955, 1958, 1959, 1960, 1961, 1964):
    print(f"   nacido en {b}: {rmd_start(b)}")

# ---- 2. dos ahorradores
print("2) límites de 2026 y una porción de 5%")
cases = [("Ana, 45, 401(k)", 24500),
         ("si Ana tuviera 61", 24500 + 11250),
         ("si Ana tuviera 52", 24500 + 8000),
         ("Ben, 62, IRA", 7500 + 1100)]
for who, c in cases:
    print(f"   {who}: aporte ${c:,}, 5% = ${0.05 * c:,.1f}")

# ---- 3. distribución mínima contra el saldo, 0% y 4% real
print("3) saldo 100 a los 73, cada año solo sale la distribución"
      " mínima")
print("   edad  div.  RMD/saldo | 0%:   RMD  saldo |"
      " 4% real: RMD saldo")
b0 = b4 = 100.0
for age in range(73, 96):
    d = ULT[age]
    m0, m4 = b0 / d, b4 / d
    if age in (73, 75, 80, 85, 90, 95):
        print(f"   {age:>3}  {d:>4.1f}  {1 / d:>6.2%}    |"
              f"  {m0:>6.2f} {b0:>6.1f} |  {m4:>6.2f} {b4:>6.1f}")
    b0 = b0 - m0
    b4 = (b4 - m4) * 1.04

# ---- 4. impuesto especial por una distribución omitida
print("4) omitidos $1,000: impuesto 25% = $", 0.25 * 1000,
      ", corregido en dos años 10% = $", 0.10 * 1000)


# ---- 5. vk8.withdraw_rmd para una vida (mismo orden de pasos)
def withdraw_rmd_one(W0, r_month, S, tau, start_age=65,
                     rmd_age=73, T=360):
    acct, side, need = W0, 0.0, S / 12.0
    forced, moved, short = False, 0.0, 0.0
    for t in range(T):
        k = t // 12
        if t % 12 == 0 and start_age + k >= rmd_age:
            rmd = acct / ULT[min(start_age + k, 100)]
            gross_year = need * 12.0 / (1.0 - tau)
            extra = min(max(rmd - gross_year, 0.0), acct)
            acct -= extra
            side += extra * (1.0 - tau)
            forced = forced or extra > 1e-12
            moved += extra * (1.0 - tau)
        pay = min(need / (1.0 - tau), acct)
        rest = need - pay * (1.0 - tau)
        from_side = min(rest, side)
        short += max(rest - from_side, 0.0)
        acct = (acct - pay) * (1 + r_month)
        side = (side - from_side) * (1 + r_month)
    return acct, side, forced, moved, short


print("5) inicio 80, gasto neto 3.2 (4%), 30 años,"
      " varios rendimientos al mes")
print("   rend.  imp.  edad RMD forzado movido neto  faltante"
      "  cta+fondo a 94")
for rm in (0.0, 0.003, 0.005):
    for tau in (0.0, 0.22):
        for ra in (73, 75):
            a, s, f, m, sh = withdraw_rmd_one(
                80.0, rm, 3.2, tau, rmd_age=ra)
            yn = "sí" if f else "no"
            print(f"   {rm:>5.1%}  {tau:>4.0%}  {ra:>5}    {yn:<6}"
                  f" {m:>8.2f}  {sh:>9.2f}  {a + s:>12.2f}")
