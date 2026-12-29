"""Capítulo 14, pruébelo: fechas de las resoluciones de Brasil, etc.

Solo biblioteca estándar. Fechas del capítulo 14 del libro original y
su Figura 14-1. El XHTML de (2) es un archivo de capítulo ficticio.
"""

import datetime as dt
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")  # salida UTF-8 también con -I

EVENTS = [
    ("2025-11-10", "Res. 519, 520 adoptadas (autorización, negocio)"),
    ("2026-02-02", "Res. 519, 520 en vigor (519 art.28, 520 art.92)"),
    ("2026-04-30", "Res. 561 adoptada (eFX sin activos virtuales)"),
    ("2026-09-23", "Res. 589 adoptada (cambia fecha y alcance)"),
    ("2026-10-01", "Parte eFX de res. 561 en vigor; rige res. 589"),
    ("2026-10-30", "Primera fecha (reemplazada) / registro eFX"),
    ("2026-11-06", "Veto a proveedores no autorizados (589)"),
]


def split(ref):
    ref = dt.date.fromisoformat(ref)
    for d, what in EVENTS:
        day = dt.date.fromisoformat(d)
        gap = (day - ref).days
        state = "pasada" if gap < 0 else ("hoy" if gap == 0 else f"faltan {gap}d")
        print(f"  {d}  {state:10s}  {what}")


# Patrones de build_digitallab.table_rows (tabla -> filas -> celdas)
def table_rows(xhtml):
    tbs = re.findall(r"<table.*?</table>", xhtml, re.S)
    out = []
    for tb in tbs:
        rows = [
            [
                re.sub(
                    r"\s+",
                    " ",
                    re.sub(r"<(?!/?(?:b|strong|i|em|sup|sub)\b)[^>]+>", "", c),
                ).strip()
                for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)
            ]
            for r in re.findall(r"<tr>(.*?)</tr>", tb, re.S)
        ]
        out.append(rows)
    return out


FAKE = """<html><body><h1>Capítulo 14: Vías legales</h1>
<table><tr><th>País</th><th>Etapa</th><th>Estado de la fuente</th></tr>
<tr><td>Brasil: autorización</td><td>En vigor 2026-02-02</td><td>primaria</td></tr>
<tr><td>México</td><td>En vigor</td><td><span class="x">primaria en parte</span></td></tr>
<tr><td>Colombia</td><td>Proyecto de ley</td><td>secundaria</td></tr></table>
<p>Texto …</p>
<table><tr><th>Afirmación</th><th>Documento</th></tr><tr><td>Fechas de Brasil</td><td>Res. 519, 520</td></tr></table>
<table><tr><th>Lo que se comparó</th><th>Lo que dice la evidencia</th><th>Vara</th></tr>
<tr><td>Vías legales en cinco países</td><td><b>Tabla de hechos</b>; sin prueba</td><td>Fecha de referencia 2026-10-08</td></tr></table>
<img src="images/fig_c14_brazil.png" alt="Figura 14-1. Fechas de Brasil"/>
</body></html>"""


def main():
    for ref in ("2026-10-08", "2026-12-19"):
        print(f"[1] fecha de referencia {ref}")
        split(ref)
    a, b = dt.date(2026, 10, 30), dt.date(2026, 11, 6)
    print(f"  días que la res. 589 movió la fecha del veto: {(b - a).days}")
    print(
        f"  res. 519/520, de adopción a vigor: {(dt.date(2026, 2, 2) - dt.date(2025, 11, 10)).days} días"
    )
    print(
        f"  res. 561, de adopción a la parte eFX: {(dt.date(2026, 10, 1) - dt.date(2026, 4, 30)).days} días"
    )

    print("\n[2] Leer tablas de un capítulo ficticio (table_rows)")
    tbs = table_rows(FAKE)
    for i, t in enumerate(tbs):
        print(f"  tabla {i}: {len(t)} filas, encabezado {t[0]}")
    led = tbs[-1]
    print(f"  cierre (última tabla) = tabla {len(tbs) - 1}: {led[1]}")
    print(f"  sin etiquetas span, con b: {tbs[0][2][2]!r}, {led[1][1]!r}")
    imgs = re.findall(
        r'<img[^>]*src="images/([^"]+)"[^>]*?(?:alt="([^"]*)")?[^>]*>', FAKE
    )
    print(f"  imagen: {imgs}")

    print("\n[3] Conteo del estado de la fuente (última celda)")
    cnt = {}
    for r in tbs[0][1:]:
        cnt[r[-1]] = cnt.get(r[-1], 0) + 1
    print("  " + ", ".join(f"{k}: {v} fila(s)" for k, v in cnt.items()))


if __name__ == "__main__":
    main()
