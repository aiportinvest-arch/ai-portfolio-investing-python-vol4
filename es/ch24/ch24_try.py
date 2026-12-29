"""Capítulo 24, pruébelo: poner impuesto a un retiro fijo y comparar
con el retiro por años restantes.

Solo biblioteca estándar. La 'historia' de 142 meses son datos
sintéticos de distribuciones normales, no es desempeño real. La
estructura sigue a x8.retire_accounts: 30 años de ahorro (1/12 al
mes) y luego 30 años de retiros.
"""
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
rng = random.Random(43)
M, LIVES, L = 142, 1000, 6.0
# rendimientos reales mensuales sintéticos (acciones, bonos, bitcoin)
HIST = [(rng.gauss(0.006, 0.043), rng.gauss(0.001, 0.015),
         rng.gauss(0.035, 0.20)) for _ in range(M)]
mean_eq = sum(h[0] for h in HIST) / M
mean_bt = sum(h[2] for h in HIST) / M
# media del bitcoin = media de las acciones
EQUAL = [(e, b, c - mean_bt + mean_eq) for e, b, c in HIST]


def sb_path(n=720):
    """Bootstrap estacionario: bloques de longitud media L."""
    out, pos = [], rng.randrange(M)
    for t in range(n):
        if t > 0 and rng.random() < 1.0 / L:
            pos = rng.randrange(M)
        out.append(pos)
        pos = (pos + 1) % M
    return out


PATHS = [sb_path() for _ in range(LIVES)]


def life(hist, path, w, taus):
    r = [0.6 * (1 - w) * hist[i][0] + 0.4 * (1 - w) * hist[i][1]
         + w * hist[i][2] for i in path]
    W = 0.0
    for t in range(360):
        W = (W + 1 / 12) * (1 + r[t])
    w360, ruined = W, []
    for tau in taus:          # fijo: 4% neto = 4%/(1-imp.) bruto
        Wf, wd = w360, 0.04 / 12 * w360 / (1 - tau)
        for t in range(360, 720):
            Wf = (Wf - wd) * (1 + r[t])
            if Wf <= 0:
                break
        ruined.append(Wf <= 0)
    Wp, spend = w360, []      # regla de años restantes
    for k in range(30):
        a = Wp / (30 - k)
        spend.append(a)
        for m in range(12):
            Wp = max((Wp - a / 12) * (1 + r[360 + 12 * k + m]),
                     0.0)
    return w360, ruined, min(s / spend[0] for s in spend)


def p10(xs):
    return sorted(xs)[len(xs) // 10]


print("1) bruto necesario para 4% neto"
      " (parte de la riqueza al jubilarse)")
for tau in (0.0, 0.10, 0.22, 0.32):
    print(f"   imp. {tau:>4.0%}: {0.04 / (1 - tau):.2%}")

print("2) sintéticos, 1,000 personas: vidas sin dinero (%) y gasto"
      " más bajo / primer año")
print("   escenario  peso    imp0 imp22 imp32 |"
      " regla, peor 10%  mediana al jubilarse")
for name, hist in (("history", HIST), ("equal_mean", EQUAL)):
    for w in (0.0, 0.10):
        res = [life(hist, p, w, (0.0, 0.22, 0.32))
               for p in PATHS]
        rr = [100 * sum(x[1][j] for x in res) / LIVES
              for j in range(3)]
        med = sorted(x[0] for x in res)[LIVES // 2]
        print(f"   {name:<10} {w:>4.0%}  {rr[0]:>5.1f}"
              f" {rr[1]:>5.1f} {rr[2]:>5.1f} |"
              f"       {p10([x[2] for x in res]):>6.1%}"
              f"       {med:>7.1f}")

print("3) resultados del libro original (datos reales, 20,000"
      " personas; rehechos en 24.5)")
BOOK = {("history", 0): (1.7, 11.0, 86.4),
        ("history", 10): (0.2, 1.3, 85.7),
        ("equal_mean", 0): (1.7, 11.0, 86.4),
        ("equal_mean", 10): (8.8, 22.3, 70.0)}
for (name, w), (a, b, c) in BOOK.items():
    print(f"   {name:<10} w{w:<3} imp0 {a:>4.1f}%"
          f"  imp22 {b:>4.1f}%  regla, peor 10% {c}%")
