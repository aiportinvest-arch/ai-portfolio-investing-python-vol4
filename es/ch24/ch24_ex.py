"""Capítulo 24, respuestas.

1, 2 y 4 solo leen ch24_real_out.txt y ch24_sens_out.txt (datos
reales, 20,000 personas). 3 usa los datos sintéticos de ch24_try.py
(historia inventada con distribuciones normales), no es desempeño
real.
"""
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TAX = [0.0, 0.05, 0.10, 0.15, 0.22, 0.25, 0.30, 0.32, 0.35, 0.40]


def read(name):
    return (HERE / name).read_text(encoding="utf-8").splitlines()


ruin = {}
for line in read("ch24_real_out.txt"):
    m = re.match(r"\s+(history|equal_mean)\s+([\d.]+)%\s+"
                 r"([\d. ]+?)\s+mediana al", line)
    if m:
        v = [float(x) for x in m.group(3).split()]
        ruin[(m.group(1), float(m.group(2)))] = dict(
            zip((0.0, 0.10, 0.22, 0.32), v))
for line in read("ch24_sens_out.txt"):
    m = re.match(r"\s+([\d. ]+?)\s+(history|equal_mean) (\d+)%$",
                 line)
    if m:
        v = [float(x) for x in m.group(1).split()]
        ruin[(m.group(2), float(m.group(3)))].update(
            zip((0.05, 0.15, 0.25, 0.30, 0.35, 0.40), v))

# las razones usan los valores sin redondear (salida guardada del capítulo 18, dos decimales)
P18 = next(p for p in (HERE / "ch18_real_out.txt", HERE.parent / "ch18" / "out" / "ch18_real_out.txt",
                       HERE.parent / "ch18" / "ch18_real_out.txt") if p.exists())
m = re.search(r"history\s+0\.0%\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)",
              P18.read_text(encoding="utf-8"))
raw = dict(zip((0.0, 0.10, 0.22, 0.32), map(float, m.groups())))

print("1) el bruto es 1/(1-imp.) veces; cuántas veces la"
      " probabilidad (sin bitcoin)")
for t in (0.10, 0.22, 0.32):
    r0 = ruin[("history", 0.0)]
    print(f"   imp. {t:.0%}: bruto x{1 / (1 - t):.3f}, prob."
          f" {r0[0.0]:.1f}% → {r0[t]:.1f}%"
          f" (x{raw[t] / raw[0.0]:.1f})")

print("2) mismo impuesto: qué cambia 10% de bitcoin"
      " (puntos, celda 10% menos sin)")
print("   impuesto  " + " ".join(f"{t:>5.0%}" for t in TAX))
for s in ("history", "equal_mean"):
    d = [ruin[(s, 10.0)][t] - ruin[(s, 0.0)][t] for t in TAX]
    print(f"   {s:<10}" + " ".join(f"{x:>+5.1f}" for x in d))

with open(os.devnull, "w", encoding="utf-8") as null:
    old, sys.stdout = sys.stdout, null
    sys.path.insert(0, str(HERE))
    import ch24_try as T  # noqa: E402  (se descarta su salida)
    sys.stdout = old


def roth_life(hist, path, w, tau):
    """Tipo Roth: entra dinero tras impuesto (1-tau), sale sin
    impuesto el mismo importe neto que el tradicional."""
    r = [0.6 * (1 - w) * hist[i][0] + 0.4 * (1 - w) * hist[i][1]
         + w * hist[i][2] for i in path]
    W = 0.0
    for t in range(360):
        W = (W + (1 - tau) / 12) * (1 + r[t])
    wd = 0.04 / 12 * W / (1 - tau)   # mismo gasto neto
    for t in range(360, 720):
        W = (W - wd) * (1 + r[t])
        if W <= 0:
            return True
    return False


print("3) datos sintéticos, 1,000 personas, 22%: tradicional y"
      " Roth con el mismo gasto neto")
for name, hist in (("history", T.HIST), ("equal_mean", T.EQUAL)):
    for w in (0.0, 0.10):
        trad = sum(T.life(hist, p, w, (0.22,))[1][0]
                   for p in T.PATHS) / 10
        roth = sum(roth_life(hist, p, w, 0.22)
                   for p in T.PATHS) / 10
        zero = sum(T.life(hist, p, w, (0.0,))[1][0]
                   for p in T.PATHS) / 10
        print(f"   {name:<10} {w:>4.0%}: tradicional {trad:>4.1f}%"
              f"  Roth {roth:>4.1f}%  (celda imp. 0 {zero:.1f}%)")

print("4) sin bitcoin: tasa donde la probabilidad pasa de 20%"
      " (interpolación lineal)")
r0 = ruin[("history", 0.0)]
for a, b in zip(TAX, TAX[1:]):
    if r0[a] < 20 <= r0[b]:
        x = a + (20 - r0[a]) / (r0[b] - r0[a]) * (b - a)
        print(f"   entre {a:.0%} ({r0[a]}%) y {b:.0%}"
              f" ({r0[b]}%), cerca de {x:.1%}")
