"""Soluciones de los ejercicios del capítulo 31.

Se comprueban con las funciones de ch31_try.py y una función pequeña
que traslada tres líneas de vi8.withdraw.
"""
import os
import random
import sys
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch31_try as T  # noqa: E402


def withdraw(W, rs, need, tau):
    """vi8.py:73-75 para una vida. Devuelve los faltantes mensuales."""
    short = []
    for r in rs:
        pay = min(need / (1.0 - tau), W)
        short.append(max(need - pay * (1.0 - tau), 0.0))
        W = (W - pay) * (1 + r)
    return short


def main():
    print("Ej 1) Tasa de retiro con la que la tradicional iguala a la\n"
          "      sujeta a impuestos (144.3) al duplicarse")
    t = 1 - T.taxable(2) / 200
    print(f"  200 x (1 - t) = {T.taxable(2):.1f} -> t = {t * 100:.2f}%")

    print("\nEj 2) Múltiplos en los que la sujeta a impuestos con\n"
          "      deducción de pérdida deja más que la Roth")
    better = []
    for k in range(5, 400, 5):
        g = k / 100
        if T.taxable(g, loss_credit=True) > T.roth(g) + 1e-9:
            better.append(g)
    lo, hi = min(better), max(better)
    print(f"  {lo:.2f} a {hi:.2f} (es decir g < 1, solo cuando la"
          " porción pierde)")

    print("\nEj 3) Ejemplo coreano: crédito de 12%, impuesto de 4%")
    pay = 9_000_000
    net = pay - round(pay * 0.12)
    left = pay * 2 * (1 - 0.04)
    print(f"  costo neto {net:,}, queda {left:,.0f},"
          f" múltiplo {left / net:.3f}")

    print("\nEj 4) ¿Son iguales los faltantes de la tradicional al 22%"
          " y de la\n      Roth (saldo x0.78, tasa 0)? (5 trayectorias"
          " sintéticas)")
    rng = random.Random(31)
    for k in range(5):
        rs = [rng.gauss(0.003, 0.03) for _ in range(360)]
        W = rng.uniform(40, 120)
        a = withdraw(W, rs, 0.27, 0.22)
        b = withdraw(W * 0.78, rs, 0.27, 0.0)
        diff = max(abs(x - y) for x, y in zip(a, b))
        print(f"  tray. {k}: inicio {W:6.1f}, faltante {sum(a):7.3f}"
              f" / {sum(b):7.3f}, brecha {diff:.1e}")


if __name__ == "__main__":
    main()
