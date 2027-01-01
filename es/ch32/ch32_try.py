"""Capítulo 32, pruébelo usted mismo: aplicar los patrones de filas de
la pestaña del apéndice a las tablas de cierre de los capítulos 21-33.

Los patrones en español de build_digitallab.py:99-101 se copian tal
cual. Los textos de las filas son las primeras palabras de la celda
«Lo que dice la evidencia» de cada tabla de cierre del libro original.
El orden de las pruebas es el de build_digitallab.py:168 (no mostrado,
luego hechos, si no veredicto). Solo biblioteca estándar.
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import re

RX_NOTSHOWN = re.compile(r"^No se mostr[oó]|^No demostrad", re.I)
RX_FACTS = re.compile(r"sin prueba|^Tabla de hechos"
                      r"|^Resultados de escenarios|^Solo descripci"
                      r"|^Aritm|^Comparaci[oó]n de divulg", re.I)
ROWS = [
    (21, "Mapa y aritmética, sin prueba"),
    (22, "Tabla de hechos, sin prueba"),
    (23, "Tabla de hechos, sin prueba"),
    (24, "Resultados de escenarios; sin prueba"),
    (25, "Resultados de escenarios; sin prueba"),
    (26, "Resultados de escenarios; sin prueba"),
    (27, "Resultados de escenarios; sin prueba"),
    (28, "Sensibilidad, sin prueba"),
    (29, "Descripción de estrés, sin prueba y sin probabilidad"),
    (30, "Matriz, sin prueba"), (31, "Aritmética, sin prueba"),
    (32, "Mapa, sin prueba"), (33, "Véanse 33.1 y 33.2"),
]


def kind(ev, ns=RX_NOTSHOWN, fa=RX_FACTS, default="verdict"):
    if ns.search(ev):
        return "notshown"
    return "facts" if fa.search(ev) else default


def count(kinds):
    out = {}
    for k in kinds:
        out[k] = out.get(k, 0) + 1
    return out


def main():
    print("1) Los patrones del sitio tal cual")
    kinds = []
    for n, ev in ROWS:
        k = kind(ev)
        kinds.append(k)
        mark = "  <- botón Veredictos" if k == "verdict" else ""
        print(f"  C{n} {ev:<52} -> {k}{mark}")
    print("  Total:", count(kinds))
    ev29 = ROWS[8][1]
    print("  C29: coincide 'sin prueba'",
          bool(re.search("sin prueba", ev29)),
          "/ empieza 'Resultados'",
          bool(re.search("^Resultados de escenarios", ev29)))

    print("\n2) Si el valor por defecto fuera facts y no verdict")
    print("  Total:", count(kind(ev, default="facts")
                            for _, ev in ROWS))

    print("\n3) Si 'sin prueba' se atara también al inicio (^)")
    fa2 = re.compile("^(?:" + RX_FACTS.pattern + ")", re.I)
    print("  Total:", count(kind(ev, fa=fa2) for _, ev in ROWS))

    print("\n4) Hallazgo y 'no se mostró' en una fila (texto inventado)")
    for ev in ("Mayor volatilidad desde 5%; no se mostró bajo 5%",
               "No se mostró bajo 5%; mayor volatilidad desde 5%",
               "Tabla de hechos, sin prueba; una celda no se mostró",
               "No se mostró; tabla de hechos, sin prueba"):
        print(f"  {ev:<52} -> {kind(ev)}")


if __name__ == "__main__":
    main()
