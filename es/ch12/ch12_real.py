"""Capítulo 12, datos reales: lee las tablas de fin de capítulo del
manuscrito en español del libro original (writing/es_v2), tipifica las
filas con la regla del sitio (verdict, notshown, facts) y las cuenta
por grupo. También cuenta los tipos de fuente de la tabla de hechos del
capítulo 12. Solo lectura.

El sitio lee las mismas tablas del EPUB (build_digitallab.py:127-141,
la última tabla de cada capítulo).
"""

import glob
import os
import re
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(
    os.path.join(ROOT_ENV, "writing", "es_v2")
):
    print(
        "Sin el motor original, lea la salida guardada. (Defina"
        " DIGITAL_ROOT: la carpeta book8_digital_asset.)"
    )
    sys.exit(0)
SRC = os.path.join(ROOT_ENV, "writing", "es_v2")

# build_digitallab.py:35-38 y 99-101 (español), copiado
GROUPS = [
    ("risk", [2, 3, 5, 15]),
    ("last", [16, 17, 19, 20]),
    ("rules", [4, 6, 7, 8, 9, 10]),
    ("latam", [11, 12, 13, 14, 23]),
    ("accts", [18, 21, 22, 24, 25]),
    ("spend", [26, 27, 28, 29]),
    ("law", [30, 31]),
    ("limits", [1, 32, 33]),
]
NOTSHOWN = r"^No se mostr[oó]|^No demostrad"
FACTS = (
    r"sin prueba|^Tabla de hechos|^Resultados de escenarios"
    r"|^Solo descripci|^Aritm|^Comparaci[oó]n de divulg"
)
ENDS = ("Lo que muestra esta comparación", "Tabla de veredictos")


def kind_of(ev, a=NOTSHOWN, b=FACTS):
    ev = ev.replace("*", "")
    if re.search(a, ev, re.I):
        return "notshown"
    if re.search(b, ev, re.I):
        return "facts"
    return "verdict"


def md_tables(n):
    """Tablas del capítulo n: (título previo, encabezado, filas)."""
    path = glob.glob(os.path.join(SRC, "%02d.md" % n))[0]
    out, heading, cur = [], "", []
    for line in open(path, encoding="utf-8").read().split("\n") + [
        ""
    ]:
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
        if line.startswith("|"):
            cur.append(
                [
                    c.strip()
                    for c in line.strip().strip("|").split("|")
                ]
            )
            continue
        if cur:
            out.append((heading, cur[0], cur[2:]))
            cur = []
    return out


def check_site_code():
    """Si el código del sitio está junto a los datos, compara."""
    p = os.path.join(
        os.path.dirname(os.path.abspath(ROOT_ENV)),
        "book8_web",
        "build_digitallab.py",
    )
    if not os.path.isfile(p):
        print("  no está el código del sitio; se omite la comparación")
        return
    s = open(p, encoding="utf-8").read()
    ok1 = '"es": re.compile(r"%s", re.I)' % NOTSHOWN in s
    ok2 = '"es": re.compile(r"%s", re.I)' % FACTS in s
    ok3 = '("latam", [11, 12, 13, 14, 23])' in s
    print(
        f"  build_digitallab.py: notshown {ok1}, facts {ok2}, grupos {ok3}"
    )


def main():
    print("Reglas copiadas frente al código del sitio")
    check_site_code()
    cells = {
        n: [r[1] for r in md_tables(n)[-1][2]] for n in range(1, 34)
    }
    kinds = {n: [kind_of(e) for e in v] for n, v in cells.items()}
    print("Última tabla de cada capítulo: título y tipos de fila")
    for n in range(1, 34):
        head, _, body = md_tables(n)[-1]
        mark = "" if head in ENDS else "  <- título inesperado"
        print(
            f"  Cap {n:>2}: '{head}', filas {len(body)}:\n"
            f"          {' '.join(kinds[n])}{mark}"
        )
    print(
        "Filas por grupo (verdict/notshown/facts) y tarjetas vacías"
    )
    for g, nums in GROUPS:
        c = {
            k: sum(kinds[x].count(k) for x in nums)
            for k in ("verdict", "notshown", "facts")
        }
        empty = [x for x in nums if "verdict" not in kinds[x]]
        print(
            f"  {g:<7} {c['verdict']:>2} / {c['notshown']:>2} /"
            f" {c['facts']:>2}   vacías {len(empty)}/{len(nums)} {empty}"
        )
    tot = {
        k: sum(v.count(k) for v in kinds.values())
        for k in ("verdict", "notshown", "facts")
    }
    print(
        f"  Total {sum(tot.values())} filas: verdict {tot['verdict']},"
        f" notshown {tot['notshown']}, facts {tot['facts']}"
    )
    print("Filas tipo 'verdict' (ningún patrón las atrapa)")
    for n in range(1, 34):
        for e, k in zip(cells[n], kinds[n]):
            if k == "verdict":
                short = e if len(e) <= 56 else e[:53] + "..."
                print(f"  Cap {n:>2}: {short}")

    print("Tabla de hechos del capítulo 12: tipo de fuente")
    tabs = md_tables(12)
    fact = [
        t
        for t in tabs
        if t[1][:3] == ["Punto", "Lo que dicen las fuentes", "Estado"]
    ][0]
    cnt = {}
    for r in fact[2]:
        st = r[2]
        k = (
            "primaria"
            if st.startswith("primaria")
            else (
                "secundaria"
                if st.startswith("secundaria")
                else "no confirmado"
            )
        )
        cnt[k] = cnt.get(k, 0) + 1
        print(f"  {k:<13} {r[0]}")
    print("  Total:", ", ".join(f"{k} {v}" for k, v in cnt.items()))
    src = [t for t in tabs if t[1][:2] == ["Afirmación", "Documento"]][
        0
    ]
    print(
        f"Tabla de fuentes del capítulo 12: {len(src[2])} filas, leídas el\n"
        f"  {sorted({r[3][:10] for r in src[2]})}"
    )


def sens():
    """Cuenta otra vez con reglas alteradas (no se cambia el sitio)."""
    ev = {
        n: [r[1] for r in md_tables(n)[-1][2]] for n in range(1, 34)
    }
    loose = (
        "sin prueba|tabla de hechos|resultados de escenarios"
        "|solo descripci|aritm|comparaci[oó]n de divulg"
    )
    variants = [
        ("reglas actuales", NOTSHOWN, FACTS),
        (
            "'no se mostró' donde sea",
            "no se mostr[oó]|no demostrad",
            FACTS,
        ),
        ("hechos donde sea", NOTSHOWN, loose),
        (
            "sin '^Solo descripci'",
            NOTSHOWN,
            FACTS.replace("|^Solo descripci", ""),
        ),
    ]
    print(
        "Reglas alteradas (verdict/notshown/facts, tarjetas vacías)"
    )
    for name, a, b in variants:
        ks = {
            n: [kind_of(e, a, b) for e in v] for n, v in ev.items()
        }
        c = [
            sum(v.count(k) for v in ks.values())
            for k in ("verdict", "notshown", "facts")
        ]
        empty = sum(1 for v in ks.values() if "verdict" not in v)
        print(
            f"  {name:<24} {c[0]:>2} / {c[1]:>2} / {c[2]:>2}   vacías {empty}/33"
        )


if __name__ == "__main__":
    main()
    sens()
