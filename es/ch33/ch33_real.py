"""Capítulo 33 con los datos reales: reconstruir el mapa de 270 celdas
desde los resultados guardados y contarlo.

La carpeta original viene de la variable de entorno DIGITAL_ROOT (la
carpeta book8_digital_asset). Ahí no se escribe nada.
El código del sitio build_digitallab_data.py se importa solo para
lectura desde la carpeta hermana book8_web (main() no se llama, así que
no se escribe cells.json). Las celdas se arman como en las líneas 63-86
de main(). También muestra (1) las diferencias de etiqueta por muestra,
(2) los márgenes de los veredictos y (3) el recuento con las 12 celdas
KE de los capítulos de Corea.
"""
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
DR = Path(os.environ.get("DIGITAL_ROOT", "_none_"))
WEB = DR.parent / "book8_web"
if not ((DR / "writing" / "values").is_dir()
        and (WEB / "build_digitallab_data.py").is_file()):
    print("Sin el motor original, lea la salida en out/.")
    sys.exit(0)
sys.path.insert(0, str(WEB))
import build_digitallab_data as BD  # noqa: E402  (read-only)

VAL = DR / "writing" / "values" / "results_values_plus.json"
d = json.loads(VAL.read_text(encoding="utf-8"))

# ---- misma construcción de celdas que main(), líneas 63-86 (sin escribir)
cells, groups = [], []
for g, ch, row, cols in BD.GROUPS:
    if g.startswith("Q"):
        smp = d["r"][g]
        names = list(smp.keys())
        first = smp[names[0]]
        for k in BD.order_keys(g, list(first.keys())):
            by = {s: BD.rec(smp[s][k]) for s in names if k in smp[s]}
            fl = first[k].get("final_label", first[k].get("label", 0))
            cells.append({"g": g, "ch": ch, "k": k, "v": fl, "s": by})
        groups.append((g, ch, names))
    else:
        src = d["v"][g] if g in ("V1", "V2", "V3", "V4", "V5") else d["c"][g]
        for k in BD.order_keys(g, list(src.keys())):
            r = src[k]
            cells.append({"g": g, "ch": ch, "k": k, "v": r.get("label", 0),
                          "s": {"S": BD.rec(r)}})
        groups.append((g, ch, ["S"]))

tot, ver = len(cells), sum(1 for c in cells if c["v"])
same = "coincide con" if (tot, ver) == (270, 32) else "difiere de"
print(f"celdas {tot}, veredictos {ver}  "
      f"({same} el assert 270, 32 del sitio)")

print("\n[por grupo]  clave  cap  celdas  veredictos(+1/-1)")
for g, ch, names in groups:
    cs = [c for c in cells if c["g"] == g]
    up = sum(1 for c in cs if c["v"] > 0)
    dn = sum(1 for c in cs if c["v"] < 0)
    print(f"  {g:4s} {ch:3d}  {len(cs):4d}  {up:3d}/{dn:d}   muestras {','.join(names)}")

bych = defaultdict(lambda: [0, 0])
for c in cells:
    bych[c["ch"]][0] += 1
    bych[c["ch"]][1] += bool(c["v"])
print("\n[por capítulo] capítulo: (celdas, veredictos)")
items = [f"{k}: ({v[0]}, {v[1]})" for k, v in sorted(bych.items())]
print("  " + ", ".join(items[:6]))
print("  " + ", ".join(items[6:]))
part1 = sum(v[1] for k, v in bych.items() if k <= 13)
print(f"  Preguntas de la Parte 1 (cap. 2-13): {part1} veredictos;"
      f" refuerzos de cap. 15-19: {ver - part1}")

# ---- cellState de dl.js: con muestra da label; por defecto, final_label
qcells = [c for c in cells if c["g"].startswith("Q")]
diff_first = sum(1 for c in qcells if c["v"] != next(iter(c["s"].values()))[4])
diff_any = sum(1 for c in qcells
               if any(bool(r[4]) != bool(c["v"]) for r in c["s"].values()))
print(f"\nceldas donde label de la 1.ª muestra difiere de final_label:"
      f" {diff_first}")
print(f"celdas donde alguna muestra cambia la condición de veredicto:"
      f" {diff_any}")


# ---- margen: |d| - c*s - vara (= lo - y o -hi - y). >= 0 es veredicto
def margin(r):
    return max(r[1] - r[3], -r[2] - r[3])


def show(m, c):
    r = next(iter(c["s"].values()))
    print(f"  {c['g']:4s} {c['k']:12s} d={r[0]:+.4f} int[{r[1]:+.4f}, {r[2]:+.4f}]"
          f" vara {r[3]:.4f} margen {m:+.4f}")


ms = [(margin(next(iter(c["s"].values()))), c) for c in cells]
print("\nceldas 'no demostrado' más cercanas a un veredicto:")
for m, c in sorted([x for x in ms if not x[1]["v"]], key=lambda x: -x[0])[:6]:
    show(m, c)
print("veredictos con el margen más pequeño:")
for m, c in sorted([x for x in ms if x[1]["v"]], key=lambda x: x[0])[:5]:
    show(m, c)

# ---- celdas con todo el intervalo dentro de la banda de la vara
inside = [c for c in cells
          if (lambda r: r[1] > -r[3] and r[2] < r[3])(next(iter(c["s"].values())))]
cnt = dict(sorted(Counter(c["g"] for c in inside).items()))
print(f"\nceldas con todo el intervalo dentro de +/-vara: {len(inside)}"
      f"\n  por grupo {cnt}")

# ---- las 12 celdas KE de los capítulos de Corea
ke = d["ke"]
yard = {"KE1": 0.02, "KE2": 0.5}
ke_cells = [(q, k, r) for q in ("KE1", "KE2") for k, r in ke[q].items()]
kv = sum(1 for q, k, r in ke_cells if r["label"])
print(f"\nceldas KE de los capítulos de Corea {len(ke_cells)} (veredictos {kv})"
      f"\n  -> en total {tot + len(ke_cells)} celdas, {ver + kv} veredictos")
ke_in = [f"{q}:{k}" for q, k, r in ke_cells
         if -yard[q] < r["lo"] and r["hi"] < yard[q]]
print(f"celdas KE con todo el intervalo dentro de +/-vara: {len(ke_in)}")
print(f"  {ke_in}")
