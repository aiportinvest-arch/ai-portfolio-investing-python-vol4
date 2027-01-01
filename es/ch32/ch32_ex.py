"""Soluciones de los ejercicios del capítulo 32: se comprueban con los
patrones y las filas de ch32_try.py (biblioteca estándar)."""
import os
import re
import sys
sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch32_try as T  # noqa: E402


def main():
    print("Ej 1) Redacciones que mueven la fila mixta del capítulo 15 al"
          "\n      botón 'No demostrado'")
    for ev in (
        "Mayor volatilidad en 4 de 8 pesos; no se mostró bajo 5%",
        "No se mostró bajo 5%; mayor volatilidad en 4 de 8 pesos",
        "No se mostró en 4 de 8 pesos (mayor en los otros 4)",
    ):
        print(f"  {ev:<57} -> {T.kind(ev)}")

    print("\nEj 2) Un cuarto tipo para las frases de guía ('Véanse')")
    rx_other = re.compile(r"^Véanse ")
    out = {}
    for n, ev in T.ROWS:
        k = "other" if rx_other.search(ev) else T.kind(ev)
        out[k] = out.get(k, 0) + 1
    print("  Total:", out)

    print("\nEj 3) Probar facts primero (frases inventadas de la parte 4)")
    for ev in ("No se mostró bajo 5%; mayor volatilidad desde 5%",
               "No se mostró; tabla de hechos, sin prueba"):
        k = "facts" if T.RX_FACTS.search(ev) else T.kind(ev)
        print(f"  {ev:<52} -> {k}")

    print("\nEj 4) Filas que quedan bajo cada botón, capítulos 32 y 33")
    pick = [(n, ev) for n, ev in T.ROWS if n in (32, 33)]
    for f in ("verdict", "notshown", "facts"):
        left = [n for n, ev in pick if T.kind(ev) == f]
        print(f"  {f:<9} {len(left)} fila(s) {left}")


if __name__ == "__main__":
    main()
