"""Capítulo 21, cámbielo: tasa al ahorrar y al retirar, el plazo y cómo
tributa una cuenta gravable (solo biblioteca estándar, supuestos
ilustrativos)."""
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("A) tradicional / Roth = (1 - t salida) / (1 - t entrada)"
      "  (sin rend. ni plazo)")
outs = (0.0, 0.12, 0.22, 0.32)
print("   ent\\sal   " + "".join(f"{t:>8.0%}" for t in outs))
for t_in in (0.12, 0.22, 0.32):
    print(f"   {t_in:>8.0%}  " + "".join(
        f"{(1 - t_out) / (1 - t_in):>8.3f}" for t_out in outs))

print("B) 5% al año, 22% (entrada, salida, ganancias):"
      " disponible de 100")
print("   años    trad.     Roth  gravable(fin) gravable(anual)")
for yrs in (10, 20, 30, 40):
    g = 1.05 ** yrs
    trad, roth = 100 * g * 0.78, 78 * g
    end = 78 + 78 * (g - 1) * 0.78
    yearly = 78 * (1 + 0.05 * 0.78) ** yrs
    print(f"   {yrs:>3}a  {trad:>7.1f}  {roth:>7.1f}  {end:>11.1f}"
          f"  {yearly:>14.1f}")

print("C) tasa bruta para 3, 4, 5% neto (impuesto 0, 10, 22, 32%)")
for net in (0.03, 0.04, 0.05):
    print(f"   neto {net:.0%}: " + ", ".join(
        f"{t:.0%}→{net / (1 - t):.2%}"
        for t in (0.0, 0.10, 0.22, 0.32)))
