"""Capítulo 33, pruébelo usted mismo: contar las 270 celdas y seguir la
regla de color de la pantalla y el esqueleto de la regla de veredicto.

Solo biblioteca estándar. No lee ningún archivo.
(1) Las celdas y veredictos por grupo se copian del recuento que
    ch33_real.py hace de los resultados guardados.
(2) cellState (dl.js:115-118) y final_label (core8.py:192-200) se
    trasladan para ver qué color sale cuando dos muestras discrepan.
(3) La regla de core8.judge (|d| - c*s >= vara, c = cuantil max-T 95%)
    se traslada en pequeño y se corre con datos sintéticos (números
    aleatorios normales). No son datos reales de mercado.
"""
import random
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")

# (1) grupo: (clave, capítulo, celdas, veredictos)
#     en el orden de build_digitallab_data.py:22-25
GROUPS = [("Q2a", 2, 18, 0), ("Q2b", 2, 6, 0), ("Q3", 3, 8, 4), ("Q4", 4, 42, 0),
          ("Q5a", 5, 4, 0), ("Q6a", 6, 4, 0), ("Q6b", 6, 16, 0), ("Q10", 10, 15, 0),
          ("Q13", 13, 4, 0), ("V1", 15, 4, 0), ("V2", 15, 4, 1), ("V3", 15, 8, 4),
          ("V4", 16, 4, 0), ("V5", 16, 2, 0), ("V6", 17, 105, 23), ("V7", 17, 8, 0),
          ("V10", 19, 18, 0)]
tot = sum(g[2] for g in GROUPS)
ver = sum(g[3] for g in GROUPS)
ok = "se cumple" if (tot, ver) == (270, 32) else "falla"
print(f"(1) Total: celdas {tot}, veredictos {ver}  -> assert(270, 32) {ok}")
bych = {}
for g, ch, n, v in GROUPS:
    a = bych.setdefault(ch, [0, 0])
    a[0] += n
    a[1] += v
items = [f"{c}:({a[0]},{a[1]})" for c, a in sorted(bych.items())]
print("    por capítulo (celdas, veredictos):", ", ".join(items[:6]))
print("                    ", ", ".join(items[6:]))
share = {g: v / ver for g, ch, n, v in GROUPS if v}
print("    origen de los 32 veredictos:",
      ", ".join(f"{g} {v * 100:.0f}%" for g, v in share.items()))
print(f"    proporción con veredicto: todo {ver / tot * 100:.1f}%, "
      f"sin V6 del capítulo 17 {(ver - 23) / (tot - 105) * 100:.1f}%")


# (2) color de un cuadro en pantalla
def final_label(l1, l2=None):
    """Traslado de core8.py:192-200: 0 si S2 es contraria;
    S1 se mantiene si S2 no puede decidir."""
    if l2 is None:
        return l1
    if l1 != 0 and l2 == -l1:
        return 0
    return l1


def cell_state(cell, choice):
    """Traslado de dl.js:115-118. 'v' es la pantalla por defecto
    (final_label); un nombre de muestra da la etiqueta de esa muestra."""
    if choice == "v":
        return cell["v"]
    r = cell["s"].get(choice)
    return None if r is None else r[4]


def colour(l):
    if l is None:
        return "vacío"
    return "azul" if l > 0 else "naranja" if l < 0 else "gris"


print("\n(2) Color en pantalla para cada par de etiquetas de muestra")
for l1, l2 in [(1, 1), (1, 0), (1, -1), (0, 1), (0, 0)]:
    cell = {"v": final_label(l1, l2),
            "s": {"S1": [0, 0, 0, 0, l1], "S2": [0, 0, 0, 0, l2]}}
    cols = [colour(cell_state(cell, k)) for k in ("v", "S1", "S2", "S9")]
    print(f"    S1={l1:+d} S2={l2:+d} | defecto {cols[0]}, con S1 {cols[1]}, "
          f"con S2 {cols[2]}, sin muestra {cols[3]}")


# (3) esqueleto de la regla: una familia de m comparaciones, bootstrap
#     de diferencias de medias, valor crítico max-T
def judge(d, D, sesoi):
    m, B = len(d), len(D)
    s = [statistics.stdev([D[b][i] for b in range(B)]) for i in range(m)]
    cen = [statistics.median([D[b][i] for b in range(B)]) for i in range(m)]
    mx = sorted(max(abs(D[b][i] - cen[i]) / s[i] for i in range(m)) for b in range(B))
    c = mx[min(B - 1, int(0.95 * (B - 1) + 0.999999))]      # cuantil 95% (superior)
    lab = [0] * m
    for i in range(m):
        if abs(d[i]) - c * s[i] >= sesoi:
            lab[i] = 1 if d[i] > 0 else -1
    return lab, c, s


def one_world(rng, effects, n=60, B=199, sd=0.04, sesoi=0.004):
    m = len(effects)
    X = [[rng.gauss(e, sd) for e in effects] for _ in range(n)]
    d = [statistics.fmean(row[i] for row in X) for i in range(m)]
    D = []
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        D.append([statistics.fmean(X[j][i] for j in idx) for i in range(m)])
    return judge(d, D, sesoi), d


rng = random.Random(20261008)
(lab, c, s), d = one_world(rng, [0.0, 0.004, 0.008, 0.016])
print("\n(3) Un mundo sintético (efectos verdaderos 0, 0.4, 0.8, 1.6 puntos,")
print("    vara de 0.4 puntos, 60 meses, B=199)")
print(f"    c = {c:.3f}  (cuantil max-T 95% de 4 celdas; con una es 1.96)")
for i in range(4):
    lo, hi = (d[i] - c * s[i]) * 100, (d[i] + c * s[i]) * 100
    print(f"    celda {i + 1}: d={d[i] * 100:+.2f}  intervalo [{lo:+.2f}, {hi:+.2f}]"
          f"  etiqueta {lab[i]:+d}")

CASES = [("todos los efectos verdaderos 0", [0.0] * 4),
         ("todos los efectos = la vara (0.4)", [0.004] * 4),
         ("todos los efectos 4 veces la vara (1.6)", [0.016] * 4)]
for name, eff in CASES:
    R, anyv, cells_v = 60, 0, 0
    for _ in range(R):
        (lab, c, s), d = one_world(rng, eff)
        anyv += any(lab)
        cells_v += sum(1 for x in lab if x)
    print(f"    {name}:\n        mundos con algún veredicto {anyv}/{R}, "
          f"celdas con veredicto {cells_v / (4 * R) * 100:.1f}%")
