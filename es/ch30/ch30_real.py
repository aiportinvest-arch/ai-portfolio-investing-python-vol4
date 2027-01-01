"""Capítulo 30, con datos reales.

Detrás de este capítulo no hay código del motor, así que solo lee el
manuscrito del libro y el código de construcción del sitio.

1) Toma de build_digitallab.py solo las asignaciones GROUPS, RX_US y
   RX_KR con ast y las ejecuta (el módulo no se ejecuta: su main
   escribe archivos).
2) Aplica RX_US y RX_KR a la segunda tabla del capítulo 21 del
   manuscrito para ver a dónde mandan cada fila los botones de país.
3) Reduce la matriz del capítulo 30 con reglas de palabras clave y la
   compara con los valores de ch30_try.py.
4) Cuenta las tablas de los capítulos 29-32 y la 'última tabla' que
   lleva la tarjeta del apéndice.
Uso: DIGITAL_ROOT=<carpeta book8_digital_asset> python ch30_real.py
     (el código del sitio se lee de la carpeta book8_web de al lado)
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
          " (falta DIGITAL_ROOT).")
    sys.exit(0)
WEB = os.path.join(os.path.dirname(os.path.abspath(ROOT_ENV)),
                   "book8_web", "build_digitallab.py")


def pick(path, names):
    """Ejecuta solo las asignaciones de los nombres dados.

    Devuelve el espacio de nombres (dict).
    """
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


def md_tables(n):
    """Tablas Markdown del capítulo n: listas [encabezado, fila...]."""
    path = glob.glob(os.path.join(SRC, "%02d.md" % n))[0]
    out, cur = [], []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("|"):
            cells = [c.strip().replace("**", "")
                     for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                cur.append(cells)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


RULES = [("Cerrada", "cerrada"), ("sin elección", "cerrada"),
         ("Depende", "depende"), ("No nombrado", "no nombrado"),
         ("No se encontró prohib", "no nombrado"),
         ("ningún fondo", "no nombrado"),
         ("no examinado", "no examinado"),
         ("No calculado", "no examinado"), ("Abierta", "abierta"),
         ("Existen", "abierta"), ("Escenario", "abierta"),
         ("diferidos", "abierta"), ("Crédito", "abierta")]
MANUAL = {  # mismos valores que M en ch30_try.py (a mano)
    "Estados Unidos 401(k)":
        ["abierta", "depende", "depende", "abierta", "abierta"],
    "Estados Unidos IRA":
        ["abierta", "depende", "depende", "abierta", "abierta"],
    "Corea DC, IRP":
        ["no nombrado", "depende", "no nombrado", "abierta",
         "no examinado"],
    "Chile AFP, México Afore":
        ["no nombrado", "cerrada", "n/a", "abierta", "no examinado"],
    "Entidades cerradas de Brasil":
        ["cerrada", "n/a", "n/a", "abierta", "n/a"]}


def auto(cell, left):
    if cell in ("\u2014", "-", ""):
        return "n/a", "\u2014"
    if cell.startswith("Igual"):
        return left, "Igual (como a la izq.)"
    for kw, st in RULES:
        if kw in cell:
            return st, kw
    return "?", "sin regla"


def main():
    ns = pick(WEB, {"GROUPS", "RX_US", "RX_KR"})
    print("1) Grupos de capítulos del apéndice"
          " (build_digitallab.py:35-38):")
    chapters = {int(os.path.basename(p)[:2])
                for p in glob.glob(os.path.join(SRC, "[0-9][0-9].md"))}
    for k, nums in ns["GROUPS"]:
        nums = [n for n in nums if n in chapters]
        if not nums:
            print(f"   {k:<7} (sin capítulo aquí: se omite)")
            continue
        run = (len(nums) > 1
               and nums == list(range(nums[0], nums[-1] + 1)))
        if run:
            lab = f"{nums[0]}\u2013{nums[-1]}"
        else:
            lab = ", ".join(map(str, nums))
        print(f"   {k:<7} capítulos {lab}")
    t21 = md_tables(21)[1]
    print(f"\n2) Capítulo 21, segunda tabla ('{t21[0][0]}',"
          f" {len(t21) - 1} filas):\n   país de cada fila")
    cnt = {}
    for r in t21[1:]:
        s = r[0]
        if ns["RX_US"].search(s):
            reg = "us"
        else:
            reg = "kr" if ns["RX_KR"].search(s) else "la"
        cnt[reg] = cnt.get(reg, 0) + 1
        print(f"   {s:<34} -> {reg}")
    print("   Filas por botón:", cnt)
    mat = md_tables(30)[0]
    head = mat[0][1:]
    print(f"\n3) Matriz del capítulo 30 ({len(mat) - 1} puertas x"
          f" {len(head)} cuentas)\n   reducida por palabras clave:")
    diff, prev = 0, None
    for j, acct in enumerate(head):
        states, keys = [], []
        for i in range(1, len(mat)):
            st, kw = auto(mat[i][j + 1], prev[i - 1] if prev else None)
            states.append(st)
            keys.append(kw)
        prev = states
        man = MANUAL[acct]
        flag = [k for k in range(5) if states[k] != man[k]]
        diff += len(flag)
        print(f"   {acct}")
        print(f"     auto {' / '.join(states)}")
        print(f"     por  {' / '.join(keys)}")
        if flag:
            hand = ", ".join(man[k] for k in flag)
            gates = [k + 1 for k in flag]
            print(f"     difiere de la lectura a mano en {gates}"
                  f" (a mano: {hand})")
    print(f"   Celdas distintas de la lectura a mano: {diff} de 25")
    print("\n4) Tablas por capítulo y la que lleva la tarjeta"
          " del apéndice\n   (la última):")
    for n in (29, 30, 31, 32):
        tb = md_tables(n)
        print(f"   Capítulo {n}: {len(tb)} tablas; encabezado en la tarjeta:")
        print("       " + " | ".join(tb[-1][0]))


if __name__ == "__main__":
    main()
