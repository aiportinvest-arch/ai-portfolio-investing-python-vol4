"""Capítulo 31, pruébelo usted mismo: ampliar la aritmética de los
impuestos y la ubicación entre cuentas (secciones 31.1-31.3 del libro
original).

Supuestos (sección 31.0 del libro original): impuesto de 22% sobre el
ingreso y los retiros, 15% sobre la ganancia de una cuenta sujeta a
impuestos, sin deducción de pérdidas, sin comisiones, la porción se
multiplica por g una sola vez. Aritmética con tasas supuestas, no las
reglas tributarias de ningún país.
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
T_IN, T_GAIN = 0.22, 0.15


def traditional(g, t_out=T_IN, pre=100.0):
    """Tradicional (diferido): se aportan los 100 antes de impuestos
    tal cual y se paga t_out sobre el total al retirar."""
    return pre * g * (1 - t_out)


def roth(g, t_in=T_IN, pre=100.0):
    """Tipo Roth: se paga t_in primero, se invierte el resto y no hay
    impuesto después."""
    return pre * (1 - t_in) * g


def taxable(g, t_in=T_IN, t_gain=T_GAIN, pre=100.0,
            loss_credit=False):
    """Sujeta a impuestos: se paga t_in primero y al final t_gain sobre
    la ganancia. Con loss_credit se devuelve t_gain de una pérdida."""
    base = pre * (1 - t_in)
    end = base * g
    gain = end - base
    if gain > 0:
        return end - t_gain * gain
    return end + (t_gain * (-gain) if loss_credit else 0.0)


def main():
    print("31.1 Los mismos 100 antes de impuestos, duplicados")
    for t in (0.12, 0.22, 0.32):
        print(f"  {t * 100:.0f}% al retirar: tradicional"
              f" {traditional(2, t):.1f}, Roth {roth(2):.1f},"
              f" sujeta {taxable(2):.2f}")
    cut, tx = 0.15 * 78, taxable(2)
    print(f"  sujeta = 156 - ganancia 78 x 15% = 156 - {cut:.2f}"
          f" = {tx:.2f}")
    tx21 = taxable(2, t_gain=0.22)
    print(f"  sujeta del capítulo 21 (22% de la ganancia):"
          f" 156 - 78 x 22%\n  = {tx21:.2f}")
    print()
    print("31.2 Duplicada / a la mitad (la tradicional paga 22% al"
          " retirar)")
    for g in (2.0, 0.5):
        lc = taxable(g, loss_credit=True)
        print(f"  x{g}: tradicional {traditional(g):.2f},"
              f" Roth {roth(g):.2f}, sujeta {taxable(g):.2f},\n"
              f"        sujeta + deducción de pérdida {lc:.2f}")
    print()
    print("Más múltiplos (tradicional 22% al salir, sujeta 15% de la"
          " ganancia):")
    print("  múltiplo  trad.    Roth   sujeta  suj+ded  sujeta-Roth")
    for g in (0.25, 0.5, 0.8, 1.0, 1.25, 2.0, 4.0, 10.0):
        a, b = traditional(g), roth(g)
        c, d = taxable(g), taxable(g, loss_credit=True)
        print(f"  {g:>6}{a:>9.2f}{b:>8.2f}{c:>9.2f}{d:>9.2f}"
              f"{c - b:>10.2f}")
    print("  La sujeta deja 0.15 x 78 x (g-1) menos que la Roth"
          " cuando g>1")
    print()
    print("Más tasas de retiro (duplicada): tradicional - Roth")
    for t in (0.0, 0.10, 0.15, 0.22, 0.30, 0.40):
        gap = traditional(2, t) - roth(2)
        print(f"  {t * 100:>4.0f}%: {gap:+7.1f}")
    print("  Las dos son iguales con una tasa de retiro de 22%, la"
          " pagada al\n  aportar (con cualquier múltiplo)")
    print()
    print("31.3 Ejemplo coreano (solo impuesto nacional: crédito de 15%"
          " e impuesto\n     de 5% sobre la pensión, capítulo 34)")
    pay = 9_000_000
    credit = round(pay * 0.15)
    net = pay - credit
    end = pay * 2
    tax = round(end * 0.05)
    left = end - tax
    print(f"  aporte {pay:,}, crédito tributario {credit:,},"
          f" costo neto {net:,}")
    print(f"  duplicado {end:,}, impuesto nacional 5% {tax:,},"
          f" queda {left:,}")
    print(f"  {left / net:.2f} veces el costo neto")
    print("  (duplicado fuera de la cuenta: 2.00 veces, antes de ese"
          " impuesto)")
    ages = ((0.05, "menos de 70"), (0.04, "70 a menos de 80"),
            (0.03, "80 o más"))
    for rate, age in ages:
        v = end * (1 - rate)
        print(f"  impuesto {rate * 100:.0f}% ({age}): queda"
              f" {v:,.0f}, {v / net:.3f} veces")
    net12 = pay - round(pay * 0.12)
    print(f"  crédito de 12% (otro tramo de ingreso): costo neto"
          f" {net12:,},\n  {left / net12:.3f} veces")


if __name__ == "__main__":
    main()
