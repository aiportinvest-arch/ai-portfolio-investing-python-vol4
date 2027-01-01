"""Capítulo 30, pruébelo usted mismo: la cadena de cinco puertas.

La matriz de la sección 30.1 del libro original reducida a palabras de
estado. Reducir una celda a una palabra es la lectura de esta edición.
1) Para cada cuenta, la primera puerta donde se detiene (leyendo en
   orden) y el valor de toda la cadena (Y de tres valores).
2) Cambia el supuesto 'no nombrado en una lista cerrada = cerrada' por
   'no nombrado = desconocida'.
3) La alternativa descartada (multiplicar puerta por puerta una
   'probabilidad de estar abierta') y cuánto oscila con las cifras.
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import itertools

GATES = ["1. Ley y regulación", "2. Menú del plan o proveedor",
         "3. Producto y custodia", "4. Impuestos y retiros",
         "5. Costo y riesgo"]
# estado: abierta / cerrada / no nombrado / depende / no examinado
#         n/a (celda '—', ya detenida antes)
M = {
    "EE. UU. 401(k)": ["abierta", "depende", "depende", "abierta", "abierta"],
    "EE. UU. IRA": ["abierta", "depende", "depende", "abierta", "abierta"],
    "Corea DC, IRP": ["no nombrado", "depende", "no nombrado", "abierta",
                      "no examinado"],
    "Chile, México": ["no nombrado", "cerrada", "n/a", "abierta",
                      "no examinado"],
    "Brasil cerradas": ["cerrada", "n/a", "n/a", "abierta", "n/a"],
}
WORD = {"T": "abierta", "F": "cerrada", "U": "desconocida"}


def value(state, name_missing_closed=True):
    """Estado -> tres valores (T abierta, F cerrada, U desconocida)."""
    if state == "abierta":
        return "T"
    if state == "cerrada":
        return "F"
    if state == "no nombrado":
        return "F" if name_missing_closed else "U"
    return "U"                  # depende, no examinado, n/a


def kleene_and(vals):
    """F si alguno es F; si no, U si hay U; T solo si todos son T."""
    if "F" in vals:
        return "F"
    return "U" if "U" in vals else "T"


def first_stop(states, name_missing_closed=True):
    for g, s in zip(GATES, states):
        if value(s, name_missing_closed) != "T":
            return g, s
    return None, None


def main():
    for closed in (True, False):
        if closed:
            print("Supuesto del libro: 'no nombrado' en lista cerrada"
                  " = cerrada")
        else:
            print("Supuesto cambiado: 'no nombrado' = desconocida")
        for acct, st in M.items():
            vals = [value(s, closed) for s in st]
            g, s = first_stop(st, closed)
            tf, n_open = "".join(vals), vals.count("T")
            chain = WORD[kleene_and(vals)]
            print(f"  {acct:<15} {tf}  abiertas {n_open}/5, cadena {chain}")
            print(f"      primer alto: {g} ({s})")
        ok = [a for a, st in M.items()
              if kleene_and([value(s, closed) for s in st]) == "T"]
        print("  Cuentas abiertas en las cinco puertas:",
              ", ".join(ok) if ok else "ninguna")
        print()
    print("Puerta 1 de IRA leída 'sin prohibición = desconocida':")
    st = ["no examinado"] + M["EE. UU. IRA"][1:]
    chain = WORD[kleene_and([value(s) for s in st])]
    print("  primer alto:", first_stop(st)[0], "/ cadena:", chain)
    print()
    print("Alternativa descartada: multiplicar 'probabilidades'")
    print("  (401(k); puertas 1, 4 y 5 puestas en 1)")
    print(f"  puerta 2 0.5, puerta 3 0.5 -> cadena"
          f" {1 * 0.5 * 0.5 * 1 * 1:.2f}")
    grid = [0.3, 0.5, 0.7, 0.9]
    pairs = itertools.product(grid, grid)
    prods = sorted(set(round(a * b, 3) for a, b in pairs))
    lo, hi = prods[0], prods[-1]
    print(f"  puertas 2 y 3 elegidas de {grid}")
    print(f"  la cadena va de {lo:.2f} a {hi:.2f}, {len(prods)} valores")
    print(f"  mismos textos, pero {hi / lo:.1f} veces de diferencia según"
          " las cifras elegidas")


if __name__ == "__main__":
    main()
