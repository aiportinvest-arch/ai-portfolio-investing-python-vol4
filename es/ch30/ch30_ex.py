"""Soluciones de ejercicios del capítulo 30.

Se comprueban con las funciones de cadena de ch30_try.py y los patrones
de país del sitio.
"""
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ch30_try as T  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

# palabras en inglés y español de build_digitallab.py:189-190
RX_US = re.compile(r"United States|Estados Unidos|401\(k\)|\bIRA\b")
RX_KR = re.compile(r"Korea|Corea|\bIRP\b|\bDC\b")


def stop_and_chain(st):
    vals = [T.value(s) for s in st]
    return T.first_stop(st)[0], T.WORD[T.kleene_and(vals)]


def main():
    print("Ej 1) Si los criptoactivos entran en la lista del decreto"
          " de Corea")
    st = ["abierta"] + T.M["Corea DC, IRP"][1:]
    print("  primer alto / cadena: %s / %s" % stop_and_chain(st))
    st2 = ["abierta", "depende", "abierta", "abierta", "no examinado"]
    print("  y además un fondo al contado en Corea: %s / %s"
          % stop_and_chain(st2))

    print("\nEj 2) Puertas que deben cambiar para que EE. UU. 401(k)"
          " quede abierta")
    st = T.M["EE. UU. 401(k)"]
    need = [T.GATES[i] for i, s in enumerate(st) if T.value(s) != "T"]
    print(f"  {len(need)}: {need}")

    print("\nEj 3) Cuentas donde el primer alto y la cadena difieren\n"
          "      ('no nombrado' = desconocida)")
    for acct, st in T.M.items():
        vals = [T.value(s, False) for s in st]
        first = next(v for v in vals if v != "T")
        chain = T.kleene_and(vals)
        if first != chain:
            a, b = T.WORD[first], T.WORD[chain]
            print(f"  {acct}: primer alto {a}, cadena {b}")

    print("\nEj 4) A dónde mandan los botones de país las filas nuevas")
    rows = ("Japón \u2014 iDeCo", "Hong Kong \u2014 MPF",
            "Corea \u2014 IRP", "Estados Unidos \u2014 403(b)",
            "Corea \u2014 ISA")
    for row in rows:
        if RX_US.search(row):
            reg = "us"
        else:
            reg = "kr" if RX_KR.search(row) else "la"
        print(f"  {row:<28} -> {reg}")


if __name__ == "__main__":
    main()
