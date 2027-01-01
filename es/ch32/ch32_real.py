"""Capítulo 32, ejecución con los datos reales.

Aplicar los patrones que clasifican las filas de cierre de la pestaña
del apéndice en tres tipos a los 33 capítulos del manuscrito en español
del libro original.
1) Extraer con ast solo RX_NOTSHOWN, RX_FACTS y GROUPS de
   build_digitallab.py (el módulo no se ejecuta: su main escribe
   archivos).
2) Aplicar los patrones en español a la celda de evidencia de la última
   tabla de cada capítulo (la que va en la tarjeta).
3) Contar, por grupo, las filas que quedan bajo cada botón.
4) Mostrar las filas que caen en el veredicto por defecto y ver qué
   cambia al mover las anclas (^).
El manuscrito es Markdown (writing/es_v2); el sitio lee el EPUB del
mismo libro.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch32_real.py
"""
import ast
import glob
import os
import re
import sys
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
SRC = os.path.join(ROOT_ENV or "", "writing", "es_v2")
if not ROOT_ENV or not os.path.isdir(SRC):
    print("Sin el motor original, lea la salida guardada"
          " (DIGITAL_ROOT no está definida).")
    sys.exit(0)
WEB = os.path.join(os.path.dirname(os.path.abspath(ROOT_ENV)),
                   "book8_web", "build_digitallab.py")


def pick(path, names):
    """Ejecutar solo las asignaciones a esos nombres y devolverlas."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    body = [ast.Import(names=[ast.alias(name="re")])]
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        tg = [t.id for t in node.targets if isinstance(t, ast.Name)]
        if any(t in names for t in tg):
            body.append(node)
    mod = ast.fix_missing_locations(
        ast.Module(body=body, type_ignores=[]))
    ns = {}
    exec(compile(mod, path, "exec"), ns)
    return ns


def last_table(n):
    """Última tabla Markdown del capítulo n, sin marcas."""
    path = glob.glob(os.path.join(SRC, "%02d.md" % n))[0]
    tabs, cur = [], []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in
                     line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                cells = [re.sub(r"\*\*|\*|`", "", c) for c in cells]
                cells = [re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", c)
                         for c in cells]
                cur.append(cells)
        elif cur:
            tabs.append(cur)
            cur = []
    if cur:
        tabs.append(cur)
    return tabs[-1] if tabs else []


def kind(ev, ns_rx, fa_rx):
    """Mismo orden que build_digitallab.py:168.

    notshown, facts y, si no, verdict.
    """
    if ns_rx.search(ev):
        return "notshown"
    return "facts" if fa_rx.search(ev) else "verdict"


def short(ev, n=50):
    return ev if len(ev) <= n else ev[:n - 3] + "..."


def main():
    ns = pick(WEB, {"RX_NOTSHOWN", "RX_FACTS", "GROUPS"})
    NS, FA = ns["RX_NOTSHOWN"]["es"], ns["RX_FACTS"]["es"]
    print("Patrones en español (build_digitallab.py:99-101):")
    print("  notshown:", NS.pattern)
    print("  facts   :", FA.pattern)
    rows = {}
    for n in range(1, 34):
        rows[n] = [(r[0], r[1] if len(r) > 1 else "")
                   for r in last_table(n)[1:]]
    print("\n1) Filas por grupo (veredicto / no mostrado / hechos)")
    tot = {"verdict": 0, "notshown": 0, "facts": 0}
    for k, nums in ns["GROUPS"]:
        nums = [n for n in nums if n in rows]
        if not nums:
            continue
        c = {"verdict": 0, "notshown": 0, "facts": 0}
        per = []
        for n in nums:
            kinds = [kind(ev, NS, FA) for _, ev in rows[n]]
            for x in kinds:
                c[x] += 1
            per.append(f"{n}:{len(kinds)}")
        for x in c:
            tot[x] += c[x]
        v, s, f = c["verdict"], c["notshown"], c["facts"]
        print(f"  {k:<7} {v:>3} {s:>3} {f:>3}"
              f"   (cap:filas {' '.join(per)})")
    v, s, f = tot["verdict"], tot["notshown"], tot["facts"]
    print(f"  total   {v:>3} {s:>3} {f:>3}")

    print("\n2) Tipo de cada fila, capítulos 26-33")
    for n in range(26, 34):
        for first, ev in rows[n]:
            print(f"  C{n} {kind(ev, NS, FA):<8} {short(ev, 40)}")

    print("\n3) Filas de tipo verdict (Veredictos y hallazgos)")
    for n in range(1, 34):
        for first, ev in rows[n]:
            if kind(ev, NS, FA) == "verdict":
                print(f"  C{n:>2} {short(ev, 56)}")
    print("\n   'no se mostró' dentro de una celda (no al inicio):")
    for n in range(1, 34):
        for first, ev in rows[n]:
            m = re.search("no se mostr", ev, re.I)
            if m and m.start() > 0:
                print(f"  C{n:>2} [en {m.start()}]"
                      f" {kind(ev, NS, FA):<8} {short(ev, 40)}")

    print("\n4) Cambiar las anclas: filas que cambian de tipo")
    NS_any = re.compile("no se mostr|no demostrad", re.I)
    FA_start = re.compile("^(?:" + FA.pattern + ")", re.I)
    for label, a, b in (("'sin prueba' atado también al inicio", NS,
                         FA_start),
                        ("'no se mostró' en cualquier lugar", NS_any, FA)):
        print(f"  {label}:")
        moved = 0
        for n in range(1, 34):
            for first, ev in rows[n]:
                x, y = kind(ev, NS, FA), kind(ev, a, b)
                if x != y:
                    moved += 1
                    print(f"    C{n:>2} {x} -> {y} | {short(ev, 34)}")
        print(f"    filas que cambian: {moved}")


if __name__ == "__main__":
    main()
