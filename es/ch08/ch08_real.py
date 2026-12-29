"""Capítulo 8, datos reales: lee las expresiones regulares de
clasificación del script que construye el sitio, sin ejecutarlo, y las
aplica a las filas (data-kind) de las tablas de tres páginas index.html.

No se importa el script (pediría otros módulos y archivos del libro
electrónico); ast lee el código y toma solo los patrones de RX_NOTSHOWN
y RX_FACTS. No escribe ningún archivo.
Defina DIGITAL_ROOT (carpeta book8_digital_asset). El código del sitio
(book8_web) y lo construido (digitallab/site) se buscan junto a ella; si
no, defina DIGITAL_WEB y DIGITAL_SITE.
"""

import ast
import html
import os
import re
import sys
from collections import Counter

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "engine8")
):
    print(
        "Falta DIGITAL_ROOT (carpeta book8_digital_asset). Sin el motor, lea la salida guardada en out/."
    )
    sys.exit(0)
UP = os.path.dirname(os.path.abspath(ROOT_ENV))
WEB = os.environ.get("DIGITAL_WEB", os.path.join(UP, "book8_web"))
SITE = os.environ.get(
    "DIGITAL_SITE", os.path.join(UP, "digitallab", "site")
)
SRC = os.path.join(WEB, "build_digitallab.py")
if not (os.path.isfile(SRC) and os.path.isdir(SITE)):
    print(
        "No se halló el código o el sitio. Lea la salida guardada en out/."
    )
    sys.exit(0)

# 1) tomar los patrones del código: RX = {"en": re.compile(r"...", re.I), ...}
tree = ast.parse(open(SRC, encoding="utf-8").read())
RX = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(
        node.targets[0], "id", ""
    ) in (
        "RX_NOTSHOWN",
        "RX_FACTS",
    ):
        d = {}
        for k, v in zip(node.value.keys, node.value.values):
            pat = v.args[0].value
            flags = re.I if len(v.args) > 1 else 0
            d[k.value] = re.compile(pat, flags)
        RX[node.targets[0].id] = (d, node.lineno, node.end_lineno)
for nm, (d, a, b) in RX.items():
    print(f"{nm} (build_digitallab.py:{a}-{b})")
    for lg in ("ko", "en", "es"):
        print(
            f"  {lg}: {ascii(d[lg].pattern)}  marca {'I' if d[lg].flags & re.I else '-'}"
        )


def kind_of(lang, ev):
    """El orden de build_digitallab.py:168: primero notshown, luego
    facts, si no verdict."""
    if RX["RX_NOTSHOWN"][0][lang].search(ev):
        return "notshown"
    if RX["RX_FACTS"][0][lang].search(ev):
        return "facts"
    return "verdict"


NS = "\uc785\uc99d \uc548 \ub428"  # "no demostrado" en coreano


def strip(s):
    return re.sub(
        r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))
    ).strip()


# 2) leer las filas de capítulos del index.html construido
rows = {}
for lg in ("ko", "en", "es"):
    s = open(
        os.path.join(SITE, lg, "index.html"), encoding="utf-8"
    ).read()
    secs = re.split(r'<section class="chap" id="c', s)[1:]
    out = []
    for sec in secs:
        n = int(re.match(r"(\d+)", sec).group(1))
        for kind, body in re.findall(
            r'<tr data-kind="(\w+)">(.*?)</tr>', sec, re.S
        ):
            tds = re.findall(r"<td>(.*?)</td>", body, re.S)
            out.append(
                (n, kind, strip(tds[1]) if len(tds) > 1 else "")
            )
    rows[lg] = out
    c = Counter(k for _, k, _ in out)
    same = sum(1 for _, k, ev in out if kind_of(lg, ev) == k)
    print(
        f"\n{lg}: {len(secs)} capítulos, {len(out)} filas: facts {c['facts']}, "
        f"notshown {c['notshown']}, verdict {c['verdict']}\n"
        f"    filas que los patrones clasifican igual: {same}"
    )

# 3) cómo se clasifica la misma fila en cada idioma
print("\nFilas con distinta clase (capítulo, fila: ko / en / es)")
by = {lg: {} for lg in rows}
for lg, out in rows.items():
    cnt = Counter()
    for n, k, ev in out:
        by[lg][(n, cnt[n])] = (k, ev)
        cnt[n] += 1
keys = sorted(set(by["ko"]) | set(by["en"]) | set(by["es"]))
diff = 0
for key in keys:
    ks = [
        by[lg].get(key, ("none", ""))[0]
        for lg in ("ko", "en", "es")
    ]
    if len(set(ks)) > 1:
        diff += 1
        ev = {
            lg: by[lg].get(key, ("", ""))[1][:46]
            for lg in ("ko", "en", "es")
        }
        print(f"  cap. {key[0]:2d} fila {key[1]}: {' / '.join(ks)}")
        print(f"      en '{ev['en']}'")
        print(f"      es '{ev['es']}'")
print(f"Filas distintas: {diff} de {len(keys)} posiciones")

# 3-1) filas que quedan al pulsar 'Veredictos y hallazgos'
print(
    "página ko, quedan en 'verdict':\n  "
    + ", ".join(
        f"cap. {n}" for n, k, _ in rows["ko"] if k == "verdict"
    )
)
print(
    "página en, quedan en 'verdict':\n  "
    + ", ".join(
        f"cap. {n}" for n, k, _ in rows["en"] if k == "verdict"
    )
)

# 4) el patrón notshown en coreano no tiene ancla (^): la frase
# está en medio de la oración
mid = [
    (n, ev)
    for n, k, ev in rows["ko"]
    if k == "notshown" and not ev.startswith(NS)
]
print(
    f"\nFilas notshown de ko sin la frase al inicio: {len(mid)}\n"
    f"  p. ej. capítulo {mid[0][0]}, el texto termina en la frase: "
    f"{mid[0][1].endswith(NS)}"
)
for test in (
    NS,
    "18\uce78 \uc911 18\uce78\uc5d0\uc11c \uc7a3\ub300 \uc774\uc0c1 \ucc28\uc774 "
    + NS,
    "Not shown in 18 of 18 cells",
    "In 18 of 18 cells: not shown",
):
    lg = "ko" if re.search("[\uac00-\ud7a3]", test) else "en"
    print(f"  {lg} {ascii(test)} -> {kind_of(lg, test)}")
