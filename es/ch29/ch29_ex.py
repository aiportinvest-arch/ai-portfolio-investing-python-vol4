"""Soluciones de ejercicios del capítulo 29: reutiliza las funciones de
ch29_try.py (datos sintéticos) para comprobarlas.
"""
import os
import random
import statistics
import sys
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch29_try as T  # noqa: E402


def main():
    print("Ej 1) Peso donde un -70% solo de bitcoin iguala la caída"
          " conjunta con\n      0% de bitcoin (-12%)")
    w = 0.6 * 0.20 / 0.70                       # w x 0.70 = 0.6 x 0.20
    print(f"  w x 0.70 = 0.6 x 0.20 = 0.12 -> w = {w * 100:.1f}%")
    a5, a15 = 0.6 * 0.95 * 0.2 * 100, 0.6 * 0.85 * 0.2 * 100
    print(f"  Extra de las acciones al mismo peso 0.6(1-w) x 0.20:\n"
          f"  5% {a5:.1f} puntos, 15% {a15:.1f} puntos")

    rng = random.Random(T.SEED)
    hist = T.synth(rng)
    lives = 400
    paths = [[hist[i] for i in T.sb_index(rng)] for _ in range(lives)]
    S = 0.04 * statistics.median(T.save(T.port(p, 0.0)) for p in paths)

    def share(w, shocks):
        c = 0
        for p in paths:
            q = list(p)
            for m, col, val in shocks:
                x = list(q[m]); x[col] = val; q[m] = tuple(x)
            r = T.port(q, w)
            c += T.short_any(T.save(r), r, S)
        return c / lives

    print("\nEj 2) Datos sintéticos (400 vidas), peso 5%: tamaño del"
          " choque del primer año")
    base = share(0.05, [])
    for size in (-0.5, -0.7, -0.9):
        v = share(0.05, [(366, 2, size)])
        print(f"  bitcoin {size * 100:.0f}%: {v * 100:.1f}%"
              f" (sin choque {base * 100:.1f}%)")
    v = share(0.05, [(366, 2, -0.7), (367, 2, -0.7), (368, 2, -0.7)])
    print(f"  -70% tres meses seguidos: {v * 100:.1f}%")

    print("\nEj 3) ¿'faltante en algún mes' = 'saldo final en"
          " 0' (peso 5%)?")
    same = 0
    for p in paths:
        r = T.port(p, 0.05)
        W = T.save(r)
        need, months = S / 12, 0
        for t in range(360, 720):
            pay = min(need, W)
            if need - pay > 1e-12:
                months += 1
            W = (W - pay) * (1 + r[t])
        same += (months > 0) == (W <= 1e-12)
    print(f"  Vidas en que los dos eventos coinciden: {same}/{lives}")
    print("  Por qué: con saldo 0, (0 - 0) x (1 + r) = 0; nunca"
          " vuelve a subir.")


if __name__ == "__main__":
    main()
