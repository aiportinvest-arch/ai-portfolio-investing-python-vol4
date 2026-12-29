"""Capítulo 14, datos reales: cómo lee build_digitallab.load el capítulo 14.

Defina DIGITAL_ROOT (book8_digital_asset). La carpeta de construcción del
sitio es DIGITAL_WEB o book8_web. Solo lectura (no se llama a main).
"""

import datetime as dt
import os
import re
import sys

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
ROOT_ENV = os.environ.get("DIGITAL_ROOT")
if not ROOT_ENV or not os.path.isdir(ROOT_ENV):
    print(
        "Falta DIGITAL_ROOT (book8_digital_asset). Lea la salida guardada."
    )
    sys.exit(0)
WEB = os.environ.get("DIGITAL_WEB") or os.path.join(
    os.path.dirname(os.path.abspath(ROOT_ENV)), "book8_web"
)
if not os.path.isfile(os.path.join(WEB, "build_digitallab.py")):
    print(
        "Falta la carpeta del sitio (book8_web). Lea la salida guardada."
    )
    sys.exit(0)
sys.path.insert(0, WEB)

import build_digitallab as BL  # noqa: E402

REF = dt.date(2026, 10, 8)  # fecha de referencia del capítulo 14


def main():
    z, ch = BL.load("es")
    c = ch[14]
    print(
        f"[1] {c['title']}: {len(c['tables'])} tablas, filas {[len(t) for t in c['tables']]}"
    )
    for i, t in enumerate(c["tables"]):
        print(f"    tabla {i}: {len(t[0])} col., primera '{t[0][0]}', última '{t[0][-1]}'")

    print("\n[2] Tabla de países (tabla 0): fila / etapa / estado de la fuente")
    rows = c["tables"][0][1:]
    for r in rows:
        print(
            f"    {BL.plain(r[0])[:30]:30s} | {BL.plain(r[2])[:16]:16s} | {BL.plain(r[5])[:16]}"
        )

    print(f"\n[3] Fechas de la tabla de países, antes/después de {REF}")
    seen = {}
    for r in rows:
        for cell in r:
            for d in re.findall(r"\d{4}-\d{2}-\d{2}", BL.plain(cell)):
                seen.setdefault(d, set()).add(BL.plain(r[0]).split(" — ")[0])
    for d in sorted(seen):
        gap = (dt.date.fromisoformat(d) - REF).days
        print(
            f"    {d}  {'pasada' if gap < 0 else f'faltan {gap}d':10s}  {', '.join(sorted(seen[d]))}"
        )
    print(
        f"    {len(seen)} fechas; después de la de referencia: "
        f"{sum((dt.date.fromisoformat(d) - REF).days > 0 for d in seen)}"
    )

    print("\n[4] Tabla de cierre y clase 'Mostrar' del apéndice")
    for r in c["ledger"][1:]:
        ev = BL.plain(r[1])
        kind = (
            "notshown"
            if BL.RX_NOTSHOWN["es"].search(ev)
            else "facts" if BL.RX_FACTS["es"].search(ev) else "verdict"
        )
        print(f"    {r}  -> data-kind={kind}")
    grp = [k for k, nums in BL.GROUPS if 14 in nums]
    print(f"    grupo del apéndice con el capítulo 14: {grp} ({BL.TXT['es']['ltabs'][grp[0]]})")

    print("\n[5] Figuras: ¿el patrón del sitio lee alt (el pie)?")
    s = z.read("OEBPS/14-00.xhtml").decode("utf-8")
    tags = re.findall(r"<img[^>]*>", s)
    for t in tags:
        print(f"    etiqueta img del libro: orden de atributos {re.findall(r'(\w+)=', t)}")
    print(f"    imgs de load(): {c['imgs']}  (alt es un texto vacío)")
    fixed = [
        (
            re.search(r'src="images/([^"]+)"', t).group(1),
            (re.search(r'alt="([^"]*)"', t) or [None, ""])[1],
        )
        for t in tags
    ]
    print(
        "    leído sin importar el orden: "
        + ", ".join(f"({a}, '{b[:16]}…' {len(b)} car.)" for a, b in fixed)
    )

    print("\n[6] Filas frente al manuscrito (es_v2/14.md)")
    md = open(
        os.path.join(ROOT_ENV, "writing", "es_v2", "14.md"), encoding="utf-8"
    ).read()
    mrows = [
        ln
        for ln in md.splitlines()
        if re.match(r"\| (Brasil|México|Colombia|Chile|Perú)", ln) and ln.count("|") == 7
    ]  # six-column table only
    print(
        f"    manuscrito {len(mrows)}, libro electrónico {len(rows)}, iguales {len(mrows) == len(rows)}"
    )


if __name__ == "__main__":
    main()
