"""Capítulo 28, pruébelo usted mismo: en una historia sintética, cambie
solo el generador y repita el experimento A (30 años de ahorro y 30 de
retiro de un costo de vida fijo): bloque medio de 1, 3, 6 y 12 meses, y
la primera y la segunda mitad de la muestra (los seis de vj8.py:66).
Biblioteca estándar, datos sintéticos (142 meses inventados, acciones
algo mejores en la primera mitad), 400 vidas. No son datos ni
desempeño reales. Bitcoin gana como las acciones (nivel equal).
"""

import random
import statistics as st

SEED = 2041
N_LIFE = 400
CO, CC = 0.0002, 0.002


def fake_history(n=142, seed=SEED):
    rnd = random.Random(seed)
    out = []
    for t in range(n):
        z1, z2, z3 = (
            rnd.gauss(0, 1),
            rnd.gauss(0, 1),
            rnd.gauss(0, 1),
        )
        e = (
            0.0110 if t < n // 2 else 0.0050
        ) + 0.040 * z1  # primera mitad mejor
        b = 0.0010 + 0.015 * (0.2 * z1 + 0.98 * z2)
        c = max(0.040 + 0.200 * (0.35 * z1 + 0.94 * z3), -0.70)
        out.append([e, b, c])
    me = st.mean(h[0] for h in out)
    mc = st.mean(h[2] for h in out)
    return [
        [e, b, c - mc + me] for e, b, c in out
    ]  # nivel equal, muestra completa


def sb_index(n, L, a, b, rnd):
    """Bootstrap estacionario dentro de [a, b) (vj8.py:69)."""
    total, idx, cur = b - a, [], 0
    for t in range(n):
        if t == 0 or rnd.random() < 1.0 / L:
            cur = rnd.randrange(total)
        else:
            cur = (cur + 1) % total
        idx.append(cur + a)
    return idx


def port(life, w):
    r, pe, pb, pc = [], 0.0, 0.0, 0.0
    te, tb, tc = 0.6 * (1 - w), 0.4 * (1 - w), w
    for e, b, c in life:
        gross = te * e + tb * b + tc * c
        r.append(
            gross
            - (
                CO * (abs(te - pe) + abs(tb - pb))
                + CC * abs(tc - pc)
            )
        )
        g1 = 1 + gross
        pe, pb, pc = (
            te * (1 + e) / g1,
            tb * (1 + b) / g1,
            tc * (1 + c) / g1,
        )
    return r


def one_life(r, S):
    """Una vida de vj8.cell_A: riqueza y faltante (sin impuesto)."""
    W = 0.0
    for k in range(360):
        W = (W + 1.0 / 12.0) * (1 + r[k])
    W360, need, short = W, S / 12.0, False
    for t in range(360):
        pay = min(need, W)
        short = short or need - pay > 1e-12
        W = (W - pay) * (1 + r[360 + t])
    return W360, short


def main():
    hist = fake_history()
    n = len(hist)
    h = n // 2
    for nm, sl in (
        ("completa", hist),
        ("1a mitad", hist[:h]),
        ("2a mitad", hist[h:]),
    ):
        print(
            f"{nm:<12} acciones {st.mean(x[0] for x in sl):+.2%}/mes,"
            f" bitcoin {st.mean(x[2] for x in sl):+.2%}/mes"
        )
    specs = [
        ("block1", 1.0, 0, n),
        ("block3", 3.0, 0, n),
        ("block6", 6.0, 0, n),
        ("block12", 12.0, 0, n),
        ("first_half", 6.0, 0, h),
        ("second_half", 6.0, h, n),
    ]
    rnd = random.Random(SEED + 1)
    lives6 = [sb_index(720, 6.0, 0, n, rnd) for _ in range(N_LIFE)]
    W0 = [
        one_life(port([hist[i] for i in li], 0.0), 1.0)[0]
        for li in lives6
    ]
    S = 0.04 * st.median(W0)
    print(
        f"S = mediana sin bitcoin (bloque 6, muestra completa)"
        f"\n    {st.median(W0):.2f} × 4% = {S:.2f}"
    )
    print(
        "generador     falt. w0     falt. w5   riqueza sin bitcoin"
    )
    for j, (nm, L, a, b) in enumerate(specs):
        rnd = random.Random(SEED + 10 + j)  # semilla propia
        lives = [sb_index(720, L, a, b, rnd) for _ in range(N_LIFE)]
        res = {}
        for w in (0.0, 0.05):
            out = [
                one_life(port([hist[i] for i in li], w), S)
                for li in lives
            ]
            res[w] = (
                sum(s for _, s in out) / N_LIFE,
                st.median(x for x, _ in out),
            )
        print(
            f"{nm:<12} {res[0.0][0]:>10.1%} {res[0.05][0]:>12.1%} {res[0.0][1]:>14.1f}"
        )
    print("libro (20,000 vidas, bitcoin como acciones):")
    for line in (
        "block1        11.35%  12.80%  riqueza  79.8",
        "block3         9.03%  12.36%  riqueza  79.8",
        "block6         9.07%  12.76%  riqueza  80.7",
        "block12        7.96%  11.51%  riqueza  80.6",
        "first_half     0.005%  0.00%  riqueza 103.1",
        "second_half   40.41%  58.37%  riqueza  62.4",
    ):
        print("  " + line)


if __name__ == "__main__":
    main()
