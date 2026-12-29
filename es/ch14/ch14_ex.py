"""Capítulo 14, ejercicios (biblioteca estándar). Patrones del sitio."""

import datetime as dt
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("[Ej.1] Fechas pasadas y pendientes al 2026-11-01")
ev = {
    "2026-10-01": "parte eFX en vigor, rige la 589",
    "2026-10-30": "primera fecha (reemplazada)",
    "2026-11-06": "veto a proveedores no autorizados",
}
R = dt.date(2026, 11, 1)
for d, w in ev.items():
    g = (dt.date.fromisoformat(d) - R).days
    print(f"  {d} {w}: {'pasada' if g < 0 else f'faltan {g}d'}")

print("\n[Ej.2] Sin la res. 589, ¿cuánto llevaría en vigor al 2026-11-01?")
print(
    f"  primera fecha 2026-10-30: {(R - dt.date(2026, 10, 30)).days} días en vigor "
    f"(con la 589: faltan {(dt.date(2026, 11, 6) - R).days} días)"
)

print("\n[Ej.3] Leer src y alt sin importar el orden de atributos")
SITE = r'<img[^>]*src="images/([^"]+)"[^>]*?(?:alt="([^"]*)")?[^>]*>'
for tag in (
    '<img alt="Fig 1" src="images/a.png"/>',
    '<img src="images/a.png" alt="Fig 1"/>',
    '<img src="images/a.png"/>',
):
    m = re.search(SITE, tag)
    fx = (
        re.search(r'src="images/([^"]+)"', tag).group(1),
        (re.search(r'alt="([^"]*)"', tag) or [None, ""])[1],
    )
    print(f"  {tag}\n    sitio {m.groups()}  corregido {fx}")

print("\n[Ej.4] Clases 'Mostrar' del apéndice (patrones en español)")
NOT = re.compile(r"^No se mostr[oó]|^No demostrad", re.I)
FREE = re.compile(r"no se mostr[oó]|no demostrad", re.I)  # sin ^
FACT = re.compile(
    r"sin prueba|^Tabla de hechos|^Resultados de escenarios|"
    r"^Solo descripci|^Aritm|^Comparaci[oó]n de divulg",
    re.I,
)


def kind(pattern, s):
    if pattern.search(s):
        return "notshown"
    return "facts" if FACT.search(s) else "verdict"


print("  con ^     sin ^      frase")
for s in (
    "Tabla de hechos; sin prueba",
    "No se mostró más allá de la vara en 4 de 4",
    "Solo descripción (diez pares): la volatilidad persistió, "
    "el desempeño no",
    "Mayor en la segunda mitad para ether–acciones; no se mostró "
    "más allá de la vara en los otros 3",
    "Mayor volatilidad en 4 de 8 pesos (5% y más); no se mostró "
    "más allá de la vara por debajo de 5%",
):
    print(f"  {kind(NOT, s):8s}  {kind(FREE, s):9s}  {s}")
