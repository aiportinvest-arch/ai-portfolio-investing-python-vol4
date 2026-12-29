"""Capítulo 21, archivos reales: correr el código propio de la pantalla
de cuentas (patrones de región y extractor de tablas) en las tres
ediciones EPUB.

Los capítulos 21-23 no usan cálculo de engine8. La pantalla 6 la arma
build_digitallab.py con tablas del EPUB. Este programa no importa ese
archivo (sus primeras líneas fijan rutas y salida); solo toma RX_US,
RX_KR y table_rows del código con ast. Los EPUB solo se leen.

Defina DIGITAL_ROOT como la carpeta book8_digital_asset. El código del
sitio (book8_web) y los EPUB (upload/...) están junto a ella.
No se escribe nada.
"""
import ast
import os
import re
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
        os.path.join(ROOT_ENV, "engine8")):
    print("Sin el motor original, lea la salida guardada.")
    sys.exit(0)
TOP = Path(ROOT_ENV).resolve().parent
WEB = TOP / "book8_web"


def pick(src_path, names):
    """Ejecuta solo las asignaciones y funciones nombradas."""
    tree = ast.parse(src_path.read_text(encoding="utf-8"))
    keep = []
    for node in tree.body:
        if (isinstance(node, ast.FunctionDef)
                and node.name in names):
            keep.append(node)
        elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id in names
                for t in node.targets):
            keep.append(node)
    ns = {"re": re}
    mod = ast.Module(body=keep, type_ignores=[])
    exec(compile(mod, str(src_path), "exec"), ns)
    return ns, [(n.lineno, n.end_lineno) for n in keep]


site, lines = pick(WEB / "build_digitallab.py",
                   {"RX_US", "RX_KR", "table_rows"})
print("líneas tomadas de build_digitallab.py:", lines)
# Los nombres de los EPUB salen del dict de build_digital_site.py
bds = (WEB / "build_digital_site.py").read_text(encoding="utf-8")
pat = r'"(en|ko|es)": UP / "([^"]+)" / "([^"]+\.epub)"'
names = {k: (a, b) for k, a, b in re.findall(pat, bds)}
RX_US, RX_KR = site["RX_US"], site["RX_KR"]
table_rows = site["table_rows"]


def plain(s):
    return re.sub(r"<[^>]+>", "", s).strip()


def region(s):
    if RX_US.search(s):
        return "us"
    return "kr" if RX_KR.search(s) else "la"


def tables(lang, n):
    d, f = names[lang]
    z = zipfile.ZipFile(TOP / "upload" / d / f)
    return table_rows(z.read("OEBPS/%02d-00.xhtml" % n)
                      .decode("utf-8"))


for lang in ("ko", "en", "es"):
    tb = {n: tables(lang, n) for n in (21, 22, 23)}
    print(f"\n[{lang}] tablas: cap21 {len(tb[21])},"
          f" cap22 {len(tb[22])}, cap23 {len(tb[23])}")
    shown = lang == "es"      # otras ediciones: solo conteos
    if shown:
        for n, i in ((21, 0), (21, 1), (22, 0), (23, 0)):
            head = " | ".join(plain(c) for c in tb[n][i][0])
            print(f"  cap{n} tables[{i}]: {head[:48]}")
    cnt = {"us": 0, "kr": 0, "la": 0}
    for r in tb[21][1][1:]:
        g = region(plain(r[0]))
        cnt[g] += 1
        if shown:
            print(f"    {plain(r[0])} → {g}")
    print("  filas por región:", cnt)

# comparar con el texto de pantalla guardado al capturar el sitio
here = Path(__file__).resolve().parent.parent / "figs" / "txt"
if here.is_dir():
    print("\ncomparación con el texto de pantalla (español):")
    body = [plain(r[0]) for r in tables("es", 21)[1][1:]]
    for k in ("all", "us", "kr", "la"):
        txt = (here / f"t6_{k}.txt").read_text(encoding="utf-8")
        seen = [s for s in body if s in txt]
        want = [s for s in body if k == "all" or region(s) == k]
        print(f"  botón {k}: pantalla {len(seen)} filas,"
              f" patrón {len(want)} filas, igual {seen == want}")
