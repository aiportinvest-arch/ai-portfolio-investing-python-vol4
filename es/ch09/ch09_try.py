"""Capítulo 9, pruébelo: ETF al contado frente a tenencia directa
(desc8._q9_path reescrito en Python puro).

Solo biblioteca estándar. Los rendimientos mensuales son datos
SINTÉTICOS (142 meses sacados de distribuciones normales), no datos de
mercado. De esos 142 meses un bootstrap estacionario por bloques
(bloque medio de 6 meses) saca trayectorias de 10 años (120 meses). Los
seis escenarios comparten las trayectorias y los sorteos de falla
(números aleatorios comunes).
"""

import random
import sys
import statistics

SEED = 20261008
N_MONTHS, T, NPATHS, L_BLOCK = 142, 120, 3000, 6.0

# (comisión anual, costo por lado en cripto, prob. anual de falla de
# custodia, pérdida en la falla): los valores de desc8.py:70-74
Q9_SCEN = {
    "E1": (0.0025, 0.0002, 0.0, 0.0),
    "E2": (0.0012, 0.0002, 0.0, 0.0),
    "D1": (0.0, 0.005, 0.0, 0.0),
    "D2": (0.0, 0.005, 0.005, 1.0),
    "D3": (0.0, 0.005, 0.02, 0.5),
    "D4": (0.0, 0.005, 0.02, 1.0),
}


def synth(rng):
    """Rendimientos mensuales sintéticos (acciones, bonos, bitcoin).
    Bitcoin se recorta para que nunca caiga más de -90%."""
    out = []
    for _ in range(N_MONTHS):
        eq = rng.gauss(0.008, 0.043)
        bd = rng.gauss(0.003, 0.020)
        bt = max(rng.gauss(0.040, 0.220), -0.9)
        out.append((eq, bd, bt))
    return out


def sb_index(n, total, rng):
    """Un índice de bootstrap estacionario por bloques: cada mes
    empieza un bloque nuevo con prob. 1/L (como core8.sb_index)."""
    idx = []
    pos = 0
    for t in range(n):
        if t == 0 or rng.random() < 1.0 / L_BLOCK:
            pos = rng.randrange(total)
        else:
            pos = (pos + 1) % total
        idx.append(pos)
    return idx


def q9_path(X, idx, fee, ccost, pf, lf, U):
    """desc8._q9_path línea por línea. El mes uno es enero
    (cal = t % 12); al final de cada trimestre (mar, jun, sep, dic)
    la mezcla vuelve a 57/38/5."""
    h0, h1, h2 = 0.57, 0.38, 0.05
    c0 = 0.95 * 0.0002 + 0.05 * ccost
    h0 *= 1 - c0
    h1 *= 1 - c0
    h2 *= 1 - c0
    nfail = 0
    for t in range(len(idx)):
        r = X[idx[t]]
        h0 *= 1 + r[0]
        h1 *= 1 + r[1]
        h2 *= 1 + r[2] - fee / 12
        if U[t] < pf / 12:
            h2 *= 1 - lf
            nfail += 1
        V = h0 + h1 + h2
        if (t % 12) % 3 == 2:
            n0, n1, n2 = 0.57 * V, 0.38 * V, 0.05 * V
            cost = (abs(n0 - h0) + abs(n1 - h1)) * 0.0002 + abs(
                n2 - h2
            ) * ccost
            sc = (V - cost) / V
            h0, h1, h2 = n0 * sc, n1 * sc, n2 * sc
    return h0 + h1 + h2, nfail


def q05(a):
    s = sorted(a)
    return s[int(0.05 * (len(s) - 1))]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rng = random.Random(SEED)
    X = synth(rng)
    IDX = [sb_index(T, N_MONTHS, rng) for _ in range(NPATHS)]
    U = [[rng.random() for _ in range(T)] for _ in range(NPATHS)]
    W, F = {}, {}
    for k, (fee, cc, pf, lf) in Q9_SCEN.items():
        res = [
            q9_path(X, IDX[b], fee, cc, pf, lf, U[b])
            for b in range(NPATHS)
        ]
        W[k] = [w for w, _ in res]
        F[k] = [n for _, n in res]
    print(
        f"Datos sintéticos, {N_MONTHS} meses; {NPATHS} trayectorias de"
        f" diez años, semilla {SEED}"
    )
    print(
        "Escenario mediana    pct. 5    trayectorias con alguna falla"
    )
    for k in Q9_SCEN:
        ratio = [a / b for a, b in zip(W[k], W["E1"])]
        share = sum(1 for n in F[k] if n > 0) / NPATHS
        print(
            f"{k:<8} {statistics.median(ratio):9.4f} {q05(ratio):9.4f}"
            f" {share * 100:8.1f}%"
        )
    # D4 según el número de fallas
    ratio4 = [a / b for a, b in zip(W["D4"], W["E1"])]
    print(
        "D4 según fallas: número, proporción, mediana de la razón"
    )
    for n in range(0, 4):
        grp = [r for r, f in zip(ratio4, F["D4"]) if f == n]
        if grp:
            print(
                f"  {n}x  {len(grp) / NPATHS * 100:5.1f}% "
                f" {statistics.median(grp):.4f}"
            )
    for p in (0.005, 0.02):
        th = 1 - (1 - p / 12) ** T
        print(
            f"{p * 100:g}% al año: prob. de al menos una falla en 10"
            f" años (teoría):"
            f" {th * 100:.1f}%"
        )


if __name__ == "__main__":
    main()
